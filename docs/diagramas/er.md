# Modelo entidad-relación

Sale de `scripts/esquema.sql` (29 tablas, SQLite). Si la base de datos cambia, este diagrama y el SQL se actualizan juntos en el mismo PR.

```mermaid
erDiagram
    USUARIOS ||--o{ SEGUIDORES : "seguidor_id"
    USUARIOS ||--o{ SEGUIDORES : "seguido_id"
    USUARIOS ||--o{ PUBLICACIONES : "autor_id"
    USUARIOS ||--o{ REACCIONES_PUBLICACION : "usuario_id"
    PUBLICACIONES ||--o{ REACCIONES_PUBLICACION : "publicacion_id"
    PUBLICACIONES ||--o{ COMENTARIOS : "publicacion_id"
    USUARIOS ||--o{ COMENTARIOS : "autor_id"
    COMENTARIOS |o--o{ COMENTARIOS : "padre_id"
    USUARIOS ||--o{ REACCIONES_COMENTARIO : "usuario_id"
    COMENTARIOS ||--o{ REACCIONES_COMENTARIO : "comentario_id"
    USUARIOS |o--o{ FOROS : "creado_por"
    FOROS ||--o{ PREGUNTAS_FORO : "foro_id"
    USUARIOS |o--o{ PREGUNTAS_FORO : "autor_id"
    PREGUNTAS_FORO ||--o{ RESPUESTAS_FORO : "pregunta_id"
    USUARIOS |o--o{ RESPUESTAS_FORO : "autor_id"
    USUARIOS ||--o{ VOTOS_RESPUESTA : "usuario_id"
    RESPUESTAS_FORO ||--o{ VOTOS_RESPUESTA : "respuesta_id"
    USUARIOS ||--o{ PROYECTOS : "autor_id"
    USUARIOS ||--o{ APLAUSOS_PROYECTO : "usuario_id"
    PROYECTOS ||--o{ APLAUSOS_PROYECTO : "proyecto_id"
    PROYECTOS ||--o{ COMENTARIOS_PROYECTO : "proyecto_id"
    USUARIOS ||--o{ COMENTARIOS_PROYECTO : "autor_id"
    USUARIOS ||--o{ EVENTOS : "creador_id"
    USUARIOS ||--o{ ACEPTACIONES_TERMINOS : "usuario_id"
    USUARIOS ||--o{ INSCRIPCIONES_EVENTO : "usuario_id"
    EVENTOS ||--o{ INSCRIPCIONES_EVENTO : "evento_id"
    CONVERSACIONES ||--o{ PARTICIPANTES_CONVERSACION : "conversacion_id"
    USUARIOS ||--o{ PARTICIPANTES_CONVERSACION : "usuario_id"
    CONVERSACIONES ||--o{ MENSAJES : "conversacion_id"
    USUARIOS ||--o{ MENSAJES : "autor_id"
    USUARIOS ||--o{ NOTIFICACIONES : "usuario_id"
    USUARIOS ||--o{ REPORTES : "reportado_por"
    USUARIOS |o--o{ REPORTES : "revisado_por"
    USUARIOS ||--o{ GUARDADOS : "usuario_id"
    PUBLICACIONES ||--o{ GUARDADOS : "publicacion_id"
    USUARIOS ||--o{ PREFERENCIAS_NOTIFICACION : "usuario_id"
    USUARIOS ||--o{ SOLICITUDES_SOPORTE : "usuario_id"
    USUARIOS ||--o{ SUSCRIPCIONES_FORO : "usuario_id"
    FOROS ||--o{ SUSCRIPCIONES_FORO : "foro_id"
    USUARIOS ||--o{ CAMBIOS_ROL : "usuario_id"
    USUARIOS ||--o{ CAMBIOS_ROL : "cambiado_por"

    USUARIOS {
        int id PK
        string nombre
        string correo UK
        string password
        string carrera
        string universidad
        int semestre
        string bio
        string avatar_url
        string rol "estudiante, moderador, admin"
        int verificado
        int activo
        datetime creado_en
    }
    SEGUIDORES {
        int seguidor_id PK, FK
        int seguido_id PK, FK
        datetime creado_en
    }
    PUBLICACIONES {
        int id PK
        int autor_id FK
        string titulo
        string contenido
        string categoria "academico, meme, foro, portafolio, general"
        string hashtags "JSON, hasta 5"
        string imagen_url
        string visibilidad "todos, seguidores, carrera"
        string estado "publicado, borrador, eliminado, pendiente"
        int es_anonimo
        datetime creado_en
        datetime editado_en
    }
    REACCIONES_PUBLICACION {
        int usuario_id PK, FK
        int publicacion_id PK, FK
        string tipo "aplauso, craneo, manos, estrella"
        datetime creado_en
    }
    COMENTARIOS {
        int id PK
        int publicacion_id FK
        int autor_id FK
        string contenido
        int padre_id FK
        datetime creado_en
    }
    REACCIONES_COMENTARIO {
        int usuario_id PK, FK
        int comentario_id PK, FK
        datetime creado_en
    }
    FOROS {
        int id PK
        string nombre UK
        string descripcion
        string categoria
        int creado_por FK
        datetime creado_en
    }
    PREGUNTAS_FORO {
        int id PK
        int foro_id FK
        int autor_id FK
        string tipo "pregunta, apuntes, duda, recurso, debate"
        string titulo
        string contenido
        int es_anonimo
        datetime creado_en
    }
    RESPUESTAS_FORO {
        int id PK
        int pregunta_id FK
        int autor_id FK
        string contenido
        int es_anonimo
        int aceptada
        datetime creado_en
    }
    VOTOS_RESPUESTA {
        int usuario_id PK, FK
        int respuesta_id PK, FK
        int valor
        datetime creado_en
    }
    PROYECTOS {
        int id PK
        int autor_id FK
        string titulo
        string descripcion
        string tecnologias
        string materia
        string estado "en_desarrollo, completado, pausado"
        date fecha_inicio
        date fecha_fin
        string imagen_url
        string repo_url
        string demo_url
        int destacado
        datetime creado_en
    }
    APLAUSOS_PROYECTO {
        int usuario_id PK, FK
        int proyecto_id PK, FK
        datetime creado_en
    }
    COMENTARIOS_PROYECTO {
        int id PK
        int proyecto_id FK
        int autor_id FK
        string contenido
        datetime creado_en
    }
    EVENTOS {
        int id PK
        int creador_id FK
        string titulo
        string descripcion
        string categoria "academico, cultural, deportivo, bienestar"
        date fecha
        time hora_inicio
        time hora_fin
        string lugar
        int cupos
        string organizador
        string agenda
        datetime creado_en
    }
    INSCRIPCIONES_EVENTO {
        int usuario_id PK, FK
        int evento_id PK, FK
        datetime creado_en
    }
    CONVERSACIONES {
        int id PK
        datetime creado_en
        datetime ultimo_msg
    }
    PARTICIPANTES_CONVERSACION {
        int conversacion_id PK, FK
        int usuario_id PK, FK
        int archivada
    }
    MENSAJES {
        int id PK
        int conversacion_id FK
        int autor_id FK
        string contenido
        int leido
        datetime creado_en
    }
    NOTIFICACIONES {
        int id PK
        int usuario_id FK
        string tipo "reaccion, comentario, seguidor, mencion, foro, proyecto, evento, reporte"
        string mensaje
        int leida
        string url
        datetime creado_en
    }
    REPORTES {
        int id PK
        int reportado_por FK
        string tipo "publicacion, comentario, usuario"
        int referencia_id
        string motivo
        string descripcion
        string estado "enviado, en_revision, resuelto, descartado"
        int revisado_por FK
        string resolucion
        datetime creado_en
        datetime resuelto_en
    }
    GUARDADOS {
        int usuario_id PK, FK
        int publicacion_id PK, FK
        datetime creado_en
    }
    PREFERENCIAS_NOTIFICACION {
        int usuario_id PK, FK
        string tipo PK "seguidor, comentario, reaccion, respuesta_foro"
        int activa
    }
    SOLICITUDES_SOPORTE {
        int id PK
        int usuario_id FK
        string asunto "hasta 100 caracteres"
        text mensaje "hasta 1000 caracteres"
        string estado "pendiente"
        datetime creado_en
    }
    SUSCRIPCIONES_FORO {
        int usuario_id PK, FK
        int foro_id PK, FK
        datetime creado_en
    }
    INTENTOS_ACCESO {
        string correo PK "puede no tener cuenta"
        string origen PK "equipo conocido o red, resumidos"
        int fallos "seguidos, hasta 5"
        datetime ultimo_fallo "UTC"
    }
    REGISTROS_RECIENTES {
        int id PK
        string red "resumida, no la IP"
        datetime creado_en "UTC"
    }
    CAMBIOS_ROL {
        int id PK
        int usuario_id FK "a quién"
        int cambiado_por FK "qué administrador"
        string rol_anterior
        string rol_nuevo
        datetime creado_en "UTC"
    }
    ACEPTACIONES_TERMINOS {
        int usuario_id PK, FK
        string version PK "1.0"
        datetime aceptado_en "UTC"
    }
    SESIONES_CERRADAS {
        string sesion_id PK "identificador que va en la cookie"
        datetime cerrada_en "UTC"
    }
```

## Cosas que tener en cuenta
- Hay 10 índices (`esquema.sql`, sección ÍNDICES, Issue #105): publicaciones por `(estado, creado_en)` y por `autor_id`, comentarios y reacciones por `publicacion_id`, notificaciones por `(usuario_id, leida)`, mensajes por `(conversacion_id, creado_en)`, preguntas de foro por `foro_id`, respuestas por `pregunta_id`, reportes por `estado` y eventos por `fecha`. No cambian las tablas ni el diagrama. Una base ya creada los recibe con `python scripts/migrar_db.py` (migración `002_indices.sql`); si agregas uno, hazlo en `esquema.sql` y en una migración nueva.
- Al eliminar un foro, `eliminar_foro` borra también sus filas de `suscripciones_foro` (#97), porque el ON DELETE CASCADE no se aplica.
- Al eliminar una cuenta (#286) la fila de `usuarios` no se borra, porque el `ON DELETE CASCADE` se llevaría su contenido. Se queda sin datos personales: `nombre` pasa a «Cuenta eliminada», `correo` a `cuenta-eliminada-<id>`, `password` queda vacía y `activo` en 0. Sí se borran sus filas de `seguidores`, `guardados`, `notificaciones`, `preferencias_notificacion`, `suscripciones_foro`, `inscripciones_evento`, `solicitudes_soporte` e `intentos_acceso`.
- `intentos_acceso` no se relaciona con `usuarios`: también cuenta los fallos de correos sin cuenta, para que el bloqueo no revele cuáles existen. Cuenta por correo y origen: con 5 fallos seguidos, ese origen espera 10 minutos y los demás no (#289). Entrar bien borra la fila, y las que llevan 24 horas sin intentos se borran solas (#78).
- `registros_recientes` limita a 50 los registros por hora desde una misma red. Guarda un resumen de la IP, no la IP, y borra las filas de más de una hora (#289).
- `sesiones_cerradas` guarda el identificador de cada sesión que se cerró con «Salir», para que una copia de la cookie no sirva. No dice de quién era. Las filas de más de 31 días se borran solas, porque la cookie ya venció (#284).
- `preferencias_notificacion` solo tiene filas de quien guardó sus preferencias en Ajustes; si no hay fila para un tipo, el usuario recibe esa notificación (#94).
- `publicaciones.hashtags` guarda en JSON los hashtags que se escriben como #tema en el contenido, por ejemplo `["#cálculo","#python"]`, o NULL si no hay (#90). `publicaciones.visibilidad` existe pero el código todavía no la usa (RF-10).
- `cambios_rol` guarda cada cambio de rol: a quién, quién lo hizo, el rol anterior, el nuevo y cuándo (#288). La app solo agrega filas. Todavía no hay pantalla para verlas; se consultan en la base de datos.
- `aceptaciones_terminos` guarda qué versión de los términos y la política de privacidad aceptó cada cuenta al registrarse, y cuándo (#283). Las cuentas anteriores y las de demostración no tienen fila.
- `usuarios.verificado` tampoco tiene un flujo que lo cambie (RF-03).
- Los reportes (`reportes.referencia_id`) apuntan a una publicación, un comentario o un usuario según `reportes.tipo`, así que esa relación no la puede forzar la base de datos y no aparece como línea en el diagrama.
- `ON DELETE CASCADE` está en casi todas las claves foráneas: borrar un usuario borra también sus publicaciones, comentarios, mensajes y reacciones.
- La tabla `migraciones_aplicadas (nombre, aplicada_en)` no aparece en el diagrama porque no es del dominio: la crea `scripts/migrar_db.py` para saber qué archivos de `scripts/migraciones/` ya se aplicaron (#126). `crear_db.py` registra todas al crear una base nueva, porque `esquema.sql` ya tiene el estado completo.
