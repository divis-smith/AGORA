-- Esquema de la base de datos de ÁGORA.

-- 1. USUARIOS
CREATE TABLE IF NOT EXISTS usuarios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT    NOT NULL,
    correo       TEXT    NOT NULL UNIQUE,
    password     TEXT    NOT NULL,
    carrera      TEXT,
    universidad  TEXT,
    semestre     INTEGER,
    bio          TEXT,
    avatar_url   TEXT,
    rol          TEXT    NOT NULL DEFAULT 'estudiante',
                         -- 'estudiante' | 'moderador' | 'admin'
    verificado   INTEGER NOT NULL DEFAULT 0,   -- 1 = verificado
    activo       INTEGER NOT NULL DEFAULT 1,   -- 0 = suspendido/baneado
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 2. SEGUIDORES  (quién sigue a quién)
CREATE TABLE IF NOT EXISTS seguidores (
    seguidor_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    seguido_id   INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (seguidor_id, seguido_id)
);

-- 3. PUBLICACIONES (feed)
CREATE TABLE IF NOT EXISTS publicaciones (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    autor_id     INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo       TEXT    NOT NULL,
    contenido    TEXT    NOT NULL,
    categoria    TEXT    NOT NULL DEFAULT 'general',
                         -- 'academico' | 'meme' | 'foro' | 'portafolio' | 'general'
    hashtags     TEXT,   -- guardados como JSON: ["#ia","#python"]
    imagen_url   TEXT,
    visibilidad  TEXT    NOT NULL DEFAULT 'todos',
                         -- 'todos' | 'seguidores' | 'carrera'
    estado       TEXT    NOT NULL DEFAULT 'publicado',
                         -- 'publicado' | 'borrador' | 'eliminado' | 'pendiente'
    es_anonimo   INTEGER NOT NULL DEFAULT 0,
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP,
    editado_en   DATETIME
);

-- 4. REACCIONES A PUBLICACIONES
CREATE TABLE IF NOT EXISTS reacciones_publicacion (
    usuario_id      INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    publicacion_id  INTEGER NOT NULL REFERENCES publicaciones(id) ON DELETE CASCADE,
    tipo            TEXT    NOT NULL DEFAULT 'aplauso',
                            -- 'aplauso' | 'craneo' | 'manos' | 'estrella'
    creado_en       DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, publicacion_id)
);

-- 5. COMENTARIOS DE PUBLICACIONES
CREATE TABLE IF NOT EXISTS comentarios (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    publicacion_id  INTEGER NOT NULL REFERENCES publicaciones(id) ON DELETE CASCADE,
    autor_id        INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    contenido       TEXT    NOT NULL,
    padre_id        INTEGER REFERENCES comentarios(id) ON DELETE CASCADE,
                    -- NULL = comentario raíz; valor = respuesta a otro comentario
    creado_en       DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 6. REACCIONES A COMENTARIOS (like)
CREATE TABLE IF NOT EXISTS reacciones_comentario (
    usuario_id    INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    comentario_id INTEGER NOT NULL REFERENCES comentarios(id) ON DELETE CASCADE,
    creado_en     DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, comentario_id)
);

-- 7. FOROS
CREATE TABLE IF NOT EXISTS foros (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre       TEXT    NOT NULL UNIQUE,
    descripcion  TEXT,
    categoria    TEXT,   -- 'matematicas' | 'sistemas' | 'campus' | etc.
    creado_por   INTEGER REFERENCES usuarios(id),
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 8. PREGUNTAS DE FORO
CREATE TABLE IF NOT EXISTS preguntas_foro (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    foro_id      INTEGER NOT NULL REFERENCES foros(id) ON DELETE CASCADE,
    autor_id     INTEGER REFERENCES usuarios(id),  -- NULL = anónimo
    tipo         TEXT    NOT NULL DEFAULT 'pregunta',
                         -- 'pregunta' | 'apuntes' | 'duda' | 'recurso' | 'debate'
    titulo       TEXT    NOT NULL,
    contenido    TEXT,
    es_anonimo   INTEGER NOT NULL DEFAULT 0,
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 9. RESPUESTAS DE FORO
CREATE TABLE IF NOT EXISTS respuestas_foro (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    pregunta_id  INTEGER NOT NULL REFERENCES preguntas_foro(id) ON DELETE CASCADE,
    autor_id     INTEGER REFERENCES usuarios(id),
    contenido    TEXT    NOT NULL,
    es_anonimo   INTEGER NOT NULL DEFAULT 0,
    aceptada     INTEGER NOT NULL DEFAULT 0,  -- 1 = respuesta marcada como correcta
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 10. VOTOS A RESPUESTAS DE FORO
CREATE TABLE IF NOT EXISTS votos_respuesta (
    usuario_id   INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    respuesta_id INTEGER NOT NULL REFERENCES respuestas_foro(id) ON DELETE CASCADE,
    valor        INTEGER NOT NULL DEFAULT 1,   -- 1 = upvote, -1 = downvote
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, respuesta_id)
);

-- 11. PROYECTOS (portafolio)
CREATE TABLE IF NOT EXISTS proyectos (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    autor_id     INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo       TEXT    NOT NULL,
    descripcion  TEXT,
    tecnologias  TEXT,   -- JSON: ["Python","Flask","MySQL"]
    materia      TEXT,   -- Ej: "Bases de Datos I · 2025"
    estado       TEXT    NOT NULL DEFAULT 'en_desarrollo',
                         -- 'en_desarrollo' | 'completado' | 'pausado'
    fecha_inicio DATE,
    fecha_fin    DATE,
    imagen_url   TEXT,
    repo_url     TEXT,
    demo_url     TEXT,
    destacado    INTEGER NOT NULL DEFAULT 0,   -- 1 = destacado en perfil
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 12. APLAUSOS A PROYECTOS
CREATE TABLE IF NOT EXISTS aplausos_proyecto (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    proyecto_id INTEGER NOT NULL REFERENCES proyectos(id) ON DELETE CASCADE,
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, proyecto_id)
);

-- 13. COMENTARIOS DE PROYECTOS
CREATE TABLE IF NOT EXISTS comentarios_proyecto (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    proyecto_id INTEGER NOT NULL REFERENCES proyectos(id) ON DELETE CASCADE,
    autor_id    INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    contenido   TEXT    NOT NULL,
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 14. EVENTOS
CREATE TABLE IF NOT EXISTS eventos (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    creador_id   INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    titulo       TEXT    NOT NULL,
    descripcion  TEXT,
    categoria    TEXT    NOT NULL DEFAULT 'academico',
                         -- 'academico' | 'cultural' | 'deportivo' | 'bienestar'
    fecha        DATE    NOT NULL,
    hora_inicio  TIME,
    hora_fin     TIME,
    lugar        TEXT,
    cupos        INTEGER,   -- NULL = sin límite
    organizador  TEXT,      -- Nombre del semillero/grupo organizador
    agenda       TEXT,      -- JSON: [{"hora":"09:00","item":"Apertura"}]
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 15. INSCRIPCIONES A EVENTOS
CREATE TABLE IF NOT EXISTS inscripciones_evento (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    evento_id   INTEGER NOT NULL REFERENCES eventos(id) ON DELETE CASCADE,
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, evento_id)
);

-- 16. CONVERSACIONES DE MENSAJERÍA
CREATE TABLE IF NOT EXISTS conversaciones (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP,
    ultimo_msg   DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS participantes_conversacion (
    conversacion_id  INTEGER NOT NULL REFERENCES conversaciones(id) ON DELETE CASCADE,
    usuario_id       INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    archivada        INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (conversacion_id, usuario_id)
);

-- 17. MENSAJES
CREATE TABLE IF NOT EXISTS mensajes (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    conversacion_id  INTEGER NOT NULL REFERENCES conversaciones(id) ON DELETE CASCADE,
    autor_id         INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    contenido        TEXT    NOT NULL,
    leido            INTEGER NOT NULL DEFAULT 0,
    creado_en        DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 18. NOTIFICACIONES
CREATE TABLE IF NOT EXISTS notificaciones (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id   INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo         TEXT    NOT NULL,
                         -- 'reaccion' | 'comentario' | 'seguidor' | 'mencion'
                         -- 'foro' | 'proyecto' | 'evento' | 'reporte'
    mensaje      TEXT    NOT NULL,
    leida        INTEGER NOT NULL DEFAULT 0,
    url          TEXT,   -- ruta a la que lleva la notificación
    creado_en    DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 19. REPORTES
CREATE TABLE IF NOT EXISTS reportes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    reportado_por   INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo            TEXT    NOT NULL,
                            -- 'publicacion' | 'comentario' | 'usuario'
    referencia_id   INTEGER NOT NULL,   -- id de la publicación/comentario/usuario
    motivo          TEXT    NOT NULL,
    descripcion     TEXT,
    estado          TEXT    NOT NULL DEFAULT 'enviado',
                            -- 'enviado' | 'en_revision' | 'resuelto' | 'descartado'
    revisado_por    INTEGER REFERENCES usuarios(id),
    resolucion      TEXT,
    creado_en       DATETIME DEFAULT CURRENT_TIMESTAMP,
    resuelto_en     DATETIME
);

-- 20. GUARDADOS (bookmarks)
CREATE TABLE IF NOT EXISTS guardados (
    usuario_id      INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    publicacion_id  INTEGER NOT NULL REFERENCES publicaciones(id) ON DELETE CASCADE,
    creado_en       DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, publicacion_id)
);

-- 21. PREFERENCIAS DE NOTIFICACIÓN (Issue #94)
-- Una fila por tipo cuando el usuario guarda sus preferencias en Ajustes.
-- Si no hay fila, el usuario recibe ese tipo de notificación.
CREATE TABLE IF NOT EXISTS preferencias_notificacion (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo        TEXT    NOT NULL,   -- 'seguidor' | 'comentario' | 'reaccion' | 'respuesta_foro'
    activa      INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (usuario_id, tipo)
);

-- 22. SOLICITUDES DE SOPORTE (Issue #95)
-- Se envían desde la página de Ayuda. El panel de administración las mostrará (#96).
CREATE TABLE IF NOT EXISTS solicitudes_soporte (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    asunto      TEXT    NOT NULL,   -- hasta 100 caracteres
    mensaje     TEXT    NOT NULL,   -- hasta 1000 caracteres
    estado      TEXT    NOT NULL DEFAULT 'pendiente',
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 23. SUSCRIPCIONES A FOROS (Issue #97)
-- Al eliminar un foro, servicios/foros.py borra también sus suscripciones
-- (las claves foráneas no se aplican porque PRAGMA foreign_keys está apagado).
CREATE TABLE IF NOT EXISTS suscripciones_foro (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    foro_id     INTEGER NOT NULL REFERENCES foros(id) ON DELETE CASCADE,
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, foro_id)
);

-- 24. INTENTOS DE INICIO DE SESIÓN (Issues #78 y #289)
-- Fallos seguidos por correo y origen (el equipo conocido o la red, resumidos): al quinto hay
-- que esperar 10 minutos. El correo puede no tener cuenta, por eso no apunta a usuarios. Un
-- inicio de sesión correcto borra la fila.
CREATE TABLE IF NOT EXISTS intentos_acceso (
    correo        TEXT     NOT NULL,
    origen        TEXT     NOT NULL,
    fallos        INTEGER  NOT NULL DEFAULT 0,
    ultimo_fallo  DATETIME NOT NULL,
    PRIMARY KEY (correo, origen)
);

-- 25. CAMBIOS DE ROL (Issue #288)
-- Quién cambió el rol de quién y cuándo. Solo se agregan filas; la app nunca las edita ni borra.
CREATE TABLE IF NOT EXISTS cambios_rol (
    id            INTEGER  PRIMARY KEY AUTOINCREMENT,
    usuario_id    INTEGER  NOT NULL REFERENCES usuarios(id),
    cambiado_por  INTEGER  NOT NULL REFERENCES usuarios(id),
    rol_anterior  TEXT     NOT NULL,
    rol_nuevo     TEXT     NOT NULL,
    creado_en     DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 26. SESIONES CERRADAS (Issue #284)
-- La sesión vive en la cookie del navegador. Al salir, su identificador queda aquí para que
-- una copia de la cookie no sirva. Las filas de más de 31 días se borran: la cookie ya venció.
CREATE TABLE IF NOT EXISTS sesiones_cerradas (
    sesion_id   TEXT     PRIMARY KEY,
    cerrada_en  DATETIME NOT NULL
);

-- 27. REGISTROS RECIENTES (Issue #289)
-- Un registro por fila, con la red resumida (no la IP): hasta 50 por hora desde la misma red.
-- Las filas de más de una hora se borran solas.
CREATE TABLE IF NOT EXISTS registros_recientes (
    id         INTEGER  PRIMARY KEY AUTOINCREMENT,
    red        TEXT     NOT NULL,
    creado_en  DATETIME NOT NULL
);

-- 28. ACEPTACIONES DE LOS TÉRMINOS (Issue #283)
-- Qué versión de los términos y la privacidad aceptó cada cuenta al registrarse, y cuándo.
-- Las cuentas creadas antes de #283 y las de demostración no tienen fila.
CREATE TABLE IF NOT EXISTS aceptaciones_terminos (
    usuario_id   INTEGER  NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    version      TEXT     NOT NULL,
    aceptado_en  DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, version)
);

-- 29. ÍNDICES (Issue #105, RNF-04)
-- Aceleran las consultas más repetidas. IF NOT EXISTS para poder volver a cargar el script.
-- Una base ya creada los recibe con la migración 002_indices.sql (python scripts/migrar_db.py).
-- Si agregas o cambias uno aquí, haz lo mismo en una migración nueva.
-- el feed: publicaciones publicadas, de la más reciente a la más antigua
CREATE INDEX IF NOT EXISTS idx_publicaciones_estado_creado ON publicaciones(estado, creado_en);
-- las publicaciones de una persona (perfil)
CREATE INDEX IF NOT EXISTS idx_publicaciones_autor ON publicaciones(autor_id);
-- los comentarios de una publicación y sus conteos
CREATE INDEX IF NOT EXISTS idx_comentarios_publicacion ON comentarios(publicacion_id);
-- las reacciones de una publicación y sus conteos
CREATE INDEX IF NOT EXISTS idx_reacciones_publicacion_publicacion ON reacciones_publicacion(publicacion_id);
-- las notificaciones de una persona y las no leídas
CREATE INDEX IF NOT EXISTS idx_notificaciones_usuario_leida ON notificaciones(usuario_id, leida);
-- los mensajes de una conversación en orden
CREATE INDEX IF NOT EXISTS idx_mensajes_conversacion_creado ON mensajes(conversacion_id, creado_en);
-- las preguntas de un foro
CREATE INDEX IF NOT EXISTS idx_preguntas_foro_foro ON preguntas_foro(foro_id);
-- las respuestas de una pregunta
CREATE INDEX IF NOT EXISTS idx_respuestas_foro_pregunta ON respuestas_foro(pregunta_id);
-- los reportes pendientes del panel de moderación
CREATE INDEX IF NOT EXISTS idx_reportes_estado ON reportes(estado);
-- los próximos eventos de la agenda
CREATE INDEX IF NOT EXISTS idx_eventos_fecha ON eventos(fecha);
