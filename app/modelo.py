"""Carga el clasificador de residuos y predice la clase de una foto.

Este archivo no sabe nada de la API ni de la app: solo del modelo. Por eso
se usa, sin cambios, en ``api/`` y en ``app/``.
"""

from pathlib import Path

import torch
from PIL import ImageOps
from torch import nn
from torchvision import models, transforms

ARCHIVO = Path(__file__).parent / "modelo" / "residuos_resnet18.pt"


class ClasificadorResiduos:
    """ResNet-18 ajustada con TrashNet, junto con su preprocesamiento.

    Parameters
    ----------
    archivo : str or pathlib.Path, default=ARCHIVO
        Archivo ``.pt`` exportado desde el cuaderno de entrenamiento.
    dispositivo : str, default="cpu"
        Dónde se ejecuta el modelo: ``"cpu"`` o ``"cuda"``.
    """

    def __init__(self, archivo=ARCHIVO, dispositivo="cpu"):
        # weights_only=True carga solo datos: un .pt desconocido puede
        # contener código
        paquete = torch.load(archivo, map_location="cpu", weights_only=True)
        self.clases = paquete["clases"]
        self.umbral = paquete["umbral"]
        self.version = paquete["version"]

        # La misma arquitectura que en el cuaderno, con los pesos ya entrenados
        self.red = models.resnet18(weights=None)
        self.red.fc = nn.Linear(self.red.fc.in_features, len(self.clases))
        self.red.load_state_dict(paquete["pesos"])
        self.red.to(dispositivo).eval()
        self.dispositivo = dispositivo

        # El mismo preprocesamiento que en la evaluación: los valores vienen
        # en el archivo
        prep = paquete["preprocesamiento"]
        self.transformacion = transforms.Compose(
            [
                transforms.Resize(prep["lado_corto"]),
                transforms.CenterCrop(prep["recorte"]),
                transforms.ToTensor(),
                transforms.Normalize(prep["media"], prep["desviacion"]),
            ]
        )

    def predecir(self, imagen):
        """Clasifica la foto de un residuo.

        Parameters
        ----------
        imagen : PIL.Image.Image
            Foto de cualquier tamaño.

        Returns
        -------
        dict
            ``clase`` (la más probable), ``confianza``, ``seguro`` (si la
            confianza alcanza el umbral) y ``probabilidades`` de cada clase.
        """
        # Endereza las fotos de celular (vienen giradas con una nota EXIF)
        imagen = ImageOps.exif_transpose(imagen).convert("RGB")
        X = self.transformacion(imagen).unsqueeze(0).to(self.dispositivo)
        with torch.inference_mode():
            probabilidades = self.red(X)[0].softmax(dim=0).cpu()
        confianza = float(probabilidades.max())
        return {
            "clase": self.clases[int(probabilidades.argmax())],
            "confianza": round(confianza, 4),
            "seguro": confianza >= self.umbral,
            "probabilidades": {
                clase: round(p, 4)
                for clase, p in zip(self.clases, probabilidades.tolist())
            },
        }
