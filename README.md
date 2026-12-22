# Clasificador de residuos: del cuaderno a producción

Material de la sesión 9 de **Aprendizaje Profundo** (EdgeHub School of Innovation). Un mismo
modelo recorre todo el camino: se entrena en un cuaderno, se publica como app web y se sirve
como API en la nube.

Le tomas una foto a un objeto y el modelo responde si es **cartón, vidrio, metal, papel,
plástico o basura general**.

[![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/RodolfoFerro/clasificador-residuos/blob/main/cuaderno/09_clasificador_de_residuos.ipynb)

## Contenido

| Carpeta | ¿Qué hay? | Guía |
|---|---|---|
| [`cuaderno/`](cuaderno/) | Entrenamiento en Colab: *fine-tuning* de una ResNet-18 y exportación del modelo | 1 |
| [`app/`](app/) | App web con Gradio, lista para Hugging Face Spaces | 1 |
| [`api/`](api/) | API con FastAPI, script de prueba y `Dockerfile` para Google Cloud Run | 2 y 3 |
| [`monitoreo/`](monitoreo/) | Simulación de 12 semanas en producción y análisis de los registros | 4 |
| [`guias/`](guias/) | Cuatro guías en PDF, paso a paso y con capturas | — |
| [`pyproject.toml`](pyproject.toml), `uv.lock` y [`requirements.txt`](requirements.txt) | Bibliotecas para trabajar con todo en tu computadora (uv o pip) | — |

1. [Del cuaderno a una app](guias/1_del_cuaderno_a_una_app.pdf) (Gradio y Hugging Face Spaces)
2. [Crear una API con FastAPI](guias/2_crear_una_api.pdf)
3. [Desplegar la API en Cloud Run](guias/3_desplegar_en_cloud_run.pdf)
4. [Monitorear y reajustar el modelo](guias/4_monitorear_y_reajustar.pdf)

## Preparar el entorno (una sola vez)

El repositorio es un proyecto de uv: [`pyproject.toml`](pyproject.toml) declara **todo lo
necesario para el cuaderno, la app y la API**, y `uv.lock` fija la versión exacta de cada
biblioteca, para que todos instalen lo mismo. Para pip, la misma lista está en
[`requirements.txt`](requirements.txt). Abre la carpeta **`clasificador-residuos`
completa** en VS Code (**File → Open Folder**) y una terminal (**Terminal → New Terminal**),
que ya empieza en la raíz del repositorio. Elige **una** de las dos opciones; la instalación
tarda unos minutos porque descarga PyTorch.

### Opción A: con uv (recomendado)

[uv](https://docs.astral.sh/uv/) es más rápido que pip y descarga Python 3.12 si no lo tienes
(la versión está en `.python-version`). Si aún no lo instalas:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh                                    # macOS y Linux
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex" # Windows
```

Cierra y vuelve a abrir la terminal. Después, desde la raíz del repositorio, un solo comando
crea el entorno e instala todo:

```bash
uv sync
```

Si alguien actualiza `pyproject.toml` o `uv.lock` (por ejemplo, al hacer `git pull`), vuelve a
ejecutar `uv sync`. Aunque se te olvide, `uv run` sincroniza el entorno antes de ejecutar.

<details>
<summary>¿Cómo se creó este proyecto? (no necesitas repetirlo)</summary>

```bash
uv init --bare --name clasificador-residuos   # crea pyproject.toml
uv python pin 3.12                            # crea .python-version
uv add -r requirements.txt                    # agrega las bibliotecas y crea uv.lock
```

Para agregar otra biblioteca a tu copia: `uv add nombre` (y quitarla: `uv remove nombre`).
</details>

### Opción B: con venv y pip

Necesitas Python 3.12 o 3.13. Desde la raíz del repositorio:

```bash
python3 -m venv .venv               # Windows: python -m venv .venv
source .venv/bin/activate           # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Usar el entorno

Las dos opciones crean la carpeta `.venv/` en la raíz. Para usarla tienes dos caminos, que
funcionan igual sin importar con qué opción la creaste:

- **Activarla** en cada terminal nueva: `source .venv/bin/activate` (Windows:
  `.venv\Scripts\activate`). Verás `(.venv)` al inicio de la línea. Para salir: `deactivate`.
- **Sin activar, con uv:** antepón `uv run` a cada comando. uv encuentra el `.venv` de la raíz
  aunque estés dentro de `app/`, `api/` o `cuaderno/`.

En VS Code, elige también ese entorno como intérprete para el editor y los cuadernos:
**Ctrl/Cmd + Shift + P → Python: Select Interpreter → `.venv`**.

## ¿Qué quieres hacer?

En cada receta, el primer comando entra a la carpeta desde la raíz del repositorio. Después
usa **una** de las dos líneas: la de la izquierda con el entorno activado, o la de `uv run`
sin activarlo.

### Entrenar el modelo

**Recomendado:** ábrelo en Colab con el botón de arriba y activa la GPU
(**Entorno de ejecución → Cambiar tipo de entorno de ejecución → GPU**). Ejecuta todo y, al
final, descarga `residuos_resnet18.pt`.

En tu computadora (sin GPU, el entrenamiento tarda bastante más), abre
`cuaderno/09_clasificador_de_residuos.ipynb` en VS Code y elige el kernel `.venv`, o bien:

```bash
cd cuaderno
jupyter lab                         # o: uv run jupyter lab
```

### Probar la app en tu computadora

```bash
cd app
python app.py                       # o: uv run python app.py
```

Abre <http://127.0.0.1:7860>. Para apagarla, presiona `Ctrl + C` en la terminal.

### Encender la API

```bash
cd api
uvicorn app:app --reload            # o: uv run uvicorn app:app --reload
```

Cuando aparezca `Application startup complete`, abre <http://127.0.0.1:8000/docs> para
probarla desde el navegador. Con `--reload`, la API se reinicia sola al guardar cambios.

### Probar la API con el script

Con la API encendida, abre **otra** terminal (el botón **+** del panel de terminales); si usas
la opción de activar, actívala también en esta terminal:

```bash
cd api
python probar_api.py                # o: uv run python probar_api.py
python probar_api.py mi_foto.jpg    # una foto tuya
python probar_api.py --url https://...   # la API publicada
```

### Publicar la app en Hugging Face Spaces

Requiere una cuenta con más de 30 días; los pasos completos están en la
[guía 1](guias/1_del_cuaderno_a_una_app.pdf).

```bash
cd app
hf auth login                       # pega tu token · o: uv run hf auth login
hf upload tu_usuario/clasificador-residuos . --repo-type=space
```

### Probar la API dentro de un contenedor (opcional)

Requiere [Docker Desktop](https://www.docker.com/products/docker-desktop/) encendido.

```bash
cd api
docker build -t api-residuos .
docker run --rm -p 8080:8080 api-residuos
python probar_api.py --url http://127.0.0.1:8080    # en otra terminal
```

### Desplegar la API en Cloud Run

Requiere un proyecto de Google Cloud con facturación y la CLI `gcloud`; los pasos completos
(y cómo borrar todo al terminar) están en la [guía 3](guias/3_desplegar_en_cloud_run.pdf).

```bash
cd api
gcloud run deploy api-residuos --source . \
    --memory 1Gi --cpu 1 --max-instances 2 --allow-unauthenticated
python probar_api.py --url https://...   # la dirección que muestra gcloud
```

### Monitorear el modelo (simulación de 12 semanas)

Los pasos y cómo leer los resultados están en la
[guía 4](guias/4_monitorear_y_reajustar.pdf). La simulación tarda un minuto y
la primera vez descarga TrashNet (43 MB).

```bash
cd monitoreo
python simular_produccion.py        # o: uv run python simular_produccion.py
python analizar_registros.py registros_simulados.jsonl
                                    # o: uv run python analizar_registros.py ...
```

### Usar tu propio modelo

Copia el `residuos_resnet18.pt` que descargaste del cuaderno en **las dos** carpetas
`app/modelo/` y `api/modelo/` (reemplaza el que viene) y vuelve a encender la app o la API.

## El modelo

- **Arquitectura:** ResNet-18 preentrenada con ImageNet y ajustada con
  [TrashNet](https://huggingface.co/datasets/garythung/trashnet) (2,527 fotos, seis clases).
- **Exactitud en prueba:** 91.1 % (F1 macro: 0.907).
- **Limitaciones:** las fotos de TrashNet tienen fondo claro y liso, y un mismo objeto aparece
  en varias fotos, así que el desempeño con fotos reales es menor. El modelo siempre elige una
  de las seis clases, aunque la foto no sea de un residuo.

Las carpetas `app/` y `api/` ya incluyen el modelo entrenado (`modelo/residuos_resnet18.pt`),
así que funcionan sin pasar por el cuaderno. Para usar el tuyo, reemplaza ese archivo.

## Créditos

- **TrashNet:** Yang, M. y Thung, G. (2016). *Classification of Trash for Recyclability Status*.
  Licencia MIT.
- **Foto del perro** (`api/fotos_prueba/no_es_un_residuo.jpg`): Cheetyuh, [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Golden_Retriever_Chewing_A_Stick.jpg), CC0.
- Proyecto educativo: las reglas de reciclaje cambian según la ciudad.

Código bajo licencia [MIT](LICENSE).
