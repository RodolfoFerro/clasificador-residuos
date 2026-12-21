---
title: Clasificador de residuos
emoji: ♻️
colorFrom: green
colorTo: gray
sdk: gradio
sdk_version: 6.33.1
python_version: "3.12"
app_file: app.py
pinned: false
license: mit
---

# Clasificador de residuos

ResNet-18 ajustada con [TrashNet](https://huggingface.co/datasets/garythung/trashnet)
(licencia MIT) para reconocer cartón, vidrio, metal, papel, plástico y basura general.

- **Exactitud en prueba:** 91.1 % (F1 macro: 0.907).
- **Limitaciones:** las fotos de entrenamiento tienen fondo claro y liso, así que el
  desempeño baja con fondos cargados. No reconoce cuándo la foto no es de un residuo.

Proyecto educativo de la asignatura Aprendizaje Profundo, EdgeHub School of Innovation.
