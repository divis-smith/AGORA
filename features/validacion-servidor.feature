# language: es
Característica: Validación de textos y correo en el servidor
  Como equipo de desarrollo
  Necesitamos que el servidor revise el largo de los textos y el formato del correo
  Para que no dependan solo del HTML, que se puede saltar

  # Referencia: Issue #110, RNF-03 y relacionados RF-01, RF-16 y RF-22.
  # Pruebas automáticas: tests/test_validacion_servidor.py

  Escenario: Correo con formato inválido en el registro
    Dado que estoy en el registro
    Cuando envío el correo "abc" saltándome la validación del navegador
    Entonces veo el mensaje "Escribe un correo válido."
    Y no se crea una cuenta

  Escenario: Correo con formato inválido en Ajustes
    Dado que estoy en Ajustes
    Cuando cambio mi correo por "abc" saltándome la validación del navegador
    Entonces veo el mensaje "Escribe un correo válido."
    Y mi correo no cambia

  Escenario: Perfil con textos demasiado largos
    Dado que estoy en Ajustes
    Cuando envío un nombre de 81 caracteres o una biografía de 301
    Entonces veo "El nombre no puede tener más de 80 caracteres." o "La biografía no puede superar 300 caracteres."
    Y el perfil no cambia

  Escenario: Pregunta de foro demasiado larga
    Dado que estoy en un foro
    Cuando envío una pregunta con título de más de 200 caracteres
    Entonces veo el mensaje "El título no puede superar 200 caracteres."
    Y no se publica

  Escenario: Evento demasiado largo
    Dado que creo o edito un evento
    Cuando envío un título de más de 120 caracteres
    Entonces veo el mensaje "El título no puede superar 120 caracteres."
    Y el evento no se guarda

  Escenario: Un texto del largo máximo con saltos de línea
    Dado que escribí una biografía de 300 caracteres con varios renglones
    Cuando la guardo
    Entonces el perfil se actualiza
