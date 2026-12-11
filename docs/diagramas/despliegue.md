# Diagrama de despliegue

Dónde corre cada parte de Ágora cuando está publicada (Issue #76, RNF-02). Los pasos para llegar aquí están en la [guía de despliegue](../despliegue.md).

```mermaid
flowchart LR
    DEV["Pull Request fusionado en main"]

    subgraph GITHUB["GitHub"]
        direction TB
        CI["GitHub Actions<br/>lint (ruff) y pruebas"]
        CD["Construir y publicar imagen<br/>(#132, #133)"]
        GHCR[("GHCR<br/>ghcr.io/divis-smith/agora")]
        SEC["Secreto RENDER_DEPLOY_HOOK"]
        CI --> CD --> GHCR
    end

    subgraph RENDER["Render"]
        direction TB
        HTTPS["HTTPS y WebSocket<br/>los entrega Render (#128)"]

        subgraph CONTENEDOR["Web Service: contenedor agora"]
            direction TB
            INICIO["scripts/iniciar_contenedor.py<br/>valida la configuración,<br/>crea la base o la migra"]
            GUNI["gunicorn · 1 worker gthread · 100 hilos<br/>puerto 5000 (PORT=5000)"]
            APP["Aplicación Flask + Flask-SocketIO<br/>/salud (#75)"]
            INICIO --> GUNI --> APP
        end

        DB[("/app/data<br/>agora.db (SQLite) y respaldos/<br/>disco de Render o efímero")]
        ENV["Variables del servicio<br/>SECRET_KEY · ADMIN_CORREO · ADMIN_PASSWORD · PORT"]
    end

    NAV["Navegador<br/>móvil o escritorio"]
    MON["Prueba de humo y monitoreo<br/>GET /salud (#119, #135)"]

    DEV --> CI
    CD -->|"Deploy Hook (#131)"| HTTPS
    SEC -.-> CD
    GHCR -->|"Render descarga la imagen"| CONTENEDOR
    NAV -->|"HTTPS y WebSocket"| HTTPS
    HTTPS --> GUNI
    APP -->|sqlite3| DB
    ENV -.->|"variables de entorno"| CONTENEDOR
    MON -->|"HTTPS"| HTTPS
```

## Cosas que tener en cuenta

- **Un solo proceso de la app.** Flask-SocketIO, en modo `threading`, guarda en memoria quién está conectado. Por eso gunicorn corre con un worker y muchos hilos. Para tener varios workers o varios servidores haría falta una cola de mensajes (por ejemplo Redis), y hoy no hay.
- **La base es un archivo.** SQLite vive en `/app/data`. En Render se conserva solo si el servicio tiene un disco montado ahí; sin disco, se recrea en cada arranque. Por eso solo puede haber una instancia de la app escribiendo en ella.
- **Lo que no está en la imagen:** la base, las imágenes subidas, los registros y el `.env` (`.dockerignore`). Por eso actualizar o recrear el contenedor no los borra.
- **En local con Docker** (camino A de la guía), la base, las imágenes y los registros van en los volúmenes `agora-datos`, `agora-imagenes` y `agora-logs`.
- **HTTPS:** lo entrega Render, con certificado, redirección de `http://` y WebSocket. La app lee `X-Forwarded-Proto` y marca la cookie de sesión como `Secure` (`SITIO_HTTPS`, #128). Si se usara otro servidor, iría un proxy inverso (ver la sección 8 de la guía).
- **Mientras no exista la imagen en GHCR (#133),** Render construye la imagen con el mismo `Dockerfile` desde el repositorio. El servicio está descrito en `render.yaml` (#129). El dibujo muestra cómo queda cuando estén #131 y #133.
