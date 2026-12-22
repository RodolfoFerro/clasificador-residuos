"""API del clasificador de residuos.

Para ejecutarla en tu computadora::

    uvicorn app:app --reload

Después abre http://127.0.0.1:8000/docs para probarla desde el navegador.
"""

import io
import json
import time
from datetime import UTC, datetime

from fastapi import FastAPI, File, HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from modelo import ClasificadorResiduos

TAMANO_MAXIMO = 10 * 1024 * 1024  # 10 MB

app = FastAPI(
    title="Clasificador de residuos",
    description="Recibe una foto y responde de qué material es el objeto.",
    version="1.0.0",
)

# El modelo se carga UNA vez, al encender la API, y no en cada petición
clasificador = ClasificadorResiduos()


@app.get("/")
def inicio():
    """Da la bienvenida e indica dónde está la documentación."""
    return {
        "mensaje": "API del clasificador de residuos",
        "documentacion": "/docs",
    }


@app.get("/salud")
def salud():
    """Indica si la API está lista y qué versión del modelo usa."""
    return {
        "estado": "ok",
        "version_modelo": clasificador.version,
        "clases": clasificador.clases,
    }


@app.post("/predecir")
def predecir(
    foto: UploadFile = File(description="Foto JPG, PNG o WebP de un objeto"),
):
    """Clasifica la foto enviada."""
    contenido = foto.file.read(TAMANO_MAXIMO + 1)
    if len(contenido) > TAMANO_MAXIMO:
        raise HTTPException(
            status_code=413, detail="La foto pesa más de 10 MB."
        )
    try:
        imagen = Image.open(io.BytesIO(contenido))
        imagen.load()
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise HTTPException(
            status_code=400, detail="El archivo no es una imagen válida."
        ) from None

    inicio_prediccion = time.perf_counter()
    resultado = clasificador.predecir(imagen)
    resultado["milisegundos"] = round(
        (time.perf_counter() - inicio_prediccion) * 1000, 1
    )
    resultado["version_modelo"] = clasificador.version

    # Registro para el seguimiento. Guardamos la respuesta, nunca la foto
    # del usuario.
    print(
        json.dumps(
            {
                "evento": "prediccion",
                "fecha": datetime.now(UTC).isoformat(timespec="seconds"),
                "clase": resultado["clase"],
                "confianza": resultado["confianza"],
                "seguro": resultado["seguro"],
                "milisegundos": resultado["milisegundos"],
                "version_modelo": clasificador.version,
            },
            ensure_ascii=False,
        ),
        flush=True,
    )
    return resultado
