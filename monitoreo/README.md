# Monitoreo del clasificador

¿El modelo sigue acertando después de publicarlo? Esta carpeta simula 12
semanas de uso en producción y analiza los registros semana por semana. Los
pasos completos y cómo interpretar los resultados están en la
[guía 4](../guias/4_monitorear_y_reajustar.pdf).

| Archivo | ¿Qué hace? |
|---|---|
| `simular_produccion.py` | Genera los registros de 12 semanas de uso, con el mismo formato que la API. La primera vez descarga TrashNet (43 MB) a `datos/`. |
| `analizar_registros.py` | Calcula las señales de cada semana, las compara con las primeras semanas y marca alertas. Dibuja `monitoreo.png`. |

**Es una simulación:** las fotos son de TrashNet (las que el modelo no vio al
entrenarse), con cambios hechos por código para parecer fotos de celular.

## Ejecutarlo

Con el entorno del repositorio (ver el README principal), desde esta carpeta:

```bash
python simular_produccion.py                               # o: uv run python simular_produccion.py
python analizar_registros.py registros_simulados.jsonl     # o: uv run python analizar_registros.py ...
```

La simulación tarda alrededor de un minuto. El análisis también funciona con
los registros reales de la API:

```bash
cd ../api
uvicorn app:app > ../monitoreo/registros.jsonl             # usa la API un rato y apágala
cd ../monitoreo
python analizar_registros.py registros.jsonl --referencia 1
```
