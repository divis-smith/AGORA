# language: es
Característica: Hora de Colombia y botón completo en Notificaciones y Moderación
  Como usuario de Ágora (estudiante o moderador)
  Quiero ver la hora de Colombia en Notificaciones y Moderación, y los botones completos en el celular
  Para saber cuándo pasó cada cosa y usar Notificaciones desde el teléfono

  # Referencia: Issue #333, RF-34, RF-41 y RNF-10.

  Escenario: Hora de una notificación
    Dado que recibí una notificación a las 22:32 del 14 de diciembre, hora de Colombia
    Cuando abro /notificaciones
    Entonces veo «2026-12-14 22:32» y no la hora UTC

  Escenario: Hora de un reporte
    Dado que soy moderador y hay un reporte abierto
    Cuando abro /moderacion
    Entonces veo la fecha y la hora del reporte en hora de Colombia

  Escenario: Notificaciones sin leer en el celular
    Dado que tengo notificaciones sin leer
    Cuando abro /notificaciones con 375 px de ancho
    Entonces el botón «Marcar todas como leídas» se ve completo
    Y no hay desplazamiento horizontal
