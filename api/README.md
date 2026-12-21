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

Necesitas Python 3.11, 3.12 o 3.13. Abre esta carpeta en VS Code y una terminal
(**Terminal → Nueva terminal**):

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
python probar_api.py --url http://127.0.0.1:8080
```
