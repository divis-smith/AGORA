# Guía de voz y tono de Ágora

Cómo escribimos cada texto de la interfaz (botones, avisos, errores, ayuda, listas vacías) para que Ágora suene como una sola voz (Issue #151, RNF-09). La siguen #152, #153, #155 y #156, y cualquier PR que agregue o cambie textos.

## La voz: la plaza de tu universidad

Ágora se presenta como «La plaza de tu universidad» y «Tu plaza académica». La voz sale de esa idea: un lugar común donde te encuentras con tus compañeros. Por eso Ágora habla así:

| Ágora es | Ágora no es |
|---|---|
| **Cercana.** Te habla de tú, como un compañero que ya conoce la plaza. | Un sistema que da órdenes ni un manual técnico. |
| **Clara.** Dice qué pasó y qué puedes hacer después, con frases cortas. | Ambigua: «Acción no válida.» no te dice qué hacer. |
| **Respetuosa.** Si algo falla, explica sin culparte. | Fría ni burlona. |
| **En español.** Usa las palabras del glosario. | Una mezcla con inglés: «post», «upvote», «feed» sin decidir. |

Ejemplos reales que ya suenan como Ágora:

- «La comunidad está tranquila.» (moderación, cuando no hay reportes pendientes)
- «Aún no hay inscritos. ¡Sé el primero!» (evento sin inscritos)
- «Solicitud enviada. El equipo la revisará.» (Ayuda)
- «No puedes abrir un chat contigo mismo.» (mensajes)

## Reglas generales

1. **Tutea siempre:** «Escribe tu pregunta», no «Escriba su pregunta».
2. **Primero lo importante:** qué pasó y, si hace falta, qué hacer. Una idea por frase.
3. **Frases completas con mayúscula inicial y punto final.** Los botones, títulos y etiquetas van sin punto.
4. **Mayúscula solo en la primera palabra:** «Mis reportes», no «Mis Reportes»; «Cambiar contraseña», no «Cambiar Contraseña».
5. **Nada de detalles técnicos** en lo que ve el usuario: ni excepciones, ni rutas, ni códigos (`{e}` lo resuelve #81).
6. **Signos de exclamación solo para celebrar algo que hizo la persona** («¡Proyecto publicado!»). Nunca en errores.
7. **Emojis e íconos solo de apoyo** (⚑ Reportar, ✓ Marcar como correcta). El texto tiene que entenderse sin ellos, y un botón nunca es solo un ícono («✕» solo no dice qué hace).

## El tono según el momento

La voz es siempre la misma. Lo que cambia es el tono según lo que está pasando.

### Éxito: confirmar y seguir

Corto, en pasado y, si ayuda, con el siguiente paso.

| Así sí | Así no |
|---|---|
| «Publicación creada.» / «¡Publicación creada!» | «Operación realizada con éxito.» |
| «Solicitud enviada. El equipo la revisará.» | «Enviado.» |
| «Preferencias guardadas.» | «Los cambios han sido guardados correctamente en el sistema.» |

### Error: qué pasó y cómo arreglarlo

Sin culpa y sin tecnicismos. Si se puede, di la regla que no se cumplió.

| Así sí | Así no |
|---|---|
| «El título no puede superar 120 caracteres.» | «Error de validación.» |
| «La contraseña debe tener al menos 6 caracteres.» | «Contraseña inválida.» |
| «Solo quien creó el evento puede editarlo.» | «Sin permiso.» |
| «No pudimos publicar. Intenta de nuevo en un momento.» | «Error al publicar: database is locked» |

### Duda: explicar y orientar

En la ayuda, las listas vacías y los textos de apoyo de los campos, explica por qué la pantalla está así y qué puedes hacer.

| Así sí | Así no |
|---|---|
| «Aún no hay inscritos. ¡Sé el primero!» | «Sin datos.» |
| «No tienes conversaciones. Escríbele a alguien desde su perfil.» | «Vacío.» |
| «JPG, PNG o WebP, máximo 2 MB.» (debajo del campo) | Descubrir el límite cuando falla la subida. |

### Urgencia: acciones que no se pueden deshacer

Di exactamente qué se pierde y que no hay vuelta atrás. «Cancelar» siempre a la vista (#153).

| Así sí | Así no |
|---|---|
| «¿Eliminar esta publicación? Se borran también sus comentarios y reacciones. No se puede deshacer.» | «¿Está seguro?» |
| «¿Suspender a Ana? No podrá iniciar sesión hasta que la reactives.» | «Confirmar acción.» |

## Botones y enlaces: verbo + objeto

Un botón dice qué va a pasar al pulsarlo: un **verbo en infinitivo** y el **objeto** sobre el que actúa.

| Así sí | Así no |
|---|---|
| «Enviar reporte» | «Enviar» |
| «Enviar solicitud» | «Enviar» |
| «Actualizar correo» | «Cambiar» |
| «Marcar como correcta» | «✓» |
| «Eliminar publicación» | «✕» |
| «Ver todos los foros» | «Todo» |

Se puede omitir el objeto solo cuando es obvio y está junto al botón (por ejemplo, «Cancelar» en un diálogo). Los enlaces de vuelta dicen a dónde llevan: «← Volver a la publicación».

## Glosario: un término por concepto

Cada concepto tiene un solo nombre en toda la interfaz. Si el texto se refiere a algo que está en pantalla, se escribe **exactamente** como aparece en ella.

| Concepto | Término aprobado | No usar |
|---|---|---|
| Lo que alguien comparte en el muro | **publicación**, publicaciones | post, posts, entrada |
| Respuesta a una publicación o a un proyecto | **comentario** | reply |
| Respuesta en un foro | **respuesta**; la buena es la **respuesta correcta** | comentario (en foros), solución |
| Lo que se pregunta en un foro | **pregunta** | hilo, tema, thread |
| Espacio de preguntas de una materia o tema | **foro** | grupo, comunidad |
| Trabajo que alguien muestra | **proyecto**, en el **portafolio** | repo, trabajo |
| Actividad con fecha | **evento**; asistir es **inscribirse** | meetup, registrarse (para eventos) |
| Votar en foros | **votar a favor** (▲) y **votar en contra** (▼) | upvote, downvote, like |
| Reacción a una publicación | **reaccionar**, reacción | like, me gusta |
| Seguir a otra persona | **seguir**, seguidores, seguidos | follow |
| Aviso de actividad | **notificación** | alerta, notif |
| Conversación privada | **mensaje**, **conversación** | chat (en textos; el ícono 💬 sí) |
| Aviso a moderación | **reporte**, reportar | denuncia, queja |
| Publicar sin nombre | **anónimo**: «Publicar como anónimo» | incógnito |
| Guardar para leer después | **guardar**, **guardados** | favoritos, bookmarks |
| Cuenta bloqueada por moderación | **suspender** / **reactivar** | banear, bloquear |
| Personas según su rol | **estudiante**, **moderador**, **administrador** | user, admin (en textos), mod |

### Pendiente de aprobación del PO

Estas decisiones son del Product Owner (Divis). Hasta que las apruebe, la interfaz sigue usando el término actual:

| Concepto | Hoy en pantalla | Propuesta | Motivo |
|---|---|---|---|
| Página principal con las publicaciones | «Feed» | **Inicio** | Es la única palabra en inglés del menú lateral. «Inicio» describe lo mismo y se entiende sin traducción. |
| Buscar personas, foros y proyectos | «Explorar» | **Explorar** (se mantiene) | Ya es español y verbo, como la regla de botones. |
| Votos en foros | ▲ / ▼, «upvote» y «downvote» en la Ayuda | **votar a favor / votar en contra** | Lo dice el glosario. |
| Mensajes privados | «Mensajería» en el menú | **Mensajes** | Es más corto y es el mismo término del glosario. |
| Mis reportes | «Mis Reportes» | **Mis reportes** | Regla 4: mayúscula solo en la primera palabra. |

## Textos que hoy no siguen la guía

Revisión del 2026-12-09, antes de #152. Es el punto de partida de #152 (botones y términos), #153 (permisos y confirmaciones) y #81 (errores técnicos). Las filas de #152 las corrige el PR #198 en las plantillas.

| Dónde | Hoy | Debería ser | Issue |
|---|---|---|---|
| Inicio de sesión, perfil, perfil de otro usuario | «Posts» en las cifras | «Publicaciones» | #152 |
| Explorar | «Busca posts, personas…», «Posts (N)», «Posts recientes» | «publicaciones» | #152 |
| Tendencias | «Posts más populares esta semana» | «Publicaciones más populares esta semana» | #152 |
| Panel y estadísticas | «Posts por categoría» | «Publicaciones por categoría» | #152 |
| Editar publicación | «← Volver al post» | «← Volver a la publicación» | #152 |
| Mensajes, perfil, administración | «✕» (archivar, eliminar), «Enviar», «Cambiar», «VER →» | «Archivar», «✕ Eliminar», «Enviar mensaje», «Cambiar rol», «Ver publicación →» | #152 |
| Confirmación de eliminar publicación | «Eliminar →» | «Eliminar publicación» | #153 (hecho) |
| Mis reportes | estado «en revision» (sin tilde) | «en revisión» | #152 |
| Rutas de foros y eventos | «Sin permiso.», «Acción no válida.» | Explicar quién puede hacerlo | #153 (hecho) |
| Rutas varias | «Error al publicar: {e}», «Error: {e}» | Mensaje sin detalles técnicos | #81 |

## Antes de abrir un PR con textos

- [ ] ¿Cada botón tiene verbo y objeto?
- [ ] ¿Usé los términos del glosario y no los de «No usar»?
- [ ] ¿Los errores dicen qué pasó y cómo arreglarlo, sin detalles técnicos?
- [ ] ¿Las acciones que no se deshacen lo dicen?
- [ ] Si cambié un texto que comparan las pruebas o los `.feature`, ¿los actualicé en el mismo PR?
