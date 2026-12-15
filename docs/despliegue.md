# Guía de despliegue

Cómo publicar Ágora, paso a paso, para que cualquiera del equipo pueda hacerlo (Issue #72, RNF-02). El dibujo de cómo queda todo está en el [diagrama de despliegue](diagramas/despliegue.md).

Ágora se publica en **Render**, que construye la imagen con el `Dockerfile` de este repositorio. La misma versión se publica también como imagen en **GitHub Container Registry (GHCR)**. Así es el flujo:

1. En cada Pull Request, el workflow `docker.yml` construye la imagen, la arranca con variables de prueba y le pasa `scripts/prueba_humo.py` (#132). Si el `Dockerfile` se rompe, el check `docker` queda en rojo. Ese workflow no publica nada.
2. Se fusiona el PR en `main` y las pruebas vuelven a correr.
3. Si pasan, Actions llama al Deploy Hook y Render construye y pone en línea la versión nueva desde `main` (#131).
4. Al mismo tiempo, `publicar-imagen.yml` publica la imagen en `ghcr.io/divis-smith/agora:latest` (#133, #327).

La sección 8 explica cómo se configura Render. Para probar en local o en otro servidor hay dos caminos:

- **A. Con Docker (recomendado).** La imagen ya trae el servidor de producción, crea la base la primera vez, aplica las migraciones en cada arranque y guarda los datos en volúmenes.
- **B. Sin Docker,** en un Linux con Python 3.13 y Git.

Los dos usan las mismas variables de entorno y los mismos scripts.

> **Estado (2026-12-14):** Ágora está publicada en **https://agora-rgtd.onrender.com** (#129). Render la construye desde el repositorio (sección 8.1). Los datos del primer despliegue están en la sección 9.

## 1. Variables de entorno

| Variable | Obligatoria | Para qué sirve |
|---|---|---|
| `AGORA_ENTORNO` | Sí, `produccion` | En producción la app no arranca si `SECRET_KEY` no es segura o si `FLASK_DEBUG` está activo (#39). La imagen de Docker ya la trae fija. |
| `SECRET_KEY` | Sí | Firma las sesiones. Al menos 32 caracteres aleatorios. Genérala con `python -c "import secrets; print(secrets.token_hex(32))"` y no la subas a Git. |
| `DATABASE_PATH` | No | Ruta del archivo SQLite. Por defecto, `data/agora.db`. En Docker es `/app/data/agora.db`, dentro del volumen. |
| `FLASK_DEBUG` | No | Debe quedar apagado (`0`) en producción. |
| `LOG_LEVEL` | No | Qué se guarda en `logs/agora.log` (#118). Por defecto, `INFO`. |
| `ADMIN_CORREO` y `ADMIN_PASSWORD` | Solo para crear la base | La cuenta de administrador de la base de producción (#73). La contraseña debe tener al menos 8 caracteres. |
| `ADMIN_NOMBRE` | No | Nombre visible del administrador. Por defecto, "Administrador". |
| `EJEMPLO_PASSWORD` | No | Contraseña de las cuentas de ejemplo, de al menos 8 caracteres. Si está definida, la base nueva se crea con contenido de ejemplo (sección 8.5). Si no, solo con el administrador. Es una clave: no la pegues en Issues ni en el chat. |
| `SITIO_HTTPS` | No | `1` cuando el sitio va por HTTPS detrás de un proxy, como en Render: la cookie de sesión lleva la marca `Secure`, la app lee `X-Forwarded-Proto` y responde con HSTS (#128). Por defecto es `1` en producción y `0` en desarrollo. `docker-compose.yml` lo pone en `0` para probar por `http://localhost`. Sin un proxy delante no se activa, porque cualquiera podría mandar esas cabeceras. |
| `ORIGENES_PERMITIDOS` | No | Direcciones desde las que se acepta la conexión en tiempo real (Socket.IO), separadas por comas, por ejemplo `https://agora.example.com,https://www.agora.example.com`. Sin definirla, solo se acepta la del propio sitio, que es lo normal. Si la defines, incluye también la del sitio. No acepta `*` ni rutas (#79). |

Si en el servidor existe un archivo `.env` en la raíz del proyecto, la app lo carga sola. Las variables definidas en el sistema tienen prioridad (#117). Para empezar, copia `.env.example` como `.env` y cambia los valores.

Cuando exista #79, se agrega aquí `ORIGENES_PERMITIDOS`.

## 2. Camino A: con Docker

Necesitas Docker con Compose (Docker Desktop en Windows o Mac; `docker` y `docker compose` en Linux) y Git.

**1. Copia el proyecto.**

```
git clone https://github.com/divis-smith/AGORA.git
cd AGORA
```

**2. Crea el `.env`** con al menos estas tres variables. El compose ya fija `AGORA_ENTORNO=produccion`, `DATABASE_PATH` y `FLASK_DEBUG=0`.

```
SECRET_KEY=<64 caracteres de secrets.token_hex(32)>
ADMIN_CORREO=admin@tu-dominio.edu
ADMIN_PASSWORD=<una contraseña larga>
```

**3. Construye y arranca.**

```
docker compose up -d --build
```

En el primer arranque, `scripts/iniciar_contenedor.py` hace esto:

1. Valida la configuración.
2. Crea la base sin datos de demostración, con la cuenta de `ADMIN_CORREO`.
3. Arranca gunicorn en el puerto 5000.

Míralo con `docker compose logs -f agora`. Debe decir `Base de datos creada en /app/data/agora.db sin datos de demostración.` y `Starting gunicorn`.

**4. Comprueba que quedó funcionando** (ver la sección 4): `http://localhost:5000/salud` responde `{"estado": "ok"}` y `docker compose ps` muestra el contenedor `(healthy)`.

**5. Entra** en `http://localhost:5000/login` con `ADMIN_CORREO` y `ADMIN_PASSWORD`.

Después del primer arranque puedes quitar `ADMIN_PASSWORD` del `.env`: solo se usa para crear la base.

### Volúmenes: dónde quedan los datos

| Volumen | Ruta en el contenedor | Qué guarda |
|---|---|---|
| `agora-datos` | `/app/data` | `agora.db` y la carpeta `respaldos/` |
| `agora-imagenes` | `/app/frontend/static/uploads` | Las imágenes que suben los usuarios |
| `agora-logs` | `/app/logs` | `agora.log` y sus rotaciones |

`docker compose down` y `docker compose up -d` **no** borran los volúmenes. `docker compose down -v` sí los borra: no lo uses en el servidor.

### Actualizar a una versión nueva

```
git pull
docker compose up -d --build
```

Al arrancar, el contenedor aplica las migraciones que falten (#126). Los datos se conservan.

## 3. Camino B: sin Docker (Linux)

Necesitas Python 3.13 (la del CI) y Git. Gunicorn no funciona en Windows: en Windows usa Docker, o `python backend/app.py` solo para desarrollo.

```
git clone https://github.com/divis-smith/AGORA.git
cd AGORA
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
```

Crea el `.env` con `AGORA_ENTORNO=produccion`, `SECRET_KEY`, `FLASK_DEBUG=0` y, para crear la base, `ADMIN_CORREO` y `ADMIN_PASSWORD`. `crear_db.py` no lee el `.env`, así que exporta esas dos en la terminal:

```
export ADMIN_CORREO=admin@tu-dominio.edu ADMIN_PASSWORD='<una contraseña larga>'
python scripts/crear_db.py --sin-demo
```

**No uses `python scripts/crear_db.py` sin `--sin-demo` en un servidor:** crea las cuentas de demostración, con contraseñas conocidas (admin123, mod123...).

Arranca con el servidor de producción (#115):

```
gunicorn --worker-class gthread --workers 1 --threads 100 --bind 0.0.0.0:5000 backend.aplicacion:app
```

- **Un solo worker:** Flask-SocketIO, en modo `threading`, guarda en memoria las salas de cada usuario. Con más workers, los mensajes en tiempo real se pierden entre procesos. Para atender más gente se suben los hilos, no los workers.
- WebSocket funciona con `simple-websocket`, que instala Flask-SocketIO.
- **No uses `python backend/app.py` en producción.** Es el servidor de desarrollo y lo avisa al arrancar.

Para que siga corriendo después de cerrar la terminal y al reiniciar el servidor, usa un servicio de systemd (o Docker).

Para actualizar: `git pull`, `pip install -r backend/requirements.txt` y `python scripts/migrar_db.py`, y reinicia gunicorn.

## 4. Comprobar el despliegue

- **`/salud`** (#75): responde `200 {"estado": "ok"}` si la app y la base responden, y `503 {"estado": "error"}` si la base no se puede abrir. No pide sesión. La usan el healthcheck de Docker y el monitoreo (#135).
- **Prueba de humo** (#119): desde cualquier máquina con Python, ejecuta lo siguiente.

  ```
  python scripts/prueba_humo.py https://<dominio>
  ```

  Debe decir `Prueba de humo: 3/3 correctas` (código 0). Si dice `Prueba de humo: falló /salud`, la app o la base no responden: revisa los registros.

## 5. Errores frecuentes al arrancar

| Lo que ves | Por qué | Cómo se arregla |
|---|---|---|
| `AGORA_ENTORNO=produccion exige definir SECRET_KEY. Genera una con: python -c "import secrets; print(secrets.token_hex(32))"` | No definiste `SECRET_KEY`. | Genera una con ese comando y ponla en el `.env` o en el entorno. En Docker, el contenedor se reinicia hasta que la definas (`docker compose logs agora`). |
| `SECRET_KEY tiene un valor de ejemplo o de desarrollo` | Dejaste el valor de `.env.example`. | Cámbialo por una clave aleatoria tuya. |
| `SECRET_KEY es muy corta: en producción debe tener al menos 32 caracteres.` | La clave es corta. | Usa `secrets.token_hex(32)` (64 caracteres). |
| `En producción no se puede activar FLASK_DEBUG` | `FLASK_DEBUG=1`. | Quítala o ponla en `0`. |
| `ORIGENES_PERMITIDOS debe tener direcciones como https://agora.example.com` | Un origen está mal escrito: sin `https://`, con una ruta o con `*`. | Escribe solo la dirección, o quita la variable para aceptar únicamente el propio sitio. |
| `Define ADMIN_CORREO y ADMIN_PASSWORD para crear el administrador.` | Es el primer arranque (no hay base) y faltan los datos del administrador. | Defínelos y vuelve a arrancar. |
| `Ya existe una base en ...` | `crear_db.py --sin-demo` no reemplaza una base. | Si de verdad quieres empezar de cero, haz un respaldo y mueve el archivo. |
| `/salud` responde 503 | La app no encuentra la base o no puede abrirla. | Revisa `DATABASE_PATH` y que el volumen o la carpeta `data/` existan. |
| Los mensajes y avisos no llegan hasta recargar la página | Definiste `ORIGENES_PERMITIDOS` sin la dirección con la que se abre el sitio. | Agrégala, con `http://` o `https://` y el puerto si tiene, o quita la variable. |

## 6. Copias de seguridad y restauración

**Respaldar** (#74). La copia se puede hacer con la app en marcha y queda en `data/respaldos/agora-AAAA-MM-DD-HHMMSS.db`:

```
python scripts/respaldar_db.py                                  # sin Docker
docker compose exec agora python scripts/respaldar_db.py        # con Docker
docker compose cp agora:/app/data/respaldos ./respaldos         # sacar las copias del servidor
```

Las copias quedan en el mismo disco que la base. Guarda también una fuera del servidor: si el disco falla, se pierden las dos.

**Restaurar** (#130). **La app debe estar detenida**, porque si no, puede escribir en la base mientras se reemplaza. El script guarda antes una copia de la base actual y rechaza archivos que no sean una copia válida de Ágora.

Sin Docker: detén gunicorn y ejecuta lo siguiente.

```
python scripts/restaurar_db.py data/respaldos/<archivo>.db
```

Con Docker:

```
docker compose stop agora
docker compose run --rm --entrypoint python agora scripts/restaurar_db.py data/respaldos/<archivo>.db
docker compose start agora
```

## 7. Imágenes subidas y registros

- Las imágenes van a `frontend/static/uploads/`. Git ignora esa carpeta y tiene que persistir entre versiones: en Docker es el volumen `agora-imagenes`; sin Docker, no la borres al actualizar. Las copias de la base no incluyen las imágenes: respáldalas aparte (por ejemplo, con `docker compose cp agora:/app/frontend/static/uploads ./uploads`).
- Los errores quedan en `logs/agora.log`, con fecha, hora y traza. El archivo rota al pasar 1 MB y se guardan 5 anteriores (#118). En Docker: `docker compose exec agora tail -n 50 logs/agora.log`. Gunicorn además escribe cada petición en la salida del contenedor (`docker compose logs agora`).

## 8. Producción en Render

**HTTPS (#128).** Render es el proxy inverso: entrega el certificado (el candado), redirige `http://` a `https://` y pasa el WebSocket, así que no hace falta Caddy ni Nginx. A la app le llega la petición por HTTP con `X-Forwarded-Proto: https`. Con `SITIO_HTTPS=1` (el valor por defecto en producción), la app:

- marca la cookie de sesión como `Secure`, `HttpOnly` y `SameSite=Lax`;
- lee las cabeceras del proxy, así que sabe que la petición fue `https://`, y Socket.IO acepta el origen `https://<sitio>` (#38);
- responde con `Strict-Transport-Security`, para que el navegador use siempre `https://`.

El servicio está descrito en [`render.yaml`](../render.yaml): Docker, plan gratis, `/salud` como Health Check y las variables de abajo.

Render construye la imagen con el `Dockerfile` del repositorio, desde la rama `main` (#129). El Auto-Deploy está apagado: despliega cuando el workflow `desplegar.yml` llama al Deploy Hook (#131, sección 8.3).

### 8.1 Crear el servicio desde el repositorio

Elige una de las dos formas. Las dos dan el mismo servicio.

**Forma 1: Blueprint (la hace el dueño del repositorio, Divis).** Lee `render.yaml`, así que no hay que escribir nada a mano.

1. En Render: **New → Blueprint**, conecta GitHub y elige `divis-smith/AGORA`. Render pide permiso para instalar su app de GitHub en el repositorio, y eso solo lo puede aprobar el dueño.
2. Render muestra el servicio `agora` y pide `ADMIN_CORREO` y `ADMIN_PASSWORD` (al menos 8 caracteres). `SECRET_KEY` la genera Render.
3. **Apply.** La primera construcción tarda unos minutos.

**Forma 2: a mano (la puede hacer cualquiera del equipo).** El repositorio es público, así que no hace falta instalar nada en GitHub.

1. En Render: **New → Web Service → Public Git Repository**: `https://github.com/divis-smith/AGORA`.
2. **Language:** Docker. **Branch:** `main`. **Instance type:** Free.
3. **Environment Variables:**
   - `SECRET_KEY`: 64 caracteres de `python -c "import secrets; print(secrets.token_hex(32))"`.
   - `ADMIN_CORREO` y `ADMIN_PASSWORD`: la cuenta de administrador.
   - `PORT=5000`: el puerto donde escucha gunicorn, para que Render le mande el tráfico.
   - La imagen ya trae `AGORA_ENTORNO=produccion`, `DATABASE_PATH` y `FLASK_DEBUG=0`.
4. **Advanced → Health Check Path:** `/salud`. **Auto-Deploy:** No (el despliegue automático es de #131).
5. **Create Web Service.**

**Después, en las dos formas:**

1. Copia la dirección que da Render (`https://<nombre>.onrender.com`) y anótala en la sección 9.
2. Comprueba el sitio con la prueba de humo (#119):
   ```
   python scripts/prueba_humo.py https://<nombre>.onrender.com
   ```
3. En **Settings → Deploy Hook**, copia la URL y guárdala en GitHub (**Settings → Secrets and variables → Actions**) como `RENDER_DEPLOY_HOOK`. La usa el workflow de CD (#131). Es una clave: no la pegues en Issues ni en el chat.

### 8.2 La imagen en GHCR (#133, #327)

El workflow `publicar-imagen.yml` publica `ghcr.io/divis-smith/agora` en dos casos:

| Cuándo | Etiquetas |
|---|---|
| Al fusionar en `main` | `latest` |
| Al subir un tag `sprint-N`, por ejemplo `git tag sprint-3 && git push origin sprint-3` | `sprint-3` y `latest` |

Antes de publicar corre las pruebas sobre ese commit: si fallan, no publica nada. Usa el `GITHUB_TOKEN` del workflow, así que no hay que guardar ninguna clave. El paquete es público y cualquiera lo puede descargar:

```
docker pull ghcr.io/divis-smith/agora:latest
```

**Render no usa esta imagen.** Construye la suya con el mismo `Dockerfile` y desde la misma rama `main`, así que las dos salen del mismo código. La de GHCR sirve para ejecutar Ágora en cualquier computador o servidor con Docker sin construirla.

Si algún día se quiere que Render descargue la imagen de GHCR, se crea el servicio con **Existing Image** y la dirección `ghcr.io/divis-smith/agora:latest`, se actualiza `render.yaml` y el despliegue tiene que esperar a que la imagen esté publicada. Hoy `desplegar.yml` y `publicar-imagen.yml` corren a la vez.

**La base en Render.** SQLite es un archivo dentro del contenedor:

- **Con disco de Render** (plan de pago): monta un disco en `/app/data`. La base y los respaldos se conservan entre despliegues y reinicios.
- **Sin disco** (plan gratis): el disco del contenedor se borra al desplegar, al reiniciar o cuando el servicio se duerme por inactividad. En cada arranque `iniciar_contenedor.py` crea una base nueva con la cuenta de `ADMIN_CORREO`, por eso esas variables se dejan definidas. Sirve para la demostración, no para guardar datos reales.

Las imágenes subidas (`/app/frontend/static/uploads`) siguen la misma regla.

**Antes de una presentación**, abre el sitio unos minutos antes: en el plan gratis el servicio tarda cerca de un minuto en despertar.

**Si no se usa Render** (otro servidor con Docker), la app va detrás de un proxy inverso que recibe el 443 y pasa el tráfico a `localhost:5000`, reenviando `Host`, `X-Forwarded-Proto`, `Upgrade` y `Connection` (#38). `SITIO_HTTPS` se deja en `1`. Con Caddy basta con lo siguiente, porque Caddy ya manda esas cabeceras y redirige `http://` a `https://`:

```
<dominio> {
    reverse_proxy localhost:5000
}
```

### 8.3 Despliegue continuo (#131)

El workflow `desplegar.yml` despliega solo: cuando el workflow **Tests** termina en verde sobre `main` (es decir, después de fusionar un PR), llama al Deploy Hook de Render, espera a que `/salud` responda 200 y le pasa la prueba de humo (#119). Las otras ramas no lo activan. También se puede lanzar a mano desde **Actions → Desplegar → Run workflow**.

**Configuración (la hace quien administra el repositorio, una sola vez).** En GitHub, **Settings → Secrets and variables → Actions**:

| Qué | Tipo | Valor |
|---|---|---|
| `RENDER_DEPLOY_HOOK` | Secreto | La URL de **Settings → Deploy Hook** del servicio en Render (8.1). Es una clave: no la pegues en Issues ni en el chat. |
| `URL_SITIO` | Variable | La dirección del sitio, por ejemplo `https://agora-rgtd.onrender.com`. |

El workflow usa el entorno de GitHub `produccion` (se crea solo la primera vez). Si falta el secreto o la variable, el workflow lo avisa con una advertencia y no despliega, para no poner en rojo cada fusión.

**Si el despliegue falla.** El workflow queda en rojo y GitHub avisa según las notificaciones de Actions de cada persona (Settings → Notifications). Entra al servicio en Render y mira el registro del despliegue (**Events** y **Logs**). Mientras tanto el sitio sigue con la versión anterior, porque Render solo cambia cuando la nueva arranca bien.

**Volver a la versión anterior.** Hay dos caminos:

1. En Render: servicio `agora` → **Events**, busca el despliegue anterior que salió bien y pulsa **Rollback**. Es lo más rápido.
2. En Git: revierte el PR con el botón **Revert** de GitHub y fusiona ese PR nuevo. El despliegue continuo publica la versión revertida.

**Lo que esta comprobación no hace.** Confirma que el sitio responde después de la orden de desplegar, pero `/salud` no dice qué versión está en línea. Si Render falla al construir y deja la versión anterior funcionando, el workflow puede salir en verde. Por eso, después de una fusión importante, mira en Render que el último despliegue diga **Live**.

### 8.4 Monitoreo de disponibilidad (#135)

El workflow `monitoreo.yml` le pregunta a `/salud` del sitio en línea cada 15 minutos. Si responde 200 con `{"estado": "ok"}`, termina en verde. Si no responde, o devuelve 503 o cualquier error, termina en **rojo** y GitHub avisa. Antes de dar el sitio por caído reintenta 3 veces, porque en el plan gratis de Render el sitio se duerme sin visitas y la primera respuesta puede tardar cerca de un minuto.

**Configuración.** Usa la misma variable que el despliegue continuo (8.3): `URL_SITIO`, en **Settings → Secrets and variables → Actions → Variables**. No necesita ningún secreto. Si la variable no está, el workflow muestra el aviso «Define URL_SITIO» y termina en verde: no lo cuenta como una caída. También se puede lanzar a mano desde **Actions → Monitoreo → Run workflow**.

**Quién recibe el aviso.** GitHub manda el correo de un workflow programado que falla a la persona que modificó por última vez la línea `cron` del archivo, y a quien tenga activadas las notificaciones de Actions en su cuenta (**Settings → Notifications → Actions**). Para que lo reciba todo el equipo, cada persona activa esas notificaciones.

**Cuando sale en rojo.** Abre el registro de la corrida y mira si es una caída real (`curl` no conectó o el sitio devolvió 5xx) o si solo está despertando. Luego entra al servicio en Render y mira **Events** y **Logs**. Si el sitio está caído después de un despliegue, vuelve a la versión anterior como dice la sección 8.3.

**Límites.**

- GitHub no garantiza la hora exacta de los workflows programados: a veces se retrasan varios minutos.
- Un workflow programado se desactiva si el repositorio pasa 60 días sin actividad. Si pasa, se vuelve a activar en la pestaña **Actions**, con el botón **Enable workflow**.
- Las corridas cuentan en los minutos gratis de Actions. El repositorio es público, así que no tienen costo.
- Revisar cada 15 minutos puede mantener despierto el servicio de Render del plan gratis, que se duerme tras unos 15 minutos sin visitas. No está garantizado, pero ayuda en la demostración.

### 8.5 Contenido de ejemplo (#334)

En el plan gratis la base se borra cuando el servicio se duerme, se reinicia o se despliega. Para que el sitio no quede vacío, `iniciar_contenedor.py` carga el contenido de `scripts/contenido_ejemplo.py` cada vez que crea la base, si la variable `EJEMPLO_PASSWORD` está definida.

- **Qué carga:** 7 estudiantes y un moderador inventados, 10 publicaciones, 5 foros con preguntas y respuestas, 5 proyectos, 4 eventos próximos, conversaciones y 2 reportes.
- **Cómo se activa:** en Render, servicio **agora** → **Environment**, agrega `EJEMPLO_PASSWORD` con una contraseña de al menos 8 caracteres que solo conozca el equipo, y despliega. En el registro debe decir `Contenido de ejemplo cargado con 8 cuentas.`
- **Cómo se entra:** con `camila@agora.example`, `mateo@agora.example` o `moderacion@agora.example` (la lista está en `USUARIOS`, en el archivo) y esa contraseña. El administrador sigue siendo el de `ADMIN_CORREO`.
- **Qué no hace:** no conserva lo que se cree después, que se sigue borrando, y no toca una base que ya existe.
- **Si algo falla**, por ejemplo una contraseña corta, el sitio arranca igual, solo con el administrador, y el registro dice por qué.

No usa las cuentas de `scripts/datos_demo.py`, porque sus contraseñas están publicadas en el repositorio.

## 9. Primer despliegue: dirección y problemas encontrados

Se llena al hacer el primer despliegue (#129).

| Dato | Valor |
|---|---|
| Dirección del sitio | https://agora-rgtd.onrender.com |
| Fecha | 2026-12-10 |
| Quién lo hizo | mihzuk |
| Forma usada (8.1) | Forma 2 (desde el repositorio público), creada con la API de Render con los mismos valores de `render.yaml`: Docker, plan Free, región Oregon, Health Check `/salud`, Auto-Deploy apagado. La primera construcción tardó menos de un minuto. |
| Administrador | `admin@agora.edu`. La contraseña está solo en las variables del servicio en Render. |
| Prueba de humo | `python scripts/prueba_humo.py https://agora-rgtd.onrender.com` → `Prueba de humo: 3/3 correctas` |

**Comprobaciones de #129:**

- [x] `https://<dirección>/salud` responde 200 (`{"estado":"ok"}`) y `/login` carga.
- [x] El administrador de `ADMIN_CORREO` entra como administrador, y en Administración → Usuarios solo aparece `admin@agora.edu`: no hay cuentas de demostración.
- [ ] Publicar con imagen, comentar y enviar un mensaje a otra cuenta funciona. La imagen se sigue viendo al recargar (hasta el siguiente reinicio, por el plan gratis).

**Comprobaciones de #128 (HTTPS):**

- [ ] `https://<dirección>/login` muestra el candado y carga.
- [ ] `http://<dirección>/` lleva a `https://<dirección>/`. Se puede ver con `curl -sI http://<dirección>/`: responde con una redirección y `Location: https://...`.
- [ ] Con dos cuentas en dos navegadores, un mensaje llega sin recargar la página (el WebSocket pasa por el proxy).
- [ ] En las herramientas del navegador (Application → Cookies), la cookie `session` tiene marcada la columna Secure.

**Comprobación de #109 (cabeceras de seguridad):**

- [ ] `curl -sI https://<dirección>/login` muestra `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY` y `Referrer-Policy: same-origin`.

**Comprobación de #290 (Content-Security-Policy):**

- [ ] El mismo comando muestra `Content-Security-Policy`.
- [ ] Con F12 → Consola abierta, se ve la letra Plus Jakarta Sans, un mensaje llega sin recargar y no sale ningún aviso de «Content Security Policy».

**Problemas encontrados y su solución:**

| Problema | Solución |
|---|---|
| La API de Render no muestra el Deploy Hook. | Se copia a mano en el panel: servicio `agora` → **Settings → Deploy Hook**, y se guarda como secreto `RENDER_DEPLOY_HOOK` en GitHub (#131). |
| La cookie de sesión sale sin `Secure` (`Set-Cookie: session=…; HttpOnly; Path=/`). | La resuelve #128 (PR #209): con `SITIO_HTTPS=1`, que ya está definido en el servicio, sale `Secure; HttpOnly; SameSite=Lax` y con HSTS. Hay que volver a desplegar cuando se fusione. |
| Plan gratis: la base y las imágenes se borran en cada despliegue o reinicio, y el servicio se duerme sin visitas. | Es lo esperado (sección 8). Antes de la exposición, abrir el sitio un minuto antes y no desplegar durante la presentación. |
