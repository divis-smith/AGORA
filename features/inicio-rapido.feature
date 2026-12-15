# language: es
Característica: Título «Inicio rápido» en /feed
  Como estudiante
  Quiero que la pantalla de publicaciones diga «Inicio rápido»
  Para distinguirla del «Inicio» del menú principal

  # Referencia: Issue #336.
  # Pruebas: tests/test_inicio_rapido.py.

  Escenario: Título de la pantalla
    Dado que inicié sesión
    Cuando abro /feed
    Entonces el título de la pantalla y la pestaña dicen «Inicio rápido»
    Y el menú principal sigue diciendo «Inicio»
