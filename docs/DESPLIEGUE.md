# Despliegue en Render con Microsoft OAuth

## 1. Crear el servicio

Sube el repositorio a GitHub y en Render selecciona **New > Blueprint**. El Blueprint
lee `render.yaml` y crea el servicio web. Configura `DATABASE_URL` con una base
PostgreSQL persistente; el SQLite local del contenedor no conserva datos entre
redespliegues.

## 2. Registrar la aplicación de Microsoft

En el [centro de administración de Microsoft Entra](https://entra.microsoft.com/),
crea un registro de aplicación y agrega una plataforma **Web** con esta URI de
redirección, sustituyendo el host por el dominio que Render asigne al servicio:

```text
https://TU-SERVICIO.onrender.com/auth/callback/microsoft
```

Copia el **Application (client) ID**. En **Certificates & secrets**, crea un secreto
y copia su **Value** (no el Secret ID). No pongas ninguno de estos valores en el
código ni en GitHub.

## 3. Configurar variables en Render

En el servicio, abre **Environment** y define:

- `MICROSOFT_CLIENT_ID`: Application (client) ID.
- `MICROSOFT_CLIENT_SECRET`: Value del secreto.
- `MICROSOFT_TENANT`: ID del tenant institucional. También se puede usar
  `organizations` para cuentas de trabajo o escuela; `common` admite además cuentas
  personales de Microsoft.
- `YAD_DOMINIOS`: `nube.unadmexico.mx`.
- `YAD_ALLOWLIST`: el correo institucional exacto si solo debe entrar esa cuenta.
  Déjala vacía para permitir cualquier cuenta del dominio indicado.
- `DATABASE_URL`: URL de la base PostgreSQL.

`render.yaml` ya define `YAD_ENV=production`, genera `YAD_SECRET_KEY` y deja las
variables OAuth como valores que se capturan en Render. `YAD_BASE_URL` puede quedar
vacía: la aplicación usa `RENDER_EXTERNAL_URL`, que Render proporciona al servicio.

## 4. Desplegar y probar

Guarda las variables y despliega el servicio. Comprueba que `/salud` responda y usa
**Continuar con Microsoft** desde la portada. Si Microsoft muestra un error de URI
de redirección, verifica que la URL de Entra coincida exactamente con el dominio
actual de Render y termine en `/auth/callback/microsoft`.
