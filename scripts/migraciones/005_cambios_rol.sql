-- 005: registro de cambios de rol (Issue #288, RF-38).
-- Una base creada antes no tiene la tabla. IF NOT EXISTS porque el servicio
-- también la crea al usarse por primera vez. Debe coincidir con esquema.sql.

CREATE TABLE IF NOT EXISTS cambios_rol (
    id            INTEGER  PRIMARY KEY AUTOINCREMENT,
    usuario_id    INTEGER  NOT NULL REFERENCES usuarios(id),
    cambiado_por  INTEGER  NOT NULL REFERENCES usuarios(id),
    rol_anterior  TEXT     NOT NULL,
    rol_nuevo     TEXT     NOT NULL,
    creado_en     DATETIME DEFAULT CURRENT_TIMESTAMP
);
