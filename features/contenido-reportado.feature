# language: es
Característica: Contenido reportado visible
  Como moderador
  Quiero ver qué contenido fue reportado
  Para decidir qué hacer sin buscarlo a mano

  # Referencia: Issue #99, RF-34 y RNF-08. Pruebas automáticas: tests/test_contenido_reportado.py

  Escenario: Reporte de una publicación
    Dado que hay un reporte abierto de una publicación
    Cuando abro la pantalla de moderación
    Entonces veo el título de la publicación y un enlace para abrirla

  Escenario: Reporte de un comentario
    Dado que hay un reporte abierto de un comentario
    Cuando abro la pantalla de moderación
    Entonces veo los primeros 120 caracteres del comentario y un enlace a su publicación

  Escenario: Reporte de un usuario
    Dado que hay un reporte abierto de un usuario
    Cuando abro la pantalla de moderación
    Entonces veo su nombre y un enlace a su perfil

  Escenario: El contenido ya no existe
    Dado que el contenido reportado fue eliminado
    Cuando abro la pantalla de moderación
    Entonces veo el mensaje "El contenido ya no existe."

  Escenario: Reporte de una publicación anónima
    Dado que hay un reporte abierto de una publicación anónima
    Cuando abro la pantalla de moderación
    Entonces veo su título
    Y no veo el nombre de quien la escribió
