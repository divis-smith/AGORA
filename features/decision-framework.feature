# language: es
Característica: Decisión del framework
  Como equipo de desarrollo
  Necesito saber si el backend debe estar en FastAPI y dejar la decisión escrita
  Para no migrar sin necesidad ni quedar sin cumplir un requisito

  # Referencia: Issue #159, RNF-05 y RNF-07. Los escenarios son los de la Issue.

  Escenario: La decisión queda escrita
    Dado que el profe respondió
    Cuando abro la Issue #159
    Entonces hay un comentario que dice qué framework se usa, quién lo confirmó, cuándo y por qué

  Escenario: Flask es aceptable
    Dado que el profe confirmó que Flask es aceptable
    Cuando se cierra la Issue
    Entonces el README y docs/diagramas/arquitectura.md explican por qué se usa Flask con Flask-SocketIO
    Y el punto 29 se responde con esa explicación

  Escenario: FastAPI es obligatorio
    Dado que el profe confirmó que FastAPI es obligatorio
    Cuando se cierra la Issue
    Entonces existe la épica de migración con sus Issues por módulo y su estimación
    Y el cambio al Sprint Backlog queda anotado en el acta de Planning
