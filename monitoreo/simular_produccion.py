"""Simula 12 semanas de uso del clasificador en producción.

La historia: el clasificador funciona en la app de reciclaje de una escuela.
Este script genera los registros que habría dejado la API durante 12 semanas,
con el mismo formato JSON de ``api/app.py``, para practicar el monitoreo.

- Semanas 1 a 3: fotos parecidas a las del entrenamiento.
- Semanas 4 a 12: cada semana llegan más fotos "de celular" (más oscuras, con
  luz cálida, algo borrosas, con el objeto más pequeño y un fondo cargado).
- Semana 7: una actualización de la app envía miniaturas de 64 x 48 píxeles
  para ahorrar datos. Se corrige la semana siguiente.
- Semanas 9 a 12 (diciembre): llegan tres veces más botellas de vidrio.
- 1 de cada 10 usuarios responde "¿Acertó?": son las únicas etiquetas.

Es una simulación: las fotos son de TrashNet (las que el modelo no vio al
entrenarse) con cambios hechos por código. Uso::

    python simular_produccion.py            # escribe registros_simulados.jsonl
"""

import argparse
import json
import random
import sys
import urllib.request
import zipfile
from datetime import date, datetime, time, timedelta
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from sklearn.model_selection import train_test_split

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI.parent / "api"))
from modelo import ClasificadorResiduos

URL = (
    "https://huggingface.co/datasets/garythung/trashnet/resolve/main/"
    "dataset-resized.zip"
)
CARPETA = AQUI / "datos" / "dataset-resized"
CARPETAS = ["cardboard", "glass", "metal", "paper", "plastic", "trash"]
SEMILLA = 42
INICIO = date(2026, 10, 5)  # lunes de la semana 1
FOTOS_POR_SEMANA = 250
TASA_RESPUESTA = 0.10  # usuarios que contestan "¿Acertó?"

# Fracción de fotos "de celular" en cada semana (semanas 1 a 12)
CELULAR = [0, 0, 0, 0.15, 0.3, 0.45, 0.55, 0.65, 0.75, 0.8, 0.85, 0.9]
SEMANA_MINIATURAS = 7
SEMANAS_DICIEMBRE = range(9, 13)


def descargar_datos():
    """Descarga TrashNet (43 MB) si aún no está en ``datos/``."""
    if CARPETA.exists():
        return
    CARPETA.parent.mkdir(parents=True, exist_ok=True)
    archivo_zip = CARPETA.parent / "trashnet.zip"
    print("Descargando TrashNet (43 MB)...")
    urllib.request.urlretrieve(URL, archivo_zip)
    with zipfile.ZipFile(archivo_zip) as z:
        z.extractall(CARPETA.parent)


def fotos_no_vistas():
    """Fotos de validación y prueba: las que el modelo no vio al entrenarse.

    Repite la división del cuaderno (70/15/15, estratificada, semilla 42).

    Returns
    -------
    list of tuple of (pathlib.Path, int)
        Ruta de cada foto y su clase real.
    """
    rutas, etiquetas = [], []
    for indice, carpeta in enumerate(CARPETAS):
        for ruta in sorted((CARPETA / carpeta).glob("*.jpg")):
            rutas.append(ruta)
            etiquetas.append(indice)
    etiquetas = np.array(etiquetas)
    indices = np.arange(len(rutas))
    _, resto = train_test_split(
        indices, test_size=0.30, stratify=etiquetas, random_state=SEMILLA
    )
    return [(rutas[i], int(etiquetas[i])) for i in resto]


def fondo(ancho, alto, azar):
    """Un fondo cargado: mesa de madera, escritorio gris o similar."""
    color = np.array(
        azar.choice(
            [(120, 85, 55), (95, 95, 100), (160, 130, 95), (60, 60, 65)]
        ),
        dtype=float,
    )
    ruido = np.random.default_rng(azar.randrange(10**6)).normal(
        0, 18, (alto // 8, ancho // 8, 3)
    )
    textura = np.clip(color + ruido, 0, 255).astype("uint8")
    return Image.fromarray(textura).resize((ancho, alto), Image.BILINEAR)


def foto_de_celular(imagen, intensidad, azar):
    """Convierte una foto de TrashNet en una foto "de celular".

    Parameters
    ----------
    imagen : PIL.Image.Image
        Foto original (fondo claro y liso).
    intensidad : float
        De 0 (sin cambios) a 1 (cambio máximo).
    azar : random.Random
        Generador de números aleatorios.

    Returns
    -------
    PIL.Image.Image
        Foto más pequeña dentro de un fondo cargado, más oscura, con luz
        cálida y algo borrosa.
    """
    ancho, alto = imagen.size
    escala = 1 - 0.45 * intensidad
    objeto = imagen.resize((int(ancho * escala), int(alto * escala)))
    foto = fondo(ancho, alto, azar)
    foto.paste(
        objeto,
        (
            azar.randint(0, ancho - objeto.width),
            azar.randint(0, alto - objeto.height),
        ),
    )
    foto = ImageEnhance.Brightness(foto).enhance(1 - 0.45 * intensidad)
    rojo, verde, azul = foto.split()
    rojo = rojo.point(lambda v: min(255, v * (1 + 0.15 * intensidad)))
    azul = azul.point(lambda v: v * (1 - 0.2 * intensidad))
    foto = Image.merge("RGB", (rojo, verde, azul))
    return foto.filter(ImageFilter.GaussianBlur(1.5 * intensidad))


def miniatura(imagen):
    """El error de la semana 7: la app envía la foto a 64 x 48 píxeles."""
    return imagen.resize((64, 48)).resize(imagen.size)


def simular(salida):
    """Genera los registros de las 12 semanas en ``salida``."""
    azar = random.Random(SEMILLA)
    fotos = fotos_no_vistas()
    clasificador = ClasificadorResiduos()
    vidrio = CARPETAS.index("glass")
    with open(salida, "w", encoding="utf-8") as archivo:
        for semana, celular in enumerate(CELULAR, start=1):
            pesos = [
                3 if semana in SEMANAS_DICIEMBRE and clase == vidrio else 1
                for _, clase in fotos
            ]
            elegidas = azar.choices(fotos, weights=pesos, k=FOTOS_POR_SEMANA)
            aciertos = 0
            for ruta, clase in elegidas:
                imagen = Image.open(ruta).convert("RGB")
                if azar.random() < celular:
                    intensidad = azar.uniform(0.4, 1.0)
                    imagen = foto_de_celular(imagen, intensidad, azar)
                if semana == SEMANA_MINIATURAS:
                    imagen = miniatura(imagen)
                resultado = clasificador.predecir(imagen)
                momento = datetime.combine(
                    INICIO
                    + timedelta(weeks=semana - 1, days=azar.randrange(7)),
                    time(azar.randrange(8, 20), azar.randrange(60)),
                ).isoformat()
                acerto = resultado["clase"] == clasificador.clases[clase]
                aciertos += acerto
                registros = [
                    {
                        "evento": "prediccion",
                        "fecha": momento,
                        "clase": resultado["clase"],
                        "confianza": resultado["confianza"],
                        "seguro": resultado["seguro"],
                        "version_modelo": clasificador.version,
                    }
                ]
                if azar.random() < TASA_RESPUESTA:
                    registros.append(
                        {
                            "evento": "retroalimentacion",
                            "fecha": momento,
                            "clase": resultado["clase"],
                            "acerto": acerto,
                        }
                    )
                for registro in registros:
                    archivo.write(json.dumps(registro, ensure_ascii=False))
                    archivo.write("\n")
            print(
                f"Semana {semana:2d}: {FOTOS_POR_SEMANA} fotos, "
                f"{celular:.0%} de celular · exactitud real "
                f"{aciertos / FOTOS_POR_SEMANA:.1%} (el monitoreo no la ve)"
            )
    print(f"\nRegistros en {salida}")


def main():
    """Descarga los datos si hace falta y simula las 12 semanas."""
    argumentos = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argumentos.add_argument(
        "--salida", type=Path, default=AQUI / "registros_simulados.jsonl"
    )
    opciones = argumentos.parse_args()
    descargar_datos()
    simular(opciones.salida)


if __name__ == "__main__":
    main()
