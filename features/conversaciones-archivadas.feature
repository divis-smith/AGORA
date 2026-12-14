# language: es
Característica: Conversaciones archivadas
  Como estudiante
  Quiero ver las conversaciones que archivé y poder recuperarlas
  Para no perder el chat con una persona

  # Referencia: Issue #311 (RF-43).

  Escenario: Ver las archivadas
    Dado que archivé una conversación
    Cuando abro «Archivadas» en Mensajes
    Entonces veo esa conversación y la puedo abrir

  Escenario: Desarchivar
    Dado que estoy en «Archivadas»
    Cuando pulso «Desarchivar» en una conversación
    Entonces vuelve a mi lista de Mensajes

  Escenario: Me escriben de nuevo
    Dado que archivé una conversación
    Cuando la otra persona me envía un mensaje
    Entonces la conversación vuelve a mi lista con su aviso de no leído

  Escenario: Solo me afecta a mí
    Dado que archivo o desarchivo una conversación
    Entonces la otra persona la sigue viendo igual que antes
