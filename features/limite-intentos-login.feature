# language: es
Característica: Límite de intentos de inicio de sesión
  Como persona con una cuenta en Ágora
  Quiero que se bloqueen los intentos repetidos con mi correo
  Para que nadie pueda adivinar mi contraseña probando muchas

  # Referencia: Issues #78 y #289 (desde #289 se cuenta por correo y origen), RNF-03 y RF-02. Pruebas automáticas: tests/test_intentos_login.py

  Escenario: Bloqueo después de 5 intentos fallidos
    Dado que escribí mal la contraseña 5 veces seguidas con el mismo correo
    Cuando intento entrar de nuevo, aunque la contraseña sea correcta
    Entonces veo el mensaje "Demasiados intentos. Espera 10 minutos e inténtalo de nuevo."
    Y no se inicia sesión

  Escenario: El bloqueo termina a los 10 minutos
    Dado que mi correo quedó bloqueado por 5 intentos fallidos
    Cuando pasan 10 minutos desde el último fallo
    Y entro con la contraseña correcta
    Entonces se inicia sesión

  Escenario: Un inicio de sesión correcto reinicia la cuenta
    Dado que fallé 4 veces seguidas
    Cuando entro con la contraseña correcta
    Entonces se inicia sesión
    Y la cuenta de intentos fallidos vuelve a cero

  Escenario: El bloqueo no revela si el correo existe
    Dado que nadie tiene una cuenta con el correo "nadie@correounivalle.edu"
    Cuando alguien falla 5 veces con ese correo y lo intenta otra vez
    Entonces ve el mismo mensaje de bloqueo

  Escenario: El bloqueo es de un solo correo
    Dado que un correo quedó bloqueado
    Cuando otra persona entra con su propio correo y su contraseña correcta
    Entonces se inicia sesión
