# Paleta de color de Ágora

Qué colores usa Ágora, dónde y por qué, cuánto contraste tiene cada texto y cómo se distinguen los estados sin depender del color (Issue #157, RNF-11). Los valores viven en `frontend/static/css/compartidos/base.css` (#138) y se eligen en **Ajustes → Apariencia** (#113). `tests/test_paleta.py` comprueba esta página contra el CSS.

## El esquema: neutros cálidos con un solo acento

Desde el rediseño del 11/12/2026 (#239, #240) Ágora usa la paleta **Piedra y rojo Univalle**: una escala de grises cálidos de tono medio y el rojo institucional de la universidad como **único color de marca**. El equipo la eligió entre tres propuestas después de compararlas con capturas reales y un prototipo navegable.

- **Teoría del color.** La base es una sola familia de neutros cálidos (piedra), así que la jerarquía sale del valor: el fondo, el panel y la tarjeta se separan por un escalón de luz y no por un cambio de tono. El rojo es el complemento cálido de esos neutros y aparece solo donde hay que actuar o ubicarse. Los colores de estado (rojo, verde, ámbar, azul, morado) siguen repartidos en la rueda para que dos estados nunca se confundan.
- **Por qué tono medio.** El tema oscuro anterior era casi negro (`#0A0A0A`) y el claro casi blanco: cansaba la vista y no separaba fondo, tarjeta y texto. Ahora el oscuro parte de `#23201E` y el claro de `#E9E5DF`, y el texto principal queda en 14.15 : 1 y 13.64 : 1.
- **Psicología del color.** El rojo Univalle dice «esto es Ágora, de tu universidad» y marca lo importante: el botón principal, el logo, la sección donde estás y las etiquetas de categoría. Fuera de eso no se usa, para que no pierda fuerza. Los estados mantienen el significado que la gente ya conoce: rojo peligro, verde éxito, ámbar «revisa», azul información, morado lo personal.
- **Dos temas, los mismos nombres.** El oscuro es el predeterminado; el claro invierte la escala y oscurece el rojo para que siga cumpliendo el contraste.
- **Nunca solo color.** Todo estado lleva también un texto o un ícono (ver «El estado no depende solo del color»).

## Neutros y acento: la base

| Variable | Oscuro | Claro | Dónde se usa | Por qué |
|---|---|---|---|---|
| `--fondo` | `#23201E` | `#E9E5DF` | Fondo de todas las páginas | Piedra oscura en vez de negro: descansa la vista y deja ver el borde de las tarjetas. En claro, un gris cálido que no deslumbra. |
| `--panel` | `#1D1B19` | `#F0EDE8` | Menú y paneles | Un escalón más oscuro que el fondo en el tema oscuro: el menú se lee como una columna aparte. |
| `--panel-alto` | `#2F2B28` | `#E0DAD2` | Superficies elevadas, botón «Ver publicación», filas al pasar el cursor | Segundo escalón de profundidad. |
| `--superficie` | `#2B2724` | `#F8F6F2` | Tarjetas, campos y modales | Lo que se puede leer o tocar queda un poco más claro que el fondo. |
| `--borde` | `#3E3934` | `#D9D2C8` | Bordes, separadores, avatares con inicial | Divide sin competir con el texto. |
| `--borde-fuerte` | `#58504A` | `#ADA497` | Bordes al pasar el cursor | Marca lo interactivo. |
| `--texto` | `#F3EFEA` | `#1F1B17` | Títulos y texto principal | Blanco cálido y casi negro cálido: el máximo contraste sin el brillo del blanco puro. |
| `--texto-suave` | `#DDD5CC` | `#3D3731` | Cuerpo de publicaciones y comentarios, etiqueta del rol | Un poco más suave para bloques largos, sin perder legibilidad. |
| `--texto-dim` | `#B5ABA0` | `#5D564E` | Fechas, autores, ayuda de los campos | Información de apoyo: se ve, pero no distrae. |
| `--texto-tenue` | `#A99F94` | `#655D55` | Placeholders y detalles | Ahora también cumple 4.5 : 1 en los dos temas. |
| `--acento` | `#C42A3F` | `#B3122C` | Botón principal y línea del menú activo | El rojo Univalle, el único color de marca. |
| `--acento-txt` | `#FFFFFF` | `#FFFFFF` | Texto sobre el botón principal | Blanco en los dos temas: el rojo es oscuro en ambos. |
| `--acento-texto` | `#FF8592` | `#A8102A` | El rojo usado como texto: logo, menú activo, etiquetas de categoría | Un rojo más claro en el oscuro y más oscuro en el claro, para que se lea como letra (nueva en #240). |
| `--acento-suave` | `#4A2A2E` | `#F3DCDF` | Fondo del menú activo y de las etiquetas | El rojo apenas insinuado: dice «estás aquí» sin gritar (nueva en #240). |

## Acentos de estado

Cada estado tiene su color de texto, un fondo muy oscuro (o muy claro) del mismo tono y un borde intermedio.

| Variable | Oscuro | Claro | Dónde se usa | Por qué |
|---|---|---|---|---|
| `--peligro` | `#EB8D8D` | `#B42318` | Errores, «Eliminar», «Salir» al pasar el cursor | Rojo: alerta y pérdida. En el oscuro se aclaró a `#EB8D8D` en #240: con el fondo nuevo el anterior daba 4.2 : 1 en «Salir». |
| `--peligro-fondo` | `#2E1A1A` | `#FDECEA` | Fondo de acciones de peligro | El mismo rojo, apenas insinuado. |
| `--peligro-borde` | `#3A1A1A` | `#F0B4AD` | Borde de acciones de peligro | |
| `--peligro-fuerte` | `#8B2020` | `#8B2020` | Botón que confirma una eliminación, contador de notificaciones | Rojo intenso para lo que no se deshace; igual en los dos temas. |
| `--exito` | `#6FCF6F` | `#1B7030` | Avisos de éxito, «Inscrito», estado «resuelto», rol moderador | Verde: listo, todo bien. |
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
| `--texto` sobre `--fondo` | Texto de las páginas | 14.15 | 13.64 |
| `--texto` sobre `--panel` | Tarjetas, modales y avisos | 15.00 | 14.65 |
| `--texto` sobre `--panel-alto` | Superficies elevadas | 12.25 | 12.33 |
| `--texto` sobre `--superficie` | Campos y menú activo | 12.93 | 15.85 |
| `--texto` sobre `--borde` | Avatares con inicial | 9.97 | 11.41 |
| `--texto-suave` sobre `--panel` | Cuerpo de publicaciones y comentarios | 11.83 | 10.05 |
| `--texto-suave` sobre `--borde` | Etiqueta del rol en el perfil | 7.86 | 7.83 |
| `--texto-dim` sobre `--fondo` | Fechas, etiquetas y textos de apoyo | 7.17 | 5.76 |
| `--texto-dim` sobre `--panel` | Fechas, etiquetas y textos de apoyo | 7.60 | 6.19 |
| `--texto-dim` sobre `--panel-alto` | Textos de apoyo en superficies elevadas | 6.21 | 5.21 |
| `--texto-dim` sobre `--superficie` | Ayuda de los campos | 6.55 | 6.69 |
| `--acento-txt` sobre `--acento` | Botón principal | 5.60 | 6.91 |
| `--peligro` sobre `--panel` | Errores y acciones de eliminar | 7.14 | 5.63 |
| `--peligro` sobre `--superficie` | Salir al pasar el cursor | 6.15 | 6.09 |
| `--peligro` sobre `--peligro-fondo` | Cancelar inscripción, salir del menú | 6.82 | 5.75 |
| `--exito` sobre `--panel` | Mensajes de éxito y estado «resuelto» | 8.86 | 5.28 |
| `--exito` sobre `--fondo` | Usuario activo, rol moderador y respuesta aceptada | 8.35 | 4.91 |
| `--exito` sobre `--exito-fondo` | Inscrito, rol moderador | 7.47 | 5.42 |
| `--aviso` sobre `--panel` | Estado «en revisión», tipo «duda» | 8.25 | 5.40 |
| `--aviso` sobre `--aviso-fondo` | Fondo de aviso | 6.37 | 5.72 |
| `--info` sobre `--panel` | Categoría académica, tipo «pregunta» | 7.32 | 5.86 |
| `--info` sobre `--info-fondo` | Botón editar al pasar el cursor | 5.95 | 5.87 |
| `--morado` sobre `--panel` | Categoría bienestar, tipo «recurso» | 5.06 | 6.32 |
| `--texto-sobre-color` sobre `--peligro-fuerte` | Botón de eliminar y contador de notificaciones | 9.03 | 9.03 |
| `--texto-sobre-color` sobre `--info-fuerte` | Contador de mensajes | 6.84 | 6.84 |
| `--acento-texto` sobre `--acento-suave` | Menú activo | 5.43 | 5.81 |
| `--acento-texto` sobre `--superficie` | Etiqueta de categoría en las tarjetas del feed | 6.36 | 7.02 |
| `--acento-texto` sobre `--panel` | Logo del menú | 7.38 | 6.49 |
| `--texto-suave` sobre `--panel-alto` | Etiquetas «Evento» y «Foro» del inicio de sesión | 9.66 | 8.46 |
| `--acento-texto` sobre `--fondo` | Segunda línea del titular del inicio de sesión | 6.96 | 6.04 |
| `--texto-suave` sobre `--fondo` | Texto del panel derecho del inicio de sesión | 11.15 | 9.35 |
| `--texto-suave` sobre `--superficie` | Pasos del registro | 10.20 | 10.87 |

**Excepción:** `--borde` sobre `--superficie` (1.30 en oscuro, 1.39 en claro) se usaba en las comillas decorativas del inicio de sesión, que salieron con el login renovado (#242); queda anotada por si vuelve a usarse en decoración. No es texto que haya que leer, y WCAG 1.4.3 no exige contraste a la decoración.

### Lo que se corrigió

Con la paleta anterior (#157) aparecieron tres combinaciones por debajo de 4.5 : 1, ya corregidas: los contadores del menú y de mensajes pasaron a `--texto-sobre-color` sobre `--peligro-fuerte` o `--info-fuerte`, el botón que confirma una eliminación en el tema claro usa texto blanco y la etiqueta del rol en el perfil usa `--texto-suave`.

Al cambiar a Piedra y rojo Univalle (#240) se ajustó esto:

| Dónde | Antes | Ahora |
|---|---|---|
| «Salir» al pasar el cursor, tema oscuro | `--peligro` `#CF6F6F` sobre `--superficie` nueva: 4.2 | `--peligro` `#EB8D8D`: 6.15 |
| Botón «Inscribirse» al pasar el cursor y etiqueta destacada del portafolio, tema oscuro | `--acento-txt` sobre `--texto`: con el acento blanco era casi negro; con el rojo pasa a blanco y daría 1.1 | `--fondo` sobre `--texto`: 14.15 en oscuro y 13.64 en claro |
| Filtros del feed («Todas», «Académico», «Foros») | Activos con `--acento` | Activos con `--texto` y `--fondo`: el rojo queda solo para el botón principal, el logo, el menú activo y las etiquetas de categoría |

La verificación final (#140) midió el texto ya dibujado en el navegador: 40 páginas con sus ventanas, en los dos temas, a 375 y 1280 px, también al pasar el cursor. La tabla de arriba no detectaba estos casos, porque el color se mezclaba con una opacidad o lo ponía el navegador:

| Dónde | Antes (oscuro / claro) | Ahora (oscuro / claro) |
|---|---|---|
| Hora de los mensajes del chat | 3.15 / 2.33, por la opacidad | 7.17 / 5.76 |
| «Salir» en el menú | 3.59 / 2.63, por la opacidad | 7.60 / 6.19 |
| Texto de ejemplo en el chat, al comentar un proyecto y otros campos | 3.21 / 4.27, gris del navegador | 6.55 / 6.69, con `--texto-dim` |
| «Publicaciones», «Seguidores» y «Siguiendo» al pasar el cursor | 4.40 / 3.20, por la opacidad | `--texto`: 12.25 / 12.33 o más |
| «Buscar» al pasar el cursor, tema oscuro | 4.42 | 4.64 |
| «Activo», rol moderador y «Respuesta aceptada», tema claro | `--exito` `#1E7B34` sobre `--fondo`: 4.25 | `--exito` `#1B7030`: 4.91 |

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
