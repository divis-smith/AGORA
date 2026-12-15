# Ágora

Ágora es una red social universitaria para la comunidad de la Universidad del Valle, Seccional Zarzal. Centraliza lo que hoy se reparte entre grupos de chat, redes genéricas y correos sueltos: publicar contenido, resolver dudas académicas en foros, mostrar proyectos, enterarse de los eventos de la universidad y escribirse entre estudiantes, con moderadores que supervisan las normas de la comunidad.

**En línea:** https://agora-rgtd.onrender.com (Render, plan gratis: tarda cerca de un minuto en despertar si nadie lo visitó). Cómo se publica: [guía de despliegue](docs/despliegue.md).

## Qué se puede hacer

Hay tres roles: estudiante, moderador y administrador.

**Estudiantes.** Crean una cuenta y entran con correo y contraseña. En el feed publican (con imagen opcional, de forma anónima si quieren), reaccionan, comentan y filtran por categoría. En los foros hacen preguntas, responden, votan las respuestas y marcan la correcta. Arman su portafolio de proyectos y abren el detalle de cada uno para aplaudirlo y comentarlo, siguen a otros estudiantes, buscan publicaciones, personas y foros desde Explorar, y consultan las tendencias. Crean eventos, se inscriben (con control de cupos) y ven los participantes. Se escriben mensajes privados en tiempo real, reciben notificaciones (y las marcan como leídas o las eliminan), editan su perfil, su correo y su contraseña, y tienen una sección de ayuda.

**Moderadores.** Revisan los reportes abiertos y los resuelven: ignorarlos, eliminar el contenido o suspender al usuario. Una cuenta suspendida pierde su sesión y no puede volver a entrar.

**Administradores.** Tienen los mismos permisos que los moderadores (también pueden eliminar cualquier evento) y, solo ellos, un panel de administración en `/admin` con los totales de la plataforma (usuarios activos, publicaciones, eventos próximos y reportes nuevos). Desde ahí entran a la gestión de usuarios, donde buscan por nombre o correo y cambian el rol de cualquiera menos el suyo, y a la gestión de foros, donde crean foros nuevos y eliminan los que sobran junto con sus preguntas y respuestas.

Falta por hacer, entre otras cosas: verificar la cuenta y recuperar la contraseña, hashtags y visibilidad de las publicaciones, las preferencias de privacidad y apariencia, suspender, reactivar y editar usuarios y gestionar los foros desde el panel de administración, y la interfaz para reportar comentarios y usuarios (las publicaciones ya se pueden reportar). Todo eso está en el [backlog inicial](docs/backlog-inicial.md) y el estado de cada requerimiento en [`docs/requerimientos/`](docs/requerimientos/funcionales.md).

## Con qué está hecho

Python con Flask 3.1 y Flask-SocketIO (mensajes y avisos en tiempo real), SQLite como base de datos, Pillow para validar y redimensionar las imágenes, plantillas Jinja2 y HTML, CSS y JavaScript escritos a mano. Las pruebas usan `unittest` y corren en GitHub Actions en cada push y en cada Pull Request.

Por qué Flask y no FastAPI: Ágora genera sus páginas en el servidor con Jinja2, usa sesiones, mensajes flash y Socket.IO, y Flask con Flask-SocketIO resuelve todo eso sin piezas extra. FastAPI está pensado para APIs JSON asíncronas, que Ágora no tiene. La decisión y sus razones están en [arquitectura](docs/diagramas/arquitectura.md#por-qué-flask-y-no-fastapi) (#159).

## Instalación en local

Necesitas Python (el CI prueba la 3.13 y la 3.14) y Git.

**1. Copia el proyecto y entra a la carpeta.**

```
git clone https://github.com/<usuario>/<repositorio>.git
cd <repositorio>
```

**2. Crea un entorno virtual e instala las dependencias.**

```
python -m venv .venv
```

Actívalo con `.venv\Scripts\activate` en Windows o con `source .venv/bin/activate` en Linux y macOS. Después:

```
pip install -r backend/requirements.txt
```

**3. Crea la base de datos con los datos de demostración.**

```
python scripts/crear_db.py
```

Esto crea `data/agora.db` con las tablas de `scripts/esquema.sql` y contenido de ejemplo. Las fechas de los eventos de ejemplo se calculan desde el día en que ejecutas el comando (entre 7 y 20 días después), así que siempre aparecen como próximos. Si quieres empezar de cero, borra ese archivo y vuelve a ejecutar el comando.

Para un sitio publicado no uses los datos de demostración: crea la base solo con tu cuenta de administrador (#73).

```
ADMIN_CORREO=tu@correo.edu ADMIN_PASSWORD=una-clave-larga python scripts/crear_db.py --sin-demo
```

En PowerShell define antes las variables con `$env:ADMIN_CORREO="tu@correo.edu"` y `$env:ADMIN_PASSWORD="una-clave-larga"`. La contraseña debe tener al menos 8 caracteres y el comando no reemplaza una base que ya exista.

Si ya tienes una base creada con una versión anterior, no la borres para recibir las tablas nuevas: aplica las migraciones que le faltan (#126). Los datos se conservan.

```
python scripts/migrar_db.py
```

**4. Arranca la aplicación.**

```
python backend/app.py
```

Abre http://localhost:5000 en el navegador. Te lleva al inicio de sesión.

### Cuentas de prueba

Los datos de `scripts/datos_demo.py` son inventados y solo sirven para trabajar en local. No los uses en un sitio publicado: ahí el contenido de ejemplo sale de `scripts/contenido_ejemplo.py` (ver la [guía de despliegue](docs/despliegue.md), sección 8.5).

| Correo | Contraseña | Rol |
|---|---|---|
| `admin@agora.edu` | `admin123` | Administrador |
| `mod@agora.edu` | `mod123` | Moderador |
| `vale@correounivalle.edu` | `vale123` | Estudiante |
| `divis@correounivalle.edu` | `divis123` | Estudiante |
| `cris@correounivalle.edu` | `cris123` | Estudiante |

### Variables de entorno

La aplicación lee estas variables del entorno y, si existe, del archivo `.env` de la raíz del proyecto (#117). Para usarlo, copia `.env.example` como `.env` y cambia los valores; Git no lo sube. Si una variable está definida en la terminal y también en el `.env`, gana la de la terminal.

| Variable | Para qué sirve | Valor por defecto |
|---|---|---|
| `AGORA_ENTORNO` | `desarrollo` o `produccion`. En `produccion` la aplicación no arranca si `SECRET_KEY` falta, es un valor de ejemplo o tiene menos de 32 caracteres. | `desarrollo` |
| `SECRET_KEY` | Firma las sesiones. En desarrollo se usa un valor fijo; en producción es obligatoria y debe ser aleatoria. Puedes generarla con `python -c "import secrets; print(secrets.token_hex(32))"`. | `dev-only-change-me` (solo en desarrollo) |
| `DATABASE_PATH` | Ruta del archivo SQLite. | `data/agora.db` |
| `FLASK_DEBUG` | `1` activa el modo de depuración. Solo en desarrollo: con `AGORA_ENTORNO=produccion` la aplicación no arranca si está activo. | apagado |
| `LOG_LEVEL` | Qué se guarda en `logs/agora.log`: `DEBUG`, `INFO`, `WARNING`, `ERROR` o `CRITICAL`. El archivo rota al pasar 1 MB y se guardan 5 anteriores (`agora.log.1` a `agora.log.5`); la carpeta `logs/` se crea sola y Git la ignora (#118). | `INFO` |
| `ORIGENES_PERMITIDOS` | Direcciones desde las que se acepta la conexión en tiempo real (Socket.IO), separadas por comas, por ejemplo `https://agora.example.com,https://www.agora.example.com`. Sin definirla, solo se acepta la del propio sitio, que es lo normal. Si la defines, incluye también la del sitio. No acepta `*` ni rutas (#79). | el propio sitio |

## Pruebas

```
python -m unittest discover -s tests -v
```

Son 1085 pruebas. Cubren reportes, suspensión de cuentas, el panel de administración, la gestión de usuarios y roles, suspender y reactivar cuentas desde el panel, la gestión de foros, las preguntas, respuestas y votos de los foros, el detalle de proyectos del portafolio, los comentarios en proyectos, la edición de proyectos, que ninguna página dé error 500 con ningún rol, que el chat abierto marque como leído el mensaje recibido, el estilo del detalle y la edición de publicación, el estilo de Mensajes, Notificaciones, Ajustes y Guardados, el estilo de Explorar, Tendencias y Foros, el estilo de Eventos, Portafolio y Perfil, las cifras de la página de presentación, la agenda de los eventos, la paginación del feed, los índices de la base de datos, las validaciones de fecha, hora y cupos de los eventos, ajustes de cuenta, subida de imágenes, notificaciones por comentarios, marcar y eliminar notificaciones, que el perfil público no muestre publicaciones anónimas, abrir el chat con la propia cuenta, el registro y el inicio de sesión, que la SECRET_KEY sea obligatoria en producción y que las publicaciones anónimas no revelen a su autor en ninguna pantalla; todavía no hay pruebas del resto de los eventos, el resto de los mensajes ni búsqueda.

### Cobertura

El CI mide qué porcentaje del código de `backend/` cubren las pruebas, lo muestra en el resumen del job y falla si baja del 60 %. Para medirla en local:

```
python -m pip install -r backend/requirements-dev.txt
coverage run -m unittest discover -s tests
coverage report
```

El mínimo está en `.coveragerc` (`fail_under`).

## Estructura del proyecto

```
backend/
  app.py            punto de entrada
  aplicacion.py     crea la app y registra los módulos
  rutas/            capa HTTP: un Blueprint por módulo
  servicios/        consultas y reglas de cada módulo
  nucleo/           base de datos, configuración, imágenes y utilidades
  tiempo_real.py    eventos de Socket.IO
frontend/
  templates/        plantillas, una carpeta por módulo
  static/           CSS y JavaScript por módulo, estilos comunes en css/compartidos/ y uploads/ (Git los ignora)
scripts/            esquema.sql, crear_db.py, migraciones, respaldos, prueba de humo y datos de demostración
tests/              pruebas con unittest
docs/               Scrum, requerimientos, diagramas y actas
features/           criterios de aceptación en Gherkin
Dockerfile          imagen de producción; docker-compose.yml la levanta con volúmenes
```

Para publicar Ágora en un servidor, sigue la [guía de despliegue](docs/despliegue.md).

## Equipo

Mantenemos el repositorio [@divis-smith](https://github.com/divis-smith), [@cristianfelipearango-cmyk](https://github.com/cristianfelipearango-cmyk) y [@Juacoelseco](https://github.com/Juacoelseco). El grupo de Galezarzal desarrolla sobre este repositorio y nosotros desarrollamos el suyo.

## Proceso Scrum y documentación

Trabajamos con Scrum y un tablero Kanban en GitHub Projects. Cómo lo hacemos, con las ceremonias y las plantillas, está en la carpeta `docs/`:

- [Cómo trabajamos con Scrum](docs/scrum.md): roles, ceremonias, tablero, Git y cambios de diseño.
- [Definition of Done](docs/DoD.md) y [Definition of Ready](docs/DoR.md).
- [Requerimientos funcionales](docs/requerimientos/funcionales.md) y [no funcionales](docs/requerimientos/no-funcionales.md).
- Diagramas en código (Mermaid): [entidad-relación](docs/diagramas/er.md), [clases](docs/diagramas/clases.md), [casos de uso](docs/diagramas/casos-de-uso.md), [secuencia](docs/diagramas/secuencia.md), [arquitectura](docs/diagramas/arquitectura.md) y [despliegue](docs/diagramas/despliegue.md).
- [Guía de despliegue](docs/despliegue.md): variables de producción, Docker, servidor de producción, respaldos y errores frecuentes.
- [Pipeline de CI/CD](docs/devops.md): cómo viaja un cambio desde el PR hasta producción, qué hace cada workflow y qué hacer cuando un check falla.
- [Colaboración entre grupos](docs/colaboracion-entre-grupos.md), [backlog inicial](docs/backlog-inicial.md) y [configuración de GitHub](docs/configuracion-github.md).
- Los diagramas originales de Desarrollo de Software I, en [draw.io](docs/legacy/Diagramas_ICONIX.drawio): descripción del problema, casos de uso, robustez, dominio, entidad-relación, paquetes y secuencia.
- Los criterios de aceptación en Gherkin están en [`features/`](features/) y las actas en [`docs/sprints/`](docs/sprints/).

Si un cambio modifica el diseño original, hay que actualizar los diagramas y la documentación en el mismo pull request.

## Cómo contribuir

La rama `main` está protegida: nadie sube cambios directo, todo entra con un pull request aprobado por un Code Owner. Trabajamos con una tarea por Issue, una rama y un pull request.

1. Elige un Issue del Backlog en el Project, asígnatelo y muévelo a In Progress.
2. Actualiza `main` y crea una rama nueva para la tarea:

   ```
   git switch main
   git pull origin main
   git switch -c feat/nombre-de-la-tarea
   ```

   Usamos `feat/...` para funciones nuevas, `fix/...` para correcciones, `refactor/...` y `chore/...` para mantenimiento, y `docs/...` para documentación.

3. Haz los cambios, corre las pruebas (`python -m unittest discover -s tests`) y sube la rama. Si agregas o cambias textos de la interfaz, sigue la [guía de voz y tono](docs/guia-voz-y-tono.md).

   ```
   git add .
   git commit -m "feat: descripción breve del cambio"
   git push -u origin feat/nombre-de-la-tarea
   ```

4. Abre un pull request hacia `main` y escribe en la descripción `Closes #número-del-issue`.
5. Espera la revisión. Si piden cambios, corrígelos en la misma rama y haz push; el pull request se actualiza solo.
6. Cuando lo aprueben y se una a `main`, borra la rama. Para la siguiente tarea crea una rama nueva (no reutilices la anterior) y siempre después de hacer `git pull` en `main`.
