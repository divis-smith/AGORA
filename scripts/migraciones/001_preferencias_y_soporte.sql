-- 001: tablas que llegaron en el Sprint 3 (#94 y #95).
-- Una base creada en el Sprint 2 no las tiene. IF NOT EXISTS porque los
-- servicios también las crean al usarse por primera vez.

CREATE TABLE IF NOT EXISTS preferencias_notificacion (
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    tipo        TEXT    NOT NULL,
    activa      INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (usuario_id, tipo)
);

CREATE TABLE IF NOT EXISTS solicitudes_soporte (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id  INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    asunto      TEXT    NOT NULL,
    mensaje     TEXT    NOT NULL,
    estado      TEXT    NOT NULL DEFAULT 'pendiente',
    creado_en   DATETIME DEFAULT CURRENT_TIMESTAMP
);
