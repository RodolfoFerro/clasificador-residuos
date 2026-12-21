FROM python:3.12-slim

WORKDIR /app

# Primero las bibliotecas: si solo cambia el código, Docker reutiliza
# este paso.
# Se usa la versión de PyTorch para CPU, mucho más ligera que la de GPU.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    --extra-index-url https://download.pytorch.org/whl/cpu

COPY app.py modelo.py ./
COPY modelo/ modelo/

# Cloud Run indica el puerto en la variable PORT
ENV PORT=8080
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port ${PORT}"]
