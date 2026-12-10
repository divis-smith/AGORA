-- 002: índices de las consultas más repetidas (Issue #105, RNF-04).
-- Una base creada antes no los tiene. IF NOT EXISTS: se puede aplicar sobre una base
-- que ya tenga alguno. Debe coincidir con la sección ÍNDICES de esquema.sql.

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
