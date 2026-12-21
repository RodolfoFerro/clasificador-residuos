# /// script
# requires-python = ">=3.11"
# dependencies = ["requests==2.34.2"]
# ///
"""Envía fotos a la API y muestra las respuestas.

Uso::

    python probar_api.py                    # todas las de fotos_prueba/
    python probar_api.py mi_foto.jpg        # una foto tuya
    python probar_api.py --url https://...  # la API publicada

Con uv no hace falta instalar nada: ``uv run probar_api.py`` lee las
dependencias del bloque ``# /// script`` de arriba.
"""

import argparse
import sys
from pathlib import Path

import requests

argumentos = argparse.ArgumentParser(
    description="Prueba la API del clasificador de residuos."
)
argumentos.add_argument("fotos", nargs="*", type=Path, help="fotos a enviar")
argumentos.add_argument(
    "--url", default="http://127.0.0.1:8000", help="dirección de la API"
)
opciones = argumentos.parse_args()

url = opciones.url.rstrip("/")
fotos = opciones.fotos or sorted(
    (Path(__file__).parent / "fotos_prueba").glob("*.jpg")
)

try:
    salud = requests.get(f"{url}/salud", timeout=60)
    salud.raise_for_status()
except requests.RequestException as error:
    sys.exit(f"La API no responde en {url}. ¿Está encendida?\n{error}")
print(f"API lista · modelo {salud.json()['version_modelo']}\n")

for ruta in fotos:
    with open(ruta, "rb") as archivo:
        respuesta = requests.post(
            f"{url}/predecir", files={"foto": archivo}, timeout=60
        )
    if respuesta.ok:
        r = respuesta.json()
        aviso = "" if r["seguro"] else "  ← no está seguro"
        print(
            f"{ruta.name:24s} {r['clase']:15s} {r['confianza']:6.1%}  "
            f"{r['milisegundos']:5.0f} ms{aviso}"
        )
    else:
        print(
            f"{ruta.name:24s} Error {respuesta.status_code}: {respuesta.text}"
        )
