# language: es
Característica: Sin envíos dobles
  Como estudiante
  Quiero evitar los envíos duplicados
  Para no duplicar publicaciones, comentarios ni mensajes

  # Referencia: Issue #85, RNF-01, RF-06 y RF-09.

  Escenario: Doble clic en Publicar
    Dado que lleno el formulario de nueva publicación
    Cuando pulso "Publicar" dos veces seguidas
    Entonces se crea una sola publicación
    Y el botón queda deshabilitado mientras se envía

  Escenario: Doble clic en Comentar
    Dado que escribo un comentario en una publicación
    Cuando pulso "Comentar" dos veces seguidas
    Entonces se guarda un solo comentario

  Escenario: Formulario incompleto
    Dado que dejo el título vacío en el formulario de publicación
    Cuando pulso "Publicar"
    Entonces el navegador me pide completar el campo
    Y el botón no queda deshabilitado

  Escenario: Doble clic al enviar un mensaje
    Dado que escribo un mensaje en una conversación
    Cuando pulso "Enviar" dos veces seguidas
    Entonces se envía un solo mensaje
    Y el botón queda deshabilitado mientras se envía
