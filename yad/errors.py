"""Errores del lenguaje YAD."""

from __future__ import annotations


class YadError(Exception):
    """Error de sintaxis, ejecución o límites del intérprete."""

    def __init__(self, mensaje: str, linea: int | None = None, columna: int | None = None,
                 pista: str | None = None, codigo: str = "error"):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.linea = linea
        self.columna = columna
        self.pista = pista
        self.codigo = codigo

    def __str__(self) -> str:
        ubicacion = ""
        if self.linea is not None:
            ubicacion = f" (línea {self.linea}"
            if self.columna is not None:
                ubicacion += f", columna {self.columna}"
            ubicacion += ")"
        texto = f"{self.mensaje}{ubicacion}"
        if self.pista:
            texto += f"\nPista: {self.pista}"
        return texto

    def as_dict(self) -> dict:
        return {
            "tipo": "error",
            "codigo": self.codigo,
            "mensaje": self.mensaje,
            "linea": self.linea,
            "columna": self.columna,
            "pista": self.pista,
        }


class ErrorNivel(YadError):
    """La instrucción pertenece a un nivel superior de YAD."""

    def __init__(self, mensaje: str, linea: int | None = None, columna: int | None = None,
                 pista: str | None = None):
        super().__init__(mensaje, linea, columna, pista, codigo="nivel")
