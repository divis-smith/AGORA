-- 006: límites de acceso por origen (Issue #289, RF-01 y RF-02).
-- Los fallos se cuentan por correo y origen, para que nadie bloquee a otra persona.
-- intentos_login solo contaba por correo; sus filas duraban un día, así que no se copian.
-- Debe coincidir con esquema.sql.

CREATE TABLE IF NOT EXISTS intentos_acceso (
    correo        TEXT     NOT NULL,
    origen        TEXT     NOT NULL,
    fallos        INTEGER  NOT NULL DEFAULT 0,
    ultimo_fallo  DATETIME NOT NULL,
    PRIMARY KEY (correo, origen)
);

CREATE TABLE IF NOT EXISTS registros_recientes (
    id         INTEGER  PRIMARY KEY AUTOINCREMENT,
    red        TEXT     NOT NULL,
    creado_en  DATETIME NOT NULL
);

DROP TABLE IF EXISTS intentos_login;
