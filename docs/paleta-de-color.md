# Paleta de color de Ágora

Qué colores usa Ágora, dónde y por qué, cuánto contraste tiene cada texto y cómo se distinguen los estados sin depender del color (Issue #157, RNF-11). Los valores viven en `frontend/static/css/compartidos/base.css` (#138) y se eligen en **Ajustes → Apariencia** (#113). `tests/test_paleta.py` comprueba esta página contra el CSS.

## El esquema: monocromático con acentos de estado

Ágora es una plaza académica: lo importante es lo que escriben los estudiantes, no la decoración. Por eso la base es una escala de grises (esquema **monocromático**) y el color se reserva para decir algo: un error, un éxito, un aviso, una categoría.

- **Teoría del color.** Una sola familia de grises da unidad y deja que la jerarquía salga del valor (claro u oscuro) y no del tono. Los acentos están repartidos en la rueda (rojo, verde, ámbar, azul, morado) para que dos estados nunca se confundan entre sí, y todos tienen la misma saturación moderada: ninguno grita más que el contenido.
- **Psicología del color.** Cada acento se usa con el significado que la gente ya conoce: rojo para peligro y error, verde para éxito, ámbar para «espera, revisa», azul para información y lo académico, morado para lo personal (bienestar, recursos).
- **Dos temas, los mismos nombres.** El tema oscuro es el predeterminado: cansa menos la vista en las sesiones largas de estudio. El claro invierte la escala de grises y oscurece cada acento para que siga cumpliendo el contraste sobre fondo blanco.
- **Nunca solo color.** Todo estado lleva también un texto o un ícono (ver «El estado no depende solo del color»).

## Grises: la base

| Variable | Oscuro | Claro | Dónde se usa | Por qué |
|---|---|---|---|---|
| `--fondo` | `#0A0A0A` | `#F4F4F1` | Fondo de todas las páginas | Casi negro y no negro puro, para que el blanco no vibre. En claro, un blanco cálido que no deslumbra. |
| `--panel` | `#141414` | `#FFFFFF` | Tarjetas, modales, avisos | Un escalón por encima del fondo: separa sin necesidad de bordes gruesos. |
| `--panel-alto` | `#1A1A1A` | `#ECECE8` | Superficies elevadas, filas al pasar el cursor | Segundo escalón de profundidad. |
| `--superficie` | `#1E1E1E` | `#FFFFFF` | Campos de formulario, elemento activo del menú | Hace evidente dónde se puede escribir. |
| `--borde` | `#2A2A2A` | `#DADAD5` | Separadores, avatares con inicial | Divide sin competir con el texto. |
| `--borde-fuerte` | `#444444` | `#ADADA8` | Bordes con más énfasis, botones secundarios al pasar el cursor | Marca lo interactivo. |
| `--texto` | `#FFFFFF` | `#141414` | Títulos y texto principal | Máximo contraste para lo que más se lee. |
| `--texto-suave` | `#CCCCCC` | `#333333` | Cuerpo de publicaciones y comentarios, etiqueta del rol | Un poco más suave para bloques largos, sin perder legibilidad. |
| `--texto-dim` | `#888888` | `#595959` | Fechas, etiquetas, ayuda de los campos | Información de apoyo: se ve, pero no distrae. Es el gris más claro que aún cumple 4.5 : 1. |
| `--texto-tenue` | `#555555` | `#707070` | Hoy ninguna hoja lo usa; queda para detalles decorativos | No sirve para texto que haya que leer: no cumple 4.5 : 1 en el tema oscuro. La clase `.u-texto-tenue` usa `--texto-dim` por eso. |
| `--acento` | `#FFFFFF` | `#141414` | Botón principal | En un esquema monocromático, el acento es el extremo de la escala: el botón principal es lo más claro (u oscuro) de la pantalla. |
| `--acento-txt` | `#0A0A0A` | `#FFFFFF` | Texto sobre el botón principal | El opuesto del acento. |

## Acentos de estado

Cada estado tiene su color de texto, un fondo muy oscuro (o muy claro) del mismo tono y un borde intermedio.

| Variable | Oscuro | Claro | Dónde se usa | Por qué |
|---|---|---|---|---|
| `--peligro` | `#CF6F6F` | `#B42318` | Errores, «Eliminar», «Salir» al pasar el cursor | Rojo: alerta y pérdida. Desaturado en oscuro para que no canse. |
| `--peligro-fondo` | `#2E1A1A` | `#FDECEA` | Fondo de acciones de peligro | El mismo rojo, apenas insinuado. |
| `--peligro-borde` | `#3A1A1A` | `#F0B4AD` | Borde de acciones de peligro | |
| `--peligro-fuerte` | `#8B2020` | `#8B2020` | Botón que confirma una eliminación, contador de notificaciones | Rojo intenso para lo que no se deshace; igual en los dos temas. |
| `--exito` | `#6FCF6F` | `#1E7B34` | Avisos de éxito, «Inscrito», estado «resuelto», rol moderador | Verde: listo, todo bien. |
| `--exito-fondo` | `#1A2E1A` | `#E6F4E9` | Fondo de «Inscrito» y del rol moderador | |
| `--exito-borde` | `#1A3A1A` | `#9CCFA8` | Borde de estados de éxito | |
| `--aviso` | `#CFB06F` | `#855600` | Estado «en revisión», tipo «duda», aplausos | Ámbar: algo pendiente o que merece atención, sin ser error. |
| `--aviso-fondo` | `#3A2E1A` | `#FFF3D6` | Fondo de avisos | |
| `--aviso-borde` | `#7C6A4A` | `#E2C273` | Borde de avisos | |
| `--info` | `#7AB0D0` | `#1F5F8B` | Categoría académica, tipo «pregunta», editar | Azul: calma, confianza y lo académico. |
| `--info-fondo` | `#2A2A40` | `#E5EFF7` | Fondo informativo | |
| `--info-borde` | `#4A7A9B` | `#9BC0DC` | Borde informativo | |
| `--info-fuerte` | `#1F5F8B` | `#1F5F8B` | Contador de mensajes nuevos | Azul oscuro que sostiene texto blanco en los dos temas. |
| `--morado` | `#A07AD0` | `#6B3FA0` | Categoría bienestar, tipo «recurso» | Morado: lo personal y lo creativo; se distingue del azul académico. |
| `--morado-borde` | `#7A4A9B` | `#C2A6E0` | Borde del acento morado | |
| `--texto-sobre-color` | `#FFFFFF` | `#FFFFFF` | Texto sobre `--peligro-fuerte` e `--info-fuerte` | En el tema claro `--texto` es casi negro y no se leería sobre rojo o azul fuerte. |

## Contraste medido

Razón de contraste según WCAG 2.1 (mínimo 4.5 : 1 para texto normal). Se calcula con los valores de `base.css`; `tests/test_paleta.py` repite el cálculo en cada PR.

| Combinación | Dónde | Oscuro | Claro |
|---|---|---|---|
| `--texto` sobre `--fondo` | Texto de las páginas | 19.80 | 16.72 |
| `--texto` sobre `--panel` | Tarjetas, modales y avisos | 18.42 | 18.42 |
| `--texto` sobre `--panel-alto` | Superficies elevadas | 17.40 | 15.55 |
| `--texto` sobre `--superficie` | Campos y menú activo | 16.67 | 18.42 |
| `--texto` sobre `--borde` | Avatares con inicial | 14.35 | 13.13 |
| `--texto-suave` sobre `--panel` | Cuerpo de publicaciones y comentarios | 11.47 | 12.63 |
| `--texto-suave` sobre `--borde` | Etiqueta del rol en el perfil | 8.94 | 9.01 |
| `--texto-dim` sobre `--fondo` | Fechas, etiquetas y textos de apoyo | 5.58 | 6.36 |
| `--texto-dim` sobre `--panel` | Fechas, etiquetas y textos de apoyo | 5.20 | 7.00 |
| `--texto-dim` sobre `--panel-alto` | Textos de apoyo en superficies elevadas | 4.91 | 5.91 |
| `--texto-dim` sobre `--superficie` | Ayuda de los campos | 4.70 | 7.00 |
| `--acento-txt` sobre `--acento` | Botón principal | 19.80 | 18.42 |
| `--peligro` sobre `--panel` | Errores y acciones de eliminar | 5.40 | 6.57 |
| `--peligro` sobre `--superficie` | «Salir» al pasar el cursor | 4.89 | 6.57 |
| `--peligro` sobre `--peligro-fondo` | Cancelar inscripción, salir del menú | 4.81 | 5.75 |
| `--exito` sobre `--panel` | Mensajes de éxito y estado «resuelto» | 9.50 | 5.33 |
| `--exito` sobre `--exito-fondo` | «Inscrito», rol moderador | 7.47 | 4.69 |
| `--aviso` sobre `--panel` | Estado «en revisión», tipo «duda» | 8.85 | 6.31 |
| `--aviso` sobre `--aviso-fondo` | Fondo de aviso | 6.37 | 5.72 |
| `--info` sobre `--panel` | Categoría académica, tipo «pregunta» | 7.85 | 6.84 |
| `--info` sobre `--info-fondo` | Botón editar al pasar el cursor | 5.95 | 5.87 |
| `--morado` sobre `--panel` | Categoría bienestar, tipo «recurso» | 5.43 | 7.38 |
| `--texto-sobre-color` sobre `--peligro-fuerte` | Botón de eliminar, contador de notificaciones | 9.03 | 9.03 |
| `--texto-sobre-color` sobre `--info-fuerte` | Contador de mensajes | 6.84 | 6.84 |

**Excepción:** `--borde` sobre `--superficie` (1.16 en oscuro, 1.40 en claro) solo se usa en las comillas decorativas de la pantalla de inicio de sesión (`.deco-cita::before`). No es texto que haya que leer, y WCAG 1.4.3 no exige contraste a la decoración.

### Lo que se corrigió

Al medir aparecieron tres combinaciones por debajo de 4.5 : 1, y quedaron corregidas en este mismo issue:

| Dónde | Antes | Ahora |
|---|---|---|
| Contadores del menú y de la lista de mensajes | `--texto` sobre `--peligro` o `--info`: 3.41 en oscuro, 2.80 en claro (y 2.3 el azul) | `--texto-sobre-color` sobre `--peligro-fuerte` (9.03) o `--info-fuerte` (6.84) |
| Botón que confirma una eliminación en el tema claro | `--texto` (casi negro) sobre `--peligro-fuerte`: 2.04 | `--texto-sobre-color` (blanco): 9.03 |
| Etiqueta del rol en el perfil, tema oscuro | `--texto-dim` sobre `--borde`: 4.05 | `--texto-suave`: 8.94 |

## El estado no depende solo del color

Se revisó con la simulación de daltonismo de Chrome (DevTools → Rendering → *Emulate vision deficiencies*): deuteranopía y protanopía (no distinguen bien rojo y verde) y acromatopsia (sin color). Las capturas están en `docs/diseno/daltonismo/`.

| Estado | Cómo se distingue sin color |
|---|---|
| Avisos de éxito y error | Antes solo cambiaba el color del borde. Ahora cada aviso empieza con su ícono: ✓ éxito, ⚠ error, ! advertencia. Además, el de error tiene el botón «Cerrar» y no desaparece solo (#155). |
| Estados de reportes (Mis reportes) | Se escriben: «enviado», «en revisión», «resuelto», «descartado». |
| Categorías de eventos y tipos de foro | Se escriben: «ACADÉMICO», «DEPORTIVO», «DUDA», «RECURSO». |
| Inscripción a un evento | El botón cambia de texto: «Inscribirse» o «✓ Inscrito». |
| Errores de formulario | Texto debajo del campo con ⚠ y `aria-invalid` (#155). |
| Notificaciones sin leer | Borde izquierdo visible, que se nota por su forma y no por su color. |

| Simulación | Reportes y avisos | Eventos |
|---|---|---|
| Deuteranopía | ![Reportes y avisos con deuteranopía](diseno/daltonismo/reportes-y-avisos-deuteranopia.png) | ![Eventos con deuteranopía](diseno/daltonismo/eventos-deuteranopia.png) |
| Protanopía | ![Reportes y avisos con protanopía](diseno/daltonismo/reportes-y-avisos-protanopia.png) | ![Eventos con protanopía](diseno/daltonismo/eventos-protanopia.png) |
| Acromatopsia | ![Reportes y avisos sin color](diseno/daltonismo/reportes-y-avisos-achromatopsia.png) | ![Eventos sin color](diseno/daltonismo/eventos-achromatopsia.png) |

## Para agregar un color

1. Define la variable en los tres bloques de `base.css`: oscuro, claro y automático (`tests/test_tema.py` lo exige).
2. Agrega una fila en la tabla que corresponda de esta página, con dónde se usa y por qué.
3. Si es un color de texto, agrega su combinación a la tabla de contraste y a `PARES` en `tests/test_paleta.py`.
4. Si marca un estado, acompáñalo con texto o ícono.
