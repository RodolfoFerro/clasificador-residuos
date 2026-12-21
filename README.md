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
| [`guias/`](guias/) | Tres guías en PDF, paso a paso y con capturas | — |

1. [Del cuaderno a una app](guias/1_del_cuaderno_a_una_app.pdf) (Gradio y Hugging Face Spaces)
2. [Crear una API con FastAPI](guias/2_crear_una_api.pdf)
3. [Desplegar la API en Cloud Run](guias/3_desplegar_en_cloud_run.pdf)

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
