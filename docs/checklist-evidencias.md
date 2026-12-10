# Evidencias de la exposición

Para cada punto de la *Checklist de Autoevaluación — Exposición de App Web* (Interfaces de Diseño de Contenido Web, 2026-2): en qué pantalla o archivo se muestra y qué Issue o PR lo resolvió (Issue #160, RNF-07).

**La regla de la checklist:** si no se puede mostrar en pantalla en ese momento, es NO. Un punto a medias solo cuenta como SÍ si se puede señalar el ejemplo bueno y explicar la falla.

## Datos del grupo

| Dato | Respuesta |
|---|---|
| Integrantes | Johan Andrés Vallecilla, Divis Smith Ramírez, Carlos Enrique Lizarazo, Michael Stivens Calderón Ulloa y José David Vergara Zapata |
| App web | Ágora — La plaza de tu universidad |
| Fecha de exposición | (por definir) |
| Enlace a la app | https://agora-rgtd.onrender.com (Render, plan gratis, #129). Abrirlo un minuto antes de exponer, porque se duerme sin visitas. No tiene datos de demostración: para mostrar contenido, se crea en vivo o se usa la versión local con `python backend/app.py`. |

## Cómo leer la tabla

- **SÍ:** se puede mostrar hoy en `main`.
- **SÍ al fusionar #N:** ya está hecho y queda en `main` cuando se fusione ese PR. Si no se fusiona antes de exponer, es NO.
- **Parcial:** hay un ejemplo bueno que mostrar, pero también una falla conocida, con su Issue.
- **NO:** no se puede mostrar. Se dice así y se nombra la Issue pendiente.

Estado revisado el 2026-12-10, después de fusionar #195, #196 y #200. **Se vuelve a revisar en el ensayo**, porque varios puntos cambian cuando se fusionen los PR abiertos.

## 1. Contenido y voz

| # | Pregunta | Estado | Dónde lo mostramos | Issue / PR |
|---|---|---|---|---|
| 1 | ¿Puedo explicar por qué mi contenido es diseño y no solo texto? | SÍ (oral) | Guion del punto 1, abajo. Ejemplo en pantalla: la Ayuda antes y después de #156. | #151, #156 (PR #195, fusionado) |
| 2 | ¿Mi app aplica UX Writing: claro, conciso, útil y humano? | Parcial | Buenos: «Solicitud enviada. El equipo la revisará.» (Ayuda), «La comunidad está tranquila.» (Moderación sin reportes), «Aún no hay inscritos. ¡Sé el primero!» (evento). Al fusionar #205, también «No encontramos ese evento. Puede que lo hayan eliminado.» (abrir un evento borrado). Falla: «Sin permiso.» al marcar como correcta la respuesta de una pregunta ajena (foros). | #152 (PR #198 y #205), #153 |
| 3 | ¿Definí la voz de mi app y la mantuve en todas las pantallas? | SÍ al fusionar #198 | `docs/guia-voz-y-tono.md` (la plaza: cercana, clara, respetuosa, en español), ya en `main`. En pantalla, con #198: feed, perfil, Tendencias y Explorar (también sus pestañas, «Publicaciones») dicen «publicación», ya no «post». | #151 (PR #195, fusionado), #152 (PR #198) |
| 4 | ¿Adapté mi tono según el momento: éxito, error, duda, urgencia? | SÍ | Éxito: «¡Publicación creada!». Error: «La contraseña debe tener al menos 6 caracteres.». Duda: «Sin respuestas aún. ¡Sé el primero en ayudar!». Urgencia: el modal «¿Eliminar publicación? Esta acción no se puede deshacer.». | Guía, sección «El tono según el momento» (PR #195) |
| 5 | ¿Tengo mi guía de estilo / criterios de voz y tono escritos? | SÍ | `docs/guia-voz-y-tono.md`: voz, reglas, tono por momento, botones, glosario y lista de textos por corregir. | #151 (PR #195, fusionado) |
| 6 | ¿Mis títulos y botones dejan claro qué va a pasar? | SÍ al fusionar #198 | «Enviar mensaje» (chat), «Cambiar rol» (Administración → Usuarios), «Ver publicación →» (feed), «Enviar solicitud» (Ayuda, ya en `main`). Una prueba automática revisa las plantillas y las pantallas ya renderizadas, y falla si vuelve un botón genérico. | #152 (PR #198), #156 (PR #195, fusionado) |
| 7 | ¿Evité jerga, ambigüedad y textos genéricos? | Parcial | Bueno: la Ayuda ya no dice «upvote» ni «downvote» (#156, en `main`); con #198, tampoco queda «post» en la interfaz. Al fusionar #205, los avisos del servidor dicen qué pasó y cómo seguir («Ese correo ya tiene una cuenta. Inicia sesión o usa otro correo.») y una prueba los revisa todos. Falla: «Acción no válida.» y los errores con detalle técnico. | #152 (PR #198 y #205), #153, #81 |
| 8 | ¿Mis palabras ayudan a decidir sin dudar? | Parcial | Bueno: el modal de eliminar publicación dice que no se puede deshacer, y la confirmación de eliminar un foro dice que borra sus preguntas y respuestas. Falla: «¿Eliminar este contenido?» en Moderación no dice qué contenido. | #153 |
| 9 | ¿En cada pantalla se entiende dónde estoy y qué sigue? | SÍ | La pestaña dice la sección («Feria · Eventos») y el menú la resalta. Las listas vacías tienen su botón: Eventos sin eventos → «Crear evento», Notificaciones vacías → «Buscar personas para seguir». Al comentar: «Comentario publicado.». Una prueba recorre 30 pantallas. | #154 (PR #200, fusionado) |
| 10 | ¿Puedo explicar el propósito de mi app en 30 segundos? | SÍ (oral) | Guion del punto 10, abajo. Pantalla: inicio de sesión («La plaza de tu universidad»). | — |

## 2. Microcopias, diseño y prototipo

| # | Pregunta | Estado | Dónde lo mostramos | Issue / PR |
|---|---|---|---|---|
| 11 | ¿Sé qué es una microcopia y puedo señalar dónde la usé? | SÍ | Ayudas de los campos: «JPG, PNG o WebP, máximo 2 MB.» (publicar), «Requerida por seguridad para cambiar el correo.» (Ajustes), «✓ Las contraseñas coinciden» (Ajustes → cambiar contraseña, mientras se escribe; en el registro solo aparece el aviso cuando no coinciden). | — |
| 12 | ¿Mis microcopias son cortas pero logran un gran resultado? | SÍ | Las mismas del 11, y el contador «0 / 120» del título al publicar, que evita el error antes de enviar. | — |
| 13 | ¿Escribí microcopias para estados vacíos, carga y éxito? | Parcial | Vacíos: «Aún no hay inscritos. ¡Sé el primero!», «La comunidad está tranquila.». Éxito: «Reporte enviado. Los moderadores lo revisarán.». Carga: **no hay** textos de carga (los formularios no dicen «Enviando…»). | #85, #154 |
| 14 | ¿Apliqué los principios de diseño 1 y 2 y puedo dar ejemplos? | Por confirmar (oral) | Guion del punto 14, abajo. **Antes del ensayo, confirmar con el material del curso cuáles son los principios 1 y 2** y ajustar los ejemplos. | — |
| 15 | ¿Mi jerarquía visual lleva el ojo a lo más importante? | SÍ | Feed: el título de cada publicación en serif grande, la categoría en mayúsculas pequeñas arriba y el autor en gris abajo. Inicio de sesión: el único botón blanco es «Entrar →». | — |
| 16 | ¿Puedo mostrar mi prototipo y qué cambié desde el primer boceto? | SÍ | `docs/diseno/cambios.md`: 5 bocetos del draw.io original y la tabla de 6 cambios con su evidencia (eventos, foros, menú, feed, ayuda e inicio de sesión). | #158 (PR #196, fusionado) |
| 17 | ¿Usé una metáfora coherente para explicar mi app? | SÍ | **La plaza (el ágora griega):** el lugar público donde los ciudadanos se reunían a conversar. En pantalla: «La plaza de tu universidad» (inicio de sesión y título de cada pestaña) y «Tu plaza académica» (registro). | #151 |
| 18 | ¿Mi metáfora ayuda a entender y no confunde? | SÍ | Cada sección es un lugar de la plaza: el feed es lo que pasa en el campus, los foros son las conversaciones por tema y los eventos son lo que se organiza. La guía de voz parte de esa idea. | PR #195 |
| 19 | ¿Evité los errores comunes en páginas web? | Parcial | Buenos: menú igual en todas las pantallas (#83), responsive con menú móvil (#82), formularios protegidos contra envíos falsos (CSRF, #38). Falla: no hay páginas propias de 404 y 500, y los errores pueden mostrar detalles técnicos. | #81, #142 |
| 20 | ¿Mis formularios tienen etiquetas, ayudas y validación clara? | Parcial | Buenos: Ajustes (etiqueta, ayuda debajo y validación en el servidor), contadores de caracteres al publicar. Falla: el error llega como aviso arriba y se pierde lo escrito en algunos modales. | #155 |

## 3. Errores, legibilidad, color y técnica

| # | Pregunta | Estado | Dónde lo mostramos | Issue / PR |
|---|---|---|---|---|
| 21 | ¿Mis errores dicen qué pasó, por qué y cómo corregirlo? | Parcial | Bueno: «SECRET_KEY es muy corta: en producción debe tener al menos 32 caracteres.» y «La contraseña debe tener al menos 6 caracteres.». Falla: «Sin permiso.» y «Error al publicar: {detalle técnico}». | #153, #81 |
| 22 | ¿Mis confirmaciones confirman sin generar ansiedad? | Parcial | Bueno: el modal propio de eliminar publicación, con «Cancelar» visible. Falla: cerrar sesión, archivar y eliminar evento usan el cuadro nativo del navegador. | #153 (depende de #139) |
| 23 | ¿Mi texto es legible: tamaño, interlineado, contraste y largo? | Parcial | Contraste: el gris de apoyo `#888888` sobre el fondo `#0A0A0A` da cerca de 5.6 a 1 (cumple 4.5 a 1). Falla: muchas etiquetas usan 9 a 10 px. | #140 |
| 24 | ¿Mi legibilidad se mantiene en móvil y en HTML real? | Parcial | `viewport` en todas las páginas y menú móvil en pantallas de hasta 640 px. Falta la revisión de todas las pantallas a 375 px. | #82 (PR #187, fusionado), #142 |
| 25 | ¿Puedo justificar mi paleta con teoría y psicología del color? | NO por ahora | Paleta monocromática en `css/compartidos/base.css` (`--fondo`, `--panel`, `--texto`…), todavía sin documentar ni justificar. | #157 (depende de #138) |
| 26 | ¿Usé una paleta definida y la mantuve en toda mi app? | Parcial | Las variables de `base.css` se usan en todas las hojas, pero hay colores sueltos (por ejemplo el rojo `#cf6f6f`). | #138 |
| 27 | ¿Mi color tiene función: jerarquía, estado y acción? | Parcial | Acción: el botón principal es el único blanco. Estado: insignias de los reportes y avisos rojos de error. Falta documentarlo. | #157 |
| 28 | ¿Mi app no depende solo del color para informar? | SÍ | Cada estado tiene texto: las insignias de reportes dicen «enviado», «en revisión», «resuelto» o «descartado», y los avisos dicen qué pasó. | #152 (PR #198, tilde de «en revisión») |
| 29 | ¿Mi app está en FastAPI y puedo explicar su estructura? | Pendiente de la respuesta del profe (#159) | La app está en Flask. Podemos explicar su estructura (Blueprints, servicios, núcleo, Socket.IO); la explicación queda en `docs/diagramas/arquitectura.md` al fusionar #197. Es SÍ si el profe acepta Flask por escrito y NO si espera FastAPI. | #159 (PR #197, espera la respuesta del profe) |
| 30 | ¿Puedo cerrar con qué aprendí y qué mejoraría? | SÍ (oral) | Guion del punto 30, abajo. | — |

## Conteo

| Escenario | SÍ | Parcial | Por confirmar | NO |
|---|---:|---:|---:|---|
| Hoy en `main` (2026-12-10) | 13 | 12 | 2 (14, 29) | 3 (3, 6, 25) |
| Con los PR #198 y #205 fusionados | 15 | 12 | 2 (14, 29) | 1 (25) |

Interpretación de la checklist: 27 a 30 excelente, 22 a 26 bueno con ajustes menores, 17 a 21 aceptable pero con fallas de contenido, menos de 17 necesita corrección.

- **Si los «Parcial» se defienden bien** (se señala el ejemplo bueno y se explica la falla), se confirma el 14 y el profe acepta Flask (29): 29 SÍ y 1 NO, excelente. Si el profe espera FastAPI: 28 SÍ y 2 NO, también excelente.
- **Si los «Parcial» se cuentan como NO:** 15 SÍ (16 si se confirma el 14 y 17 si además el profe acepta Flask), en el límite de «aceptable».

Por eso lo que más puntos mueve es, primero, fusionar #198 y #205, tener la respuesta del profe (#159) y, después, cerrar las Issues de los «Parcial» (#153, #155, #140, #142, #157).

## Mi cierre (borrador para la hoja)

- **Lo que mejor nos quedó fue:** que la app funciona completa y en tiempo real (feed, foros, eventos, chat y moderación), con textos que dicen qué va a pasar y una Ayuda que describe la app tal como es.
- **Lo que mejoraríamos es:** los errores y las confirmaciones (que digan qué pasó y cómo seguir, sin el cuadro del navegador) y una paleta justificada con teoría del color.
- **Compromiso antes de la entrega final:** cerrar #153 y #157 y revisar todas las pantallas en el celular (#142).

## Guiones de los puntos orales

### Punto 1: por qué el contenido es diseño (3 a 5 líneas)

> En Ágora el texto decide si la persona puede usar la app. Ejemplo real: la Ayuda explicaba cómo usar hashtags y nombraba un botón «✓ Correcta» que no existía, así que quien la seguía se perdía. La corregimos para que solo explique lo que hay y con el mismo nombre de la pantalla, y una prueba avisa si alguien cambia un botón y la Ayuda queda vieja (#156). Por eso escribimos una guía de voz (#151): el texto se diseña como un botón o un color.

### Punto 10: el propósito en 30 segundos

> Ágora es la plaza de tu universidad: un solo lugar para publicar, preguntar en foros por materia, mostrar tus proyectos, inscribirte a eventos y hablar en tiempo real con otros estudiantes. Lo hicimos porque esa información hoy está regada en grupos de chat que se pierden. Hay moderación y reportes para que la plaza sea segura, y puedes publicar como anónimo cuando lo necesites.

### Punto 14: principios de diseño 1 y 2 (borrador)

> **Confirmar con el material del curso cuáles son los principios 1 y 2 antes del ensayo.** Si son **jerarquía** y **consistencia**:
> Jerarquía: en el feed, lo primero que se lee es el título de la publicación (serif grande); la categoría y el autor van más pequeños y en gris. Consistencia: el mismo menú lateral en todas las pantallas (#83), los mismos términos en toda la interfaz (glosario, #151) y la misma regla para cada botón: verbo + objeto (#152).

### Punto 30: cierre (aprendizajes y cambios)

> **Tres cosas que aprendimos**
> 1. El texto es parte del diseño: un botón que dice solo «Enviar», o una ayuda que promete funciones que no existen, rompe la experiencia igual que un error de código (#151, #156).
> 2. Las pruebas automáticas y el CI nos dejaron cambiar textos y estructura sin miedo: más de 500 pruebas corren en cada PR y detectan, por ejemplo, un «Posts» que vuelve a aparecer (#152).
> 3. Trabajar en paralelo exige coordinar: antes de cada PR revisamos qué archivos tocaban los demás, para no chocar en `main`.
>
> **Tres cosas que haríamos distinto**
> 1. Escribir la guía de voz y la paleta (#151, #157) al principio, no al final: muchos textos y colores se hicieron antes y hubo que corregirlos.
> 2. Decidir el framework en el primer sprint, contra la checklist del curso (#159): hoy el punto 29 depende de que el profe acepte Flask.
> 3. Hacer textos de carga, errores junto al campo y diálogos propios desde el inicio (#85, #153, #155), en lugar de avisos que desaparecen y el `confirm()` del navegador.

## Ensayo y pendientes

Se completa después del ensayo de la exposición: fecha, quiénes estuvieron y qué puntos no se pudieron mostrar.

| Fecha del ensayo | Asistentes |
|---|---|
| (por definir) | |

| Punto | Qué no se pudo mostrar | Issue pendiente o decisión |
|---|---|---|
| 25 | Justificación de la paleta | #157, después de #138 |
| 29 | App en FastAPI | Pendiente: preguntarle al profe por escrito si Flask es aceptable y anotar su respuesta (quién, cuándo y por qué) en #159 y en `arquitectura.md` |
| (llenar en el ensayo) | | |
