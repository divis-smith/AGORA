# Del boceto al prototipo

Qué cambió entre el boceto inicial de las pantallas y la aplicación actual, y por qué (Issue #158, RNF-07).

## El boceto inicial

El boceto es del curso Desarrollo de Software I y está en [`docs/legacy/Diagramas_ICONIX.drawio`](../legacy/Diagramas_ICONIX.drawio), en las páginas de pantallas (01 a 12). Los CSS del prototipo lo citan: `login.css` y `registro.css` («detalle del draw.io») y `feed.css` («Layout fiel al draw.io»).

Las cinco pantallas exportadas de ese archivo, sin retocar:

| Pantalla | Página del .drawio | Imagen |
|---|---|---|
| Inicio de sesión | `01 — Login` | [bocetos/01-login.png](bocetos/01-login.png) |
| Registro | `1.1 — Registro` | [bocetos/01-1-registro.png](bocetos/01-1-registro.png) |
| Feed | `02 — Feed` | [bocetos/02-feed.png](bocetos/02-feed.png) |
| Foros | `2.3 — Foros` | [bocetos/02-3-foros.png](bocetos/02-3-foros.png) |
| Eventos | `7 — Eventos` | [bocetos/07-eventos.png](bocetos/07-eventos.png) |

Las flechas rojas con números son del boceto original: indican a qué página del `.drawio` lleva cada botón.

![Boceto: inicio de sesión](bocetos/01-login.png)
![Boceto: registro](bocetos/01-1-registro.png)
![Boceto: feed](bocetos/02-feed.png)
![Boceto: foros](bocetos/02-3-foros.png)
![Boceto: eventos](bocetos/07-eventos.png)

Cómo se exportaron: abrir el `.drawio` en [diagrams.net](https://app.diagrams.net) o en draw.io de escritorio, ir a la página, *Archivo → Exportar como → PNG*, con «Página actual» y zoom al 100 %. Desde la terminal: `draw.io --export --format png --page-index <N> --output <archivo> docs/legacy/Diagramas_ICONIX.drawio` (páginas 2, 3, 4, 5 y 32).

## Cambios

| Pantalla | En el boceto | En el prototipo | Por qué | Evidencia |
|---|---|---|---|---|
| Menú lateral (todas) | Feed, Explorar, Foros, Portafolio, Perfil, Ajustes, Eventos, Notificaciones y Mensajería (`02 — Feed`). | Además, Tendencias, Mis Reportes y Ayuda, y Moderación solo para moderadores y administradores. El mismo menú en todas las pantallas. | Cada función nueva tiene que poder encontrarse desde el menú: el estado de los reportes (RF-33), las tendencias (RF-21) y la ayuda (RF-25). | PR #48 (Mis Reportes, #26), PR #166 (Tendencias, #102), PR #167 (menú consistente, #83) |
| Eventos | Pestañas TODOS, PRÓXIMOS y MIS INSCRIPCIONES, y fechas fijas («15 Jun 2026») (`7 — Eventos`). | Las pestañas cambiaron por filtros por categoría («+ Crear evento» sigue igual). Los eventos de demostración se crean con fechas relativas al día en que se crea la base. | Con fechas fijas, la demo dejaba de mostrar eventos en cuanto pasaba junio de 2026: la lista salía vacía. | PR #59 (#29), commit `b44ff90` |
| Foros | Tarjetas con «2.4k posts», sin filtros (`2.3 — Foros`). | Filtro por categoría (Todos, Matemáticas…), ícono por categoría y contador de **preguntas**. | En un foro se publican preguntas, no posts (RF-15 a RF-17). El filtro no funcionaba y se corrigió. | PR #63 (#41), `features/filtro-categorias-foros.feature` |
| Feed | Publicaciones solo de texto, con una reacción distinta por tipo (👏, 💀, 🙌, ⭐) (`02 — Feed`). | Publicaciones con imagen (JPG, PNG o WebP de hasta 2 MB, validadas y recodificadas), y Guardar para leer después. | La imagen apareció en el primer prototipo. Se validan en el servidor por seguridad (RNF-03). Guardar viene de RF-45. | Primer commit `0edfb2a` (`backend/nucleo/imagenes.py`), PR #162 (#92) |
| Ayuda | Preguntas frecuentes (`06 — Ayuda & Soporte`). | Además, un formulario de solicitud de soporte. Las respuestas se corrigieron para que solo describan lo que existe. | RF-25 pide un canal de contacto. La ayuda explicaba funciones que no había (hashtags) y botones con otro nombre. | PR #179 (#95), PR #195 (#156) |
| Página de presentación | No existía: la primera pantalla era el inicio de sesión (`01 — Login`). | `/` presenta Ágora a quien no tiene sesión, con cabecera propia (Qué es, Cómo funciona, Preguntas) y los botones para entrar o registrarse. | Quien llegaba por primera vez no podía saber qué es Ágora antes de crear una cuenta. | Issue #277, `features/pagina-presentacion.feature` |
| Inicio de sesión | Cifras «12k estudiantes, 340 foros, 89k posts» y la frase de tendencia (`01 — Login`). | Cifras reales: cuentas activas, foros y publicaciones vigentes. La tendencia es una tarjeta de ejemplo desde #242. | Las cifras que Ágora muestra de sí misma deben ser verdad. | Issue #112 |
