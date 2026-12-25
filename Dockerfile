# syntax=docker/dockerfile:1
# Imagen de producción de YAD: IDE web + LMS + laboratorio interactivo.
# Se construye con:  docker build -t yad .
# Se ejecuta con:    docker run -p 8000:8000 --env-file .env yad

FROM python:3.13-slim

# Salida sin búfer y sin archivos .pyc dentro de la imagen.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8000

WORKDIR /app

# Usuario sin privilegios: si alguien compromete el servicio, no es root.
RUN groupadd --system yad && useradd --system --gid yad --home-dir /app --shell /usr/sbin/nologin yad

# Las dependencias se instalan primero para aprovechar la caché de capas.
COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

# Código de la aplicación (ver .dockerignore: sin pruebas, docs ni herramientas).
COPY --chown=yad:yad yad ./yad
COPY --chown=yad:yad yad_web ./yad_web
COPY --chown=yad:yad contenido ./contenido
COPY --chown=yad:yad wsgi.py ./

USER yad

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8000') + '/salud', timeout=4)" || exit 1

# Gunicorn delante de Flask. Render inyecta la variable PORT.
# --access-logfile - envía los registros a la salida estándar (visibles en Render).
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8000} --workers 2 --threads 4 --timeout 60 --access-logfile - --error-logfile - wsgi:app"]
