FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY main.py ./main.py
COPY inputs ./inputs
COPY config.json ./config.json

EXPOSE 8000

CMD ["uvicorn", "app.adaptadores.adaptador_http_local:aplicacion_http", "--host", "0.0.0.0", "--port", "8000"]
