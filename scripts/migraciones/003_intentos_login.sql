-- 003: intentos fallidos de inicio de sesión (Issue #78, RF-02).
-- Una base creada antes no tiene la tabla. IF NOT EXISTS porque el servicio
-- también la crea al usarse por primera vez. Debe coincidir con esquema.sql.

CREATE TABLE IF NOT EXISTS intentos_login (
    correo        TEXT     PRIMARY KEY,
    fallos        INTEGER  NOT NULL DEFAULT 0,
    ultimo_fallo  DATETIME NOT NULL
);
