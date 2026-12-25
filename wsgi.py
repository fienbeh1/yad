"""Punto de entrada WSGI para Gunicorn (Render) y para ejecución local.

Producción:  gunicorn --bind 0.0.0.0:$PORT wsgi:app
Local:       py wsgi.py   (servidor de desarrollo de Flask)
"""

from __future__ import annotations

import os

from yad_web import create_app

app = create_app()

if __name__ == "__main__":
    puerto = int(os.environ.get("PORT", "5000"))
    app.run(host="127.0.0.1", port=puerto, debug=app.config["ENV"] != "production")
