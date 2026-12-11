# language: es
# Issue #152, escenario 3: los mensajes del servidor siguen la guía de voz y tono
# (docs/guia-voz-y-tono.md). Pruebas: tests/test_mensajes_servidor.py.
# Los mensajes con detalles técnicos ({e}) los resuelve #81, y los de permisos, #153.

Característica: Mensajes del servidor con el tono de Ágora
  Como estudiante
  quiero que los avisos de Ágora me digan qué pasó y qué puedo hacer
  para no dudar después de cada acción

  Escenario: Cada mensaje es una frase completa
    Dado que reviso los mensajes flash y los errores JSON de backend/
    Entonces cada uno empieza con mayúscula y termina con punto o signo de exclamación

  Escenario: Los errores no llevan signos de exclamación
    Dado que reviso los mensajes flash de tipo error
    Entonces ninguno tiene "!"

  Escenario: Los mensajes de éxito son cortos
    Dado que edito un evento
    Cuando guardo los cambios
    Entonces veo "Evento actualizado." y no "Evento actualizado correctamente."

  Escenario: Los mensajes usan los términos del glosario
    Dado que reviso los mensajes del servidor
    Entonces no aparece "post", "upvote", "downvote", "banear" ni "incógnito"

  Escenario: Cuando algo no existe, el mensaje explica qué pasó
    Dado que abro un evento que ya fue eliminado
    Entonces veo "No encontramos ese evento. Puede que lo hayan eliminado."
    Y no veo un mensaje genérico como "Evento no encontrado."
