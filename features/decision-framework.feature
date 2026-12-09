# language: es
Característica: Decisión del framework
  Como equipo de desarrollo
  Necesito dejar escrito en qué framework está el backend y por qué
  Para no migrar sin necesidad ni quedar sin cumplir un requisito

  # Referencia: Issue #159, RNF-05 y RNF-07.
  # Decisión del equipo (2026-12-09): se mantiene Flask con Flask-SocketIO.

  Escenario: La decisión queda escrita
    Dado que el equipo tomó la decisión
    Cuando abro la Issue #159
    Entonces hay un comentario que dice qué framework se usa, quién lo decidió, cuándo y por qué

  Escenario: Flask se mantiene
    Dado que se decidió mantener Flask
    Cuando se cierra la Issue
    Entonces el README y docs/diagramas/arquitectura.md explican por qué se usa Flask con Flask-SocketIO
