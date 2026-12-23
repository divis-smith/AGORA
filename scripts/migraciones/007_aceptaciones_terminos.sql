-- 007: aceptación de los términos y la política de privacidad (Issue #283, RF-01).
-- Las cuentas que ya existían quedan sin fila: no se puede anotar algo que no aceptaron.
-- Debe coincidir con esquema.sql.

CREATE TABLE IF NOT EXISTS aceptaciones_terminos (
    usuario_id   INTEGER  NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    version      TEXT     NOT NULL,
    aceptado_en  DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usuario_id, version)
);
