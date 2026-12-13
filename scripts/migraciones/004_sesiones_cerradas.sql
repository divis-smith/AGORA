-- 004: sesiones cerradas al salir (Issue #284, RNF-03).
-- Una base creada antes no tiene la tabla. IF NOT EXISTS porque el servicio
-- también la crea al usarse por primera vez. Debe coincidir con esquema.sql.

CREATE TABLE IF NOT EXISTS sesiones_cerradas (
    sesion_id   TEXT     PRIMARY KEY,
    cerrada_en  DATETIME NOT NULL
);
