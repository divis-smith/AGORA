# language: es
Característica: Mostrar la contraseña
  Como estudiante
  Quiero mostrar u ocultar lo que escribo en un campo de contraseña
  Para comprobar que no me equivoqué, sobre todo desde el celular

  # Referencia: Issue #111 y RNF-01.

  Escenario: Mostrar la contraseña
    Dado que estoy en el inicio de sesión
    Cuando escribo mi contraseña y pulso "Mostrar"
    Entonces veo lo que escribí
    Y el botón dice "Ocultar"

  Escenario: Ocultarla de nuevo
    Dado que la contraseña se está mostrando
    Cuando pulso "Ocultar"
    Entonces vuelvo a ver puntos en lugar del texto

  Escenario: Otras pantallas con contraseña
    Dado que estoy en el registro o en Ajustes
    Cuando reviso los campos de contraseña
    Entonces cada uno tiene su botón "Mostrar"
