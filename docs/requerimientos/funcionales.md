# Requerimientos funcionales (línea base)

El documento de diagramas de Agora (`docs/legacy/Diagramas_ICONIX.drawio`) trae la descripción del problema y los casos de uso por módulo, pero no una lista numerada de requerimientos. Esta lista la armamos a partir de esos casos de uso, agrupados por módulo y numerados desde el RF-01. Los requerimientos nuevos siguen desde el RF-45 y entran como Issue con la plantilla.

En la columna Estado anotamos si el requerimiento ya está hecho en `main`: "Sí" cuando la operación principal existe en el código, "Parcial" cuando falta algo y "No" cuando no existe. Entre paréntesis va la explicación.

| ID | Módulo | Descripción | Estado |
|---|---|---|---|
| RF-01 | Autenticación | El sistema debe permitir registrar una cuenta nueva con nombre, correo, carrera, universidad y contraseña. La cuenta nace con rol estudiante. | Sí |
| RF-02 | Autenticación | El sistema debe permitir iniciar y cerrar sesión con correo y contraseña, asignando el rol de la cuenta (estudiante, moderador o administrador). Una cuenta suspendida no puede entrar y pierde su sesión abierta. | Sí |
| RF-03 | Autenticación | El sistema debe permitir verificar la cuenta del usuario. | No: la tabla `usuarios` tiene el campo `verificado`, pero ningún flujo lo cambia |
| RF-04 | Autenticación | El sistema debe permitir recuperar la contraseña. | No |
| RF-05 | Feed | El sistema debe mostrar el feed de publicaciones y permitir filtrarlo por categoría (académico, meme, foro, portafolio, general). | Sí: el orden es por fecha; no hay feed personalizado |
| RF-06 | Feed | El sistema debe permitir crear una publicación con título, contenido, categoría, imagen opcional y opción de publicar de forma anónima. | Sí |
| RF-07 | Feed | El sistema debe permitir al autor editar y eliminar sus publicaciones. | Sí |
| RF-08 | Feed | El sistema debe permitir reaccionar a una publicación y quitar la reacción. | Sí |
| RF-09 | Feed | El sistema debe permitir comentar una publicación y consultar sus comentarios. | Sí: comentar y listar; las respuestas anidadas (`padre_id`) y las reacciones a comentarios existen en la base de datos pero no en el código |
| RF-10 | Feed | El sistema debe permitir agregar hashtags a las publicaciones y elegir su visibilidad (todos, seguidores o carrera). | Parcial: los hashtags se escriben como #tema en el contenido; al publicar y al editar se guardan en `publicaciones.hashtags` (máximo 5, de hasta 30 caracteres, sin repetir) y se muestran en el feed y en el detalle (#90). Las publicaciones de un hashtag se ven en `/hashtag/<tema>` (#91). Falta elegir la visibilidad (la columna `visibilidad` existe pero no se usa) |
| RF-11 | Perfil | El sistema debe permitir consultar el perfil propio y el de otros usuarios con sus publicaciones y estadísticas. | Sí |
| RF-12 | Perfil | El sistema debe permitir seguir y dejar de seguir a otros usuarios y consultar la lista de seguidores y de seguidos. | Sí |
| RF-13 | Perfil | El sistema debe permitir crear proyectos en el portafolio (con imagen opcional), consultar el portafolio y aplaudir proyectos. | Sí: las URL del repositorio y de la demo solo aceptan HTTP(S); las URL con esquemas no permitidos de proyectos anteriores no se muestran (#80) |
| RF-14 | Perfil | El sistema debe permitir ver el detalle de un proyecto, editarlo, eliminarlo y comentarlo. | Parcial: se puede abrir el detalle de un proyecto desde el portafolio (autor, descripción, tecnologías, estado, enlaces, aplausos y comentarios), aplaudirlo y comentarlo; faltan editar y eliminar |
| RF-15 | Foros | El sistema debe permitir consultar los foros y las preguntas de cada uno. | Sí |
| RF-16 | Foros | El sistema debe permitir crear preguntas en un foro (tipos: pregunta, apuntes, duda, recurso y debate), con opción anónima. | Sí |
| RF-17 | Foros | El sistema debe permitir responder preguntas, votar las respuestas y que el autor marque una como aceptada. | Sí |
| RF-18 | Foros | El sistema debe permitir suscribirse a un foro. | Sí: en el detalle de un foro el botón "Suscribirme" suscribe y "Suscrito ✓" cancela; se guarda en `suscripciones_foro` (#97). Avisar de preguntas nuevas a los suscritos queda para otra historia |
| RF-19 | Explorar | El sistema debe permitir buscar publicaciones, personas y foros por texto. | Sí |
| RF-20 | Explorar | El sistema debe permitir buscar proyectos. | Sí |
| RF-21 | Explorar | El sistema debe mostrar tendencias y el detalle de cada tendencia. | Parcial: lista las publicaciones más populares de la semana y se llega desde el menú. Cada hashtag de una publicación lleva a `/hashtag/<tema>`, con todas las publicaciones que lo usan, la más reciente primero (#91). Falta la sección de hashtags populares en Tendencias |
| RF-22 | Ajustes | El sistema debe permitir modificar el perfil (nombre, biografía, carrera, universidad y foto). | Sí |
| RF-23 | Ajustes | El sistema debe permitir cambiar el correo y la contraseña, pidiendo la contraseña actual. | Sí |
| RF-24 | Ajustes | El sistema debe permitir configurar la privacidad, las notificaciones, la apariencia y el idioma. | Parcial: en Ajustes, sección "Notificaciones", se elige si recibir avisos de nuevos seguidores, comentarios y respuestas en foros (#94); se guarda en `preferencias_notificacion`. En la sección "Apariencia" se elige tema Oscuro, Claro o Automático (según el dispositivo); se guarda en el navegador y el oscuro sigue siendo el de siempre (#113). Faltan privacidad e idioma, y guardar el tema en la cuenta |
| RF-25 | Ayuda | El sistema debe ofrecer una sección de ayuda y soporte con preguntas frecuentes y un canal de contacto. | Parcial: la página `/ayuda` tiene preguntas frecuentes que describen solo lo que existe, con los nombres de la pantalla (#156), y un formulario para enviar una solicitud de soporte, que queda en `solicitudes_soporte` con estado "pendiente" (#95). Se quitó el correo `soporte@agora.edu.co` porque no hay un buzón confirmado. Falta verlas desde el panel (#96) |
| RF-26 | Eventos | El sistema debe permitir consultar los eventos próximos por categoría y ver el detalle de cada uno. | Sí |
| RF-27 | Eventos | El sistema debe permitir crear un evento con fecha, hora, lugar, cupos y organizador, validando que la fecha no sea anterior a hoy (hora de Colombia), que la hora de fin sea posterior a la de inicio y que los cupos sean un entero mayor que cero. | Sí |
| RF-28 | Eventos | El sistema debe permitir al creador editar su evento, con las mismas validaciones de fecha, hora y cupos, y sin bajar los cupos por debajo de los inscritos. | Sí |
| RF-29 | Eventos | El sistema debe permitir eliminar un evento al creador, al moderador o al administrador. | Sí |
| RF-30 | Eventos | El sistema debe permitir inscribirse a un evento y cancelar la inscripción, respetando el cupo. | Sí |
| RF-31 | Eventos | El sistema debe permitir ver los participantes de un evento. | Sí |
| RF-32 | Reportes | El sistema debe permitir reportar una publicación, un comentario o un usuario, evitando reportes duplicados abiertos. | Parcial: se puede reportar una publicación desde su detalle (botón «⚑ Reportar» y modal) y nadie puede reportar su propio contenido; faltan los botones para comentarios y usuarios, y las plantillas `reportar_*.html` siguen sin ruta |
| RF-33 | Reportes | El sistema debe permitir al usuario consultar el estado de sus reportes. | Sí: `/reportes` muestra el estado actual y la resolución genérica cuando un moderador actuó; los reportes ignorados aparecen como descartados y los abiertos no muestran resolución |
| RF-34 | Moderación | El sistema debe permitir al moderador y al administrador revisar los reportes abiertos. | Sí |
| RF-35 | Moderación | El sistema debe permitir resolver un reporte: ignorarlo, eliminar el contenido o suspender al usuario. | Sí: ignorar deja el reporte como `descartado`; eliminar o suspender lo deja como `resuelto` y registra una resolución genérica y la fecha de cierre |
| RF-36 | Moderación | El sistema debe permitir aprobar publicaciones pendientes y levantar las sanciones. | Parcial: una cuenta suspendida se reactiva desde `/admin/usuarios` (#20). El estado `pendiente` existe en la base de datos pero no se usa |
| RF-37 | Administración | El sistema debe ofrecer al administrador un panel con estadísticas (usuarios activos, publicaciones totales, reportes abiertos y eventos próximos). | Sí: `/admin` muestra los cuatro totales y enlaza a moderación; solo entra el administrador (enlace "Administración" en el menú lateral). Gestión de usuarios enlaza a `/admin/usuarios`, gestión de foros a `/admin/foros` y estadísticas a `/admin/estadisticas`, que muestra los posts por categoría, el top 5 de publicadores (sin contar publicaciones anónimas) y los registros por día de los últimos 7 días (#33) |
| RF-38 | Administración | El sistema debe permitir al administrador gestionar usuarios (banear, desbanear, editar y cambiar el rol). | Parcial: en `/admin/usuarios` el administrador busca usuarios por nombre o correo y cambia su rol, y suspende o reactiva cuentas (no puede cambiar su propio rol ni suspenderse a sí mismo). Falta editar sus datos |
| RF-39 | Administración | El sistema debe permitir al administrador gestionar los foros (crear, editar y eliminar). | Parcial: en `/admin/foros` el administrador crea foros (nombre único sin importar mayúsculas, categoría de una lista fija) y los elimina con sus preguntas, respuestas y votos (#32). Falta editarlos |
| RF-40 | Notificaciones | El sistema debe generar notificaciones por eventos relevantes (seguidores nuevos, reacciones, comentarios, respuestas en foros, eventos, mensajes y reportes). | Parcial: se guarda una notificación cuando alguien te sigue, comenta tu publicación, reacciona a tu publicación (#98) o responde tu pregunta en un foro (no cuando es tu propia acción); cada usuario puede desactivar estos tipos en Ajustes (#94). Faltan eventos, mensajes y reportes |
| RF-41 | Notificaciones | El sistema debe permitir consultar las notificaciones y marcarlas como leídas. | Sí: en `/notificaciones` se marca una sola (botón ✓ o al abrirla) o todas a la vez; abrir la página ya no las marca |
| RF-42 | Notificaciones | El sistema debe permitir eliminar notificaciones. | Sí: botón ✕ en cada notificación de `/notificaciones` |
| RF-43 | Mensajería | El sistema debe permitir consultar las conversaciones, con el contador de no leídos, y archivarlas. | Sí |
| RF-44 | Mensajería | El sistema debe permitir enviar y recibir mensajes privados en tiempo real. | Sí: usa Socket.IO |
| RF-45 | Feed | El sistema debe permitir al estudiante guardar una publicación para verla después, quitarla de sus guardados y consultar la lista de lo que guardó. | Sí: en el detalle de una publicación el botón "Guardar" la guarda y "Guardado" la quita (#92); la página "Guardados" del menú lista lo guardado, la última primero (#93) |

Las pantallas de administración de publicaciones y de eventos que aparecen en el documento (10.2 y 10.4) hoy se cubren con la moderación de reportes (RF-35) y con la eliminación de eventos por moderador (RF-29); no existen como pantallas propias.

El estado lo sacamos leyendo el código, corriendo los 72 tests y visitando cada ruta con cuentas de prueba (estudiante, moderador y administrador). Cuando escribamos el Gherkin de cada requerimiento lo confirmamos corriendo la aplicación y ajustamos esta tabla.
