# language: es
Característica: Notificación por respuesta en un foro
  Como estudiante
  Quiero que me avisen cuando alguien responde mi pregunta en un foro
  Para leer la respuesta sin tener que revisar el foro a mano

  # Referencia: Épica #4 y RF-40.

  Escenario: Alguien responde mi pregunta
    Dado que hice una pregunta en un foro
    Cuando otro estudiante responde mi pregunta
    Entonces recibo una notificación nueva que dice "<nombre> respondió tu pregunta en el foro."
    Y al pulsarla llego a esa pregunta

  Escenario: Respuesta anónima
    Dado que hice una pregunta en un foro
    Cuando otro estudiante responde marcando "Responder de forma anónima"
    Entonces recibo una notificación que dice "Alguien respondió tu pregunta en el foro."
    Y la notificación no muestra el nombre de quien respondió

  Escenario: Respondo mi propia pregunta
    Dado que hice una pregunta en un foro
    Cuando yo respondo mi propia pregunta
    Entonces no recibo ninguna notificación
