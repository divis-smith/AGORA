# Arquitectura y paquetes

Es una aplicación web en Python con Flask, sin base de datos externa (SQLite en `data/agora.db`), con mensajería en tiempo real por Socket.IO. El navegador recibe páginas HTML generadas con Jinja2 y archivos estáticos (CSS y JS) organizados por módulo.

## Por qué Flask y no FastAPI

Decisión del equipo de desarrollo (#159, cerrada el 2026-12-10): **Ágora sigue en Flask 3.1 con Flask-SocketIO**. No se migra a FastAPI.

> No se le consultó al profe. El punto 29 de la checklist del curso pregunta si la app está en FastAPI, así que puede contar como NO en la exposición. El equipo aceptó ese riesgo.

- **Encaja con lo que es Ágora.** Las páginas se generan en el servidor con Jinja2 (casi 40 plantillas). Flask trae las piezas que usa la app: sesión firmada, `flash`, `url_for` y Blueprints. Flask-SocketIO da el chat y las notificaciones en tiempo real sobre la misma sesión. FastAPI rinde mejor en APIs JSON asíncronas, y Ágora casi no tiene: sus pocas respuestas JSON son para `fetch` desde sus propias páginas.
- **Cumple los requerimientos.** RNF-05 pide agregar módulos sin tocar el núcleo, y eso lo dan los Blueprints (un módulo por carpeta en `rutas/`, `servicios/` y `nucleo/`). Ningún requerimiento pide un framework en particular.
- **Migrar costaría todo lo hecho.** Habría que reescribir unas 70 rutas y eventos de Socket.IO, la sesión, la protección CSRF (#38), la validación de la configuración (#39), el servidor de producción (#115) y más de 500 pruebas que usan el `test_client` de Flask. También chocaría con todos los PR abiertos. En el último sprint, ese riesgo no deja ninguna mejora visible para el usuario.
- **La arquitectura no depende del framework.** Las consultas y reglas están en `servicios/` y no importan Flask. Si algún día hiciera falta una API pública, se podría exponer esa capa sin reescribirla.

```mermaid
flowchart TB
    B[Navegador: móvil o escritorio]

    subgraph FRONT[frontend/]
        direction LR
        TPL[templates/<br/>una carpeta por módulo<br/>+ compartidos/base.html]
        STA[static/<br/>css y js por módulo<br/>+ css/compartidos/base.css<br/>tokens, menú y tipografía<br/>+ css/compartidos/componentes.css<br/>modales, campos y estados vacíos<br/>+ js/compartidos/interaccion.js<br/>apertura y cierre delegados<br/>+ uploads/ de imágenes]
    end

    subgraph BACK[backend/ · Flask]
        direction TB
        APP[aplicacion.py · app.py<br/>crea la app y registra los Blueprints]
        subgraph RUT[rutas/ · capa HTTP]
            direction LR
            R1[autenticacion · ajustes]
            R2[publicaciones · portafolio]
            R3[foros · eventos]
            R4[social · mensajes]
            R5[moderacion · salud · decoradores]
        end
        subgraph SER[servicios/ · consultas y reglas]
            direction LR
            S1[cuentas · publicaciones]
            S2[portafolio · foros · eventos]
            S3[social · mensajes · moderacion · salud]
        end
        subgraph NUC[nucleo/ · utilidades compartidas]
            direction LR
            N1[base_datos · configuracion]
            N2[imagenes · utilidades]
        end
        RT[tiempo_real.py<br/>eventos de Socket.IO]
    end

    DB[(SQLite<br/>29 tablas)]

    B -->|HTTP| APP
    B <-->|WebSocket| RT
    APP --> RUT
    RUT --> SER
    SER --> NUC
    NUC -->|sqlite3| DB
    RUT -->|render_template| TPL
    TPL --> STA
    RUT --> RT
```

## Cosas que tener en cuenta
- Cada módulo funcional tiene un Blueprint en `backend/rutas/`, un servicio en `backend/servicios/` (con las consultas SQL) y su carpeta en `frontend/templates/` y `frontend/static/`. Así se agrega un módulo sin tocar el núcleo (RNF-05).
- `/` muestra la página de presentación (`templates/publico/inicio.html`) a quien no tiene sesión y lleva al feed a quien sí. Su cabecera es solo de esa página: no usa el menú de la app (#277). Las cifras (#278) y la vista previa (`servicios/vista_previa.py`, #280) salen de la base; esas consultas no leen el nombre de ningún estudiante y, si una falla, solo se oculta esa parte.
- El menú lateral se define una sola vez en `frontend/static/css/compartidos/base.css`; las hojas de cada página solo contienen sus propios estilos y reglas de distribución.
- `frontend/static/css/compartidos/componentes.css` es la fuente de estilos de modales, campos y estados vacíos. `frontend/static/js/compartidos/interaccion.js` centraliza abrirlos y cerrarlos con Cancelar, clic fuera o Escape.
- Los colores viven solo como variables en `:root` de `compartidos/base.css`. `:root[data-tema="claro"]` y `:root[data-tema="automatico"]` (con `prefers-color-scheme: light`) cambian esos valores. `static/js/compartidos/tema.js` se carga en el `<head>` antes de los estilos, lee la elección guardada en `localStorage` y pone `data-tema` en `<html>`; si no hay elección, queda el tema oscuro (#113).
- Las familias tipográficas se definen como `--fuente-body` y `--fuente-display` en el mismo archivo. La paleta, las clases de componentes y sus tamaños actuales están descritos en [`docs/guia-de-estilos.md`](../guia-de-estilos.md) (#138).
- En ventanas de menos de 900 px, el menú compartido se abre como cajón superpuesto; desde ese ancho queda fijo a la izquierda (#226).
- Protección CSRF (`nucleo/csrf.py`): cada sesión tiene un token. Los formularios POST lo mandan en un campo oculto y los `fetch` en la cabecera `X-CSRFToken` (`static/js/compartidos/csrf.js`); antes de cada petición que cambia datos se compara con el de la sesión. Socket.IO solo acepta conexiones del mismo sitio. Cerrar sesión (`/logout`) también es POST con token.
- Socket.IO (`tiempo_real.py`) rechaza a quien no tiene una sesión activa. Los avisos de «está escribiendo» usan el usuario de la sesión, no el que manda el navegador, y solo llegan entre participantes de la conversación (#285).
- Estado «en línea» (#316): todas las páginas con menú se conectan a Socket.IO, así que una persona está en línea si su sala `user_<id>` tiene a alguien. El chat pregunta con `ver_presencia`, y el servidor solo responde a quien participa en la conversación.
- La base guarda las fechas en UTC. Las páginas las muestran en hora de Colombia con los filtros `fecha_colombia` y `hora_colombia` (`nucleo/utilidades.py`, #316).
- Los enlaces de repositorio y demo de proyectos se validan en `rutas/portafolio.py` y el filtro `url_http_valida` del núcleo oculta los esquemas no permitidos, incluso en proyectos guardados antes de la validación (#80).
- `nucleo/cabeceras.py` agrega `Content-Security-Policy` a todas las respuestas: solo corren los scripts de `static/js` y el de Socket.IO. Las plantillas no pueden llevar `<script>` con código, `style="..."` ni `onclick="..."`; un recurso de otro sitio se agrega a `POLITICA_CONTENIDO` (#290).
- La configuración viene de variables de entorno (`AGORA_ENTORNO`, `SECRET_KEY`, `DATABASE_PATH`, `FLASK_DEBUG`, `LOG_LEVEL`, `SITIO_HTTPS`, `ORIGENES_PERMITIDOS`); si existe un `.env` en la raíz, `nucleo/configuracion.py` lo carga sin pisar las variables ya definidas (#117). Con `AGORA_ENTORNO=produccion`, `nucleo/configuracion.py` detiene el arranque si `SECRET_KEY` no es segura o si `FLASK_DEBUG` está activo.
- Las imágenes subidas se validan, se vuelven a codificar con Pillow y se guardan en `frontend/static/uploads/` (que Git ignora).
- Los roles son estudiante, moderador y administrador (columna `usuarios.rol`). Cada cambio de rol hecho por un administrador queda en `cambios_rol` (#288). `before_request` expulsa las sesiones de cuentas suspendidas, las que ya se cerraron y las que se abrieron con una contraseña anterior (`servicios/sesiones.py`, #284).
- `nucleo/origen.py` dice de dónde viene un intento de entrar o un registro: del navegador donde ya se entró con esa cuenta (cookie firmada `agora_equipo`, 180 días) o de la red (la IP resumida con la clave del sitio). Detrás de un proxy lee `X-Forwarded-For` de derecha a izquierda y salta las IP internas y las de Cloudflare (#289).
- `/terminos` y `/privacidad` (`rutas/legal.py`) son públicas. El registro exige aceptarlas y el servidor también lo revisa; `servicios/terminos.py` tiene la versión vigente, que se sube cada vez que cambian los textos (#283).
- Los tests (`tests/`) y el workflow de CI (`.github/workflows/tests.yml`) corren con `unittest`.
- `nucleo/registro.py` agrega a `app.logger` el archivo `logs/agora.log`, que rota cada 1 MB y guarda 5 anteriores; los errores no manejados quedan con fecha, hora y traza (#118).
- `nucleo/errores.py` muestra las páginas de 404 y 500 (`templates/errores/`), o JSON si la petición es del JavaScript. Las rutas nunca muestran el texto de una excepción inesperada: avisan con un mensaje genérico y la guardan con `current_app.logger.exception` (#81).
