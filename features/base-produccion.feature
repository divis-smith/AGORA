# language: es
Característica: Base de datos de producción
  Como equipo de desarrollo
  Necesito crear la base de datos sin las cuentas ni el contenido de demostración
  Para no publicar un sitio con cuentas de contraseña conocida (admin123, mod123...)

  # Referencia: Issue #73, RNF-02 y RNF-03.

  Escenario: Crear la base sin demostración
    Dado que defino ADMIN_CORREO y ADMIN_PASSWORD
    Cuando ejecuto "python scripts/crear_db.py --sin-demo"
    Entonces se crean las tablas
    Y existe una única cuenta, la de administrador, con esos datos
    Y no existe ninguna publicación, foro, evento ni cuenta de demostración

  Escenario: Faltan los datos del administrador
    Dado que no defino ADMIN_CORREO o ADMIN_PASSWORD
    Cuando ejecuto "python scripts/crear_db.py --sin-demo"
    Entonces veo el mensaje "Define ADMIN_CORREO y ADMIN_PASSWORD para crear el administrador."
    Y no se crea la base

  Escenario: El modo de demostración sigue igual
    Dado que ejecuto "python scripts/crear_db.py" sin opciones
    Cuando entro con admin@agora.edu y admin123
    Entonces entro como administrador
