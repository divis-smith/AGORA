# Diagrama de despliegue

Dónde corre cada parte de Ágora cuando está publicada (Issue #76, RNF-02). Los pasos para llegar aquí están en la [guía de despliegue](../despliegue.md).

```mermaid
flowchart LR
    NAV["Navegador<br/>móvil o escritorio"]

    subgraph SERVIDOR["Servidor Linux con Docker"]
        direction LR
        PROXY["Proxy inverso con HTTPS<br/>Caddy o Nginx (#128)<br/>puertos 80 y 443"]

        subgraph CONTENEDOR["Contenedor agora (Dockerfile, docker-compose.yml)"]
            direction TB
            INICIO["scripts/iniciar_contenedor.py<br/>valida la configuración,<br/>crea la base o la migra"]
            GUNI["gunicorn · 1 worker gthread · 100 hilos<br/>puerto 5000 (#115)"]
            APP["Aplicación Flask + Flask-SocketIO<br/>backend.aplicacion:app<br/>/salud (#75)"]
            INICIO --> GUNI --> APP
        end

        subgraph VOLUMENES["Volúmenes de Docker"]
            direction TB
            DB[("agora-datos → /app/data<br/>agora.db (SQLite)<br/>respaldos/ (#74)")]
            UP[("agora-imagenes →<br/>/app/frontend/static/uploads<br/>imágenes subidas")]
            LOG[("agora-logs → /app/logs<br/>agora.log, rota cada 1 MB (#118)")]
        end

        ENV["Archivo .env<br/>SECRET_KEY · ADMIN_CORREO · ADMIN_PASSWORD · LOG_LEVEL<br/>fijas en el compose: AGORA_ENTORNO=produccion,<br/>DATABASE_PATH=/app/data/agora.db, FLASK_DEBUG=0"]
    end

    MON["Monitoreo y prueba de humo<br/>GET /salud (#119, #135)"]

    NAV -->|"HTTPS"| PROXY
    NAV <-->|"WebSocket (Socket.IO)"| PROXY
    PROXY -->|"HTTP y WebSocket<br/>reenvía Host, Upgrade y Connection"| GUNI
    APP -->|sqlite3| DB
    APP -->|"guarda y sirve"| UP
    APP -->|logging| LOG
    ENV -.->|"variables de entorno"| CONTENEDOR
    MON -->|"HTTPS"| PROXY
```

## Cosas que tener en cuenta

- **Un solo proceso de la app.** Flask-SocketIO, en modo `threading`, guarda en memoria quién está conectado. Por eso gunicorn corre con un worker y muchos hilos. Para tener varios workers o varios servidores haría falta una cola de mensajes (por ejemplo Redis), y hoy no hay.
- **La base es un archivo.** SQLite vive en el volumen `agora-datos`, junto con sus respaldos. Por eso solo puede haber un contenedor de la app escribiendo en ella.
- **Lo que no está en la imagen:** la base, las imágenes subidas, los registros y el `.env` (`.dockerignore`). Por eso actualizar o recrear el contenedor no los borra.
- **Sin Docker** (camino B de la guía), el dibujo es el mismo: el contenedor pasa a ser un proceso de gunicorn y los volúmenes, las carpetas `data/`, `frontend/static/uploads/` y `logs/` del proyecto.
- El proxy inverso y el dominio están pendientes de la decisión del PO (#128, #129). Si la plataforma ya entrega HTTPS, ese recuadro lo pone la plataforma.
