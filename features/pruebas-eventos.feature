# language: es
Característica: Pruebas de eventos
  Como equipo de desarrollo
  Necesitamos pruebas automáticas de crear, editar, eliminar e inscribirse a eventos
  Para proteger la lógica de cupos

  # Referencia: Issue #108, RNF-07 y relacionados RF-27 a RF-31.
  # Pruebas automáticas: tests/test_eventos.py

  Escenario: Las pruebas cubren el comportamiento de los eventos
    Dado que corro las pruebas
    Cuando se ejecutan las de eventos
    Entonces hay pruebas de crear, editar (solo el creador), eliminar (creador, moderador o administrador) e inscribirse
    Y todas pasan

  Escenario: Cupo lleno
    Dado que un evento tiene todos sus cupos ocupados
    Cuando otra persona intenta inscribirse
    Entonces la prueba comprueba que recibe "Ya no quedan cupos en este evento." y no queda inscrita

  Escenario: Evento sin límite de cupos
    Dado que un evento no tiene límite de cupos
    Cuando varias personas se inscriben
    Entonces todas quedan inscritas

  Escenario: Cancelar la inscripción libera el cupo
    Dado que un evento con un solo cupo lo tiene ocupado
    Cuando la persona inscrita cancela su inscripción
    Entonces otra persona puede inscribirse

  Escenario: Un evento lleno muestra cero cupos libres
    Dado que un evento tiene todos sus cupos ocupados
    Cuando otra persona ve la lista de eventos
    Entonces ve "0" cupos libres y no el símbolo de infinito
