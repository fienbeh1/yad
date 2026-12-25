"""Intérprete del lenguaje YAD.

YAD tiene dos niveles que comparten sintaxis:

* ``yad basico``: Unidad 1 (vectores). Es el nivel para empezar.
* ``yad pro``: Unidades 1, 2 y 3, con matrices, sistemas, determinantes,
  Gauss, Gauss-Jordan, inversa y regla de Cramer.

La sintaxis es deliberadamente cercana a MATLAB en lo esencial (matrices con
``[1 2; 3 4]``, ``A'``, ``A\\b``, ``det(A)``), pero usa palabras clave en
español y nombres de funciones en español, con alias en inglés para facilitar
la transición.
"""

from __future__ import annotations

import cmath
import difflib
import math
import time
from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable

from . import matriz as M
from .errors import ErrorNivel, YadError

MAX_SOURCE = 80_000
MAX_PASOS = 300_000
MAX_SALIDA = 120_000
MAX_ITERACIONES = 50_000


# ===========================================================================
# Lexer
# ===========================================================================

@dataclass
class Token:
    tipo: str          # NUM, STR, ID, OP, NEWLINE, EOF
    valor: Any
    inicio: int
    fin: int
    linea: int
    columna: int


class Lexer:
    def __init__(self, fuente: str):
        self.fuente = fuente.replace("\r\n", "\n").replace("\r", "\n")
        self.n = len(self.fuente)
        self.i = 0
        self.linea = 1
        self.columna = 1

    def _avanzar(self, cantidad: int = 1) -> str:
        texto = self.fuente[self.i:self.i + cantidad]
        for ch in texto:
            if ch == "\n":
                self.linea += 1
                self.columna = 1
            else:
                self.columna += 1
        self.i += cantidad
        return texto

    def _espacios(self) -> None:
        while self.i < self.n:
            ch = self.fuente[self.i]
            if ch in " \t":
                self._avanzar()
            elif ch in "%#":
                while self.i < self.n and self.fuente[self.i] != "\n":
                    self._avanzar()
            elif self.fuente.startswith("...", self.i):
                # Continuación de línea al estilo MATLAB.
                while self.i < self.n and self.fuente[self.i] != "\n":
                    self._avanzar()
                if self.i < self.n:
                    self._avanzar()
            else:
                break

    def tokenizar(self) -> list[Token]:
        tokens: list[Token] = []
        while True:
            self._espacios()
            if self.i >= self.n:
                tokens.append(Token("EOF", "", self.i, self.i, self.linea, self.columna))
                return tokens
            ch = self.fuente[self.i]
            inicio, linea, columna = self.i, self.linea, self.columna
            if ch == "\n":
                self._avanzar()
                tokens.append(Token("NEWLINE", "\n", inicio, self.i, linea, columna))
                continue
            if ch == '"':
                self._avanzar()
                caracteres: list[str] = []
                while self.i < self.n and self.fuente[self.i] != '"':
                    actual = self.fuente[self.i]
                    if actual == "\\":
                        self._avanzar()
                        if self.i >= self.n:
                            raise YadError("Cadena sin cerrar.", linea, columna)
                        escape = self._avanzar()
                        caracteres.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(escape, escape))
                    elif actual == "\n":
                        raise YadError("Cadena sin cerrar antes del final de la línea.", linea, columna)
                    else:
                        caracteres.append(self._avanzar())
                if self.i >= self.n:
                    raise YadError("Cadena sin cerrar.", linea, columna)
                self._avanzar()
                tokens.append(Token("STR", "".join(caracteres), inicio, self.i, linea, columna))
                continue
            if ch.isdigit() or (ch == "." and self.i + 1 < self.n and self.fuente[self.i + 1].isdigit()):
                # Número: entero, decimal o notación científica.
                j = self.i
                while j < self.n and self.fuente[j].isdigit():
                    j += 1
                if j < self.n and self.fuente[j] == ".":
                    j += 1
                    while j < self.n and self.fuente[j].isdigit():
                        j += 1
                if j < self.n and self.fuente[j] in "eE":
                    k = j + 1
                    if k < self.n and self.fuente[k] in "+-":
                        k += 1
                    if k < self.n and self.fuente[k].isdigit():
                        while k < self.n and self.fuente[k].isdigit():
                            k += 1
                        j = k
                texto = self.fuente[self.i:j]
                # Notación compacta de imaginarios: 2i, -3.5i, 0.5i.
                if j < self.n and self.fuente[j] in "iI" and (j + 1 >= self.n or not (self.fuente[j + 1].isalnum() or self.fuente[j + 1] == "_")):
                    self._avanzar(j - self.i + 1)
                    try:
                        magnitud = int(texto) if texto.isdigit() else float(texto)
                    except ValueError as exc:
                        raise YadError(f"Número inválido: {texto}", linea, columna) from exc
                    tokens.append(Token("NUM", complex(0.0, float(magnitud)), inicio, self.i, linea, columna))
                    continue
                self._avanzar(j - self.i)
                try:
                    valor: Any = int(texto) if texto.isdigit() else float(texto)
                except ValueError as exc:
                    raise YadError(f"Número inválido: {texto}", linea, columna) from exc
                tokens.append(Token("NUM", valor, inicio, self.i, linea, columna))
                continue
            if ch.isalpha() or ch == "_":
                j = self.i + 1
                while j < self.n and (self.fuente[j].isalnum() or self.fuente[j] == "_"):
                    j += 1
                texto = self.fuente[self.i:j]
                self._avanzar(j - self.i)
                tokens.append(Token("ID", texto, inicio, self.i, linea, columna))
                continue
            # Operadores de dos caracteres primero.
            dos = self.fuente[self.i:self.i + 2]
            if dos in (".*", "./", ".^", "==", "~=", "!=", "<=", ">=", "&&", "||"):
                self._avanzar(2)
                tokens.append(Token("OP", dos, inicio, self.i, linea, columna))
                continue
            if ch in "+-*/\\^'=:,;()[]<>~!&|":
                self._avanzar()
                tokens.append(Token("OP", ch, inicio, self.i, linea, columna))
                continue
            raise YadError(f"Carácter no reconocido: {ch!r}", linea, columna)


# ===========================================================================
# AST
# ===========================================================================

@dataclass
class Nodo:
    linea: int = 0
    columna: int = 0


@dataclass
class Programa(Nodo):
    nivel: str = "pro"
    cuerpo: list[Nodo] = field(default_factory=list)


# Sentencias
@dataclass
class Asignacion(Nodo):
    nombre: str = ""
    indices: list[Nodo] | None = None
    expr: Nodo | None = None
    silenciar: bool = False


@dataclass
class Mostrar(Nodo):
    args: list[Nodo] = field(default_factory=list)


@dataclass
class ExpresionStmt(Nodo):
    expr: Nodo | None = None
    silenciar: bool = False


@dataclass
class Si(Nodo):
    cond: Nodo | None = None
    cuerpo: list[Nodo] = field(default_factory=list)
    sino: list[Nodo] = field(default_factory=list)


@dataclass
class Para(Nodo):
    variable: str = ""
    inicio: Nodo | None = None
    fin: Nodo | None = None
    paso: Nodo | None = None
    cuerpo: list[Nodo] = field(default_factory=list)


@dataclass
class Mientras(Nodo):
    cond: Nodo | None = None
    cuerpo: list[Nodo] = field(default_factory=list)


@dataclass
class Romper(Nodo):
    pass


@dataclass
class Continuar(Nodo):
    pass


# Expresiones
@dataclass
class Numero(Nodo):
    valor: Any = 0


@dataclass
class Texto(Nodo):
    valor: str = ""


@dataclass
class Booleano(Nodo):
    valor: bool = False


@dataclass
class Ident(Nodo):
    nombre: str = ""


@dataclass
class Llamada(Nodo):
    nombre: str = ""
    args: list[Nodo] = field(default_factory=list)


@dataclass
class MatrizLiteral(Nodo):
    filas: list[list[Nodo]] = field(default_factory=list)


@dataclass
class Binaria(Nodo):
    op: str = ""
    izq: Nodo | None = None
    der: Nodo | None = None


@dataclass
class Unaria(Nodo):
    op: str = ""
    expr: Nodo | None = None


@dataclass
class Transpuesta(Nodo):
    expr: Nodo | None = None


@dataclass
class Rango(Nodo):
    inicio: Nodo | None = None
    paso: Nodo | None = None
    fin: Nodo | None = None


@dataclass
class Todos(Nodo):
    pass


# ===========================================================================
# Parser
# ===========================================================================

PALABRAS = {
    "si", "entonces", "sino", "fin", "para", "hasta", "paso", "mientras",
    "romper", "continuar", "mostrar", "y", "o", "verdadero", "falso",
}


class Parser:
    def __init__(self, fuente: str):
        self.fuente = fuente
        self.tokens = Lexer(fuente).tokenizar()
        self.pos = 0
        self._matriz_depth = 0

    # -- utilidades de tokens -------------------------------------------------
    def actual(self) -> Token:
        return self.tokens[self.pos]

    def anterior(self) -> Token:
        return self.tokens[self.pos - 1]

    def ver(self, desplazamiento: int = 1) -> Token:
        idx = min(self.pos + desplazamiento, len(self.tokens) - 1)
        return self.tokens[idx]

    def avanzar(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.tipo != "EOF":
            self.pos += 1
        return tok

    def es_op(self, valor: str, desplazamiento: int = 0) -> bool:
        tok = self.ver(desplazamiento)
        return tok.tipo == "OP" and tok.valor == valor

    def es_id(self, valor: str | None = None, desplazamiento: int = 0) -> bool:
        tok = self.ver(desplazamiento)
        if tok.tipo != "ID":
            return False
        return valor is None or tok.valor.lower() == valor

    def comer(self, tipo: str, valor: Any = None) -> Token | None:
        tok = self.actual()
        if tok.tipo == tipo and (valor is None or tok.valor == valor):
            return self.avanzar()
        return None

    def esperar_op(self, valor: str, mensaje: str | None = None) -> Token:
        tok = self.actual()
        if tok.tipo == "OP" and tok.valor == valor:
            return self.avanzar()
        raise YadError(mensaje or f"Se esperaba '{valor}'.", tok.linea, tok.columna)

    def _error(self, mensaje: str, tok: Token | None = None, pista: str | None = None) -> YadError:
        tok = tok or self.actual()
        return YadError(mensaje, tok.linea, tok.columna, pista)

    # -- programa -------------------------------------------------------------
    def parse_programa(self) -> Programa:
        self._saltar_separadores()
        nivel = "pro"
        tok = self.actual()
        if tok.tipo == "ID" and tok.valor.lower() == "yad":
            siguiente = self.ver().valor.lower() if self.ver().tipo == "ID" else ""
            if siguiente in ("basico", "básico", "pro", "nivel"):
                self.avanzar()
                if self.es_id("nivel"):
                    self.avanzar()
                if self.es_id("basico") or self.es_id("básico"):
                    nivel = "basico"
                elif self.es_id("pro"):
                    nivel = "pro"
                else:
                    t = self.actual()
                    raise self._error("Después de 'yad' escribe 'basico' o 'pro'.", t,
                                      "Ejemplo: yad pro")
                self.avanzar()
                if self.actual().tipo not in ("NEWLINE", "EOF"):
                    t = self.actual()
                    raise self._error("La cabecera 'yad ...' debe ocupar sola la primera línea.", t)
        elif tok.tipo == "ID" and tok.valor.lower() == "nivel" and self.ver().tipo == "ID" and \
                self.ver().valor.lower() in ("basico", "básico", "pro"):
            self.avanzar()
            nivel = "basico" if self.actual().valor.lower() in ("basico", "básico") else "pro"
            self.avanzar()
            if self.actual().tipo not in ("NEWLINE", "EOF"):
                raise self._error("La cabecera 'nivel ...' debe ocupar sola la primera línea.")
        cuerpo = self.parse_bloque(hasta=set())
        if self.actual().tipo != "EOF":
            raise self._error(f"Token inesperado: {self.actual().valor!r}.")
        return Programa(linea=1, columna=1, nivel=nivel, cuerpo=cuerpo)

    def _saltar_separadores(self) -> None:
        while self.actual().tipo == "NEWLINE" or self.es_op(";"):
            self.avanzar()

    def _fin_sentencia(self) -> bool:
        return self.actual().tipo in ("NEWLINE", "EOF") or self.es_op(";")

    def _consumir_fin_sentencia(self) -> None:
        if self.actual().tipo == "NEWLINE":
            self.avanzar()
        elif self.es_op(";"):
            self.avanzar()
        elif self.actual().tipo != "EOF":
            t = self.actual()
            raise self._error(f"Se esperaba el final de la instrucción y se encontró {t.valor!r}.", t)

    def parse_bloque(self, hasta: set[str]) -> list[Nodo]:
        cuerpo: list[Nodo] = []
        self._saltar_separadores()
        while self.actual().tipo != "EOF":
            if self.actual().tipo == "ID" and self.actual().valor.lower() in hasta:
                break
            if self.es_op("}"):
                break
            sentencia = self.parse_sentencia()
            # Un ';' al final de una asignación o expresión silencia su salida,
            # igual que en MATLAB. El ';' dentro de [...] pertenece a la matriz
            # y ya fue consumido por el parser de expresiones.
            if self.es_op(";") and isinstance(sentencia, (Asignacion, ExpresionStmt)):
                sentencia.silenciar = True
            cuerpo.append(sentencia)
            # Separador obligatorio salvo que la siguiente palabra cierre el bloque.
            if self.actual().tipo == "ID" and self.actual().valor.lower() in hasta:
                continue
            if self.actual().tipo == "OP" and self.actual().valor == "}" and "}" in hasta:
                continue
            self._consumir_fin_sentencia()
            self._saltar_separadores()
        return cuerpo

    def parse_sentencia(self) -> Nodo:
        tok = self.actual()
        if tok.tipo == "ID":
            palabra = tok.valor.lower()
            if palabra == "mostrar":
                return self.parse_mostrar()
            if palabra == "si":
                return self.parse_si()
            if palabra == "para":
                return self.parse_para()
            if palabra == "mientras":
                return self.parse_mientras()
            if palabra == "romper":
                self.avanzar()
                return Romper(tok.linea, tok.columna)
            if palabra == "continuar":
                self.avanzar()
                return Continuar(tok.linea, tok.columna)
            if palabra in ("fin", "sino", "entonces", "hasta", "paso"):
                raise self._error(f"'{tok.valor}' no puede iniciar una instrucción aquí.", tok)
            asignacion = self._intentar_asignacion()
            if asignacion is not None:
                return asignacion
        expr = self.parse_expr()
        return ExpresionStmt(tok.linea, tok.columna, expr=expr)

    def _intentar_asignacion(self) -> Asignacion | None:
        tok = self.actual()
        if tok.tipo != "ID":
            return None
        # Caso 1: x = expr
        if self.es_op("=", 1):
            self.avanzar()
            self.avanzar()
            expr = self.parse_expr()
            return Asignacion(tok.linea, tok.columna, nombre=tok.valor, expr=expr)
        # Caso 2: A(i, j) = expr
        if self.es_op("(", 1):
            guardado = self.pos
            try:
                self.avanzar()  # ID
                self.avanzar()  # (
                indices = self._parse_argumentos(cierre=")", permitir_todos=True)
                self.esperar_op(")")
                if self.es_op("="):
                    self.avanzar()
                    expr = self.parse_expr()
                    return Asignacion(tok.linea, tok.columna, nombre=tok.valor, indices=indices, expr=expr)
            except YadError:
                pass
            self.pos = guardado
        return None

    def parse_mostrar(self) -> Mostrar:
        tok = self.avanzar()
        args: list[Nodo] = []
        if self._fin_sentencia() or self.es_id("fin") or self.es_id("sino"):
            raise self._error("'mostrar' necesita al menos una expresión.", tok)
        args.append(self.parse_expr())
        while self.comer("OP", ","):
            args.append(self.parse_expr())
        return Mostrar(tok.linea, tok.columna, args=args)

    def _bloque_hasta(self, cierres: set[str]) -> list[Nodo]:
        # Opcionalmente puede haber 'entonces' antes del bloque.
        if self.es_id("entonces"):
            self.avanzar()
        return self.parse_bloque(hasta=cierres)

    def parse_si(self) -> Si:
        tok = self.avanzar()
        cond = self.parse_expr()
        cuerpo = self._bloque_hasta({"sino", "fin"})
        sino: list[Nodo] = []
        if self.es_id("sino"):
            self.avanzar()
            sino = self._bloque_hasta({"fin"})
        if not self.es_id("fin"):
            raise self._error("Falta 'fin' para cerrar el 'si'.", tok,
                              "Cada 'si' se cierra con 'fin' en su propia línea.")
        self.avanzar()
        return Si(tok.linea, tok.columna, cond=cond, cuerpo=cuerpo, sino=sino)

    def parse_para(self) -> Para:
        tok = self.avanzar()
        if self.actual().tipo != "ID":
            raise self._error("Después de 'para' escribe una variable, por ejemplo: para i = 1 hasta 5")
        var = self.avanzar()
        self.esperar_op("=", "Se esperaba '=' después de la variable del 'para'.")
        inicio = self.parse_expr()
        if not self.es_id("hasta"):
            raise self._error("Falta 'hasta' en el ciclo 'para'.", self.actual(),
                              "Sintaxis: para i = 1 hasta 5 [paso 1] ... fin")
        self.avanzar()
        fin = self.parse_expr()
        paso = None
        if self.es_id("paso"):
            self.avanzar()
            paso = self.parse_expr()
        cuerpo = self._bloque_hasta({"fin"})
        if not self.es_id("fin"):
            raise self._error("Falta 'fin' para cerrar el 'para'.", tok)
        self.avanzar()
        return Para(tok.linea, tok.columna, variable=var.valor, inicio=inicio, fin=fin, paso=paso, cuerpo=cuerpo)

    def parse_mientras(self) -> Mientras:
        tok = self.avanzar()
        cond = self.parse_expr()
        cuerpo = self._bloque_hasta({"fin"})
        if not self.es_id("fin"):
            raise self._error("Falta 'fin' para cerrar el 'mientras'.", tok)
        self.avanzar()
        return Mientras(tok.linea, tok.columna, cond=cond, cuerpo=cuerpo)

    # -- expresiones ----------------------------------------------------------
    def parse_expr(self) -> Nodo:
        return self.parse_o()

    def parse_o(self) -> Nodo:
        izq = self.parse_y()
        while self.es_id("o") or self.es_op("||") or self.es_op("|"):
            tok = self.avanzar()
            der = self.parse_y()
            izq = Binaria(tok.linea, tok.columna, op="o", izq=izq, der=der)
        return izq

    def parse_y(self) -> Nodo:
        izq = self.parse_comparacion()
        while self.es_id("y") or self.es_op("&&") or self.es_op("&"):
            tok = self.avanzar()
            der = self.parse_comparacion()
            izq = Binaria(tok.linea, tok.columna, op="y", izq=izq, der=der)
        return izq

    def parse_comparacion(self) -> Nodo:
        izq = self.parse_rango()
        while self.actual().tipo == "OP" and self.actual().valor in ("==", "~=", "!=", "<", "<=", ">", ">="):
            tok = self.avanzar()
            der = self.parse_rango()
            izq = Binaria(tok.linea, tok.columna, op=tok.valor, izq=izq, der=der)
        return izq

    def parse_rango(self) -> Nodo:
        izq = self.parse_suma()
        if self.es_op(":"):
            tok = self.avanzar()
            segundo = self.parse_suma()
            if self.es_op(":"):
                self.avanzar()
                tercero = self.parse_suma()
                return Rango(tok.linea, tok.columna, inicio=izq, paso=segundo, fin=tercero)
            return Rango(tok.linea, tok.columna, inicio=izq, paso=None, fin=segundo)
        return izq

    def _corta_suma_en_matriz(self) -> bool:
        """En [1 -2], el '-' pertenece al siguiente elemento, no resta."""
        if self._matriz_depth <= 0:
            return False
        tok = self.actual()
        if not (tok.tipo == "OP" and tok.valor in ("+", "-")):
            return False
        anterior = self.anterior()
        siguiente = self.ver()
        return tok.inicio > anterior.fin and siguiente.tipo != "EOF" and siguiente.inicio == tok.fin

    def parse_suma(self) -> Nodo:
        izq = self.parse_multiplicativa()
        while self.actual().tipo == "OP" and self.actual().valor in ("+", "-"):
            if self._corta_suma_en_matriz():
                break
            tok = self.avanzar()
            der = self.parse_multiplicativa()
            izq = Binaria(tok.linea, tok.columna, op=tok.valor, izq=izq, der=der)
        return izq

    def parse_multiplicativa(self) -> Nodo:
        izq = self.parse_unaria()
        while self.actual().tipo == "OP" and self.actual().valor in ("*", "/", ".*", "./", "\\"):
            tok = self.avanzar()
            der = self.parse_unaria()
            izq = Binaria(tok.linea, tok.columna, op=tok.valor, izq=izq, der=der)
        return izq

    def parse_unaria(self) -> Nodo:
        tok = self.actual()
        if tok.tipo == "OP" and tok.valor in ("+", "-", "~", "!"):
            self.avanzar()
            expr = self.parse_unaria()
            return Unaria(tok.linea, tok.columna, op=("~" if tok.valor == "!" else tok.valor), expr=expr)
        return self.parse_potencia()

    def parse_potencia(self) -> Nodo:
        izq = self.parse_postfija()
        if self.actual().tipo == "OP" and self.actual().valor in ("^", ".^"):
            tok = self.avanzar()
            der = self.parse_unaria()  # permite 2^-3 y hace la potencia asociativa a la derecha
            return Binaria(tok.linea, tok.columna, op=tok.valor, izq=izq, der=der)
        return izq

    def parse_postfija(self) -> Nodo:
        expr = self.parse_primaria()
        while self.es_op("'"):
            tok = self.avanzar()
            expr = Transpuesta(tok.linea, tok.columna, expr=expr)
        return expr

    def parse_primaria(self) -> Nodo:
        tok = self.actual()
        if tok.tipo == "NUM":
            self.avanzar()
            return Numero(tok.linea, tok.columna, valor=tok.valor)
        if tok.tipo == "STR":
            self.avanzar()
            return Texto(tok.linea, tok.columna, valor=tok.valor)
        if tok.tipo == "ID":
            palabra = tok.valor.lower()
            if palabra in ("verdadero", "falso"):
                self.avanzar()
                return Booleano(tok.linea, tok.columna, valor=(palabra == "verdadero"))
            if palabra in PALABRAS and palabra not in ("y", "o", "fin"):
                raise self._error(f"'{tok.valor}' no puede usarse como valor aquí.", tok)
            self.avanzar()
            if self.es_op("("):
                self.avanzar()
                args = self._parse_argumentos(cierre=")", permitir_todos=True)
                self.esperar_op(")", "Falta ')' para cerrar la llamada o los índices.")
                return Llamada(tok.linea, tok.columna, nombre=tok.valor, args=args)
            return Ident(tok.linea, tok.columna, nombre=tok.valor)
        if tok.tipo == "OP" and tok.valor == "(":
            self.avanzar()
            expr = self.parse_expr()
            if self.es_op(","):
                raise self._error("No se admiten tuplas; usa una matriz [a, b] o una llamada a función.", self.actual())
            self.esperar_op(")", "Falta ')' para cerrar la expresión.")
            return expr
        if tok.tipo == "OP" and tok.valor == "[":
            return self.parse_matriz()
        raise self._error(f"Se esperaba un valor y se encontró {tok.valor!r}.", tok)

    def _parse_argumentos(self, cierre: str, permitir_todos: bool) -> list[Nodo]:
        args: list[Nodo] = []
        if self.es_op(cierre):
            return args
        # Los saltos de línea dentro de paréntesis no separan instrucciones.
        while True:
            while self.actual().tipo == "NEWLINE":
                self.avanzar()
            if self.es_op(":") and permitir_todos:
                tok = self.avanzar()
                args.append(Todos(tok.linea, tok.columna))
            else:
                args.append(self.parse_expr())
            while self.actual().tipo == "NEWLINE":
                self.avanzar()
            if self.es_op(","):
                self.avanzar()
                while self.actual().tipo == "NEWLINE":
                    self.avanzar()
                continue
            break
        return args

    def parse_matriz(self) -> MatrizLiteral:
        tok = self.esperar_op("[")
        self._matriz_depth += 1
        filas: list[list[Nodo]] = []
        fila: list[Nodo] = []
        try:
            while True:
                if self.es_op("]"):
                    self.avanzar()
                    if fila:
                        filas.append(fila)
                    break
                if self.es_op(";") or self.actual().tipo == "NEWLINE":
                    # Un salto de línea o un ';' dentro de [...] separa filas.
                    while self.actual().tipo == "NEWLINE" or self.es_op(";"):
                        self.avanzar()
                    if fila:
                        filas.append(fila)
                        fila = []
                    continue
                if self.es_op(","):
                    self.avanzar()
                    continue
                if self.actual().tipo == "EOF":
                    raise self._error("Falta ']' para cerrar la matriz.", tok)
                fila.append(self.parse_expr())
                # Después de un elemento: separador, cierre, nueva fila o siguiente elemento.
                if self.actual().tipo == "EOF":
                    raise self._error("Falta ']' para cerrar la matriz.", tok)
        finally:
            self._matriz_depth -= 1
        if not filas:
            raise self._error("La matriz no puede estar vacía.", tok)
        return MatrizLiteral(tok.linea, tok.columna, filas=filas)


# ===========================================================================
# Control de flujo interno
# ===========================================================================

class _Romper(Exception):
    pass


class _Continuar(Exception):
    pass


# ===========================================================================
# Funciones integradas
# ===========================================================================

@dataclass
class FuncionYad:
    nombre: str
    func: Callable[..., Any]
    nivel: int              # 1 = básico, 2 = pro
    firma: str
    descripcion: str
    ejemplo: str


FUNCIONES: dict[str, FuncionYad] = {}
ALIAS: dict[str, str] = {}


def registrar(nombre: str, nivel: int, firma: str, descripcion: str, ejemplo: str,
              aliases: tuple[str, ...] = ()):
    def decorador(func: Callable[..., Any]) -> Callable[..., Any]:
        entrada = FuncionYad(nombre, func, nivel, firma, descripcion, ejemplo)
        FUNCIONES[nombre] = entrada
        for alias in aliases:
            ALIAS[alias.lower()] = nombre
        return func
    return decorador


def _clave(nombre: str) -> str:
    return nombre.strip().lower().replace("í", "i").replace("ó", "o").replace("á", "a").replace("é", "e").replace("ú", "u")


def _resolver_nombre(nombre: str) -> str | None:
    k = _clave(nombre)
    if k in FUNCIONES:
        return k
    if k in ALIAS:
        return ALIAS[k]
    return None


def _n(args: tuple[Any, ...], minimo: int, maximo: int | None = None) -> None:
    maximo = minimo if maximo is None else maximo
    if not (minimo <= len(args) <= maximo):
        if minimo == maximo:
            raise YadError(f"Esta función espera {minimo} argumento(s) y recibió {len(args)}.")
        raise YadError(f"Esta función espera entre {minimo} y {maximo} argumentos y recibió {len(args)}.")


def _num_entero(valor: Any, nombre: str = "índice") -> int:
    if isinstance(valor, bool) or isinstance(valor, complex) or not M.es_numero(valor):
        raise YadError(f"{nombre} debe ser un número entero.")
    if isinstance(valor, Fraction):
        if valor.denominator != 1:
            raise YadError(f"{nombre} debe ser entero.")
        return int(valor)
    if isinstance(valor, float):
        if not valor.is_integer():
            raise YadError(f"{nombre} debe ser entero.")
        return int(valor)
    return int(valor)


def _vector(args: tuple[Any, ...], indice: int, nombre: str = "vector") -> list[Any]:
    return M.como_vector(args[indice], nombre)


# -- Unidad 1 ----------------------------------------------------------------

@registrar("norma", 1, "norma(v)", "Magnitud (norma euclidiana) de un vector o matriz.",
            'mostrar norma([3, 5])', ("norm", "magnitud"))
def fn_norma(v: Any) -> Any:
    if M.es_matriz(v):
        M.validar_matriz(v)
        return M.norma_vectorial([x for fila in v for x in fila])
    if M.es_numero(v):
        return abs(v)
    raise YadError("norma espera un vector, una matriz o un número.")


@registrar("direccion", 1, "direccion(v)", "Ángulo en grados respecto al eje X positivo (en 3D: ángulos directores).",
            'mostrar direccion([1, -6])', ("direction",))
def fn_direccion(v: Any) -> Any:
    comps = _vector((v,), 0)
    if any(float(x) == 0.0 for x in comps) and all(float(x) == 0.0 for x in comps):
        raise YadError("El vector cero no tiene dirección.")
    if len(comps) == 2:
        grados = math.degrees(math.atan2(float(comps[1]), float(comps[0])))
        if grados < 0:
            grados += 360.0
        return M.limpiar(grados)
    if len(comps) == 3:
        n = M.norma_vectorial(comps)
        return [[M.limpiar(math.degrees(math.acos(max(-1.0, min(1.0, float(x) / n))))) for x in comps]]
    raise YadError("direccion solo está definida para vectores de 2 o 3 componentes.")


@registrar("direccion_rad", 1, "direccion_rad(v)", "Ángulo en radianes (en 3D: ángulos directores).",
            'mostrar direccion_rad([1, 1])', ("direction_rad",))
def fn_direccion_rad(v: Any) -> Any:
    comps = _vector((v,), 0)
    if all(float(x) == 0.0 for x in comps):
        raise YadError("El vector cero no tiene dirección.")
    if len(comps) == 2:
        ang = math.atan2(float(comps[1]), float(comps[0]))
        if ang < 0:
            ang += 2 * math.pi
        return M.limpiar(ang)
    if len(comps) == 3:
        n = M.norma_vectorial(comps)
        return [[M.limpiar(math.acos(max(-1.0, min(1.0, float(x) / n)))) for x in comps]]
    raise YadError("direccion_rad solo está definida para vectores de 2 o 3 componentes.")


@registrar("sentido", 1, "sentido(v)", "Descripción del sentido de un vector según los signos de sus componentes.",
            'mostrar sentido([1, -6])')
def fn_sentido(v: Any) -> str:
    comps = _vector((v,), 0)
    if len(comps) not in (2, 3):
        raise YadError("sentido solo está definido para vectores de 2 o 3 componentes.")
    if all(float(x) == 0.0 for x in comps):
        return "vector nulo (sin sentido)"
    partes: list[str] = []
    x = float(comps[0])
    y = float(comps[1])
    if x > 0:
        partes.append("derecha")
    elif x < 0:
        partes.append("izquierda")
    if y > 0:
        partes.append("arriba")
    elif y < 0:
        partes.append("abajo")
    if len(comps) == 3:
        z = float(comps[2])
        if z > 0:
            partes.append("hacia adelante")
        elif z < 0:
            partes.append("hacia atrás")
    if not partes:
        return "sobre un eje (una componente es cero)"
    if len(partes) == 1:
        return partes[0]
    if len(partes) == 2:
        return f"{partes[0]} y {partes[1]}"
    return f"{partes[0]}, {partes[1]} y {partes[2]}"


@registrar("unitario", 1, "unitario(v)", "Vector unitario con la misma dirección y sentido que v.",
            'mostrar unitario([5, 2])', ("normalizar", "unit"))
def fn_unitario(v: Any) -> list[list[Any]]:
    comps = _vector((v,), 0)
    n = M.norma_vectorial(comps)
    if n == 0:
        raise YadError("El vector cero no tiene vector unitario.")
    return [[M.limpiar(x / n) for x in comps]]


@registrar("punto", 1, "punto(u, v)", "Producto escalar (producto punto) de dos vectores.",
            'mostrar punto([3, 5], [-5, 3])', ("dot", "producto_punto", "producto_escalar"))
def fn_punto(u: Any, v: Any) -> Any:
    a, b = M.como_vector(u, "u"), M.como_vector(v, "v")
    if len(a) != len(b):
        raise YadError(f"Los vectores deben tener la misma dimensión ({len(a)} y {len(b)}).")
    total: Any = 0
    for x, y in zip(a, b):
        total += x * y
    return M.limpiar(total)


@registrar("angulo", 1, "angulo(u, v)", "Ángulo en grados (de 0 a 180) entre dos vectores.",
            'mostrar angulo([2, -4], [3, 2])', ("angle",))
def fn_angulo(u: Any, v: Any) -> Any:
    a, b = M.como_vector(u, "u"), M.como_vector(v, "v")
    if len(a) != len(b):
        raise YadError(f"Los vectores deben tener la misma dimensión ({len(a)} y {len(b)}).")
    na, nb = M.norma_vectorial(a), M.norma_vectorial(b)
    if na == 0 or nb == 0:
        raise YadError("El ángulo no está definido si uno de los vectores es cero.")
    produ = float(sum(x * y for x, y in zip(a, b)))
    coseno = max(-1.0, min(1.0, produ / (na * nb)))
    return M.limpiar(math.degrees(math.acos(coseno)))


@registrar("perpendiculares", 1, "perpendiculares(u, v)", "Devuelve verdadero si u·v = 0.",
            'mostrar perpendiculares([3, 5], [-5, 3])', ("ortogonales", "perpendicular"))
def fn_perpendiculares(u: Any, v: Any) -> bool:
    return abs(float(fn_punto(u, v))) < 1e-10


@registrar("cruz", 1, "cruz(u, v)", "Producto cruz (vectorial) de dos vectores en R³.",
            'mostrar cruz([1, 1, -1], [2, -3, 5])', ("cross", "producto_cruz", "producto_vectorial"))
def fn_cruz(u: Any, v: Any) -> list[list[Any]]:
    a, b = M.como_vector(u, "u"), M.como_vector(v, "v")
    if len(a) != 3 or len(b) != 3:
        raise YadError("El producto cruz solo está definido para vectores de 3 componentes.")
    return [[
        M.limpiar(a[1] * b[2] - a[2] * b[1]),
        M.limpiar(a[2] * b[0] - a[0] * b[2]),
        M.limpiar(a[0] * b[1] - a[1] * b[0]),
    ]]


@registrar("triple", 1, "triple(u, v, w)", "Triple producto escalar u · (v × w).",
            'mostrar triple([1, 0, 0], [0, 1, 0], [0, 0, 1])', ("triple_escalar",))
def fn_triple(u: Any, v: Any, w: Any) -> Any:
    return fn_punto(u, fn_cruz(v, w))


@registrar("triple_vectorial", 1, "triple_vectorial(u, v, w)", "Triple producto vectorial u × (v × w).",
            'mostrar triple_vectorial([1, 0, 0], [0, 1, 0], [0, 0, 1])', ("triple_producto_vectorial",))
def fn_triple_vectorial(u: Any, v: Any, w: Any) -> list[list[Any]]:
    return fn_cruz(u, fn_cruz(v, w))


# -- Utilidades generales -----------------------------------------------------

@registrar("longitud", 1, "longitud(v)", "Número de componentes de un vector (o de elementos de una matriz).",
            'mostrar longitud([1, 2, 3])', ("numel", "length"))
def fn_longitud(v: Any) -> int:
    if M.es_matriz(v):
        M.validar_matriz(v)
        return len(v) * len(v[0])
    return 1


def _mapear_unaria(x: Any, nombre: str, func: Callable[[float], float]) -> Any:
    try:
        if M.es_matriz(x):
            return M.mapear(x, lambda y: func(float(y)))
        if M.es_numero(x):
            return M.limpiar(func(float(x)))
    except (ValueError, OverflowError) as exc:
        raise YadError(f"{nombre}: {exc}") from exc
    raise YadError(f"{nombre} espera un número o una matriz numérica.")


@registrar("raiz", 1, "raiz(x)", "Raíz cuadrada. Si x < 0 devuelve el valor complejo principal (3i para raiz(-9)).",
            'mostrar raiz(25)', ("sqrt",))
def fn_raiz(x: Any) -> Any:
    def _(y: Any) -> Any:
        if isinstance(y, complex):
            return M.limpiar(cmath.sqrt(y))
        fy = float(y)
        if fy < 0:
            return M.limpiar(complex(0.0, math.sqrt(-fy)))
        return math.sqrt(fy)
    try:
        if M.es_matriz(x):
            return M.mapear(x, _)
        if M.es_numero(x):
            return M.limpiar(_(x))
    except (ValueError, OverflowError) as exc:
        raise YadError(f"raiz: {exc}") from exc
    raise YadError("raiz espera un número o una matriz numérica.")


@registrar("conjugado", 1, "conjugado(z)", "Conjugado complejo: si z = a + bi, devuelve a - bi.",
            'mostrar conjugado(3 + 2i)', ("conj",))
def fn_conjugado(x: Any) -> Any:
    if M.es_matriz(x):
        return M.mapear(x, lambda y: y.conjugate() if isinstance(y, complex) else y)
    if M.es_numero(x):
        return M.limpiar(x.conjugate() if isinstance(x, complex) else x)
    raise YadError("conjugado espera un número o una matriz.")


@registrar("parte_real", 1, "parte_real(z)", "Parte real de un número complejo.", 'mostrar parte_real(3 + 2i)', ("real",))
def fn_parte_real(x: Any) -> Any:
    def _(y: Any) -> Any:
        return M.limpiar(y.real if isinstance(y, complex) else y)
    if M.es_matriz(x):
        return M.mapear(x, _)
    if M.es_numero(x):
        return _(x)
    raise YadError("parte_real espera un número o una matriz.")


@registrar("parte_imaginaria", 1, "parte_imaginaria(z)", "Parte imaginaria de un número complejo.", 'mostrar parte_imaginaria(3 + 2i)', ("imag",))
def fn_parte_imaginaria(x: Any) -> Any:
    def _(y: Any) -> Any:
        return M.limpiar(y.imag if isinstance(y, complex) else 0.0)
    if M.es_matriz(x):
        return M.mapear(x, _)
    if M.es_numero(x):
        return _(x)
    raise YadError("parte_imaginaria espera un número o una matriz.")


@registrar("argumento", 1, "argumento(z)", "Argumento principal de z en radianes, en (-π, π].", 'mostrar argumento(i)', ("arg",))
def fn_argumento(x: Any) -> Any:
    if not M.es_numero(x):
        raise YadError("argumento espera un número.")
    if x == 0:
        raise YadError("El argumento de 0 no está definido.")
    return M.limpiar(cmath.phase(complex(x)))


@registrar("abs", 1, "abs(x)", "Valor absoluto.", 'mostrar abs(-7)', ("valor_absoluto",))
def fn_abs(x: Any) -> Any:
    if M.es_matriz(x):
        return M.mapear(x, abs)
    if M.es_numero(x):
        return M.limpiar(abs(x))
    raise YadError("abs espera un número o una matriz.")


@registrar("redondear", 1, "redondear(x, decimales)", "Redondea un número (o matriz) a cierta cantidad de decimales.",
            'mostrar redondear(3.14159, 2)', ("round",))
def fn_redondear(x: Any, decimales: Any = 0) -> Any:
    d = _num_entero(decimales, "decimales")
    def _(v: Any) -> Any:
        if isinstance(v, complex):
            return M.limpiar(complex(round(v.real, d), round(v.imag, d)))
        if isinstance(v, Fraction):
            return M.limpiar(round(v, d))
        return M.limpiar(round(float(v), d))
    if M.es_matriz(x):
        return M.mapear(x, _)
    if M.es_numero(x):
        return _(x)
    raise YadError("redondear espera un número o una matriz.")


@registrar("seno", 1, "seno(x)", "Seno de un ángulo en radianes.", 'mostrar seno(pi/2)', ("sin",))
def fn_seno(x: Any) -> Any:
    return _mapear_unaria(x, "seno", math.sin)


@registrar("coseno", 1, "coseno(x)", "Coseno de un ángulo en radianes.", 'mostrar coseno(pi)', ("cos",))
def fn_coseno(x: Any) -> Any:
    return _mapear_unaria(x, "coseno", math.cos)


@registrar("tangente", 1, "tangente(x)", "Tangente de un ángulo en radianes.", 'mostrar tangente(pi/4)', ("tan",))
def fn_tangente(x: Any) -> Any:
    return _mapear_unaria(x, "tangente", math.tan)


@registrar("arctan", 1, "arctan(x)", "Arcotangente en radianes.", 'mostrar arctan(1)', ("atan",))
def fn_arctan(x: Any) -> Any:
    return _mapear_unaria(x, "arctan", math.atan)


@registrar("atan2", 1, "atan2(y, x)", "Ángulo en radianes del punto (x, y).", 'mostrar atan2(1, 1)')
def fn_atan2(y: Any, x: Any) -> Any:
    if not (M.es_numero(y) and M.es_numero(x)):
        raise YadError("atan2 espera dos números.")
    return M.limpiar(math.atan2(float(y), float(x)))


@registrar("grados", 1, "grados(rad)", "Convierte radianes a grados.", 'mostrar grados(pi)', ("deg", "degrees"))
def fn_grados(x: Any) -> Any:
    return _mapear_unaria(x, "grados", math.degrees)


@registrar("radianes", 1, "radianes(grad)", "Convierte grados a radianes.", 'mostrar radianes(180)', ("rad", "radians"))
def fn_radianes(x: Any) -> Any:
    return _mapear_unaria(x, "radianes", math.radians)


@registrar("max", 1, "max(x)", "Máximo de los elementos de un vector o matriz.", 'mostrar max([3, 9, 2])', ("maximo",))
def fn_max(x: Any) -> Any:
    if M.es_matriz(x):
        M.validar_matriz(x)
        return max((v for fila in x for v in fila), key=float)
    if M.es_numero(x):
        return x
    raise YadError("max espera un vector o una matriz.")


@registrar("min", 1, "min(x)", "Mínimo de los elementos de un vector o matriz.", 'mostrar min([3, 9, 2])', ("minimo",))
def fn_min(x: Any) -> Any:
    if M.es_matriz(x):
        M.validar_matriz(x)
        return min((v for fila in x for v in fila), key=float)
    if M.es_numero(x):
        return x
    raise YadError("min espera un vector o una matriz.")


@registrar("suma", 1, "suma(v)", "Suma de todos los elementos de un vector o matriz; con dos argumentos, suma matrices.",
            'mostrar suma([1, 2, 3, 4])', ("sum", "suma_total"))
def fn_suma(a: Any, b: Any = None) -> Any:
    if b is not None:
        return M.suma(a, b)
    if M.es_matriz(a):
        M.validar_matriz(a)
        total: Any = 0
        for fila in a:
            for x in fila:
                total += x
        return M.limpiar(total)
    if M.es_numero(a):
        return a
    raise YadError("suma espera un vector, una matriz o dos valores sumables.")


# -- Unidad 2: matrices y sistemas -------------------------------------------

def _pro(argumentos: tuple[Any, ...]) -> tuple[list[list[Any]], list[list[Any]]]:
    """Extrae A y b (como vector fila) de gauss(A,b), cramer(A,b), etc."""
    A, vector = M._extraer_aumentada(argumentos)
    return A, [vector]


@registrar("traspuesta", 2, "traspuesta(A)", "Matriz transpuesta (también se escribe A').",
            'mostrar traspuesta([1, 2; 3, 4])', ("transpose", "transpuesta"))
def fn_traspuesta(a: Any) -> list[list[Any]]:
    if not M.es_matriz(a):
        raise YadError("traspuesta espera una matriz.")
    M.validar_matriz(a)
    return M.traspuesta(a)


@registrar("identidad", 2, "identidad(n)", "Matriz identidad de n×n.", 'mostrar identidad(3)', ("eye",))
def fn_identidad(n: Any) -> list[list[Any]]:
    return M.identidad(_num_entero(n, "n"))


@registrar("ceros", 2, "ceros(m, n)", "Matriz de ceros de m×n (con un argumento, cuadrada).",
            'mostrar ceros(2, 3)', ("zeros",))
def fn_ceros(m: Any, n: Any = None) -> list[list[Any]]:
    fm = _num_entero(m, "m")
    fn = fm if n is None else _num_entero(n, "n")
    return M.matriz_ceros(fm, fn, 0)


@registrar("unos", 2, "unos(m, n)", "Matriz de unos de m×n (con un argumento, cuadrada).",
            'mostrar unos(2, 3)', ("ones",))
def fn_unos(m: Any, n: Any = None) -> list[list[Any]]:
    fm = _num_entero(m, "m")
    fn = fm if n is None else _num_entero(n, "n")
    return M.matriz_ceros(fm, fn, 1)


@registrar("rango", 2, "rango(A)", "Rango de una matriz (número de filas linealmente independientes).",
            'mostrar rango([1, 2; 2, 4])', ("rank",))
def fn_rango(a: Any) -> int:
    if not M.es_matriz(a):
        raise YadError("rango espera una matriz.")
    return M.rango(a)


@registrar("rref", 2, "rref(A)", "Forma escalonada reducida por filas (Gauss-Jordan).",
            'mostrar rref([1, 2; 3, 4])', ("forma_escalonada_reducida",))
def fn_rref(a: Any) -> list[list[Any]]:
    if not M.es_matriz(a):
        raise YadError("rref espera una matriz.")
    return M.rref(a)


@registrar("gauss", 2, "gauss(A, b)", "Resuelve Ax=b por eliminación de Gauss. Devuelve la solución como columna.",
            'mostrar gauss([2, 1; 1, -1], [5, 1])', ("eliminacion_gauss", "gauss_eliminacion"))
def fn_gauss(*args: Any) -> list[list[Any]]:
    A, b = _pro(args)
    x, _ = M.gauss_resolver(A, b, pasos=False)
    return M.como_columna(x)


@registrar("gauss_jordan", 2, "gauss_jordan(A, b)", "Resuelve Ax=b por Gauss-Jordan. Devuelve la solución como columna.",
            'mostrar gauss_jordan([2, 1; 1, -1], [5, 1])', ("gaussjordan", "gauss-jordan"))
def fn_gauss_jordan(*args: Any) -> list[list[Any]]:
    A, b = _pro(args)
    x, _ = M.gauss_jordan_resolver(A, b, pasos=False)
    return M.como_columna(x)


@registrar("gauss_pasos", 2, "gauss_pasos(A, b)", "Texto con los pasos de eliminación de Gauss y la solución.",
            'mostrar gauss_pasos([2, 1; 1, -1], [5, 1])', ("pasos_gauss",))
def fn_gauss_pasos(*args: Any) -> str:
    return M.gauss_pasos_texto(args)


@registrar("gauss_jordan_pasos", 2, "gauss_jordan_pasos(A, b)", "Texto con los pasos de Gauss-Jordan y la solución.",
            'mostrar gauss_jordan_pasos([2, 1; 1, -1], [5, 1])', ("pasos_gauss_jordan", "gaussjordan_pasos"))
def fn_gauss_jordan_pasos(*args: Any) -> str:
    return M.gauss_jordan_pasos_texto(args)


@registrar("resolver", 2, "resolver(A, b)", "Resuelve el sistema Ax=b. Equivale a A \\ b.",
            'mostrar resolver([2, 1; 1, -1], [5, 1])', ("solve",))
def fn_resolver(a: Any, b: Any) -> list[list[Any]]:
    return M.resolver(a, b)


@registrar("inversa_pasos", 2, "inversa_pasos(A)", "Texto con el procedimiento de Gauss-Jordan para calcular A⁻¹.",
            'mostrar inversa_pasos([2, 1; 1, -1])', ("pasos_inversa",))
def fn_inversa_pasos(a: Any) -> str:
    return M.inversa_pasos_texto(a)


# -- Unidad 3: determinantes, inversa y Cramer -------------------------------

@registrar("det", 2, "det(A)", "Determinante de una matriz cuadrada.", 'mostrar det([5, -3; 4, 11])',
            ("determinante",))
def fn_det(a: Any) -> Any:
    return M.determinante(a)


@registrar("inv", 2, "inv(A)", "Matriz inversa de A (si existe).", 'mostrar inv([2, 1; 1, -1])',
            ("inversa",))
def fn_inv(a: Any) -> list[list[Any]]:
    return M.inversa(a)


@registrar("cofactor", 2, "cofactor(A, i, j)", "Cofactor A_ij (índices 1-based) de una matriz cuadrada.",
            'mostrar cofactor([5, -3; 4, 11], 1, 1)', ("cof",))
def fn_cofactor(a: Any, i: Any, j: Any) -> Any:
    return M.cofactor(a, _num_entero(i, "i"), _num_entero(j, "j"))


@registrar("menor", 2, "menor(A, i, j)", "Menor M_ij: determinante de la submatriz al eliminar fila i y columna j.",
            'mostrar menor([5, -3; 4, 11], 1, 1)')
def fn_menor(a: Any, i: Any, j: Any) -> Any:
    return M.determinante(M.menor(a, _num_entero(i, "i"), _num_entero(j, "j")))


@registrar("cramer", 2, "cramer(A, b)", "Resuelve Ax=b por la regla de Cramer. Devuelve la solución como columna.",
            'mostrar cramer([1, -2, 1; 0, 2, -8; 4, 1, -5], [0, 8, 9])', ("regla_cramer",))
def fn_cramer(*args: Any) -> list[list[Any]]:
    A, b = _pro(args)
    return M.cramer(A, b)


@registrar("cramer_det", 2, "cramer_det(A, b)", "Devuelve [D, D1, D2, ...]: el determinante de A y los de Cramer.",
            'mostrar cramer_det([1, -2, 1; 0, 2, -8; 4, 1, -5], [0, 8, 9])', ("determinantes_cramer",))
def fn_cramer_det(*args: Any) -> list[list[Any]]:
    A, b = _pro(args)
    return [M.determinantes_cramer(A, b)]


@registrar("cramer_pasos", 2, "cramer_pasos(A, b)", "Texto con D, D1, D2, ... y las soluciones por Cramer.",
            'mostrar cramer_pasos([1, -2, 1; 0, 2, -8; 4, 1, -5], [0, 8, 9])', ("pasos_cramer",))
def fn_cramer_pasos(*args: Any) -> str:
    return M.cramer_pasos_texto(args)


@registrar("ayuda", 1, "ayuda(\"funcion\")", "Muestra la descripción y un ejemplo de una función de YAD.",
            'ayuda("det")', ("help",))
def fn_ayuda(nombre: Any) -> str:
    if not isinstance(nombre, str):
        raise YadError("ayuda espera el nombre de una función entre comillas; por ejemplo: ayuda(\"det\")")
    clave = _resolver_nombre(nombre)
    if clave is None:
        raise YadError(f"No existe la función '{nombre}'.")
    f = FUNCIONES[clave]
    nivel = "YAD Básico" if f.nivel == 1 else "YAD Pro"
    return f"{f.firma}  [{nivel}]\n{f.descripcion}\nEjemplo: {f.ejemplo}"


# Registrar alias de constantes como funciones sin argumentos no es necesario:
# el intérprete reconoce pi, e, inf como identificadores especiales.
CONSTANTES: dict[str, Any] = {
    "pi": math.pi,
    "e": math.e,
    "inf": math.inf,
    "i": complex(0.0, 1.0),
}


# ===========================================================================
# Intérprete
# ===========================================================================

@dataclass
class Resultado:
    ok: bool
    salida: list[str]
    error: dict | None
    nivel: str
    tiempo_ms: float
    variables: dict[str, str] = field(default_factory=dict)

    @property
    def texto(self) -> str:
        return "\n".join(self.salida)

    def as_dict(self) -> dict:
        return {
            "ok": self.ok,
            "salida": self.salida,
            "texto": self.texto,
            "error": self.error,
            "nivel": self.nivel,
            "tiempo_ms": self.tiempo_ms,
            "variables": self.variables,
        }


class Interprete:
    def __init__(self, nivel: str = "pro", max_pasos: int = MAX_PASOS,
                 max_salida: int = MAX_SALIDA):
        self.nivel = nivel
        self.max_pasos = max_pasos
        self.max_salida = max_salida
        self.pasos = 0
        self.salida: list[str] = []
        self.caracteres_salida = 0
        self.entorno: dict[str, Any] = {}

    # -- salida y control -----------------------------------------------------
    def _emitir(self, texto: str) -> None:
        self.caracteres_salida += len(texto) + 1
        if self.caracteres_salida > self.max_salida:
            raise YadError("La salida es demasiado grande; se detuvo la ejecución.",
                           codigo="limite")
        self.salida.append(texto)

    def _paso(self, nodo: Nodo | None = None) -> None:
        self.pasos += 1
        if self.pasos > self.max_pasos:
            raise YadError(
                "El programa es demasiado largo o tiene un ciclo infinito (límite de pasos).",
                nodo.linea if nodo else None, nodo.columna if nodo else None, codigo="limite",
            )

    def _error(self, mensaje: str, nodo: Nodo | None, pista: str | None = None,
               tipo: type[YadError] = YadError, codigo: str = "error") -> YadError:
        error = tipo(mensaje, nodo.linea if nodo else None, nodo.columna if nodo else None, pista)
        if codigo != "error":
            error.codigo = codigo
        return error

    # -- ejecución ------------------------------------------------------------
    def ejecutar(self, programa: Programa) -> None:
        for stmt in programa.cuerpo:
            self._ejecutar_sentencia(stmt)

    def _ejecutar_sentencia(self, stmt: Nodo) -> None:
        self._paso(stmt)
        if isinstance(stmt, Asignacion):
            valor = self._eval(stmt.expr)  # type: ignore[arg-type]
            if stmt.indices is None:
                self.entorno[stmt.nombre] = valor
                if not stmt.silenciar:
                    self._emitir(f"{stmt.nombre} = {M.texto_valor(valor)}")
            else:
                if stmt.nombre not in self.entorno:
                    raise self._error(f"La variable '{stmt.nombre}' no existe; no se puede modificar.", stmt)
                contenedor = self.entorno[stmt.nombre]
                if not M.es_matriz(contenedor):
                    raise self._error(f"'{stmt.nombre}' no es una matriz y no se puede indexar.", stmt)
                indices = self._eval_indices(stmt.indices, contenedor, stmt)
                if not M.es_numero(valor):
                    raise self._error("Solo se puede asignar un número a una entrada de matriz.", stmt)
                self._asignar_indice(contenedor, indices, valor, stmt)
                if not stmt.silenciar:
                    self._emitir(f"{stmt.nombre} = {M.texto_valor(contenedor)}")
            return
        if isinstance(stmt, Mostrar):
            valores = [self._eval(a) for a in stmt.args]
            self._emitir(" ".join(M.texto_valor(v) for v in valores))
            return
        if isinstance(stmt, ExpresionStmt):
            valor = self._eval(stmt.expr)  # type: ignore[arg-type]
            if not stmt.silenciar:
                self._emitir(M.texto_valor(valor))
            return
        if isinstance(stmt, Si):
            if self._a_bool(self._eval(stmt.cond), stmt):  # type: ignore[arg-type]
                for s in stmt.cuerpo:
                    self._ejecutar_sentencia(s)
            else:
                for s in stmt.sino:
                    self._ejecutar_sentencia(s)
            return
        if isinstance(stmt, Para):
            self._ejecutar_para(stmt)
            return
        if isinstance(stmt, Mientras):
            iteraciones = 0
            while self._a_bool(self._eval(stmt.cond), stmt):  # type: ignore[arg-type]
                iteraciones += 1
                if iteraciones > MAX_ITERACIONES:
                    raise self._error("El ciclo 'mientras' superó el límite de iteraciones.", stmt, codigo="limite")
                try:
                    for s in stmt.cuerpo:
                        self._ejecutar_sentencia(s)
                except _Continuar:
                    continue
                except _Romper:
                    break
            return
        if isinstance(stmt, Romper):
            raise _Romper()
        if isinstance(stmt, Continuar):
            raise _Continuar()
        raise self._error("Sentencia no reconocida por YAD.", stmt)

    def _ejecutar_para(self, stmt: Para) -> None:
        inicio = self._eval(stmt.inicio)  # type: ignore[arg-type]
        fin = self._eval(stmt.fin)  # type: ignore[arg-type]
        paso = self._eval(stmt.paso) if stmt.paso is not None else 1
        for nombre, valor in (("inicio", inicio), ("fin", fin), ("paso", paso)):
            if not M.es_numero(valor):
                raise self._error(f"El {nombre} del ciclo 'para' debe ser numérico.", stmt)
        if paso == 0:
            raise self._error("El paso de un ciclo 'para' no puede ser cero.", stmt)
        actual: Any = inicio
        iteraciones = 0
        while (paso > 0 and actual <= fin) or (paso < 0 and actual >= fin):
            iteraciones += 1
            if iteraciones > MAX_ITERACIONES:
                raise self._error("El ciclo 'para' superó el límite de iteraciones.", stmt, codigo="limite")
            self.entorno[stmt.variable] = M.limpiar(actual)
            try:
                for s in stmt.cuerpo:
                    self._ejecutar_sentencia(s)
            except _Continuar:
                pass
            except _Romper:
                break
            actual = actual + paso

    # -- expresiones ----------------------------------------------------------
    def _eval(self, nodo: Nodo) -> Any:
        self._paso(nodo)
        if isinstance(nodo, Numero):
            return nodo.valor
        if isinstance(nodo, Texto):
            return nodo.valor
        if isinstance(nodo, Booleano):
            return nodo.valor
        if isinstance(nodo, Ident):
            return self._eval_ident(nodo)
        if isinstance(nodo, MatrizLiteral):
            filas: list[list[Any]] = []
            for fila in nodo.filas:
                valores = [self._eval(e) for e in fila]
                if not all(M.es_numero(v) for v in valores):
                    raise self._error("Las entradas de una matriz deben ser números.", nodo)
                filas.append(valores)
            try:
                return M.crear_matriz(filas)
            except YadError as exc:
                raise self._error(exc.mensaje, nodo, exc.pista) from exc
        if isinstance(nodo, Rango):
            return self._eval_rango(nodo)
        if isinstance(nodo, Unaria):
            valor = self._eval(nodo.expr)  # type: ignore[arg-type]
            if nodo.op == "+":
                if not (M.es_numero(valor) or M.es_matriz(valor)):
                    raise self._error("El operador unario '+' necesita un valor numérico.", nodo)
                return valor
            if nodo.op == "-":
                if M.es_matriz(valor):
                    return M.mapear(valor, lambda x: -x)
                if M.es_numero(valor):
                    return M.limpiar(-valor)
                raise self._error("El operador unario '-' necesita un valor numérico.", nodo)
            if nodo.op == "~":
                if M.es_matriz(valor):
                    return M.mapear(valor, lambda x: not self._a_bool(x, nodo))
                return not self._a_bool(valor, nodo)
        if isinstance(nodo, Transpuesta):
            valor = self._eval(nodo.expr)  # type: ignore[arg-type]
            if not M.es_matriz(valor):
                if M.es_numero(valor):
                    return valor
                raise self._error("La transpuesta solo se aplica a matrices.", nodo)
            return M.traspuesta(valor)
        if isinstance(nodo, Binaria):
            return self._eval_binaria(nodo)
        if isinstance(nodo, Llamada):
            return self._eval_llamada(nodo)
        if isinstance(nodo, Todos):
            raise self._error("El símbolo ':' solo tiene sentido dentro de un índice, por ejemplo A(:, 1).", nodo)
        raise self._error("Expresión no reconocida por YAD.", nodo)

    def _eval_ident(self, nodo: Ident) -> Any:
        if nodo.nombre in self.entorno:
            return self.entorno[nodo.nombre]
        clave = nodo.nombre.lower()
        if clave in CONSTANTES:
            return CONSTANTES[clave]
        if clave in ("verdadero", "falso"):
            return clave == "verdadero"
        parecida = difflib.get_close_matches(nodo.nombre, list(self.entorno) + list(FUNCIONES), n=1)
        pista = f"¿Quisiste decir '{parecida[0]}'?" if parecida else "Primero asígnale un valor, por ejemplo: x = 5"
        raise self._error(f"La variable '{nodo.nombre}' no está definida.", nodo, pista)

    def _eval_rango(self, nodo: Rango) -> list[list[Any]]:
        inicio = self._eval(nodo.inicio)  # type: ignore[arg-type]
        fin = self._eval(nodo.fin)  # type: ignore[arg-type]
        paso = self._eval(nodo.paso) if nodo.paso is not None else 1
        for nombre, valor in (("inicio", inicio), ("fin", fin), ("paso", paso)):
            if not M.es_numero(valor):
                raise self._error(f"El {nombre} de un rango debe ser numérico.", nodo)
        if paso == 0:
            raise self._error("El paso de un rango no puede ser cero.", nodo)
        valores: list[Any] = []
        actual: Any = inicio
        while (paso > 0 and actual <= fin) or (paso < 0 and actual >= fin):
            valores.append(M.limpiar(actual))
            if len(valores) > 100_000:
                raise self._error("El rango es demasiado grande.", nodo, codigo="limite")
            actual = actual + paso
        return [valores]

    def _eval_binaria(self, nodo: Binaria) -> Any:
        op = nodo.op
        # Cortocircuito para 'y' y 'o' lógicos.
        if op == "y":
            izq = self._eval(nodo.izq)  # type: ignore[arg-type]
            if not self._a_bool(izq, nodo):
                return False
            return self._a_bool(self._eval(nodo.der), nodo)  # type: ignore[arg-type]
        if op == "o":
            izq = self._eval(nodo.izq)  # type: ignore[arg-type]
            if self._a_bool(izq, nodo):
                return True
            return self._a_bool(self._eval(nodo.der), nodo)  # type: ignore[arg-type]
        a = self._eval(nodo.izq)  # type: ignore[arg-type]
        b = self._eval(nodo.der)  # type: ignore[arg-type]
        try:
            if op == "+":
                if isinstance(a, str) or isinstance(b, str):
                    return M.texto_valor(a) + M.texto_valor(b)
                return M.suma(a, b)
            if op == "-":
                if not all(M.es_numero(x) or M.es_matriz(x) for x in (a, b)):
                    raise YadError("La resta solo está definida para números o matrices.")
                return M.resta(a, b)
            if op == ".*":
                if not all(M.es_numero(x) or M.es_matriz(x) for x in (a, b)):
                    raise YadError("El producto elemento a elemento solo está definido para números o matrices.")
                return M.multiplicar_elemento(a, b)
            if op == "./":
                if not all(M.es_numero(x) or M.es_matriz(x) for x in (a, b)):
                    raise YadError("La división elemento a elemento solo está definida para números o matrices.")
                return M.dividir_elemento(a, b)
            if op == ".^":
                if not all(M.es_numero(x) or M.es_matriz(x) for x in (a, b)):
                    raise YadError("La potencia elemento a elemento solo está definida para números o matrices.")
                return M.potencia_elemento(a, b)
            if op == "*":
                return self._multiplicar(a, b, nodo)
            if op == "/":
                return self._dividir(a, b, nodo)
            if op == "\\":
                return self._dividir_izquierda(a, b, nodo)
            if op == "^":
                if M.es_matriz(a):
                    if self.nivel == "basico":
                        raise self._error_nivel("La potencia de matrices requiere YAD Pro.", nodo)
                    if M.es_matriz(b):
                        raise self._error("El exponente de una matriz debe ser un número entero.", nodo)
                    return self._potencia_matriz(a, b, nodo)
                if M.es_numero(a) and M.es_numero(b):
                    return M.potencia(a, b)
                raise YadError("La potencia solo está definida para números o matrices cuadradas.")
            if op in ("==", "~=", "!=", "<", "<=", ">", ">="):
                return self._comparar(op, a, b, nodo)
        except YadError as exc:
            if exc.linea is None:
                raise self._error(exc.mensaje, nodo, exc.pista, type(exc)) from exc
            raise
        raise self._error(f"Operador no soportado: {op}", nodo)

    def _error_nivel(self, mensaje: str, nodo: Nodo) -> ErrorNivel:
        return ErrorNivel(
            mensaje, nodo.linea, nodo.columna,
            "Este contenido pertenece a las Unidades 2 y 3. Cambia la primera línea a 'yad pro'.",
        )

    def _multiplicar(self, a: Any, b: Any, nodo: Nodo) -> Any:
        if M.es_matriz(a) and M.es_matriz(b):
            if self.nivel == "basico":
                raise self._error_nivel("El producto de matrices requiere YAD Pro.", nodo)
            return M.multiplicar_matrices(a, b)
        if M.es_matriz(a) or M.es_matriz(b):
            if self.nivel == "basico":
                # En básico se permite escalar por vector/matriz; ambos matrices ya se rechazó arriba.
                pass
            if M.es_matriz(a) and M.es_numero(b):
                return M.escalar_matriz(b, a)
            if M.es_numero(a) and M.es_matriz(b):
                return M.escalar_matriz(a, b)
            raise YadError("No se puede multiplicar una matriz por un valor no numérico.")
        if M.es_numero(a) and M.es_numero(b):
            return M.limpiar(a * b)
        raise YadError("El producto solo está definido para números o matrices.")

    def _dividir(self, a: Any, b: Any, nodo: Nodo) -> Any:
        if M.es_matriz(b):
            if self.nivel == "basico":
                raise self._error_nivel("La división por matrices requiere YAD Pro.", nodo)
            if M.es_matriz(a):
                return M.multiplicar_matrices(a, M.inversa(b))
            if M.es_numero(a):
                return M.escalar_matriz(a, M.inversa(b))
            raise YadError("División no válida.")
        if M.es_numero(b):
            if M.es_matriz(a):
                return M.mapear(a, lambda x: M.dividir(x, b))
            if M.es_numero(a):
                return M.dividir(a, b)
            raise YadError("La división solo está definida entre números o matrices compatibles.")
        raise YadError("El divisor debe ser un número o una matriz.")

    def _dividir_izquierda(self, a: Any, b: Any, nodo: Nodo) -> Any:
        if self.nivel == "basico":
            raise self._error_nivel("El operador A \\ b requiere YAD Pro.", nodo)
        if M.es_numero(a):
            return self._dividir(b, a, nodo)
        if not M.es_matriz(a):
            raise YadError("El operando izquierdo de '\\' debe ser una matriz o un número.")
        A = a
        M.validar_matriz(A)
        m, n = M.dimensiones(A)
        if m != n:
            raise YadError(f"A \\ b requiere que A sea cuadrada; A es de {m}×{n}.")
        if M.es_matriz(b):
            filas, columnas = M.dimensiones(b)
            if filas != m:
                raise YadError(f"Las filas de b ({filas}) deben coincidir con las de A ({m}).")
            columnas_sol = []
            for j in range(columnas):
                xv, _ = M.gauss_jordan_resolver(A, [[b[i][j] for i in range(filas)]], pasos=False)
                columnas_sol.append(xv)
            return [[columnas_sol[j][i] for j in range(columnas)] for i in range(n)]
        if M.es_numero(b):
            x, _ = M.gauss_jordan_resolver(A, [[b] + [0] * (m - 1)], pasos=False)
            return M.como_columna(x)
        raise YadError("El operando derecho de '\\' debe ser un vector o una matriz.")

    def _potencia_matriz(self, a: list[list[Any]], b: Any, nodo: Nodo) -> list[list[Any]]:
        if not M.es_matriz(a):
            raise YadError("La base debe ser una matriz.")
        M.validar_matriz(a)
        n = M._validar_cuadrada(a)
        if isinstance(b, bool) or not M.es_numero(b) or (isinstance(b, float) and not b.is_integer()):
            raise self._error("El exponente de una matriz debe ser un número entero.", nodo)
        entero = int(b)
        if entero < 0:
            base = M.inversa(a)
            entero = -entero
        else:
            base = a
        resultado = M.identidad(n)
        while entero > 0:
            if entero % 2 == 1:
                resultado = M.multiplicar_matrices(resultado, base)
            entero //= 2
            if entero:
                base = M.multiplicar_matrices(base, base)
        return resultado

    def _comparar(self, op: str, a: Any, b: Any, nodo: Nodo) -> Any:
        def comparar_escalar(x: Any, y: Any) -> Any:
            if isinstance(x, str) or isinstance(y, str):
                if op not in ("==", "~=", "!="):
                    raise YadError("Las cadenas solo se pueden comparar con == o ~=.")
                igual = x == y
                return igual if op == "==" else not igual
            if isinstance(x, bool) or isinstance(y, bool):
                x, y = self._a_bool(x, nodo), self._a_bool(y, nodo)
            elif M.es_numero(x) and M.es_numero(y):
                pass
            else:
                raise YadError("No se pueden comparar estos valores.")
            if op == "==":
                return x == y
            if op in ("~=", "!="):
                return x != y
            if op == "<":
                return x < y
            if op == "<=":
                return x <= y
            if op == ">":
                return x > y
            if op == ">=":
                return x >= y
            raise YadError(f"Comparador no soportado: {op}")
        if M.es_matriz(a) or M.es_matriz(b):
            return M.operar_binario(a, b, comparar_escalar)
        return comparar_escalar(a, b)

    def _a_bool(self, valor: Any, nodo: Nodo | None) -> bool:
        if isinstance(valor, bool):
            return valor
        if M.es_numero(valor):
            if isinstance(valor, float) and math.isnan(valor):
                return False
            return valor != 0
        if M.es_matriz(valor) and M.dimensiones(valor) == (1, 1):
            return self._a_bool(valor[0][0], nodo)
        raise self._error("Se esperaba una condición lógica (verdadero/falso).", nodo,
                          "Usa comparadores como ==, ~=, <, <=, >, >=.")

    # -- llamadas, índices y matrices -----------------------------------------
    def _eval_llamada(self, nodo: Llamada) -> Any:
        # ¿Índice de una variable matriz? A(1,2), v(2), A(:,1)
        if nodo.nombre in self.entorno and M.es_matriz(self.entorno[nodo.nombre]):
            contenedor = self.entorno[nodo.nombre]
            indices = self._eval_indices(nodo.args, contenedor, nodo)
            return self._indexar(contenedor, indices, nodo)
        clave = _resolver_nombre(nodo.nombre)
        if clave is None:
            if nodo.nombre in self.entorno:
                raise self._error(f"'{nodo.nombre}' es una variable, no una función; no se puede llamar con paréntesis.", nodo)
            parecida = difflib.get_close_matches(nodo.nombre, list(FUNCIONES) + list(ALIAS) + list(self.entorno), n=1)
            pista = f"¿Quisiste decir '{parecida[0]}'?" if parecida else "Escribe ayuda(\"nombre\") para ver las funciones disponibles."
            raise self._error(f"Función no reconocida: '{nodo.nombre}'.", nodo, pista)
        funcion = FUNCIONES[clave]
        if funcion.nivel > (1 if self.nivel == "basico" else 2):
            raise self._error_nivel(f"'{clave}' pertenece a YAD Pro (Unidades 2 y 3), no a YAD Básico.", nodo)
        argumentos = tuple(self._eval(a) for a in nodo.args)
        try:
            return funcion.func(*argumentos)
        except YadError as exc:
            if exc.linea is None:
                tipo = ErrorNivel if isinstance(exc, ErrorNivel) else YadError
                raise self._error(exc.mensaje, nodo, exc.pista, tipo) from exc
            raise
        except ZeroDivisionError as exc:
            raise self._error("División entre cero.", nodo) from exc
        except (ValueError, TypeError, OverflowError) as exc:
            raise self._error(f"No se pudo aplicar '{clave}': {exc}", nodo) from exc

    def _eval_indices(self, args: list[Nodo], contenedor: list[list[Any]], nodo: Nodo) -> list[Any]:
        indices: list[Any] = []
        for arg in args:
            if isinstance(arg, Todos):
                indices.append(":")
                continue
            if isinstance(arg, Ident) and arg.nombre.lower() in ("fin", "end"):
                indices.append("fin")
                continue
            valor = self._eval(arg)
            indices.append(valor)
        return indices

    def _resolver_indice(self, valor: Any, dimension: int, nodo: Nodo, nombre: str = "índice") -> Any:
        """Devuelve ':', 'fin', un entero o una lista de enteros 1-based."""
        if valor == ":":
            return ":"
        if valor == "fin":
            return dimension
        if M.es_numero(valor):
            i = _num_entero(valor, nombre)
            if i < 1 or i > dimension:
                raise self._error(f"{nombre} {i} fuera de rango (1..{dimension}).", nodo)
            return i
        if M.es_matriz(valor):
            try:
                plano = M.como_vector(valor, nombre)
            except YadError as exc:
                raise self._error(exc.mensaje, nodo) from exc
            salida: list[int] = []
            for x in plano:
                i = _num_entero(x, nombre)
                if i < 1 or i > dimension:
                    raise self._error(f"{nombre} {i} fuera de rango (1..{dimension}).", nodo)
                salida.append(i)
            if not salida:
                raise self._error("El índice no puede estar vacío.", nodo)
            return salida
        raise self._error(f"{nombre} inválido: se esperaba un entero, un rango o ':'.", nodo)

    def _indexar(self, contenedor: list[list[Any]], indices: list[Any], nodo: Nodo) -> Any:
        m, n = M.dimensiones(contenedor)
        if len(indices) == 1:
            # Indexación lineal estilo MATLAB (orden por columnas).
            plano = [contenedor[i][j] for j in range(n) for i in range(m)]
            r = self._resolver_indice(indices[0], m * n, nodo)
            if r == ":":
                return M.como_columna(plano)
            if isinstance(r, list):
                return M.como_columna([plano[i - 1] for i in r])
            return plano[r - 1]
        if len(indices) == 2:
            r = self._resolver_indice(indices[0], m, nodo, "fila")
            c = self._resolver_indice(indices[1], n, nodo, "columna")
            if isinstance(r, int) and isinstance(c, int):
                return contenedor[r - 1][c - 1]
            filas = list(range(1, m + 1)) if r == ":" else ([r] if isinstance(r, int) else r)
            columnas = list(range(1, n + 1)) if c == ":" else ([c] if isinstance(c, int) else c)
            return [[contenedor[i - 1][j - 1] for j in columnas] for i in filas]
        raise self._error("YAD solo admite índices de una o dos dimensiones.", nodo)

    def _asignar_indice(self, contenedor: list[list[Any]], indices: list[Any], valor: Any, nodo: Nodo) -> None:
        m, n = M.dimensiones(contenedor)
        if len(indices) == 1:
            r = self._resolver_indice(indices[0], m * n, nodo)
            if not isinstance(r, int):
                raise self._error("Solo se puede asignar a una entrada individual (no a una rebanada completa).", nodo)
            i = (r - 1) % m
            j = (r - 1) // m
            contenedor[i][j] = M.limpiar(valor)
            return
        if len(indices) == 2:
            r = self._resolver_indice(indices[0], m, nodo, "fila")
            c = self._resolver_indice(indices[1], n, nodo, "columna")
            if isinstance(r, int) and isinstance(c, int):
                contenedor[r - 1][c - 1] = M.limpiar(valor)
                return
            raise self._error("Solo se puede asignar a una entrada individual A(i, j).", nodo)
        raise self._error("Asignación de índices no soportada.", nodo)


# ===========================================================================
# API pública del intérprete
# ===========================================================================

def interpretar(fuente: str, *, max_pasos: int = MAX_PASOS,
                max_salida: int = MAX_SALIDA) -> Resultado:
    """Analiza y ejecuta un programa YAD. Nunca lanza excepciones de usuario."""
    inicio = time.perf_counter()
    nivel = "pro"
    interprete: Interprete | None = None
    try:
        if not isinstance(fuente, str):
            raise YadError("El programa debe ser texto.")
        if len(fuente) > MAX_SOURCE:
            raise YadError(f"El programa supera el límite de {MAX_SOURCE} caracteres.", codigo="limite")
        programa = Parser(fuente).parse_programa()
        nivel = programa.nivel
        interprete = Interprete(nivel=nivel, max_pasos=max_pasos, max_salida=max_salida)
        interprete.ejecutar(programa)
        variables = {k: M.texto_valor(v) for k, v in interprete.entorno.items()}
        return Resultado(True, interprete.salida, None, nivel,
                         round((time.perf_counter() - inicio) * 1000, 2), variables)
    except YadError as exc:
        # Si el programa falla a mitad de camino se conserva lo que ya había impreso.
        parcial = list(interprete.salida) if interprete is not None else []
        return Resultado(False, parcial, exc.as_dict(), nivel,
                         round((time.perf_counter() - inicio) * 1000, 2))
    except RecursionError:
        error = YadError("El programa es demasiado profundo (posible recursión o anidamiento excesivo).",
                         codigo="limite")
        parcial = list(interprete.salida) if interprete is not None else []
        return Resultado(False, parcial, error.as_dict(), nivel,
                         round((time.perf_counter() - inicio) * 1000, 2), {})
    except Exception as exc:  # pragma: no cover - red de seguridad para el servicio web
        error = YadError(f"Error interno del intérprete: {type(exc).__name__}: {exc}", codigo="interno")
        parcial = list(interprete.salida) if interprete is not None else []
        return Resultado(False, parcial, error.as_dict(), nivel,
                         round((time.perf_counter() - inicio) * 1000, 2), {})


def catalogo_funciones(nivel: str = "pro") -> list[dict[str, Any]]:
    max_nivel = 1 if nivel == "basico" else 2
    return [
        {
            "nombre": f.nombre,
            "firma": f.firma,
            "nivel": "basico" if f.nivel == 1 else "pro",
            "descripcion": f.descripcion,
            "ejemplo": f.ejemplo,
            "alias": sorted(a for a, destino in ALIAS.items() if destino == f.nombre),
        }
        for f in sorted(FUNCIONES.values(), key=lambda x: (x.nivel, x.nombre))
        if f.nivel <= max_nivel
    ]
