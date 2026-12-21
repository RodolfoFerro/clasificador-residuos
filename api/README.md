# API del clasificador de residuos

Recibe la foto de un objeto y responde si es cartón, vidrio, metal, papel, plástico o basura
general.

| Archivo | ¿Qué hace? |
|---|---|
| `modelo/residuos_resnet18.pt` | El modelo exportado desde el cuaderno 09. Reemplázalo por el tuyo. |
| `modelo.py` | Carga el modelo, prepara la foto y predice. |
| `app.py` | La API: `GET /salud` y `POST /predecir`. |
| `probar_api.py` | Envía fotos a la API y muestra las respuestas. |
| `Dockerfile` | Instrucciones para empaquetar la API en un contenedor. |

## Ejecutarla en tu computadora

Abre esta carpeta en VS Code y una terminal (**Terminal → New Terminal**).

### Con el entorno general del repositorio

Si ya preparaste el entorno como indica el README principal:

```bash
uvicorn app:app --reload              # con el entorno activado
uv run uvicorn app:app --reload       # o con uv, sin activarlo
```

### Con uv, solo esta carpeta

[uv](https://docs.astral.sh/uv/) instala Python y las bibliotecas de `requirements.txt` por
ti, sin crear entornos a mano. La primera vez tarda unos minutos porque descarga PyTorch.

```bash
uv run --no-project --python 3.12 --with-requirements requirements.txt uvicorn app:app --reload
```

Cuando aparezca `Application startup complete`, abre <http://127.0.0.1:8000/docs> o, en
**otra** terminal:

```bash
uv run probar_api.py                  # las fotos de fotos_prueba/
uv run probar_api.py mi_foto.jpg      # una foto tuya
```

### Con pip

Necesitas Python 3.11, 3.12 o 3.13 (esta carpeta tiene sus propias versiones):

```bash
# 1. Crear y activar un entorno virtual
python3 -m venv .venv
source .venv/bin/activate        # macOS y Linux
.venv\Scripts\activate           # Windows

# 2. Instalar las bibliotecas (PyTorch tarda unos minutos)
pip install -r requirements.txt

# 3. Encender la API
uvicorn app:app --reload
```

La primera vez puede tardar varios segundos en encender. Cuando aparezca
`Application startup complete`, abre <http://127.0.0.1:8000/docs> o, en **otra** terminal con
el entorno activado:

```bash
python probar_api.py                  # las fotos de fotos_prueba/
python probar_api.py mi_foto.jpg      # una foto tuya
```

Fíjate en `no_es_un_residuo.jpg`: es un perro, y el modelo responde "plástico".

## Ejecutarla con Docker (opcional)

```bash
docker build -t api-residuos .
docker run --rm -p 8080:8080 api-residuos
uv run probar_api.py --url http://127.0.0.1:8080   # o: python probar_api.py --url ...
```
