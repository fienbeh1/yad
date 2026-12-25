"""Punto de entrada del pipeline de extracción de libros.

Uso rápido (Windows, PowerShell):

    py herramientas/extraer_libros.py --pdf "libro.pdf" --salida salida/libro ^
        --tessdata C:\\ruta\\tessdata --paginas 1-40

Véase herramientas/README.md para la explicación completa.
"""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from extraccion.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
