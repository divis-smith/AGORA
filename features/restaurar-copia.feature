# language: es
Característica: Restaurar una copia
  Como equipo de desarrollo
  Necesito un comando que restaure la base de datos desde una copia
  Para recuperar la información si algo falla

  # Referencia: Issue #130 y RNF-02. La aplicación debe estar detenida al restaurar.

  Escenario: Restaurar una copia válida
    Dado que existe una copia hecha con scripts/respaldar_db.py
    Cuando ejecuto "python scripts/restaurar_db.py <archivo>"
    Entonces la base queda igual que en la copia

  Escenario: La copia no es válida
    Dado que el archivo no existe o no es una base SQLite
    Cuando ejecuto el comando
    Entonces veo el mensaje "No se pudo restaurar: el archivo no es una copia válida."
    Y la base actual no cambia

  Escenario: No se pierde la base actual
    Dado que ya existe una base con datos
    Cuando restauro otra copia
    Entonces antes se guarda una copia de la base actual
