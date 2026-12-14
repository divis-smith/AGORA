# language: es
Característica: Estado en línea real
  Como estudiante
  Quiero saber si la otra persona del chat está conectada
  Para saber si me puede responder ahora

  # Referencia: Issue #316 (RF-44).

  Escenario: La otra persona está conectada
    Dado que la otra persona tiene Ágora abierta
    Cuando abro el chat con esa persona
    Entonces dice «en línea»

  Escenario: La otra persona se conecta o se va
    Dado que tengo abierto el chat con otra persona
    Cuando esa persona entra a Ágora o cierra su última página
    Entonces el estado cambia sin recargar

  Escenario: La otra persona no está
    Dado que la otra persona no tiene Ágora abierta
    Cuando abro el chat con esa persona
    Entonces no dice «en línea»

  Escenario: Solo entre quienes conversan
    Dado que no participo en una conversación
    Cuando pregunto por el estado de una de sus personas
    Entonces no recibo respuesta
