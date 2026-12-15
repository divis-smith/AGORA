# Revisión en el celular (375 px)

Recorrido de todas las pantallas a 375 × 667 px, al cierre del rediseño (Issue #142, RNF-01 y RNF-10).

- **Fecha:** 2026-12-12, sobre `main` en `526bb4b`.
- **Navegadores:** Edge y Brave, emulando un celular con pantalla táctil. Falta probarlo en un teléfono real; la compatibilidad entre navegadores es de #146.
- **Datos:** los de demostración, más textos difíciles: títulos de 120 caracteres con una palabra de 50 letras, un enlace largo sin espacios y una tecnología de nombre largo.
- **Qué se buscó:** desplazamiento horizontal, elementos fuera de la pantalla, botones tapados por su contenedor y texto cortado.

## Resultado

Todas las pantallas pasan. «Corregida» indica que falló en el recorrido y se arregló en #142.

| Pantalla | Resultado | Qué fallaba |
|---|---|---|
| Inicio de sesión | Pasa | |
| Registro | Pasa | |
| Inicio (feed) | Pasa | |
| Nueva publicación | Corregida | Había que desplazarse para encontrar «Publicar» |
| Detalle de publicación | Corregida | Una palabra larga en el título ensanchaba la página 105 px |
| Editar publicación | Pasa | |
| Publicaciones de un hashtag | Pasa | |
| Explorar | Corregida | Las tarjetas de personas se salían 95 px y la descripción del foro se cortaba |
| Explorar: resultados | Corregida | La línea de datos de cada resultado se salía 50 px |
| Tendencias | Pasa | |
| Foros | Corregida | La descripción de cada foro se cortaba |
| Foro | Corregida | Una palabra larga en una pregunta ensanchaba la página 86 px |
| Nueva pregunta | Corregida | Se ensanchaba junto con el foro |
| Pregunta | Corregida | Una palabra larga en el título ensanchaba la página 238 px |
| Portafolio | Pasa | |
| Nuevo proyecto | Corregida | Había que desplazarse para encontrar «Publicar proyecto» |
| Proyecto | Corregida | «Editar proyecto» quedaba fuera de la pantalla |
| Editar proyecto | Pasa | |
| Eventos | Pasa | |
| Nuevo evento | Corregida | Había que desplazarse para encontrar el botón de crear |
| Evento | Pasa | Se redujo el título a 24 px, como en los demás detalles |
| Editar evento | Pasa | |
| Participantes | Pasa | |
| Mi perfil | Corregida | La lista se salía 446 px con los datos de demostración (912 con textos largos) |
| Perfil de otra persona | Corregida | Las cifras se salían 32 px y los títulos se cortaban |
| Seguidores y siguiendo | Pasa | |
| Guardados | Pasa | |
| Notificaciones | Pasa | |
| Mensajes | Pasa | |
| Chat | Corregida | «Enviar mensaje» quedaba 34 px por debajo de la pantalla |
| Ajustes | Pasa | |
| Ayuda | Pasa | |
| Mis reportes | Pasa | |
| Moderación | Corregida | «Suspender autor» se cortaba en pantallas de 360 px |
| Administración: panel, usuarios, foros, estadísticas y solicitudes de soporte | Pasa | |
| Página no encontrada | Pasa | |
| Página de presentación (`/`) | Corregida | El botón de tema medía 40 px de ancho; quedó en 44 px (#281) |

## Página de presentación (#281)

Revisada el 2026-12-14 en Edge y Brave, con los datos de demostración, en los dos temas, a 320, 360, 375, 414, 640, 768 y 1280 px de ancho.

- **Celular:** sin desplazamiento horizontal en ningún ancho. Los enlaces de la cabecera bajan a otra fila en vez de esconderse. Todo lo que se toca mide al menos 44 × 44 px: el botón de tema medía 40 px de ancho por debajo de 640 px y se corrigió sin cambiar el número de filas de la cabecera.
- **Teclado:** los 19 elementos que reciben el foco lo muestran, en el orden de lectura. Las preguntas frecuentes se abren con Enter y el botón de tema cambia el tema con Enter.
- **Accesibilidad:** un solo título principal y los demás en orden; axe no encontró problemas (reglas WCAG 2 A y AA y buenas prácticas) en ningún ancho ni tema.
- **Temas:** los colores salen de las variables de la paleta, cuyo contraste ya está probado en los dos temas (#140, #157).

## Chat y formularios

- **Chat:** la altura usa `100dvh` y descuenta los 48 px de la barra del menú. El campo y el botón se ven a 667 px y también a 360 px de alto, que simulan el teclado abierto.
- **Ventanas con formulario:** los botones quedan fijos abajo mientras el contenido se desplaza.
- **Páginas con formulario** (registro, editar y Ajustes): el botón va al final de la página y se llega desplazándose.

## Lo que se recorta a propósito

- El último mensaje en la lista de conversaciones y la biografía en seguidores y siguiendo se resumen en una línea con «…».
- Los títulos del feed muestran dos líneas. El texto completo está en la publicación.
