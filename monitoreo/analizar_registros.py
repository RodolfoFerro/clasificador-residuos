"""Analiza los registros del clasificador semana por semana.

Lee los registros JSON que deja la API (o la simulación), calcula las señales
de monitoreo de cada semana, las compara con las primeras semanas (la
referencia) y marca alertas. Las líneas que no son JSON se ignoran, así que
sirve también con la salida completa de ``uvicorn``. Uso::

    python analizar_registros.py registros_simulados.jsonl
    python analizar_registros.py registros.jsonl --referencia 2

Para guardar los registros de la API mientras funciona::

    uvicorn app:app > ../monitoreo/registros.jsonl
"""

import argparse
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt

AQUI = Path(__file__).parent
CLASES = ["cartón", "vidrio", "metal", "papel", "plástico", "basura general"]

# Umbrales de alerta: se acuerdan con el equipo antes de publicar el modelo
CAIDA_CONFIANZA = 0.05  # la confianza promedio baja más de 0.05
AUMENTO_DUDAS = 1.5  # el % de "no estoy seguro" crece más de 1.5 veces
CAMBIO_CLASES = 0.15  # más del 15 % de las predicciones cambió de clase
EXACTITUD_MINIMA = 0.85  # exactitud estimada con las respuestas de usuarios


def leer(archivo):
    """Lee las líneas JSON del archivo e ignora todo lo demás.

    Returns
    -------
    list of dict
        Registros con su ``fecha`` convertida a ``datetime``.
    """
    registros = []
    for linea in Path(archivo).read_text(encoding="utf-8").splitlines():
        if not linea.startswith("{"):
            continue
        registro = json.loads(linea)
        if "fecha" in registro:
            registro["fecha"] = datetime.fromisoformat(registro["fecha"])
            registros.append(registro)
    return registros


def por_semana(registros):
    """Agrupa los registros por semana, contando desde el primer lunes."""
    lunes = min(r["fecha"] for r in registros).date()
    lunes -= timedelta(days=lunes.weekday())
    semanas = defaultdict(list)
    for registro in registros:
        semanas[(registro["fecha"].date() - lunes).days // 7 + 1].append(
            registro
        )
    return dict(sorted(semanas.items()))


def resumir(registros):
    """Calcula las señales de monitoreo de un grupo de registros."""
    predicciones = [r for r in registros if r["evento"] == "prediccion"]
    respuestas = [r for r in registros if r["evento"] == "retroalimentacion"]
    n = len(predicciones)
    conteo = Counter(r["clase"] for r in predicciones)
    return {
        "n": n,
        "confianza": sum(r["confianza"] for r in predicciones) / n,
        "dudas": sum(not r["seguro"] for r in predicciones) / n,
        "clases": {clase: conteo[clase] / n for clase in CLASES},
        "respuestas": len(respuestas),
        "exactitud": (
            sum(r["acerto"] for r in respuestas) / len(respuestas)
            if respuestas
            else None
        ),
    }


def cambio_de_clases(actual, referencia):
    """Fracción de las predicciones que "cambió de clase" (de 0 a 1).

    Es la mitad de la suma de las diferencias entre las dos distribuciones:
    0 si son idénticas y 1 si no se parecen en nada.
    """
    return sum(abs(actual[c] - referencia[c]) for c in CLASES) / 2


def alertas(resumen, referencia):
    """Lista de alertas de una semana comparada con la referencia."""
    avisos = []
    if resumen["confianza"] < referencia["confianza"] - CAIDA_CONFIANZA:
        avisos.append("confianza baja")
    if resumen["dudas"] > referencia["dudas"] * AUMENTO_DUDAS:
        avisos.append("más dudas")
    if cambio_de_clases(resumen["clases"], referencia["clases"]) > (
        CAMBIO_CLASES
    ):
        avisos.append("clases distintas")
    if (
        resumen["exactitud"] is not None
        and resumen["exactitud"] < EXACTITUD_MINIMA
    ):
        avisos.append("exactitud baja")
    return avisos


def margen(exactitud, n):
    """Margen aproximado (95 %) de una exactitud estimada con ``n`` datos."""
    return 1.96 * math.sqrt(exactitud * (1 - exactitud) / n)


def graficar(semanas, resumenes, referencia, n_referencia, salida):
    """Dibuja las cuatro señales semana por semana."""
    fig, ejes = plt.subplots(2, 2, figsize=(10, 6.2), layout="constrained")
    zona = {"color": "#e8f5d0", "zorder": 0}
    for eje in ejes.flat:
        eje.axvspan(0.5, n_referencia + 0.5, **zona)
        eje.set_xticks(semanas)
        eje.grid(alpha=0.3)
        eje.spines[["top", "right"]].set_visible(False)

    eje = ejes[0, 0]
    eje.plot(semanas, [r["confianza"] for r in resumenes], "o-")
    eje.axhline(referencia["confianza"] - CAIDA_CONFIANZA, ls="--", c="red")
    eje.set_title("Confianza promedio (sin etiquetas)")

    eje = ejes[0, 1]
    eje.plot(semanas, [100 * r["dudas"] for r in resumenes], "o-", c="C1")
    eje.axhline(100 * referencia["dudas"] * AUMENTO_DUDAS, ls="--", c="red")
    eje.set_title("% de «no estoy seguro» (sin etiquetas)")

    eje = ejes[1, 0]
    abajo = [0] * len(semanas)
    for clase in CLASES:
        valores = [100 * r["clases"][clase] for r in resumenes]
        eje.bar(semanas, valores, bottom=abajo, label=clase)
        abajo = [a + v for a, v in zip(abajo, valores)]
    eje.set_ylim(0, 100)
    eje.set_title("Predicciones por clase (%)")

    eje = ejes[1, 1]
    con_datos = [
        (s, r)
        for s, r in zip(semanas, resumenes)
        if r["exactitud"] is not None
    ]
    eje.errorbar(
        [s for s, _ in con_datos],
        [100 * r["exactitud"] for _, r in con_datos],
        yerr=[
            100 * margen(r["exactitud"], r["respuestas"]) for _, r in con_datos
        ],
        fmt="o-",
        c="C2",
        capsize=3,
    )
    eje.axhline(100 * EXACTITUD_MINIMA, ls="--", c="red")
    eje.set_title("Exactitud según los usuarios (con etiquetas)")
    for eje in ejes[1]:
        eje.set_xlabel("Semana")
    fig.legend(
        *ejes[1, 0].get_legend_handles_labels(),
        loc="outside lower center",
        ncols=len(CLASES),
        fontsize=8,
        frameon=False,
    )
    fig.suptitle(
        "Zona verde: semanas de referencia · línea roja: umbral de alerta",
        fontsize=9,
        color="#555555",
    )
    fig.savefig(salida, dpi=200, facecolor="white")
    print(f"\nGráfica en {salida}")


def main():
    """Lee los registros, imprime la tabla semanal y dibuja la gráfica."""
    argumentos = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argumentos.add_argument("registros", type=Path)
    argumentos.add_argument(
        "--referencia",
        type=int,
        default=3,
        help="semanas iniciales que se toman como lo normal",
    )
    argumentos.add_argument(
        "--grafica", type=Path, default=AQUI / "monitoreo.png"
    )
    opciones = argumentos.parse_args()

    grupos = por_semana(leer(opciones.registros))
    semanas = list(grupos)
    resumenes = [resumir(grupos[s]) for s in semanas]
    inicio = [r for s in semanas[: opciones.referencia] for r in grupos[s]]
    referencia = resumir(inicio)

    print(
        f"Referencia (semanas 1 a {opciones.referencia}): confianza "
        f"{referencia['confianza']:.3f} · dudas {referencia['dudas']:.1%}\n"
    )
    print("Semana  Fotos  Confianza  Dudas  Cambio  Exactitud*   Alertas")
    for semana, r in zip(semanas, resumenes):
        cambio = cambio_de_clases(r["clases"], referencia["clases"])
        exactitud = (
            f"{r['exactitud']:.0%} ({r['respuestas']:2d})"
            if r["exactitud"] is not None
            else "—"
        )
        avisos = ", ".join(alertas(r, referencia)) or "—"
        print(
            f"{semana:6d} {r['n']:6d} {r['confianza']:10.3f} "
            f"{r['dudas']:6.1%} {cambio:7.1%}  {exactitud:>9s}   {avisos}"
        )
    print(
        "\n* Según los usuarios que respondieron «¿Acertó?» "
        "(entre paréntesis)."
    )
    graficar(
        semanas, resumenes, referencia, opciones.referencia, opciones.grafica
    )


if __name__ == "__main__":
    main()
