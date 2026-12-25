"""Pipeline de extracción de libros para YAD (OCR, maquetación, tablas, figuras, índice)."""

from .cli import Configuracion, ejecutar

__all__ = ["Configuracion", "ejecutar"]
