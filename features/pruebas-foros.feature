# language: es
Característica: Pruebas de foros
  Como equipo de desarrollo
  Necesito pruebas automáticas de preguntas, respuestas y votos de los foros
  Para detectar regresiones en una de las secciones más usadas

  # Referencia: Issue #107, RNF-07 (relacionado: RF-15, RF-16 y RF-17).
  # Pruebas automáticas: tests/test_foros_preguntas.py

  Escenario: Las pruebas cubren el comportamiento de los foros
    Dado que corro las pruebas
    Cuando se ejecutan las de foros
    Entonces hay pruebas de crear pregunta (con y sin anónimo), responder, votar y aceptar una respuesta
    Y todas pasan

  Escenario: Solo el autor acepta una respuesta
    Dado que otra persona intenta marcar una respuesta como correcta
    Cuando se envía la petición
    Entonces la prueba comprueba que ninguna respuesta queda aceptada

  Escenario: Votar dos veces alterna el voto
    Dado que ya voté a favor una respuesta
    Cuando vuelvo a votar a favor
    Entonces mi voto se quita
    Y si voto en contra, mi voto cambia sin duplicarse

  Escenario: Límite de 2000 caracteres en una respuesta
    Dado que escribo una respuesta de 2001 caracteres
    Cuando pulso "Responder"
    Entonces veo el mensaje "La respuesta no puede superar 2000 caracteres."
    Y la respuesta no se guarda

  Escenario: Aceptar una respuesta que no es de la pregunta
    Dado que mi pregunta ya tiene una respuesta aceptada
    Cuando se intenta aceptar una respuesta de otra pregunta
    Entonces la respuesta aceptada de mi pregunta no cambia

  Escenario: Votar una respuesta que no existe
    Dado que la respuesta no existe
    Cuando se envía el voto
    Entonces la respuesta es "no encontrada" y no se guarda ningún voto

  Escenario: Publicar en un foro que no existe
    Dado que el foro no existe
    Cuando se envía una pregunta
    Entonces veo el mensaje "Foro no encontrado." y no se crea la pregunta
