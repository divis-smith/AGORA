# Evidencias de la exposición

Para cada punto de la *Checklist de Autoevaluación — Exposición de App Web* (Interfaces de Diseño de Contenido Web, 2026-2): en qué pantalla o archivo se muestra y qué Issue o PR lo resolvió (Issue #160, RNF-07).

**La regla de la checklist:** si no se puede mostrar en pantalla en ese momento, es NO. Un punto a medias solo cuenta como SÍ si se puede señalar el ejemplo bueno y explicar la falla.

## Datos del grupo

| Dato | Respuesta |
|---|---|
| Integrantes | Johan Andrés Vallecilla, Divis Smith Ramírez, Carlos Enrique Lizarazo, Michael Stivens Calderón Ulloa y José David Vergara Zapata |
| App web | Ágora — La plaza de tu universidad |
| Fecha de exposición | Jueves 17 de diciembre de 2026, 2:00 p. m. (ensayo el miércoles 16) |
| Enlace a la app | https://agora-rgtd.onrender.com (Render, plan gratis, #129). Abrirlo un minuto antes de exponer, porque se duerme sin visitas. **La base se borra cuando Render se duerme:** con `EJEMPLO_PASSWORD` definida vuelve con contenido de ejemplo (`docs/despliegue.md`, sección 8.5), pero se pierde lo que se haya creado en vivo. Respaldo: la versión local con `python backend/app.py`. |

## Cómo leer la tabla

- **SÍ:** se puede mostrar hoy en `main`.
- **SÍ al fusionar PR #N:** ya está hecho y queda en `main` cuando se fusione ese PR. Si no se fusiona antes de exponer, vuelve al estado que dice entre paréntesis.
- **Parcial:** hay un ejemplo bueno que mostrar, pero también una falla conocida, con su Issue.
- **NO:** no se puede mostrar. Se dice así y se nombra la Issue pendiente.

Estado revisado el 2026-12-12, sobre `main` en `ed83cef`, después de fusionar el rediseño (PR #256 a #276): errores sin detalles técnicos (#81), tipografía (#224), revisión a 375 px (#142), legibilidad (#140) y estructura accesible (#145). Corren 1006 pruebas. No queda ningún PR abierto que cambie el conteo. **Se vuelve a revisar en el ensayo.**

## 1. Contenido y voz

| # | Pregunta | Estado | Dónde lo mostramos | Issue / PR |
|---|---|---|---|---|
| 1 | ¿Puedo explicar por qué mi contenido es diseño y no solo texto? | SÍ (oral) | Guion del punto 1, abajo. Ejemplo en pantalla: la Ayuda antes y después de #156. | #151, #156 (PR #195, fusionado) |
| 2 | ¿Mi app aplica UX Writing: claro, conciso, útil y humano? | SÍ | «Solicitud enviada. El equipo la revisará.» (Ayuda), «La comunidad está tranquila.» (Moderación sin reportes), «Aún no hay inscritos. ¡Sé el primero!» (evento). Sin permiso, ahora se explica quién puede: «Solo quien hizo la pregunta puede marcar la respuesta correcta.» (foros). | #152 (PR #198, #205 y #233), #153 (PR #234), fusionados |
| 3 | ¿Definí la voz de mi app y la mantuve en todas las pantallas? | SÍ | `docs/guia-voz-y-tono.md` (la plaza: cercana, clara, respetuosa, en español). En pantalla: feed, perfil, Tendencias y Explorar (también sus pestañas, «Publicaciones») dicen «publicación», ya no «post». | #151 (PR #195), #152 (PR #198), fusionados |
| 4 | ¿Adapté mi tono según el momento: éxito, error, duda, urgencia? | SÍ | Éxito: «✓ ¡Publicación creada!». Error: «La contraseña debe tener al menos 8 caracteres.», debajo del campo. Duda: «Sin respuestas aún. ¡Sé el primero en ayudar!». Urgencia: eliminar un evento abre el cuadro «¿Eliminar este evento? Se borran también todas las inscripciones. No se puede deshacer.» con el botón rojo «Eliminar evento». | Guía, sección «El tono según el momento» (PR #195); #153 (PR #234) |
| 5 | ¿Tengo mi guía de estilo / criterios de voz y tono escritos? | SÍ | `docs/guia-voz-y-tono.md`: voz, reglas, tono por momento, botones, glosario y lista de textos por corregir. | #151 (PR #195, fusionado) |
| 6 | ¿Mis títulos y botones dejan claro qué va a pasar? | SÍ | «Enviar mensaje» (chat), «Cambiar rol» (Administración → Usuarios), «Ver publicación →» (feed), y en las confirmaciones el botón nombra la acción: «Eliminar publicación», «Suspender cuenta», «Archivar conversación». Una prueba automática falla si vuelve un botón genérico. | #152 (PR #198), #153 (PR #234), #156 (PR #195), fusionados |
| 7 | ¿Evité jerga, ambigüedad y textos genéricos? | SÍ | La interfaz ya no dice «post», «upvote», «downvote» ni «Feed»: el menú dice Inicio, Mensajes y Mis reportes (#152). «Acción no válida.» se cambió por lo que hay que elegir (#153). Ya no aparece «Error al publicar: {detalle técnico}»: el error dice qué hacer, sin detalles internos (#81). | #152 (PR #233), #153 (PR #234), #81 (PR #256), fusionados |
| 8 | ¿Mis palabras ayudan a decidir sin dudar? | SÍ | Cada confirmación dice qué se pierde y si se deshace: «Eliminar contenido» en Moderación dice «Deja de verse para todos y el reporte queda resuelto. No se puede deshacer.»; suspender dice «No podrá iniciar sesión hasta que reactives su cuenta. Sus publicaciones no se borran.». | #153 (PR #234, fusionado) |
| 9 | ¿En cada pantalla se entiende dónde estoy y qué sigue? | SÍ | La pestaña dice la sección («Feria · Eventos») y el menú la resalta. Las listas vacías tienen su botón: Eventos sin eventos → «Crear evento», Notificaciones vacías → «Buscar personas para seguir». Al comentar: «Comentario publicado.». Una prueba recorre 30 pantallas. | #154 (PR #200, fusionado) |
| 10 | ¿Puedo explicar el propósito de mi app en 30 segundos? | SÍ (oral) | Guion del punto 10, abajo. Pantalla: inicio de sesión («La plaza de tu universidad»). | — |

## 2. Microcopias, diseño y prototipo

| # | Pregunta | Estado | Dónde lo mostramos | Issue / PR |
|---|---|---|---|---|
| 11 | ¿Sé qué es una microcopia y puedo señalar dónde la usé? | SÍ | Ayudas de los campos: «JPG, PNG o WebP, máximo 2 MB.» (publicar), «Requerida por seguridad para cambiar el correo.» (Ajustes), «✓ Las contraseñas coinciden» (Ajustes → cambiar contraseña, mientras se escribe; en el registro solo aparece el aviso cuando no coinciden). | — |
| 12 | ¿Mis microcopias son cortas pero logran un gran resultado? | SÍ | Las del 11, y el contador «Quedan 120 caracteres» en publicar, eventos, proyectos, foros y comentarios, que evita el error antes de enviar. | #155 (PR #235, fusionado) |
| 13 | ¿Escribí microcopias para estados vacíos, carga y éxito? | Parcial | Vacíos: «Aún no hay inscritos. ¡Sé el primero!», «La comunidad está tranquila.». Éxito: «✓ Reporte enviado. Los moderadores lo revisarán.». Carga: los botones se desactivan para no enviar dos veces (#85), pero **no dicen** «Enviando…». | #85 (cerrada), #154 |
| 14 | ¿Apliqué los principios de diseño 1 y 2 y puedo dar ejemplos? | Por confirmar (oral) | Guion del punto 14, abajo. **Antes del ensayo, confirmar con el material del curso cuáles son los principios 1 y 2** y ajustar los ejemplos. | — |
| 15 | ¿Mi jerarquía visual lleva el ojo a lo más importante? | SÍ | Feed: el título de cada publicación en negrita, la categoría en mayúsculas pequeñas arriba y el autor en gris abajo. Títulos de página en 26 px y de detalle en 30 px (#224). El feed se ve en tarjetas con la imagen en 16:9 (#243). Inicio de sesión: el único botón rojo Univalle es «Entrar →». | #240 (PR #251), #224 (PR #259) |
| 16 | ¿Puedo mostrar mi prototipo y qué cambié desde el primer boceto? | SÍ | `docs/diseno/cambios.md`: 5 bocetos del draw.io original y la tabla de 6 cambios con su evidencia (eventos, foros, menú, feed, ayuda e inicio de sesión). Además, el rediseño del sprint 3: componentes redondeados, login nuevo, feed en tarjetas y todas las secciones con el mismo estilo. | #158 (PR #196), rediseño #241 a #247 (PR #261 a #272), fusionados |
| 17 | ¿Usé una metáfora coherente para explicar mi app? | SÍ | **La plaza (el ágora griega):** el lugar público donde los ciudadanos se reunían a conversar. En pantalla: «La plaza de tu universidad» (inicio de sesión y vista previa al compartir un enlace), «Tu plaza académica» (registro) y el logo, la «A» de Ágora con un birrete universitario (favicon e ícono de la pantalla de inicio). | #151, #144 |
| 18 | ¿Mi metáfora ayuda a entender y no confunde? | SÍ | Cada sección es un lugar de la plaza: el feed es lo que pasa en el campus, los foros son las conversaciones por tema y los eventos son lo que se organiza. La guía de voz parte de esa idea. | PR #195 |
| 19 | ¿Evité los errores comunes en páginas web? | SÍ | Menú igual en todas las pantallas (#83), responsive con menú móvil (#82), todas las pantallas revisadas a 375 px (`docs/revision-responsive.md`, #142), CSRF (#38), cookie segura, límite de intentos y cabeceras de seguridad (#77, #78, #109). Páginas propias de 404 y 500 sin detalles técnicos (#81). | #141 (PR #237), #142 (PR #273), #81 (PR #256), #77, #78, #109, fusionados |
| 20 | ¿Mis formularios tienen etiquetas, ayudas y validación clara? | SÍ | Registro: la regla «Mínimo 8 caracteres.» debajo de la contraseña. Publicar sin título: «Completa «Título».» debajo del campo, sin perder lo escrito. Evento con fecha pasada: el modal vuelve a abrirse con lo escrito y el error queda junto a la fecha. | #155 (PR #235, fusionado) |

## 3. Errores, legibilidad, color y técnica

| # | Pregunta | Estado | Dónde lo mostramos | Issue / PR |
|---|---|---|---|---|
| 21 | ¿Mis errores dicen qué pasó, por qué y cómo corregirlo? | SÍ | «La contraseña debe tener al menos 8 caracteres.», «Solo quien creó el evento puede editarlo. Si ves un error, escríbele un mensaje.», «Ese correo ya tiene una cuenta. Inicia sesión o usa otro correo.». Una dirección que no existe muestra la página 404 de Ágora con el camino de vuelta. | #153 (PR #234), #155 (PR #235), #81 (PR #256), fusionados |
| 22 | ¿Mis confirmaciones confirman sin generar ansiedad? | SÍ | Cuadro propio de Ágora para eliminar, suspender, archivar y cerrar sesión: el foco empieza en «Cancelar», Escape o un clic fuera lo cierran y no se borra nada. Ya no aparece el cuadro del navegador. | #153 (PR #234, fusionado) |
| 23 | ¿Mi texto es legible: tamaño, interlineado, contraste y largo? | SÍ | Contraste medido en `docs/paleta-de-color.md`: todo el texto cumple 4.5 a 1 en los dos temas. Tamaño: con Plus Jakarta Sans, nada queda por debajo de 13 px, el menú usa 16 px y el contenido de lectura se limita a 960 px de ancho (#224, PR #265). Legibilidad verificada pantalla por pantalla (#140). | #157 (PR #236), #224 (PR #259 y #265), #140 (PR #275), fusionados |
| 24 | ¿Mi legibilidad se mantiene en móvil y en HTML real? | SÍ | `viewport` en todas las páginas, menú móvil y tablas de administración como tarjetas a 640 px (#141). Todas las pantallas revisadas a 375 × 667 px con textos difíciles (títulos de 120 caracteres, palabras de 50 letras): `docs/revision-responsive.md`. HTML con estructura semántica y etiquetas accesibles (#145). | #82, #141 (PR #237), #142 (PR #273), #145 (PR #276), fusionados |
| 25 | ¿Puedo justificar mi paleta con teoría y psicología del color? | SÍ | `docs/paleta-de-color.md`: Piedra y rojo Univalle, cada color con su variable, dónde se usa y por qué, para el tema oscuro y el claro. | #157 (PR #236), #240 (PR #251), fusionados |
| 26 | ¿Usé una paleta definida y la mantuve en toda mi app? | SÍ | Las variables de `base.css` se usan en todas las hojas y `tests/test_tema.py` falla si aparece un color suelto. | #138, #240 (PR #251) |
| 27 | ¿Mi color tiene función: jerarquía, estado y acción? | SÍ | Acción: el rojo Univalle solo en el botón principal. Estado: verde éxito, ámbar en revisión, rojo error. Documentado en `docs/paleta-de-color.md` con su tabla de contraste. | #157 (PR #236), #240 (PR #251) |
| 28 | ¿Mi app no depende solo del color para informar? | SÍ | Cada estado tiene texto («enviado», «en revisión», «resuelto», «descartado») y los avisos llevan ✓, ⚠ o !. Capturas con daltonismo simulado en `docs/diseno/daltonismo/`. | #152 (PR #198), #157 (PR #236) |
| 29 | ¿Mi app está en FastAPI y puedo explicar su estructura? | Decisión del equipo: Flask (#159) | La app está en Flask. Explicamos su estructura (Blueprints, servicios, núcleo, Socket.IO) y por qué no se migró: `docs/diagramas/arquitectura.md`, sección «Por qué Flask y no FastAPI» (#197). No se le consultó al profe: si evalúa contra FastAPI, es NO. | #159 (cerrada), PR #197 |
| 30 | ¿Puedo cerrar con qué aprendí y qué mejoraría? | SÍ (oral) | Guion del punto 30, abajo. | — |

## Conteo

| Escenario | SÍ | Parcial | Por confirmar | NO |
|---|---:|---:|---:|---|
| Hoy en `main` (2026-12-12) | 27 | 1 (13) | 2 (14; 29 depende de que el profe acepte Flask) | 0 |

Interpretación de la checklist: 27 a 30 excelente, 22 a 26 bueno con ajustes menores, 17 a 21 aceptable pero con fallas de contenido, menos de 17 necesita corrección.

- **Si el 13 se defiende bien** y se confirman el 14 y el 29: 30 SÍ, excelente. Si el profe evalúa contra FastAPI: 29 SÍ y 1 NO, también excelente.
- **Si el 13 cuenta como NO y el 14 no se confirma:** 27 SÍ (28 con el 29), sigue siendo excelente.

Lo que falta mover: confirmar el 14 en el ensayo con el material del curso.

## Mi cierre (borrador para la hoja)

- **Lo que mejor nos quedó fue:** que la app funciona completa y en tiempo real (feed, foros, eventos, chat y moderación), con textos que dicen qué va a pasar y una Ayuda que describe la app tal como es.
- **Lo que mejoraríamos es:** los textos de carga («Enviando…») y probar en un teléfono real, no solo emulado; y haber escrito la guía de voz y la paleta desde el primer sprint.
- **Compromiso antes de la entrega final:** cumplido: se fusionaron #81, #224 y #142 antes del congelamiento.

## Guiones de los puntos orales

### Punto 1: por qué el contenido es diseño (3 a 5 líneas)

> En Ágora el texto decide si la persona puede usar la app. Ejemplo real: la Ayuda explicaba cómo usar hashtags y nombraba un botón «✓ Correcta» que no existía, así que quien la seguía se perdía. La corregimos para que solo explique lo que hay y con el mismo nombre de la pantalla, y una prueba avisa si alguien cambia un botón y la Ayuda queda vieja (#156). Por eso escribimos una guía de voz (#151): el texto se diseña como un botón o un color.

### Punto 10: el propósito en 30 segundos

> Ágora es la plaza de tu universidad: un solo lugar para publicar, preguntar en foros por materia, mostrar tus proyectos, inscribirte a eventos y hablar en tiempo real con otros estudiantes. Lo hicimos porque esa información hoy está regada en grupos de chat que se pierden. Hay moderación y reportes para que la plaza sea segura, y puedes publicar como anónimo cuando lo necesites.

### Punto 14: principios de diseño 1 y 2 (borrador)

> **Confirmar con el material del curso cuáles son los principios 1 y 2 antes del ensayo.** Si son **jerarquía** y **consistencia**:
> Jerarquía: en el feed, lo primero que se lee es el título de la publicación (en negrita y más grande); la categoría y el autor van más pequeños y en gris, y el único botón rojo es la acción principal. Consistencia: el mismo menú lateral en todas las pantallas (#83), los mismos términos en toda la interfaz (glosario, #151) y la misma regla para cada botón: verbo + objeto (#152).

### Punto 30: cierre (aprendizajes y cambios)

> **Tres cosas que aprendimos**
> 1. El texto es parte del diseño: un botón que dice solo «Enviar», o una ayuda que promete funciones que no existen, rompe la experiencia igual que un error de código (#151, #156).
> 2. Las pruebas automáticas y el CI nos dejaron cambiar textos y estructura sin miedo: más de 1000 pruebas corren en cada PR y detectan, por ejemplo, un «Posts» que vuelve a aparecer (#152) o un color que no llega al contraste mínimo (#157).
> 3. Trabajar en paralelo exige coordinar: antes de cada PR revisamos qué archivos tocaban los demás, para no chocar en `main`.
>
> **Tres cosas que haríamos distinto**
> 1. Escribir la guía de voz y la paleta (#151, #157) al principio, no al final: muchos textos y colores se hicieron antes y hubo que corregirlos.
> 2. Decidir el framework en el primer sprint, contra la checklist del curso (#159): lo decidimos al final, sin consultar al profe, y el punto 29 depende de que acepte Flask.
> 3. Hacer los errores junto al campo y las confirmaciones propias desde el inicio (#153, #155): los hicimos en el sprint 3, después de usar avisos que desaparecían y el cuadro del navegador.

## Ensayo y pendientes

Se completa después del ensayo de la exposición: fecha, quiénes estuvieron y qué puntos no se pudieron mostrar.

| Fecha del ensayo | Asistentes |
|---|---|
| (por definir) | |

| Punto | Qué no se pudo mostrar | Issue pendiente o decisión |
|---|---|---|
| 13 | Texto de carga («Enviando…») | No está en ninguna Issue: se dice en la exposición como mejora pendiente |
| 24 | Revisión de todas las pantallas a 375 px | Resuelto: #142 (PR #273). Falta probar en un teléfono real |
| 29 | App en FastAPI | Decisión del equipo: se mantiene Flask (#159, cerrada). Riesgo aceptado: puede contar como NO |
| (llenar en el ensayo) | | |
