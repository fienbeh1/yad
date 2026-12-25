"""Pruebas de la aplicación web: acceso, seguridad, LMS, laboratorio, IDE y API."""

from __future__ import annotations

from urllib.parse import parse_qs, urlparse

import pytest

from conftest import CORREO, DOMINIO, crear_app, iniciar_sesion, preparar_csrf
from contenido import LECCIONES, MODULOS
from contenido.taller import TALLERES
from yad_web.config import configuracion_inicial


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------

def _id_snippet_en(location: str, clave: str = "snippet") -> str:
    return parse_qs(urlparse(location).query)[clave][0]


def _respuestas(leccion: dict, correctas: bool = True) -> dict:
    datos: dict[str, str] = {}
    for pregunta in leccion["quiz"]:
        clave = f"q_{pregunta['id']}"
        tipo = pregunta.get("tipo", "opcion")
        if tipo == "opcion":
            n = len(pregunta["opciones"])
            datos[clave] = str(pregunta["correcta"] if correctas else (pregunta["correcta"] + 1) % n)
        elif tipo == "numero":
            datos[clave] = str(pregunta["respuesta"] if correctas else pregunta["respuesta"] + 5)
        else:
            datos[clave] = str(pregunta["respuesta"] if correctas else "respuesta incorrecta")
    return datos


# ---------------------------------------------------------------------------
# Configuración y acceso
# ---------------------------------------------------------------------------

def test_configuracion_produccion_exige_clave_y_desactiva_dev_mode():
    with pytest.raises(RuntimeError):
        configuracion_inicial({"YAD_ENV": "production"})
    cfg = configuracion_inicial({
        "YAD_ENV": "production", "YAD_SECRET_KEY": "x" * 50, "YAD_DEV_MODE": "true",
        "DATABASE_URL": "postgresql://u:p@host/db", "YAD_ALLOWLIST": "A@Nube.UNadmexico.mx; b@nube.unadmexico.mx",
    })
    assert cfg["ENV"] == "production" and cfg["PRODUCCION"] is True
    assert cfg["DEV_MODE"] is False
    assert cfg["SESSION_COOKIE_SECURE"] is True
    assert cfg["ALLOWLIST"] == ["a@nube.unadmexico.mx", "b@nube.unadmexico.mx"]
    assert cfg["DOMINIOS_PERMITIDOS"] == [DOMINIO]


def test_configuracion_local_sin_oauth_activa_dev_mode():
    cfg = configuracion_inicial({})
    assert cfg["PRODUCCION"] is False and cfg["DEV_MODE"] is True
    assert cfg["SECRET_KEY"] and cfg["SESSION_COOKIE_SECURE"] is False


def test_portada_publica_muestra_acceso_de_desarrollo(cliente):
    respuesta = cliente.get("/")
    html = respuesta.get_data(as_text=True)
    assert respuesta.status_code == 200
    assert "Entrar en modo desarrollo" in html
    assert "Entra con tu cuenta institucional" in html
    assert "Modo desarrollo · solo local" in html


def test_rutas_privadas_redirigen_al_inicio_sin_sesion(cliente):
    for ruta in ("/panel", "/curso/", "/laboratorio/", "/laboratorio/lab-gauss", "/ide/",
                 "/formulario/", "/snippets/", "/perfil/"):
        respuesta = cliente.get(ruta)
        assert respuesta.status_code == 302, ruta
        assert urlparse(respuesta.headers["Location"]).path == "/", ruta


def test_salud_responde_ok(cliente):
    respuesta = cliente.get("/salud")
    assert respuesta.status_code == 200
    assert respuesta.get_json() == {"status": "ok", "base_datos": "ok"}


def test_login_dev_rechaza_correo_externo(cliente):
    token = preparar_csrf(cliente)
    respuesta = cliente.post("/auth/dev", data={"email": "alguien@gmail.com", "csrf_token": token})
    assert respuesta.status_code == 302
    with cliente.session_transaction() as sesion:
        assert "usuario_id" not in sesion
    html = cliente.get("/").get_data(as_text=True)
    assert "Solo se permite ingresar con cuentas institucionales" in html


def test_login_dev_respeta_allowlist(tmp_path):
    app = crear_app(tmp_path, ALLOWLIST=["autorizado@" + DOMINIO])
    cliente = app.test_client()
    with cliente.session_transaction() as sesion:
        sesion["csrf"] = "csrf-pruebas"
    respuesta = cliente.post("/auth/dev", data={"email": "otro@" + DOMINIO, "csrf_token": "csrf-pruebas"})
    assert respuesta.status_code == 302
    with cliente.session_transaction() as sesion:
        assert "usuario_id" not in sesion
    assert "lista de acceso del equipo" in cliente.get("/").get_data(as_text=True)

    cliente2 = app.test_client()
    iniciar_sesion(cliente2, email="autorizado@" + DOMINIO)
    assert cliente2.get("/panel").status_code == 200


def test_login_dev_desactivado_sin_dev_mode(tmp_path):
    app = crear_app(tmp_path, DEV_MODE=False)
    cliente = app.test_client()
    with cliente.session_transaction() as sesion:
        sesion["csrf"] = "csrf-pruebas"
    respuesta = cliente.post("/auth/dev", data={"email": CORREO, "csrf_token": "csrf-pruebas"})
    assert respuesta.status_code == 404
    html = cliente.get("/").get_data(as_text=True)
    assert "Entrar en modo desarrollo" not in html


def test_proveedor_no_configurado_redirige_con_aviso(cliente):
    respuesta = cliente.get("/auth/login/google")
    assert respuesta.status_code == 302
    assert urlparse(respuesta.headers["Location"]).path == "/"
    assert "no está configurado" in cliente.get("/").get_data(as_text=True).lower()


def test_proveedor_desconocido_es_404(cliente):
    assert cliente.get("/auth/login/github").status_code == 404
    assert cliente.get("/auth/callback/github").status_code == 404


def test_login_dev_inicia_sesion_y_cierra(cliente_logueado):
    cliente = cliente_logueado
    assert cliente.get("/panel").status_code == 200
    respuesta = cliente.post("/auth/logout", data={"csrf_token": cliente.csrf})
    assert respuesta.status_code == 302
    assert cliente.get("/panel").status_code == 302


def test_registro_local_crea_cuenta_y_permite_iniciar_sesion(cliente):
    token = preparar_csrf(cliente)
    respuesta = cliente.post("/auth/registro", data={
        "email": "nuevo@" + DOMINIO,
        "nombre": "Estudiante Nuevo",
        "password": "ClaveSegura123",
        "password_confirm": "ClaveSegura123",
        "csrf_token": token,
    })
    assert respuesta.status_code == 302
    with cliente.session_transaction() as sesion:
        assert sesion.get("usuario_id")
        token_logout = sesion["csrf"]

    cliente.post("/auth/logout", data={"csrf_token": token_logout})
    token = preparar_csrf(cliente)
    respuesta = cliente.post("/auth/login-local", data={
        "email": "nuevo@" + DOMINIO,
        "password": "ClaveSegura123",
        "csrf_token": token,
    })
    assert respuesta.status_code == 302
    with cliente.session_transaction() as sesion:
        assert sesion.get("usuario_id")


def test_registro_local_valida_contrasena_y_correo_allowlist(tmp_path):
    app = crear_app(tmp_path, ALLOWLIST=["permitido@" + DOMINIO])
    cliente = app.test_client()
    token = preparar_csrf(cliente)

    respuesta = cliente.post("/auth/registro", data={
        "email": "otro@" + DOMINIO,
        "nombre": "Otro",
        "password": "ClaveSegura123",
        "password_confirm": "ClaveSegura123",
        "csrf_token": token,
    })
    assert respuesta.status_code == 302
    assert "lista de acceso" in cliente.get("/").get_data(as_text=True)

    token = preparar_csrf(cliente)
    respuesta = cliente.post("/auth/registro", data={
        "email": "permitido@" + DOMINIO,
        "nombre": "Permitido",
        "password": "corta",
        "password_confirm": "corta",
        "csrf_token": token,
    })
    assert respuesta.status_code == 302
    assert "al menos 8 caracteres" in cliente.get("/").get_data(as_text=True)


# ---------------------------------------------------------------------------
# Seguridad web
# ---------------------------------------------------------------------------

def test_cabeceras_de_seguridad(cliente_logueado):
    cliente = cliente_logueado
    for ruta in ("/panel", "/laboratorio/", "/laboratorio/lab-complejos", "/ide/"):
        respuesta = cliente.get(ruta)
        assert respuesta.status_code == 200, ruta
        csp = respuesta.headers.get("Content-Security-Policy", "")
        assert "default-src 'self'" in csp
        assert "script-src 'self' https://cdn.jsdelivr.net 'unsafe-inline'" in csp
        assert "frame-ancestors 'none'" in csp
        assert respuesta.headers.get("X-Frame-Options") == "DENY"
        assert respuesta.headers.get("X-Content-Type-Options") == "nosniff"
        assert respuesta.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"
        assert "no-store" in respuesta.headers.get("Cache-Control", "")


def test_post_sin_csrf_es_rechazado(cliente_logueado):
    cliente = cliente_logueado
    respuesta = cliente.post("/perfil/", data={"nombre_mostrar": "Sin token"})
    assert respuesta.status_code == 400
    respuesta = cliente.post("/api/ejecutar", json={"codigo": "mostrar 1"},
                             headers={"X-CSRF-Token": "incorrecto"})
    assert respuesta.status_code == 400
    assert respuesta.get_json()["ok"] is False


def test_post_con_csrf_incorrecto_en_formulario_es_400(cliente_logueado):
    cliente = cliente_logueado
    respuesta = cliente.post("/perfil/", data={"nombre_mostrar": "X", "csrf_token": "falso"})
    assert respuesta.status_code == 400
    assert "Token CSRF" in respuesta.get_data(as_text=True)


def test_csp_permite_los_scripts_propios_del_laboratorio(cliente_logueado):
    html = cliente_logueado.get("/laboratorio/lab-complejos").get_data(as_text=True)
    for script in ("js/lab-base.js", "js/lab-geometria.js", "js/lab-matrices.js", "js/leccion.js"):
        assert script in html
    assert "MathJax" in html and "tex-svg.js" in html
    # Los scripts del laboratorio son archivos propios; el único guion inline es la configuración de MathJax.
    import re

    inline = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, re.S)
    assert len(inline) == 1 and "window.MathJax" in inline[0]
    externos = re.findall(r'<script[^>]*\bsrc="(https?://[^"]+)"', html)
    assert externos == ["https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js"]
    assert "onclick=" not in html and "onload=" not in html


def test_archivos_estaticos_del_laboratorio_se_sirven(cliente):
    for archivo in ("js/lab-base.js", "js/lab-geometria.js", "js/lab-matrices.js", "css/yad.css"):
        respuesta = cliente.get("/static/" + archivo)
        assert respuesta.status_code == 200, archivo
        assert len(respuesta.data) > 1000


def test_pagina_404_personalizada(cliente):
    respuesta = cliente.get("/ruta-que-no-existe")
    assert respuesta.status_code == 404
    assert "Página no encontrada" in respuesta.get_data(as_text=True)


# ---------------------------------------------------------------------------
# Curso, práctica y avance
# ---------------------------------------------------------------------------

def test_curso_lista_los_cuatro_modulos_y_trece_lecciones(cliente_logueado):
    html = cliente_logueado.get("/curso/").get_data(as_text=True)
    for modulo in MODULOS:
        assert modulo["titulo"] in html
    for leccion in LECCIONES:
        assert leccion["titulo"] in html
    assert "Abrir laboratorio" in html and "Laboratorio interactivo" in html


def test_todas_las_lecciones_se_renderizan(cliente_logueado):
    cliente = cliente_logueado
    for leccion in LECCIONES:
        respuesta = cliente.get("/curso/" + leccion["id"])
        assert respuesta.status_code == 200, leccion["id"]
        html = respuesta.get_data(as_text=True)
        assert leccion["titulo"] in html
        assert f'action="/curso/{leccion["id"]}/quiz"' in html
        # Las respuestas y explicaciones no viajan al navegador antes de responder.
        for pregunta in leccion["quiz"]:
            assert pregunta["explicacion"] not in html, leccion["id"]


def test_leccion_inexistente_es_404(cliente_logueado):
    assert cliente_logueado.get("/curso/no-existe").status_code == 404
    respuesta = cliente_logueado.post("/curso/no-existe/quiz", data={"csrf_token": cliente_logueado.csrf})
    assert respuesta.status_code == 404


def test_quiz_perfecto_aprueba_y_guarda_avance(app, cliente_logueado):
    cliente = cliente_logueado
    leccion = LECCIONES[0]
    datos = _respuestas(leccion, correctas=True)
    datos["csrf_token"] = cliente.csrf
    respuesta = cliente.post(f"/curso/{leccion['id']}/quiz", data=datos)
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith(f"/curso/{leccion['id']}#quiz")

    html = cliente.get(f"/curso/{leccion['id']}").get_data(as_text=True)
    assert "Práctica aprobada" in html
    assert "Acertaste 5 de 5 preguntas" in html
    assert "100<span>%</span>" in html

    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    db = app.extensions["yad_db"]
    progreso = db.progreso_de(uid)[leccion["id"]]
    assert bool(progreso["completada"]) is True
    assert float(progreso["mejor_puntaje"]) == 1.0
    assert int(progreso["intentos"]) == 1
    assert len(db.ultimos_intentos(uid, 10)) == 1


def test_quiz_incorrecto_no_aprueba_y_luego_se_mejora_el_puntaje(app, cliente_logueado):
    cliente = cliente_logueado
    leccion = LECCIONES[1]  # incluye una pregunta de respuesta exacta
    datos = _respuestas(leccion, correctas=False)
    datos["csrf_token"] = cliente.csrf
    cliente.post(f"/curso/{leccion['id']}/quiz", data=datos)
    html = cliente.get(f"/curso/{leccion['id']}").get_data(as_text=True)
    assert "Aún no alcanzas el 80" in html
    assert "Acertaste 0 de 5 preguntas" in html
    assert "Por qué:" in html  # explicación tras responder

    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    db = app.extensions["yad_db"]
    progreso = db.progreso_de(uid)[leccion["id"]]
    assert bool(progreso["completada"]) is False
    assert float(progreso["mejor_puntaje"]) == 0.0
    assert int(progreso["intentos"]) == 1

    # Segundo intento con 4 de 5 aciertos (80 %): se aprueba y se conserva el mejor.
    datos = _respuestas(leccion, correctas=True)
    primera = leccion["quiz"][0]
    if primera.get("tipo", "opcion") == "opcion":
        datos[f"q_{primera['id']}"] = str((primera["correcta"] + 1) % len(primera["opciones"]))
    else:
        datos[f"q_{primera['id']}"] = "respuesta incorrecta"
    datos["csrf_token"] = cliente.csrf
    cliente.post(f"/curso/{leccion['id']}/quiz", data=datos)
    html = cliente.get(f"/curso/{leccion['id']}").get_data(as_text=True)
    assert "Práctica aprobada" in html
    assert "Acertaste 4 de 5 preguntas" in html

    progreso = db.progreso_de(uid)[leccion["id"]]
    assert bool(progreso["completada"]) is True
    assert float(progreso["mejor_puntaje"]) == 0.8
    assert int(progreso["intentos"]) == 2

    # Un tercer intento peor no baja el mejor puntaje.
    datos = _respuestas(leccion, correctas=False)
    datos["csrf_token"] = cliente.csrf
    cliente.post(f"/curso/{leccion['id']}/quiz", data=datos)
    progreso = db.progreso_de(uid)[leccion["id"]]
    assert float(progreso["mejor_puntaje"]) == 0.8
    assert int(progreso["intentos"]) == 3


def test_quiz_acepta_respuesta_numerica_equivalente_y_fraccion(cliente_logueado):
    cliente = cliente_logueado
    for leccion in LECCIONES:
        datos = _respuestas(leccion, correctas=True)
        for pregunta in leccion["quiz"]:
            clave = f"q_{pregunta['id']}"
            if pregunta.get("tipo") == "numero":
                datos[clave] = "5.0000" if float(pregunta["respuesta"]) == 5 else str(pregunta["respuesta"])
            elif pregunta.get("tipo") == "exacta":
                datos[clave] = " 3/4 "
        datos["csrf_token"] = cliente.csrf
        cliente.post(f"/curso/{leccion['id']}/quiz", data=datos)
        html = cliente.get(f"/curso/{leccion['id']}").get_data(as_text=True)
        assert "Acertaste 5 de 5 preguntas" in html, leccion["id"]


def test_panel_muestra_avance_tras_aprobar(cliente_logueado):
    cliente = cliente_logueado
    leccion = LECCIONES[0]
    datos = _respuestas(leccion, correctas=True)
    datos["csrf_token"] = cliente.csrf
    cliente.post(f"/curso/{leccion['id']}/quiz", data=datos)
    html = cliente.get("/panel").get_data(as_text=True)
    assert "1<span>/13</span>" in html
    assert "13" in html and "Laboratorio" in html
    # 1 de 13 lecciones aprobadas = 7.69 % -> se muestra 8 %.
    assert "8<span>%</span>" in html
    assert "100<span>%</span>" in html


def test_panel_inicial_sin_avance(cliente_logueado):
    html = cliente_logueado.get("/panel").get_data(as_text=True)
    assert "0<span>/13</span>" in html


# ---------------------------------------------------------------------------
# Laboratorio interactivo
# ---------------------------------------------------------------------------

def test_indice_del_laboratorio_muestra_los_cinco(cliente_logueado):
    html = cliente_logueado.get("/laboratorio/").get_data(as_text=True)
    for taller in TALLERES:
        assert taller["titulo"] in html
        assert f'/laboratorio/{taller["id"]}' in html


def test_cada_laboratorio_se_renderiza_con_su_widget(cliente_logueado):
    cliente = cliente_logueado
    for taller in TALLERES:
        respuesta = cliente.get("/laboratorio/" + taller["id"])
        assert respuesta.status_code == 200, taller["id"]
        html = respuesta.get_data(as_text=True)
        assert taller["titulo"] in html
        assert f'data-widget="{taller["widget"]}"' in html
        assert "Cargando el laboratorio interactivo" in html
        assert taller["widget_titulo"] in html
        for seccion in taller["secciones"]:
            assert seccion["titulo"] in html
        for problema in taller["problemas"]:
            assert problema["titulo"] in html
        for reto in taller["retos"]:
            assert reto["titulo"] in html
        assert "js-ejecutar" in html
        assert "Sobre las fuentes" in html
        # Navegación anterior/siguiente
        if taller["siguiente"]:
            assert f'/laboratorio/{taller["siguiente"]}' in html
        if taller["anterior"]:
            assert f'/laboratorio/{taller["anterior"]}' in html


def test_laboratorio_inexistente_es_404(cliente_logueado):
    assert cliente_logueado.get("/laboratorio/lab-inexistente").status_code == 404


def test_scripts_del_laboratorio_no_tienen_dependencias_externas(cliente):
    for archivo in ("lab-base.js", "lab-geometria.js", "lab-matrices.js"):
        codigo = cliente.get("/static/js/" + archivo).get_data(as_text=True)
        # El único identificador con forma de URL es el espacio de nombres SVG del DOM.
        codigo_sin_svg = codigo.replace("http://www.w3.org/2000/svg", "")
        assert "http://" not in codigo_sin_svg and "https://" not in codigo_sin_svg, archivo
        assert "eval(" not in codigo and "new Function" not in codigo, archivo
        assert "fetch(" not in codigo and "XMLHttpRequest" not in codigo, archivo
    base = cliente.get("/static/js/lab-base.js").get_data(as_text=True)
    geometria = cliente.get("/static/js/lab-geometria.js").get_data(as_text=True)
    matrices = cliente.get("/static/js/lab-matrices.js").get_data(as_text=True)
    for nombre in ("complejos", "vectores", "determinante", "cramer"):
        assert f'L.registrar("{nombre}"' in geometria
    assert 'L.registrar("gauss"' in matrices
    assert "window.YADLab" in base


# ---------------------------------------------------------------------------
# IDE y API de ejecución
# ---------------------------------------------------------------------------

def test_ide_carga_ejemplos_y_catalogo(cliente_logueado):
    cliente = cliente_logueado
    html = cliente.get("/ide/").get_data(as_text=True)
    assert "catalogo" in html.lower() or "Funciones" in html
    assert "cramer" in html and "gauss" in html
    assert "/api/ejecutar" in cliente.get("/static/js/ide.js").get_data(as_text=True)

    ejemplo = LECCIONES[0]["ejemplos_yad"][0]
    html = cliente.get("/ide/?ejemplo=n0-conjuntos:0").get_data(as_text=True)
    assert ejemplo["titulo"] in html


def test_api_ejecutar_requiere_sesion(cliente):
    # Sin sesión ni CSRF: el guardia CSRF responde primero.
    respuesta = cliente.post("/api/ejecutar", json={"codigo": "mostrar 1"})
    assert respuesta.status_code == 400
    assert respuesta.get_json()["ok"] is False
    # Con CSRF válido pero sin sesión: 401 en JSON.
    token = preparar_csrf(cliente)
    respuesta = cliente.post("/api/ejecutar", json={"codigo": "mostrar 1"},
                             headers={"X-CSRF-Token": token})
    assert respuesta.status_code == 401
    assert respuesta.get_json()["ok"] is False


def test_api_ejecutar_ok_y_error_de_usuario(cliente_logueado):
    cliente = cliente_logueado
    cabeceras = {"X-CSRF-Token": cliente.csrf}
    respuesta = cliente.post("/api/ejecutar", json={"codigo": "mostrar 2 + 2\nmostrar 1/3 + 1/6"},
                             headers=cabeceras)
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["ok"] is True and datos["texto"] == "4\n1/2"
    assert "error" in datos and datos["error"] is None

    respuesta = cliente.post("/api/ejecutar", json={"codigo": "mostrar 1/0"}, headers=cabeceras)
    assert respuesta.status_code == 200
    datos = respuesta.get_json()
    assert datos["ok"] is False
    assert datos["error"]["mensaje"] == "División entre cero."
    assert datos["error"]["linea"] == 1
    assert "tiempo_ms" in datos


def test_api_ejecutar_valida_entrada(cliente_logueado):
    cliente = cliente_logueado
    cabeceras = {"X-CSRF-Token": cliente.csrf}
    for cuerpo in ({}, {"codigo": 5}, {"codigo": "   "}, {"codigo": "mostrar 1\n" + " " * 90000}):
        respuesta = cliente.post("/api/ejecutar", json=cuerpo, headers=cabeceras)
        assert respuesta.status_code == 400, cuerpo
        assert respuesta.get_json()["ok"] is False
    respuesta = cliente.post("/api/ejecutar", data="no es json", headers=cabeceras,
                             content_type="text/plain")
    assert respuesta.status_code == 400


def test_api_respeta_nivel_basico_pro(cliente_logueado):
    cliente = cliente_logueado
    cabeceras = {"X-CSRF-Token": cliente.csrf}
    datos = cliente.post("/api/ejecutar", json={"codigo": "yad basico\nmostrar det([1,2;3,4])"},
                         headers=cabeceras).get_json()
    assert datos["ok"] is False and datos["error"]["codigo"] == "nivel"
    datos = cliente.post("/api/ejecutar", json={"codigo": "yad basico\nmostrar det([1,2;3,4])".replace("yad basico", "yad pro")},
                         headers=cabeceras).get_json()
    assert datos["ok"] is True and datos["texto"] == "-2"


# ---------------------------------------------------------------------------
# Snippets y galería comunitaria
# ---------------------------------------------------------------------------

def _guardar_snippet(cliente, **campos):
    datos = {"titulo": "Mi snippet", "descripcion": "Prueba", "codigo": "mostrar 1 + 1\n",
             "nivel": "pro", "csrf_token": preparar_csrf(cliente)}
    datos.update(campos)
    return cliente.post("/snippets/guardar", data=datos)


def test_crear_snippet_desde_el_ide_redirige_al_ide(app, cliente_logueado):
    cliente = cliente_logueado
    respuesta = _guardar_snippet(cliente, titulo="Suma sencilla", origen="ide")
    assert respuesta.status_code == 302
    assert urlparse(respuesta.headers["Location"]).path == "/ide/"
    snippet_id = _id_snippet_en(respuesta.headers["Location"])
    assert respuesta.headers["Location"].endswith("?snippet=" + snippet_id)

    html = cliente.get("/ide/?snippet=" + snippet_id).get_data(as_text=True)
    assert "Suma sencilla" in html and "mostrar 1 + 1" in html

    html = cliente.get("/snippets/?editar=" + snippet_id).get_data(as_text=True)
    assert "Suma sencilla" in html


def test_snippet_requiere_titulo_y_codigo(cliente_logueado, app):
    cliente = cliente_logueado
    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    _guardar_snippet(cliente, titulo="No se guarda", codigo="   ")
    _guardar_snippet(cliente, titulo="   ", codigo="mostrar 1")
    assert app.extensions["yad_db"].listar_snippets(uid) == []
    html = cliente.get("/snippets/").get_data(as_text=True)
    assert "El snippet no puede estar vacío" in html


def test_editar_descargar_y_eliminar_snippet_propio(app, cliente_logueado):
    cliente = cliente_logueado
    respuesta = _guardar_snippet(cliente, titulo="Original", codigo="mostrar i^2\n")
    assert urlparse(respuesta.headers["Location"]).path == "/snippets/"
    sid = _id_snippet_en(respuesta.headers["Location"], "editar")
    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    db = app.extensions["yad_db"]

    respuesta = _guardar_snippet(cliente, id=sid, titulo="Renombrado", codigo="mostrar i^3\n", nivel="basico")
    assert respuesta.status_code == 302
    snippet = db.obtener_snippet(sid, uid)
    assert snippet["titulo"] == "Renombrado" and snippet["nivel"] == "basico"
    assert snippet["codigo"] == "mostrar i^3\n"

    descarga = cliente.get(f"/snippets/{sid}/descargar")
    assert descarga.status_code == 200
    assert "attachment" in descarga.headers["Content-Disposition"]
    assert "Renombrado.yad" in descarga.headers["Content-Disposition"]
    assert descarga.data == "mostrar i^3\n".encode("utf-8")

    respuesta = cliente.post(f"/snippets/{sid}/eliminar", data={"csrf_token": cliente.csrf})
    assert respuesta.status_code == 302
    assert db.obtener_snippet(sid, uid) is None
    assert cliente.get(f"/snippets/{sid}/descargar").status_code == 404


def test_galeria_publica_y_copia_a_la_cuenta_propia(app, cliente_logueado):
    autor = cliente_logueado
    _guardar_snippet(autor, titulo="Público del docente", publico="on", origen="ide")
    db = app.extensions["yad_db"]
    with autor.session_transaction() as sesion:
        uid_autor = sesion["usuario_id"]
    original = db.listar_snippets_publicos(50)[0]
    assert original["titulo"] == "Público del docente"

    # Otro usuario ve el snippet en la galería, pero no puede descargarlo ni abrirlo en su IDE.
    otro = app.test_client()
    csrf_otro = iniciar_sesion(otro, email="estudiante@" + DOMINIO, nombre="Estudiante")
    with otro.session_transaction() as sesion:
        uid_otro = sesion["usuario_id"]
    assert uid_otro != uid_autor
    html = otro.get("/snippets/").get_data(as_text=True)
    assert "Público del docente" in html
    assert otro.get(f"/snippets/{original['id']}/descargar").status_code == 404

    # Al copiarlo, se crea una copia privada en la cuenta del otro usuario y se abre en su IDE.
    respuesta = otro.post(f"/snippets/{original['id']}/copiar", data={"csrf_token": csrf_otro})
    assert respuesta.status_code == 302
    assert urlparse(respuesta.headers["Location"]).path == "/ide/"
    copia_id = _id_snippet_en(respuesta.headers["Location"])
    assert copia_id != original["id"]
    copia = db.obtener_snippet(copia_id, uid_otro)
    assert copia is not None
    assert copia["titulo"] == "Público del docente (copia)"
    assert copia["codigo"] == "mostrar 1 + 1\n"
    assert not bool(copia["publico"])
    assert db.obtener_snippet(copia_id, uid_autor) is None  # pertenece a otro usuario

    html = otro.get("/ide/?snippet=" + copia_id).get_data(as_text=True)
    assert "Público del docente (copia)" in html
    # El original sigue intacto y público.
    assert db.obtener_snippet_publico(original["id"]) is not None


def test_no_se_puede_copiar_un_snippet_privado_ni_ajeno(app, cliente_logueado):
    autor = cliente_logueado
    _guardar_snippet(autor, titulo="Privado del docente", origen="ide")
    db = app.extensions["yad_db"]
    with autor.session_transaction() as sesion:
        uid_autor = sesion["usuario_id"]
    privado = db.listar_snippets(uid_autor)[0]

    otro = app.test_client()
    csrf_otro = iniciar_sesion(otro, email="estudiante@" + DOMINIO)
    with otro.session_transaction() as sesion:
        uid_otro = sesion["usuario_id"]

    respuesta = otro.post(f"/snippets/{privado['id']}/copiar", data={"csrf_token": csrf_otro})
    assert respuesta.status_code == 302
    assert respuesta.headers["Location"].endswith("/snippets/#galeria")
    assert db.listar_snippets(uid_otro) == []
    assert otro.get("/snippets/").get_data(as_text=True).find("Privado del docente") == -1

    # Tampoco puede editar ni eliminar un snippet ajeno.
    _guardar_snippet(otro, id=privado["id"], titulo="Secuestrado")
    respuesta = otro.post(f"/snippets/{privado['id']}/eliminar", data={"csrf_token": csrf_otro})
    assert respuesta.status_code == 302
    sigue = db.obtener_snippet(privado["id"], uid_autor)
    assert sigue is not None and sigue["titulo"] == "Privado del docente"


# ---------------------------------------------------------------------------
# Formulario y perfil
# ---------------------------------------------------------------------------

def test_formulario_muestra_formulas_base_y_permite_propias(app, cliente_logueado):
    cliente = cliente_logueado
    html = cliente.get("/formulario/").get_data(as_text=True)
    assert "Mis fórmulas" in html
    assert r"\det" in html or "det" in html

    respuesta = cliente.post("/formulario/nueva", data={
        "csrf_token": cliente.csrf, "titulo": "Regla de Sarrus", "categoria": "Determinantes",
        "latex": r"\det(A)=a_{11}C_{11}+a_{12}C_{12}+a_{13}C_{13}", "descripcion": "Desarrollo por la primera fila",
    })
    assert respuesta.status_code == 302
    html = cliente.get("/formulario/").get_data(as_text=True)
    assert "Regla de Sarrus" in html
    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    propias = app.extensions["yad_db"].listar_formulas_usuario(uid)
    assert len(propias) == 1 and propias[0]["titulo"] == "Regla de Sarrus"

    # Otra persona no puede eliminarla.
    otro = app.test_client()
    csrf_otro = iniciar_sesion(otro, email="estudiante@" + DOMINIO)
    otro.post(f"/formulario/{propias[0]['id']}/eliminar", data={"csrf_token": csrf_otro})
    assert len(app.extensions["yad_db"].listar_formulas_usuario(uid)) == 1

    cliente.post(f"/formulario/{propias[0]['id']}/eliminar", data={"csrf_token": cliente.csrf})
    assert app.extensions["yad_db"].listar_formulas_usuario(uid) == []
    assert "Regla de Sarrus" not in cliente.get("/formulario/").get_data(as_text=True)


def test_formulario_propia_incompleta_no_se_guarda(app, cliente_logueado):
    cliente = cliente_logueado
    respuesta = cliente.post("/formulario/nueva", data={"csrf_token": cliente.csrf, "titulo": "", "latex": ""})
    assert respuesta.status_code == 302
    assert "necesita un título y una expresión LaTeX" in cliente.get("/formulario/").get_data(as_text=True)
    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    assert app.extensions["yad_db"].listar_formulas_usuario(uid) == []


def test_formulario_filtra_por_categoria(cliente_logueado):
    html = cliente_logueado.get("/formulario/?categoria=Determinantes").get_data(as_text=True)
    assert "Determinantes" in html
    html_vacia = cliente_logueado.get("/formulario/?categoria=Inventada").get_data(as_text=True)
    assert html_vacia.count("formula-card") <= html.count("formula-card")


def test_perfil_se_actualiza(app, cliente_logueado):
    cliente = cliente_logueado
    respuesta = cliente.post("/perfil/", data={
        "csrf_token": cliente.csrf, "nombre_mostrar": "Ana Docente", "matricula": "UNADM-001",
        "grupo": "Grupo 101", "objetivo": "Aprobar las tres unidades",
    })
    assert respuesta.status_code == 302
    html = cliente.get("/perfil/").get_data(as_text=True)
    assert "Ana Docente" in html and "UNADM-001" in html and "Grupo 101" in html
    with cliente.session_transaction() as sesion:
        uid = sesion["usuario_id"]
    perfil = app.extensions["yad_db"].perfil_de(uid)
    assert perfil["nombre_mostrar"] == "Ana Docente" and perfil["objetivo"] == "Aprobar las tres unidades"


def test_perfil_rechaza_objetivo_demasiado_largo(cliente_logueado):
    cliente = cliente_logueado
    respuesta = cliente.post("/perfil/", data={
        "csrf_token": cliente.csrf, "nombre_mostrar": "X", "objetivo": "a" * 501,
    })
    assert respuesta.status_code == 302
    assert "demasiado largo" in cliente.get("/perfil/").get_data(as_text=True)


def test_paginas_privadas_funcionan_para_otro_usuario(app):
    cliente = app.test_client()
    iniciar_sesion(cliente, email="estudiante@" + DOMINIO, nombre="Estudiante")
    for ruta in ("/panel", "/curso/", "/curso/u2-gauss", "/laboratorio/", "/laboratorio/lab-gauss",
                 "/ide/", "/formulario/", "/snippets/", "/perfil/"):
        assert cliente.get(ruta).status_code == 200, ruta
