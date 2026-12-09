# Guía de despliegue

Cómo publicar Ágora en un servidor, paso a paso, para que cualquiera del equipo pueda hacerlo (Issue #72, RNF-02). El dibujo de cómo queda todo está en el [diagrama de despliegue](diagramas/despliegue.md).

Hay dos caminos:

- **A. Con Docker (recomendado).** La imagen ya trae el servidor de producción, crea la base la primera vez, aplica las migraciones en cada arranque y guarda los datos en volúmenes.
- **B. Sin Docker,** en un Linux con Python 3.13 y Git.

Los dos usan las mismas variables de entorno y los mismos scripts.

> **Estado (2026-12-09):** el servidor, el dominio y el HTTPS todavía no están decididos. Los decide el PO en #128 y #129. Esta guía se probó en local con Docker Desktop. Cuando se haga el primer despliegue (#129), se anotan abajo la dirección del sitio y los problemas encontrados.

## 1. Variables de entorno

| Variable | Obligatoria | Para qué sirve |
|---|---|---|
| `AGORA_ENTORNO` | Sí, `produccion` | En producción la app no arranca si `SECRET_KEY` no es segura o si `FLASK_DEBUG` está activo (#39). La imagen de Docker ya la trae fija. |
| `SECRET_KEY` | Sí | Firma las sesiones. Al menos 32 caracteres aleatorios. Genérala con `python -c "import secrets; print(secrets.token_hex(32))"` y no la subas a Git. |
| `DATABASE_PATH` | No | Ruta del archivo SQLite. Por defecto, `data/agora.db`. En Docker es `/app/data/agora.db`, dentro del volumen. |
| `FLASK_DEBUG` | No | Debe quedar apagado (`0`) en producción. |
| `LOG_LEVEL` | No | Qué se guarda en `logs/agora.log` (#118). Por defecto, `INFO`. |
| `ADMIN_CORREO` y `ADMIN_PASSWORD` | Solo para crear la base | La cuenta de administrador de la base de producción (#73). La contraseña debe tener al menos 6 caracteres. |
| `ADMIN_NOMBRE` | No | Nombre visible del administrador. Por defecto, "Administrador". |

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
| `Define ADMIN_CORREO y ADMIN_PASSWORD para crear el administrador.` | Es el primer arranque (no hay base) y faltan los datos del administrador. | Defínelos y vuelve a arrancar. |
| `Ya existe una base en ...` | `crear_db.py --sin-demo` no reemplaza una base. | Si de verdad quieres empezar de cero, haz un respaldo y mueve el archivo. |
| `/salud` responde 503 | La app no encuentra la base o no puede abrirla. | Revisa `DATABASE_PATH` y que el volumen o la carpeta `data/` existan. |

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

## 8. HTTPS y proxy inverso

La app no maneja HTTPS: va detrás de un proxy inverso (#128) que recibe el tráfico en el puerto 443 y lo pasa a `localhost:5000`. El proxy debe:

- reenviar la cabecera `Host`, porque Socket.IO solo acepta conexiones del mismo sitio (#38);
- reenviar `Upgrade` y `Connection`, para que funcione el WebSocket del chat;
- redirigir `http://` a `https://`.

Caddy hace las tres cosas y saca el certificado solo. Este ejemplo **todavía no se probó en un servidor** (#128):

```
<dominio> {
    reverse_proxy localhost:5000
}
```

Si la plataforma elegida ya entrega HTTPS, esta sección se cambia por su configuración (decisión pendiente del PO).

## 9. Primer despliegue: dirección y problemas encontrados

Pendiente de #129. Al hacerlo se anota aquí la dirección del sitio, la plataforma, la fecha y cada problema con su solución. Al terminar se ejecuta la prueba de humo contra el sitio.
