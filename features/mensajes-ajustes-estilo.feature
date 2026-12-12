# language: es
Característica: Mensajes, Notificaciones, Ajustes y Guardados con el estilo nuevo
  Como estudiante
  Quiero que Mensajes, Notificaciones, Ajustes y Guardados tengan el mismo ancho, títulos y tarjetas que el resto
  Para que nada se vea a medio terminar

  # Referencia: Issue #247, épica #71, cambio #239, RNF-01, RNF-10.
  # El ancho es el del marco de página de #241 con el ajuste de #266 (hasta 1600 px, centrado).

  Escenario: Mismo marco
    Dado que abro Mensajes, Notificaciones, Ajustes o Guardados
    Entonces el título tiene 26 px, el contenido usa el marco de página y las tarjetas tienen 16 px de radio

  Escenario: Chat
    Dado que estoy en una conversación
    Entonces mis mensajes y los de la otra persona se distinguen por posición y fondo, no solo por color
