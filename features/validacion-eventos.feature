# language: es
Característica: Validaciones de eventos
  Como organizador de un evento
  Quiero que Ágora me impida guardar fechas, horas o cupos que no tienen sentido
  Para que los eventos publicados sean correctos

  # Referencia: Issue #101, RF-27 y RF-28.
  # Pruebas automáticas: tests/test_validar_eventos.py

  Escenario: Fecha en el pasado
    Dado que estoy creando un evento
    Cuando escribo la fecha de ayer y pulso "Publicar evento"
    Entonces veo el mensaje "La fecha del evento no puede ser anterior a hoy."
    Y no se crea el evento

  Escenario: La fecha de hoy es la de Colombia
    Dado que en Colombia son las 9 p. m. del 8 de diciembre
    Y que el servidor ya marca el 9 de diciembre
    Cuando creo un evento con fecha 8 de diciembre
    Entonces el evento se acepta porque todavía es hoy en Colombia

  Escenario: Hora de fin antes de la de inicio
    Dado que estoy creando un evento
    Cuando escribo hora de inicio 10:00 y hora de fin 09:00
    Entonces veo el mensaje "La hora de fin debe ser posterior a la de inicio."
    Y no se crea el evento

  Escenario: Cupos menores que los inscritos
    Dado que mi evento tiene 8 inscritos
    Cuando edito los cupos y escribo 5
    Entonces veo el mensaje "Los cupos no pueden ser menores que los 8 inscritos."
    Y los cupos no cambian

  Escenario: Cupos vacíos significan sin límite
    Dado que estoy creando un evento
    Cuando dejo los cupos vacíos y lo publico
    Entonces el evento se crea sin límite de cupos

  Escenario: Corregir un evento que ya pasó
    Dado que mi evento ya pasó
    Cuando edito su título sin cambiar la fecha
    Entonces el cambio se guarda
