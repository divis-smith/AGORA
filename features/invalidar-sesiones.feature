# language: es
Característica: Invalidar sesiones
  Como estudiante
  Quiero que mi sesión deje de servir cuando la cierro
  Para proteger mi cuenta si alguien copió esa sesión

  # Referencia: Issue #284, RF-02, RF-23 y RNF-03
  # Pruebas automáticas: tests/test_sesiones.py

  Escenario: Cerrar sesión
    Dado que alguien tiene una copia de mi sesión
    Cuando salgo de Ágora
    Entonces esa sesión ya no sirve
    Y sus conexiones del chat se cortan

  Escenario: Otros dispositivos al salir
    Dado que tengo sesiones abiertas en dos dispositivos
    Cuando salgo en uno
    Entonces el otro sigue abierto

  Escenario: Cambiar la contraseña
    Dado que tengo sesiones abiertas en otros dispositivos
    Cuando cambio mi contraseña
    Entonces se cierran las demás sesiones
    Y la sesión actual sigue abierta
