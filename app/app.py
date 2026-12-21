"""App web del clasificador de residuos, hecha con Gradio.

Para ejecutarla en tu computadora::

    python app.py
"""

# ZeroGPU de Hugging Face pide importar spaces antes que torch
import spaces

# isort: split

import gradio as gr
import torch

from modelo import ClasificadorResiduos

# En tu computadora usa la CPU; en un Space con ZeroGPU, la GPU
clasificador = ClasificadorResiduos(
    dispositivo="cuda" if torch.cuda.is_available() else "cpu"
)


# Pide la GPU solo mientras clasifica; en tu computadora no hace nada
@spaces.GPU(duration=10)
def clasificar(foto):
    """Clasifica la foto y prepara lo que se muestra en pantalla.

    Parameters
    ----------
    foto : PIL.Image.Image or None
        Foto enviada por la persona.

    Returns
    -------
    tuple of (str, dict or None)
        Mensaje en Markdown y probabilidades de cada clase.
    """
    if foto is None:
        return "Sube o toma una foto para empezar.", None
    resultado = clasificador.predecir(foto)
    if resultado["seguro"]:
        mensaje = f"## Parece **{resultado['clase']}**"
    else:
        mensaje = (
            "## No estoy seguro\n"
            f"Podría ser **{resultado['clase']}**. Intenta con otro ángulo, "
            "más luz o un fondo liso."
        )
    return mensaje, resultado["probabilidades"]


with gr.Blocks(title="Clasificador de residuos") as demo:
    gr.Markdown(
        "# ¿De qué material es?\n"
        "Toma una foto de **un solo objeto**. El modelo distingue entre "
        "cartón, vidrio, metal, papel, plástico y basura general."
    )
    with gr.Row():
        with gr.Column():
            entrada = gr.Image(
                type="pil",
                sources=["upload", "webcam", "clipboard"],
                label="Tu foto",
            )
            boton = gr.Button("Clasificar", variant="primary")
        with gr.Column():
            mensaje = gr.Markdown()
            barras = gr.Label(num_top_classes=3, label="Probabilidades")
    gr.Examples(
        [
            ["ejemplos/vidrio.jpg"],
            ["ejemplos/metal.jpg"],
            ["ejemplos/carton.jpg"],
        ],
        inputs=entrada,
    )
    gr.Markdown(
        "*Proyecto educativo. El modelo puede equivocarse, y siempre elige "
        "una de las seis clases aunque la foto sea de otra cosa. Las reglas "
        "de reciclaje cambian según la ciudad: consulta las de tu "
        "localidad.*"
    )
    boton.click(clasificar, inputs=entrada, outputs=[mensaje, barras])

if __name__ == "__main__":
    demo.launch()
