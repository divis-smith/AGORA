# language: es
Característica: Avisos de «está escribiendo» seguros
  Como estudiante
  Quiero que los avisos del chat vengan de la persona con la que hablo
  Para confiar en lo que veo en mis conversaciones

  # Referencia: Issue #285, RF-44 y RNF-03
  # Pruebas automáticas: tests/test_aviso_escribiendo.py

  Escenario: Sin sesión
    Dado que no he iniciado sesión
    Cuando intento conectarme al chat en tiempo real
    Entonces la conexión se rechaza

  Escenario: Usuario de la sesión
    Dado que participo en una conversación
    Cuando envío un aviso de «está escribiendo» a nombre de otra persona
    Entonces el aviso usa el usuario de mi sesión, no el que manda el navegador

  Escenario: Solo participantes
    Dado que no participo en una conversación
    Cuando envío un aviso para esa conversación
    Entonces el aviso no le llega a nadie

  Escenario: El chat sigue igual
    Dado que participo en una conversación
    Cuando escribo y dejo de escribir
    Entonces la otra persona ve aparecer y desaparecer el aviso
