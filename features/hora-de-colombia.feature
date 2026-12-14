# language: es
Característica: Hora de Colombia
  Como estudiante
  Quiero ver las horas y fechas de Colombia
  Para saber cuándo pasó cada cosa

  # Referencia: Issue #316.

  Escenario: Hora de los mensajes
    Dado que envío un mensaje a las 3:41 p. m. en Colombia
    Entonces el mensaje muestra las 15:41 al enviarlo y al recargar la página

  Escenario: Fechas en la noche
    Dado que en Colombia son las 8 p. m. del 13 de diciembre
    Cuando envío un mensaje, hago un reporte o creo una cuenta
    Entonces la fecha que se muestra es 13 de diciembre y no 14
