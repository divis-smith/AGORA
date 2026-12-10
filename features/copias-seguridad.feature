# language: es
Característica: Copia de seguridad
  Como equipo de desarrollo
  Necesito un comando que haga una copia de la base de datos
  Para poder recuperar la información si algo falla

  # Referencia: Issue #74 y RNF-02.

  Escenario: Respaldar la base
    Dado que existe la base de datos
    Cuando ejecuto "python scripts/respaldar_db.py"
    Entonces se crea un archivo con la fecha en data/respaldos/
    Y al abrirlo tiene las mismas tablas que la base original

  Escenario: Respaldar dos veces el mismo día
    Dado que ya hice un respaldo hoy
    Cuando ejecuto el comando otra vez
    Entonces el segundo archivo no reemplaza al primero

  Escenario: No existe la base de datos
    Dado que no existe la base de datos
    Cuando ejecuto el comando
    Entonces veo el mensaje "No se encontró la base de datos en" seguido de la ruta
    Y no se crea ningún archivo
