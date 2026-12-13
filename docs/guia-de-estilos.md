# Guía de estilos de Ágora

Referencia de la paleta, la tipografía y los componentes visuales de la interfaz (Issue #138, RNF-01 y RNF-07). Los valores se definen en `frontend/static/css/compartidos/base.css`; las plantillas cargan ese archivo desde `frontend/templates/compartidos/base.html`.

## Temas y colores

El tema oscuro es el predeterminado. El tema claro reemplaza los mismos tokens y el tema automático aplica esos valores cuando el dispositivo está en modo claro. La selección se guarda desde **Ajustes → Apariencia** (#113).

| Token | Uso | Oscuro | Claro |
|---|---|---|---|
| `--fondo` | Fondo principal de página | `#0A0A0A` | `#F4F4F1` |
| `--panel` | Paneles y tarjetas | `#141414` | `#FFFFFF` |
| `--panel-alto` | Superficie elevada | `#1A1A1A` | `#ECECE8` |
| `--superficie` | Campos y superficies interiores | `#1E1E1E` | `#FFFFFF` |
| `--borde` | Separadores y bordes | `#2A2A2A` | `#DADAD5` |
| `--borde-fuerte` | Borde con más énfasis | `#444444` | `#ADADA8` |
| `--texto` | Texto principal | `#FFFFFF` | `#141414` |
| `--texto-suave` | Texto secundario | `#CCCCCC` | `#333333` |
| `--texto-dim` | Etiquetas y texto auxiliar | `#888888` | `#595959` |
| `--texto-tenue` | Texto de énfasis bajo | `#555555` | `#707070` |
| `--acento` | Acción principal | `#FFFFFF` | `#141414` |
| `--acento-txt` | Texto sobre el acento | `#0A0A0A` | `#FFFFFF` |

### Colores semánticos

Usa el token por función, no el código de color directamente. Los tonos de fondo y borde permiten acompañar los estados con texto legible.

| Token | Uso | Oscuro | Claro |
|---|---|---|---|
| `--peligro` | Error, eliminación o estado peligroso | `#CF6F6F` | `#B42318` |
| `--peligro-fondo` | Fondo de un estado peligroso | `#2E1A1A` | `#FDECEA` |
| `--peligro-borde` | Borde de un estado peligroso | `#3A1A1A` | `#F0B4AD` |
| `--peligro-fuerte` | Acción destructiva destacada | `#8B2020` | `#8B2020` |
| `--info-fuerte` | Fondo del contador de mensajes | `#1F5F8B` | `#1F5F8B` |
| `--texto-sobre-color` | Texto sobre `--peligro-fuerte` e `--info-fuerte` | `#FFFFFF` | `#FFFFFF` |
| `--exito` | Éxito o estado completado | `#6FCF6F` | `#1B7030` |
| `--exito-fondo` | Fondo de un estado exitoso | `#1A2E1A` | `#E6F4E9` |
| `--exito-borde` | Borde de un estado exitoso | `#1A3A1A` | `#9CCFA8` |
| `--aviso` | Aviso o estado pendiente | `#CFB06F` | `#855600` |
| `--aviso-fondo` | Fondo de un aviso | `#3A2E1A` | `#FFF3D6` |
| `--aviso-borde` | Borde de un aviso | `#7C6A4A` | `#E2C273` |
| `--info` | Información | `#7AB0D0` | `#1F5F8B` |
| `--info-fondo` | Fondo informativo | `#2A2A40` | `#E5EFF7` |
| `--info-borde` | Borde informativo | `#4A7A9B` | `#9BC0DC` |
| `--morado` | Acento secundario | `#A07AD0` | `#6B3FA0` |
| `--morado-borde` | Borde del acento secundario | `#7A4A9B` | `#C2A6E0` |

El porqué de cada color, el contraste de cada combinación y la revisión con daltonismo están en [paleta-de-color.md](paleta-de-color.md) (#157).

Para añadir un color reutilizable, define su token y sus valores de tema en `base.css`. Las demás hojas deben consumirlo con `var(--nombre-del-token)`. `tests/test_tema.py` comprueba que no queden colores fijos fuera de las variables de tema y que todo token utilizado esté definido.

## Tipografía y tamaños

Ágora usa una sola fuente, **Plus Jakarta Sans**, elegida por el equipo el 11/12/2026 (Issue #224, RNF-10). Se carga desde Google Fonts en `base.html` con los pesos 400, 500, 600, 700 y 800. Si no carga, el navegador usa la fuente del sistema (`system-ui`).

| Token | Fuente | Uso |
|---|---|---|
| `--fuente-body` | Plus Jakarta Sans, system-ui, sans-serif | Texto, controles y botones |
| `--fuente-display` | Plus Jakarta Sans, system-ui, sans-serif | Títulos (se deja el token para no tocar cada hoja) |

`button, input, select, textarea` heredan la fuente, porque el navegador les pone otra por defecto.

### Escala

| Antes | Ahora | Ejemplos |
|---:|---:|---|
| 7–8 px | 12 px | Etiquetas de categoría, contadores |
| 9–10 px | 13 px | Fechas, autores, ayuda de los campos |
| 11–12 px | 14 px | Texto de lectura, botones, menú |
| 13 px | 15 px | Campos de formulario, títulos de tarjeta |
| 14 px | 16 px | Subtítulos |
| 16 px | 18 px | Logo del menú |
| 18 px | 20 px | Títulos de sección grandes |
| 20 px | 24 px | Cifras destacadas |
| — | **26 px** | Título de cada página (`.feed-titulo`, `.page-titulo`, `.ad-header h1`…) |
| — | **30 px** | Título del detalle (publicación, pregunta, foro, evento y proyecto); 24 px en el celular |

Reglas que revisa `tests/test_tipografia.py`:

- Ningún texto mide menos de 12 px.
- Los botones miden al menos 14 px.
- Ningún texto se apaga con `opacity` por debajo de 0.85, porque pierde contraste: usa `--texto-dim`. Se exceptúan los botones desactivados o enviando (#140).
- `letter-spacing` va en `em`: 0.06em en las etiquetas en mayúsculas y 0 en lo demás.
- Las mayúsculas quedan solo en etiquetas cortas (categoría, tipo, estado, rol, encabezados de sección y de tabla). Botones, fechas, autores y títulos van en minúscula normal.

## Componentes y clases

| Componente | Clases principales | Hoja de estilos |
|---|---|---|
| Botón principal y secundario | `.btn-primary`, `.btn-secondary`: esquinas de 12 px, 14 px sin mayúsculas y al menos 42 px de alto | `compartidos/componentes.css` (#241) |
| Filtro en píldora (feed, foros y eventos) | `.filtro-btn`, `.cat-btn` y `.active` para el elegido: se rellena con `--texto`, sin el rojo de marca | `compartidos/componentes.css` (#241) |
| Píldora de categoría y de hashtag | `.pildora` junto a la clase propia del elemento (`.post-cat`, `.foro-cat-badge`…) y `.post-etiquetas a` para los hashtags; fondo `--acento-suave` y letra `--acento-texto` | `compartidos/componentes.css` (#241) |
| Marco de página | `.marco-pagina` (hasta 1180 px, `padding: 28px 36px 48px`) y `.titulo-pagina` (26 px sin mayúsculas) | `compartidos/componentes.css` (#241) |
| Navegación lateral | `.sidebar`, `.sidebar-nav`, `.nav-item`, `.nav-icon`; los íconos salen de `icono()` en `compartidos/iconos.html` | `compartidos/base.css` y `compartidos/sidebar.css` |
| Foto de una persona | `avatar(nombre, foto)`: la foto o, si no hay o no carga, la inicial | `compartidos/avatar.html`; el tamaño lo da la hoja de cada pantalla |
| Mensaje temporal | `.toast-container`, `.toast`, `.toast--success`, `.toast--error`, `.toast--warning` | `compartidos/base.css` |
| Aviso cuando falla una acción sin recargar | `enviarAccion(url, opciones)` hace el POST y, si falla, llama a `mostrarAviso(texto, categoria)`, que crea un `.toast` con `role="alert"`. Texto: «No se pudo completar la acción. Revisa tu conexión.» | `js/compartidos/interaccion.js` (#114) |
| Campo de formulario | `.campo`, `.campo-fila`, `.campo-hint`, `.campo-error` | `compartidos/componentes.css` |
| Modal | `.modal-overlay`, `.modal-box`, `.modal-header`, `.modal-titulo`, `.modal-cerrar`, `.modal-sub`, `.modal-footer` (en el celular queda fijo abajo, #142) | `compartidos/componentes.css` |
| Estado vacío | `.vacio-wrap`, `.vacio-icono`, `.vacio-titulo`, `.vacio-sub`, `.vacio-accion` | `compartidos/componentes.css` |
| Foco de teclado | `:focus-visible` | `compartidos/base.css` |
| Apertura y cierre de modales | `data-abrir-modal`, `data-cerrar-modal` | `js/compartidos/interaccion.js` |
| Campo de contraseña con "Mostrar"/"Ocultar" | `.campo-contrasena`, `.btn-ver-contrasena` y `data-ver-contrasena` | `compartidos/componentes.css` y `js/compartidos/interaccion.js` (#111) |
| Vista previa de la imagen elegida (miniatura 16:9, nombre y «Quitar imagen») | `data-validar-imagen` en el `<input type="file">`; el JavaScript arma `.imagen-previa`, `.imagen-previa-pie` y `.imagen-previa-quitar` | `compartidos/componentes.css` y `js/compartidos/interaccion.js` (#143) |
| Tabla que en el celular (640 px o menos) muestra cada fila como tarjeta | `.tabla-tarjetas` en la `<table>`, `data-etiqueta` con el encabezado en cada `<td>` y `.tabla-acciones` en la celda de botones | `compartidos/componentes.css` (#141) |

**Forma (#241).** Radios: 8 px en lo pequeño (botón de cerrar un modal), 12 px en botones y campos, 16 px en tarjetas y estados vacíos, 18 px en modales; las píldoras van redondas del todo. El ícono de un estado vacío va en un recuadro de 64 px con fondo `--acento-suave`.

Los componentes compartidos se estructuran igual en todas las páginas. Las hojas CSS de cada módulo conservan únicamente los estilos y la distribución propios de esa página; la apertura y el cierre de modales se delegan al archivo de interacción compartida (#139).

### Menú lateral

Queda fijo a la izquierda desde 900 px de ancho. Por debajo se guarda tras el botón «Menú» y el contenido usa todo el ancho (#82, #226).

- Las opciones se reparten el alto de la ventana, así que el menú no saca una segunda barra junto a la de la página. Si la ventana es muy baja, se desplaza sin barra y una sombra avisa que hay más opciones.
- Para agregar una opción, añade su ícono de línea en `compartidos/iconos.html`. No se usan símbolos ni emojis.
- Si cambias el límite de 900 px, cámbialo también en `menu-movil.js` y en `mensajes/chat.css`.

### Barras deslizantes

Se definen una sola vez, en `compartidos/base.css` (#225). Las hojas de módulo no las cambian.

- Riel `--panel`, barra `--borde-fuerte` y `--texto-dim` al pasar el cursor. Nunca el rojo.
- En el celular y en Firefox se usa la barra del sistema con los mismos colores.

## Formularios

Lo maneja `frontend/static/js/compartidos/formularios.js`, que se carga en todas las páginas (Issue #155):

| Atributo | Dónde va | Qué hace |
|---|---|---|
| `data-contar` | campo con `maxlength` | Muestra debajo «Quedan N caracteres». |
| `data-conservar="nombre"` | `<form>` | Guarda lo escrito al enviar. Si el servidor lo rechaza, al volver se rellena, se abre su modal y el error queda debajo del campo que nombra el mensaje. |
| `data-nombre-error="…"` | campo | Cómo lo llama el servidor cuando no coincide con la etiqueta (por ejemplo, «hora de fin»). |
| `data-error-requerido="…"` | campo obligatorio | Mensaje propio cuando queda vacío. Si no está, se usa «Completa «Etiqueta».». |

- La regla de un campo se escribe antes de que la persona se equivoque, con `.campo-hint` debajo del campo y enlazada con `aria-describedby` (por ejemplo, «Mínimo 8 caracteres.»).
- El error va en `.campo-error` debajo del campo, con `aria-invalid="true"`, y se queda hasta que el campo queda bien.
- Los avisos de error del servidor no desaparecen solos: tienen el botón «Cerrar».

## Identidad visual

El logo es la «A» de Ágora con un birrete universitario. El rojo va solo en la borla. Usa la paleta Piedra y rojo Univalle (#239, #240) y hay una versión para cada tema (#144):

| Tema | Trazo | Borla |
|---|---|---|
| Claro | `#1F1B17` | `#B3122C` |
| Oscuro | `#F3EFEA` | `#FF8592` |

| Archivo en `frontend/static/` | Uso |
|---|---|
| `img/logo.svg`, `img/logo-oscuro.svg` | Logo junto al nombre en el inicio de sesión y en el menú lateral. Se incluye con `compartidos/logo.html` y `base.css` muestra el del tema activo (`.marca-logo`) |
| `img/favicon.svg` | Favicon de la pestaña; cambia de color con el tema del sistema |
| `img/icono-32.png` | Favicon para navegadores sin SVG |
| `img/icono-180.png` | Ícono de la pantalla de inicio en iPhone (`apple-touch-icon`) |
| `img/icono-192.png`, `img/icono-512.png` | Íconos de `manifest.json` para Android |
| `img/compartir.png` | Imagen de 1200 × 630 de la vista previa al compartir un enlace (Open Graph) |

Los PNG usan la versión oscura sobre `#23201E`, el fondo oscuro de la paleta nueva. Los de la pantalla de inicio van sin esquinas redondeadas porque el sistema las recorta, y en los de Android la marca va reducida para quedar dentro de ese recorte. Si cambia el logo, hay que volver a exportarlos. El título de cada pestaña tiene el formato `<página> — Ágora`, y las etiquetas `description`, `theme-color` y Open Graph están en `compartidos/base.html`.

## Accesibilidad

Reglas que revisa `tests/test_estructura_accesible.py` (#145):

- Cada página tiene un solo `<main>` y un solo `<h1>`. El menú ya trae su `<nav>`.
- Un botón que solo muestra un ícono lleva `aria-label`. Si se activa y desactiva (votar, aplaudir), lleva también `aria-pressed`, y el script lo actualiza.
- Los íconos decorativos llevan `aria-hidden="true"`.
- Todo campo tiene un `<label for>` o, si no cabe, un `aria-label`. El texto de ejemplo no cuenta como etiqueta.
- Dentro de un enlace no van otros enlaces, botones ni formularios.
- Para que un lector de pantalla lea un aviso sin mover el foco, usa `anunciar(texto)` de `interaccion.js`. `mostrarAviso` y los mensajes del servidor ya se anuncian.
- Nada depende solo de pasar el mouse: lo que aparece con `:hover` también aparece con el teclado y se ve en el celular.

## Reglas para cambios

1. Define colores y familias tipográficas globales en `:root` de `compartidos/base.css` y sus variantes de tema en los selectores de tema existentes.
2. Usa los tokens con `var(...)`; no agregues valores de color o familias tipográficas duplicados a hojas de página.
3. Usa las clases de componente documentadas y deja en las hojas de cada módulo solo los estilos y la distribución específicos de esa página.
4. Si cambia un token o su significado, actualiza esta guía y verifica visualmente las pantallas que lo usan.
