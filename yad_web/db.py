"""Persistencia de YAD: PostgreSQL (Neon) en producción, SQLite en local.

Todas las consultas usan ``?`` como marcador de parámetro y se traducen a
``%s`` cuando el motor es PostgreSQL. Los identificadores son UUID en texto y
las fechas son ISO-8601 en UTC, de modo que el mismo esquema funciona en ambos
motores sin cambios.
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
from uuid import uuid4

try:  # PostgreSQL es opcional en desarrollo local.
    import psycopg
    from psycopg.rows import dict_row
except ImportError:  # pragma: no cover - depende del entorno
    psycopg = None  # type: ignore[assignment]
    dict_row = None  # type: ignore[assignment]


def ahora() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    nombre TEXT NOT NULL DEFAULT '',
    proveedor TEXT NOT NULL DEFAULT '',
    avatar_url TEXT NOT NULL DEFAULT '',
    password_hash TEXT NOT NULL DEFAULT '',
    rol TEXT NOT NULL DEFAULT 'estudiante',
    creado_en TEXT NOT NULL,
    ultimo_acceso TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS perfiles (
    usuario_id TEXT PRIMARY KEY REFERENCES usuarios(id) ON DELETE CASCADE,
    nombre_mostrar TEXT NOT NULL DEFAULT '',
    matricula TEXT NOT NULL DEFAULT '',
    grupo TEXT NOT NULL DEFAULT '',
    objetivo TEXT NOT NULL DEFAULT '',
    actualizado_en TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS progreso (
    usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    leccion_id TEXT NOT NULL,
    completada INTEGER NOT NULL DEFAULT 0,
    mejor_puntaje REAL NOT NULL DEFAULT 0,
    intentos INTEGER NOT NULL DEFAULT 0,
    actualizado_en TEXT NOT NULL,
    PRIMARY KEY (usuario_id, leccion_id)
);

CREATE TABLE IF NOT EXISTS intentos (
    id TEXT PRIMARY KEY,
    usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    leccion_id TEXT NOT NULL,
    puntaje REAL NOT NULL,
    respuestas_json TEXT NOT NULL DEFAULT '{}',
    creado_en TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS snippets (
    id TEXT PRIMARY KEY,
    usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    codigo TEXT NOT NULL,
    nivel TEXT NOT NULL DEFAULT 'pro',
    publico INTEGER NOT NULL DEFAULT 0,
    creado_en TEXT NOT NULL,
    actualizado_en TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS formulas (
    id TEXT PRIMARY KEY,
    clave TEXT NOT NULL UNIQUE,
    titulo TEXT NOT NULL,
    categoria TEXT NOT NULL,
    latex TEXT NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    variables_json TEXT NOT NULL DEFAULT '[]',
    orden INTEGER NOT NULL DEFAULT 0,
    creado_en TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS formulas_usuario (
    id TEXT PRIMARY KEY,
    usuario_id TEXT NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo TEXT NOT NULL,
    categoria TEXT NOT NULL DEFAULT 'Mis fórmulas',
    latex TEXT NOT NULL,
    descripcion TEXT NOT NULL DEFAULT '',
    creado_en TEXT NOT NULL,
    actualizado_en TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_intentos_usuario ON intentos(usuario_id, creado_en);
CREATE INDEX IF NOT EXISTS idx_snippets_usuario ON snippets(usuario_id, actualizado_en);
CREATE INDEX IF NOT EXISTS idx_snippets_publicos ON snippets(publico, actualizado_en);
CREATE INDEX IF NOT EXISTS idx_formulas_usuario ON formulas_usuario(usuario_id, creado_en);
"""


class BaseDatos:
    """Capa fina y portable sobre PostgreSQL y SQLite."""

    def __init__(self, url: str):
        self.url = url
        self.es_postgres = url.startswith(("postgresql://", "postgres://"))
        self.sqlite_path: Path | None = None
        if self.es_postgres:
            if psycopg is None:
                raise RuntimeError(
                    "DATABASE_URL apunta a PostgreSQL, pero falta el paquete psycopg. "
                    "Instala requirements.txt (psycopg[binary])."
                )
            if url.startswith("postgres://"):
                self.url = "postgresql://" + url[len("postgres://"):]
        elif url.startswith("sqlite:///"):
            self.sqlite_path = Path(url[len("sqlite:///"):]).expanduser().resolve()
            self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        else:
            raise ValueError(
                "DATABASE_URL debe empezar con postgresql://, postgres:// o sqlite:///."
            )

    # -- conexión -------------------------------------------------------------
    def _conectar(self) -> Any:
        if self.es_postgres:
            return psycopg.connect(self.url, row_factory=dict_row, connect_timeout=10)
        assert self.sqlite_path is not None
        con = sqlite3.connect(str(self.sqlite_path), timeout=20)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        return con

    @contextmanager
    def conexion(self) -> Iterator[Any]:
        con = self._conectar()
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()

    def _sql(self, sql: str) -> str:
        return sql.replace("?", "%s") if self.es_postgres else sql

    def ejecutar(self, sql: str, parametros: tuple[Any, ...] = ()) -> int:
        with self.conexion() as con:
            cur = con.cursor()
            cur.execute(self._sql(sql), parametros)
            return cur.rowcount

    def consultar(self, sql: str, parametros: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        with self.conexion() as con:
            cur = con.cursor()
            cur.execute(self._sql(sql), parametros)
            filas = cur.fetchall()
            return [dict(fila) for fila in filas]

    def consultar_uno(self, sql: str, parametros: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        filas = self.consultar(sql, parametros)
        return filas[0] if filas else None

    # -- inicialización -------------------------------------------------------
    def inicializar(self, formulas_semilla: list[dict[str, Any]] | None = None) -> None:
        with self.conexion() as con:
            cur = con.cursor()
            for sentencia in [s.strip() for s in ESQUEMA.split(";") if s.strip()]:
                cur.execute(sentencia)
            if self.es_postgres:
                cur.execute(
                    "ALTER TABLE usuarios ADD COLUMN IF NOT EXISTS password_hash "
                    "TEXT NOT NULL DEFAULT ''"
                )
            else:
                columnas = {fila[1] for fila in cur.execute("PRAGMA table_info(usuarios)").fetchall()}
                if "password_hash" not in columnas:
                    cur.execute(
                        "ALTER TABLE usuarios ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''"
                    )
        if formulas_semilla:
            self.sincronizar_formulas(formulas_semilla)

    def sincronizar_formulas(self, formulas: list[dict[str, Any]]) -> None:
        """Inserta o actualiza el formulario base sin tocar las fórmulas propias."""
        import json

        with self.conexion() as con:
            cur = con.cursor()
            for f in formulas:
                cur.execute(
                    self._sql(
                        "INSERT INTO formulas (id, clave, titulo, categoria, latex, descripcion, "
                        "variables_json, orden, creado_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?) "
                        "ON CONFLICT (clave) DO UPDATE SET titulo = EXCLUDED.titulo, "
                        "categoria = EXCLUDED.categoria, latex = EXCLUDED.latex, "
                        "descripcion = EXCLUDED.descripcion, variables_json = EXCLUDED.variables_json, "
                        "orden = EXCLUDED.orden"
                    ),
                    (
                        "formula-" + f["clave"],
                        f["clave"],
                        f["titulo"],
                        f["categoria"],
                        f["latex"],
                        f.get("descripcion", ""),
                        json.dumps(f.get("variables", []), ensure_ascii=False),
                        int(f.get("orden", 0)),
                        ahora(),
                    ),
                )

    # -- usuarios y perfiles --------------------------------------------------
    def usuario_por_id(self, usuario_id: str) -> dict[str, Any] | None:
        return self.consultar_uno("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))

    def usuario_por_email(self, email: str) -> dict[str, Any] | None:
        return self.consultar_uno("SELECT * FROM usuarios WHERE email = ?", (email,))

    def establecer_password(self, usuario_id: str, password_hash: str,
                            nombre: str = "") -> dict[str, Any] | None:
        valores = [password_hash, ahora(), usuario_id]
        if nombre:
            self.ejecutar(
                "UPDATE usuarios SET nombre = ?, password_hash = ?, ultimo_acceso = ? "
                "WHERE id = ?",
                (nombre, password_hash, ahora(), usuario_id),
            )
        else:
            self.ejecutar(
                "UPDATE usuarios SET password_hash = ?, ultimo_acceso = ? WHERE id = ?",
                tuple(valores),
            )
        return self.usuario_por_id(usuario_id)

    def actualizar_ultimo_acceso(self, usuario_id: str) -> None:
        self.ejecutar(
            "UPDATE usuarios SET ultimo_acceso = ? WHERE id = ?",
            (ahora(), usuario_id),
        )

    def registrar_acceso(self, email: str, nombre: str, proveedor: str,
                         avatar_url: str = "") -> dict[str, Any]:
        """Crea el usuario si no existe y actualiza sus datos de perfil OAuth."""
        email = email.strip().lower()
        nombre = (nombre or email.split("@")[0]).strip()
        ahora_iso = ahora()
        existente = self.usuario_por_email(email)
        if existente:
            self.ejecutar(
                "UPDATE usuarios SET nombre = ?, proveedor = ?, avatar_url = ?, ultimo_acceso = ? "
                "WHERE id = ?",
                (nombre or existente["nombre"], proveedor, avatar_url or existente["avatar_url"],
                 ahora_iso, existente["id"]),
            )
            self.ejecutar(
                "INSERT INTO perfiles (usuario_id, nombre_mostrar, actualizado_en) VALUES (?, ?, ?) "
                "ON CONFLICT (usuario_id) DO NOTHING",
                (existente["id"], nombre or existente["nombre"], ahora_iso),
            )
            return self.usuario_por_id(existente["id"]) or existente
        usuario_id = uuid4().hex
        self.ejecutar(
            "INSERT INTO usuarios (id, email, nombre, proveedor, avatar_url, rol, creado_en, ultimo_acceso) "
            "VALUES (?, ?, ?, ?, ?, 'estudiante', ?, ?)",
            (usuario_id, email, nombre, proveedor, avatar_url, ahora_iso, ahora_iso),
        )
        self.ejecutar(
            "INSERT INTO perfiles (usuario_id, nombre_mostrar, actualizado_en) VALUES (?, ?, ?)",
            (usuario_id, nombre, ahora_iso),
        )
        return self.usuario_por_id(usuario_id)  # type: ignore[return-value]

    def perfil_de(self, usuario_id: str) -> dict[str, Any] | None:
        fila = self.consultar_uno(
            "SELECT u.id, u.email, u.nombre, u.proveedor, u.avatar_url, u.rol, u.creado_en, "
            "u.ultimo_acceso, p.nombre_mostrar, p.matricula, p.grupo, p.objetivo, p.actualizado_en "
            "FROM usuarios u LEFT JOIN perfiles p ON p.usuario_id = u.id WHERE u.id = ?",
            (usuario_id,),
        )
        if fila and not fila.get("nombre_mostrar"):
            fila["nombre_mostrar"] = fila.get("nombre") or fila["email"].split("@")[0]
        return fila

    def actualizar_perfil(self, usuario_id: str, nombre_mostrar: str, matricula: str,
                          grupo: str, objetivo: str) -> None:
        self.ejecutar(
            "INSERT INTO perfiles (usuario_id, nombre_mostrar, matricula, grupo, objetivo, actualizado_en) "
            "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (usuario_id) DO UPDATE SET "
            "nombre_mostrar = EXCLUDED.nombre_mostrar, matricula = EXCLUDED.matricula, "
            "grupo = EXCLUDED.grupo, objetivo = EXCLUDED.objetivo, actualizado_en = EXCLUDED.actualizado_en",
            (usuario_id, nombre_mostrar[:80], matricula[:40], grupo[:60], objetivo[:500], ahora()),
        )

    # -- progreso e intentos --------------------------------------------------
    def progreso_de(self, usuario_id: str) -> dict[str, dict[str, Any]]:
        filas = self.consultar("SELECT * FROM progreso WHERE usuario_id = ?", (usuario_id,))
        return {f["leccion_id"]: f for f in filas}

    def registrar_intento(self, usuario_id: str, leccion_id: str, puntaje: float,
                          respuestas: dict[str, Any], umbral: float = 0.8) -> dict[str, Any]:
        ahora_iso = ahora()
        with self.conexion() as con:
            cur = con.cursor()
            cur.execute(
                self._sql("INSERT INTO intentos (id, usuario_id, leccion_id, puntaje, respuestas_json, creado_en) "
                          "VALUES (?, ?, ?, ?, ?, ?)"),
                (uuid4().hex, usuario_id, leccion_id, float(puntaje),
                 __import__("json").dumps(respuestas, ensure_ascii=False), ahora_iso),
            )
            cur.execute(
                self._sql("SELECT * FROM progreso WHERE usuario_id = ? AND leccion_id = ?"),
                (usuario_id, leccion_id),
            )
            anterior = cur.fetchone()
            if anterior:
                mejor = max(float(anterior["mejor_puntaje"]), float(puntaje))
                completada = 1 if (anterior["completada"] or puntaje >= umbral) else 0
                intentos = int(anterior["intentos"]) + 1
            else:
                mejor = float(puntaje)
                completada = 1 if puntaje >= umbral else 0
                intentos = 1
            cur.execute(
                self._sql(
                    "INSERT INTO progreso (usuario_id, leccion_id, completada, mejor_puntaje, intentos, actualizado_en) "
                    "VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (usuario_id, leccion_id) DO UPDATE SET "
                    "completada = EXCLUDED.completada, mejor_puntaje = EXCLUDED.mejor_puntaje, "
                    "intentos = EXCLUDED.intentos, actualizado_en = EXCLUDED.actualizado_en"
                ),
                (usuario_id, leccion_id, completada, mejor, intentos, ahora_iso),
            )
            return {"leccion_id": leccion_id, "completada": bool(completada),
                    "mejor_puntaje": mejor, "intentos": intentos, "puntaje": float(puntaje),
                    "actualizado_en": ahora_iso}

    def ultimos_intentos(self, usuario_id: str, limite: int = 8) -> list[dict[str, Any]]:
        return self.consultar(
            "SELECT leccion_id, puntaje, creado_en FROM intentos WHERE usuario_id = ? "
            "ORDER BY creado_en DESC LIMIT ?",
            (usuario_id, int(limite)),
        )

    # -- snippets -------------------------------------------------------------
    def listar_snippets(self, usuario_id: str) -> list[dict[str, Any]]:
        return self.consultar(
            "SELECT * FROM snippets WHERE usuario_id = ? ORDER BY actualizado_en DESC", (usuario_id,)
        )

    def listar_snippets_publicos(self, limite: int = 30) -> list[dict[str, Any]]:
        return self.consultar(
            "SELECT s.*, u.nombre AS autor_nombre FROM snippets s JOIN usuarios u ON u.id = s.usuario_id "
            "WHERE s.publico = 1 ORDER BY s.actualizado_en DESC LIMIT ?",
            (int(limite),),
        )

    def obtener_snippet(self, snippet_id: str, usuario_id: str) -> dict[str, Any] | None:
        return self.consultar_uno(
            "SELECT * FROM snippets WHERE id = ? AND usuario_id = ?", (snippet_id, usuario_id)
        )

    def obtener_snippet_publico(self, snippet_id: str) -> dict[str, Any] | None:
        return self.consultar_uno(
            "SELECT s.*, u.nombre AS autor_nombre FROM snippets s JOIN usuarios u ON u.id = s.usuario_id "
            "WHERE s.id = ? AND s.publico = 1",
            (snippet_id,),
        )

    def crear_snippet(self, usuario_id: str, titulo: str, descripcion: str, codigo: str,
                      nivel: str, publico: bool) -> str:
        snippet_id = uuid4().hex
        ahora_iso = ahora()
        self.ejecutar(
            "INSERT INTO snippets (id, usuario_id, titulo, descripcion, codigo, nivel, publico, "
            "creado_en, actualizado_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (snippet_id, usuario_id, titulo[:120], descripcion[:600], codigo, nivel if nivel in ("basico", "pro") else "pro",
             1 if publico else 0, ahora_iso, ahora_iso),
        )
        return snippet_id

    def actualizar_snippet(self, snippet_id: str, usuario_id: str, titulo: str, descripcion: str,
                           codigo: str, nivel: str, publico: bool) -> bool:
        filas = self.ejecutar(
            "UPDATE snippets SET titulo = ?, descripcion = ?, codigo = ?, nivel = ?, publico = ?, "
            "actualizado_en = ? WHERE id = ? AND usuario_id = ?",
            (titulo[:120], descripcion[:600], codigo, nivel if nivel in ("basico", "pro") else "pro",
             1 if publico else 0, ahora(), snippet_id, usuario_id),
        )
        return filas > 0

    def eliminar_snippet(self, snippet_id: str, usuario_id: str) -> bool:
        return self.ejecutar(
            "DELETE FROM snippets WHERE id = ? AND usuario_id = ?", (snippet_id, usuario_id)
        ) > 0

    # -- fórmulas -------------------------------------------------------------
    def listar_formulas(self) -> list[dict[str, Any]]:
        return self.consultar("SELECT * FROM formulas ORDER BY categoria, orden, titulo")

    def listar_formulas_usuario(self, usuario_id: str) -> list[dict[str, Any]]:
        return self.consultar(
            "SELECT * FROM formulas_usuario WHERE usuario_id = ? ORDER BY creado_en DESC", (usuario_id,)
        )

    def crear_formula_usuario(self, usuario_id: str, titulo: str, categoria: str, latex: str,
                              descripcion: str) -> str:
        formula_id = uuid4().hex
        ahora_iso = ahora()
        self.ejecutar(
            "INSERT INTO formulas_usuario (id, usuario_id, titulo, categoria, latex, descripcion, "
            "creado_en, actualizado_en) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (formula_id, usuario_id, titulo[:120], (categoria or "Mis fórmulas")[:60], latex[:1500],
             descripcion[:800], ahora_iso, ahora_iso),
        )
        return formula_id

    def eliminar_formula_usuario(self, formula_id: str, usuario_id: str) -> bool:
        return self.ejecutar(
            "DELETE FROM formulas_usuario WHERE id = ? AND usuario_id = ?", (formula_id, usuario_id)
        ) > 0

    # -- salud ----------------------------------------------------------------
    def ping(self) -> bool:
        try:
            self.consultar_uno("SELECT 1 AS ok")
            return True
        except Exception:
            return False


def url_base_datos(config: dict[str, Any], raiz: Path) -> str:
    """Determina la URL de base de datos según configuración y entorno."""
    url = (config.get("DATABASE_URL") or os.environ.get("DATABASE_URL") or "").strip()
    if url:
        return url
    ruta = config.get("SQLITE_PATH") or os.environ.get("YAD_SQLITE_PATH") or str(raiz / "instance" / "yad.db")
    return "sqlite:///" + str(Path(ruta).expanduser().resolve()).replace("\\", "/")
