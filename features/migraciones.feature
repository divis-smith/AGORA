# language: es
Característica: Migraciones de la base de datos
  Como equipo de desarrollo
  Necesito aplicar cambios de esquema a una base ya creada sin perder datos
  Para desplegar versiones nuevas (tablas, índices) sin recrear la base

  # Referencia: Issue #126, RNF-02 y RNF-07.

  Escenario: Aplicar las migraciones pendientes
    Dado que existe una base con datos, creada con la versión anterior
    Cuando ejecuto "python scripts/migrar_db.py"
    Entonces se aplican en orden las migraciones que faltan
    Y los datos anteriores siguen ahí
    Y veo la lista de migraciones aplicadas

  Escenario: La base ya está al día
    Dado que no hay migraciones pendientes
    Cuando ejecuto el comando
    Entonces veo el mensaje "La base de datos ya está al día."
    Y no cambia nada

  Escenario: Una migración falla
    Dado que una migración tiene un error
    Cuando ejecuto el comando
    Entonces esa migración se deshace y la base queda como estaba
    Y veo el nombre de la migración y el error
    Y no se aplican las siguientes
