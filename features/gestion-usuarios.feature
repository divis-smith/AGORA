# language: es
Característica: Gestión de usuarios y roles
  Como administrador
  Quiero buscar usuarios por nombre o correo y cambiar su rol
  Para nombrar moderadores sin tocar la base de datos

  # Referencia: Issues #19, #288 y #313, RF-38.
  # Pruebas automáticas: tests/test_gestion_usuarios.py

  Escenario: Buscar un usuario
    Dado que soy administrador y estoy en "Gestión de usuarios"
    Cuando busco "vale"
    Entonces veo solo los usuarios cuyo nombre o correo contiene "vale"

  Escenario: Cambiar el rol de un estudiante a moderador
    Dado que soy administrador y veo a un estudiante en la lista
    Cuando elijo el rol "Moderador" y pulso "Cambiar"
    Entonces veo el mensaje "Rol actualizado."
    Y esa persona puede abrir la pantalla de moderación

  Escenario: Cambio de rol
    Dado que un administrador cambia el rol de un usuario
    Entonces queda guardado quién hizo el cambio, a quién se lo hizo y cuándo

  Escenario: Cambiar el rol sin elegir otro
    Dado que soy administrador y una persona es estudiante
    Cuando pulso "Cambiar rol" sin elegir un rol distinto
    Entonces veo el mensaje "Esa persona ya tiene ese rol. Elige otro en la lista."

  Escenario: Intentar cambiar mi propio rol
    Dado que soy administrador
    Cuando intento cambiar mi propio rol
    Entonces veo el mensaje "No puedes cambiar tu propio rol."
    Y mi rol sigue siendo administrador
