# Imagen de Ágora para producción (Issues #115 y #116).
#   docker build -t agora .
#   docker run -e SECRET_KEY=<64 caracteres> -e ADMIN_CORREO=... -e ADMIN_PASSWORD=... -p 5000:5000 agora
# Para usarla con volúmenes y un .env, ver docker-compose.yml (#127) y docs/despliegue.md (#72).

# La misma versión de Python que el CI.
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    AGORA_ENTORNO=produccion \
    DATABASE_PATH=/app/data/agora.db

WORKDIR /app

# Un usuario sin privilegios: si alguien rompe la app, no es root en el contenedor.
RUN useradd --create-home --uid 1000 agora

# Primero las dependencias, para que Docker reutilice esta capa si solo cambia el código.
COPY backend/requirements.txt backend/requirements.txt
RUN pip install -r backend/requirements.txt

COPY backend backend
COPY frontend frontend
COPY scripts scripts

# La base, las imágenes subidas y los logs van en volúmenes que escribe el usuario agora.
RUN mkdir -p data frontend/static/uploads logs \
    && chown -R agora:agora data frontend/static/uploads logs

USER agora
VOLUME ["/app/data", "/app/frontend/static/uploads"]
EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import sys, urllib.request; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/salud', timeout=4).status == 200 else 1)"

ENTRYPOINT ["python", "scripts/iniciar_contenedor.py"]
# Servidor de producción (#115): gunicorn con un worker de hilos. Flask-SocketIO en modo
# threading necesita un solo worker (las salas viven en memoria) y simple-websocket,
# que ya instala Flask-SocketIO, para aceptar WebSocket.
CMD ["gunicorn", "--worker-class", "gthread", "--workers", "1", "--threads", "100", \
     "--bind", "0.0.0.0:5000", "--access-logfile", "-", "backend.aplicacion:app"]
