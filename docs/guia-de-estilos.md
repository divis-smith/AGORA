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
| `--exito` | Éxito o estado completado | `#6FCF6F` | `#1E7B34` |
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

Para añadir un color reutilizable, define su token y sus valores de tema en `base.css`. Las demás hojas deben consumirlo con `var(--nombre-del-token)`. `tests/test_tema.py` comprueba que no queden colores fijos fuera de las variables de tema y que todo token utilizado esté definido.

## Tipografía y tamaños

| Token | Fuente | Uso |
|---|---|---|
| `--fuente-body` | Nunito, sans-serif | Texto, controles y botones |
| `--fuente-display` | Georgia, serif | Títulos y encabezados destacados |

Nunito se carga desde Google Fonts en `base.html`; el navegador usa la alternativa genérica si la fuente no está disponible. Las hojas de página deben usar estos tokens en lugar de declarar otra familia.

Los tamaños aún se declaran en los componentes y las hojas de cada página; no son una escala de tokens. Referencias actuales:

| Selector | Tamaño habitual | Archivo de referencia |
|---|---:|---|
| `.btn-primary`, `.btn-secondary` | 10 px | `compartidos/base.css` |
| `.nav-item` | 11 px | `compartidos/base.css` |
| `.toast` | 12 px | `compartidos/base.css` |
| `.sidebar-logo` | 16 px | `compartidos/base.css` |
| `.campo` input, textarea y select | 13 px | `compartidos/componentes.css` |
| Etiquetas `.campo > label` | 10 px | `compartidos/componentes.css` |
| `.campo-hint`, `.campo-error` | 10 px | `compartidos/componentes.css` |
| `.btn-ver-contrasena` | 11 px | `compartidos/componentes.css` |
| `.modal-titulo`, `.vacio-titulo` | 13 px | `compartidos/componentes.css` |

Los tamaños pequeños de otros textos existentes no se corrigen en esta historia; su ajuste corresponde al Issue #140.

## Componentes y clases

| Componente | Clases principales | Hoja de estilos |
|---|---|---|
| Botón principal y secundario | `.btn-primary`, `.btn-secondary` | `compartidos/base.css` |
| Navegación lateral | `.sidebar`, `.sidebar-nav`, `.nav-item`, `.nav-icon` | `compartidos/base.css` y `compartidos/sidebar.css` |
| Mensaje temporal | `.toast-container`, `.toast`, `.toast--success`, `.toast--error`, `.toast--warning` | `compartidos/base.css` |
| Campo de formulario | `.campo`, `.campo-fila`, `.campo-hint`, `.campo-error` | `compartidos/componentes.css` |
| Modal | `.modal-overlay`, `.modal-box`, `.modal-header`, `.modal-titulo`, `.modal-cerrar`, `.modal-sub`, `.modal-footer` | `compartidos/componentes.css` |
| Estado vacío | `.vacio-wrap`, `.vacio-icono`, `.vacio-titulo`, `.vacio-sub`, `.vacio-accion` | `compartidos/componentes.css` |
| Foco de teclado | `:focus-visible` | `compartidos/base.css` |
| Apertura y cierre de modales | `data-abrir-modal`, `data-cerrar-modal` | `js/compartidos/interaccion.js` |
| Campo de contraseña con "Mostrar"/"Ocultar" | `.campo-contrasena`, `.btn-ver-contrasena` y `data-ver-contrasena` | `compartidos/componentes.css` y `js/compartidos/interaccion.js` (#111) |

Los componentes compartidos se estructuran igual en todas las páginas. Las hojas CSS de cada módulo conservan únicamente los estilos y la distribución propios de esa página; la apertura y el cierre de modales se delegan al archivo de interacción compartida (#139).

## Identidad visual

El logo son dos globos de diálogo, la conversación de «La plaza de tu universidad», con un birrete universitario recortado en el primero. Va en blanco `#FFFFFF` sobre `--fondo` oscuro `#0A0A0A`, y la borla del birrete usa `--aviso` `#CFB06F`. Es geométrico para que se lea igual a 16 px que a 512 px (#144).

| Archivo en `frontend/static/` | Uso |
|---|---|
| `img/logo.svg` | Logo y favicon de la pestaña; también va junto al nombre en el inicio de sesión y en el menú lateral (clase `.marca-logo`) |
| `img/icono-32.png` | Favicon para navegadores sin SVG |
| `img/icono-180.png` | Ícono de la pantalla de inicio en iPhone (`apple-touch-icon`) |
| `img/icono-192.png`, `img/icono-512.png` | Íconos de `manifest.json` para Android |
| `img/compartir.png` | Imagen de 1200 × 630 de la vista previa al compartir un enlace (Open Graph) |

Los PNG salen de `logo.svg`; los de la pantalla de inicio van sin esquinas redondeadas porque el sistema las recorta, y en los de Android la marca va reducida para quedar dentro del círculo que recorta el sistema. Si cambia el logo, hay que volver a exportarlos. El título de cada pestaña tiene el formato `<página> — Ágora`, y las etiquetas `description`, `theme-color` y Open Graph están en `compartidos/base.html`.

## Reglas para cambios

1. Define colores y familias tipográficas globales en `:root` de `compartidos/base.css` y sus variantes de tema en los selectores de tema existentes.
2. Usa los tokens con `var(...)`; no agregues valores de color o familias tipográficas duplicados a hojas de página.
3. Usa las clases de componente documentadas y deja en las hojas de cada módulo solo los estilos y la distribución específicos de esa página.
4. Si cambia un token o su significado, actualiza esta guía y verifica visualmente las pantallas que lo usan.
