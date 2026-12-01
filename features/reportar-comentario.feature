# language: es
Característica: Reportar un comentario
  Como estudiante
  Quiero reportar un comentario inapropiado
  Para que los moderadores lo revisen

  # Referencia: Issue #21 y RF-32.

  Escenario: Reportar un comentario ajeno
    Dado que inicié sesión como estudiante y estoy viendo una publicación con un comentario de otra persona
    Cuando pulso "Reportar" en ese comentario, elijo un motivo y envío el reporte
    Entonces veo el mensaje "Reporte enviado. Los moderadores lo revisarán."
    Y el reporte aparece en la pantalla de moderación como reporte de comentario

  Escenario: Reporte duplicado
    Dado que ya reporté ese comentario y mi reporte sigue abierto
    Cuando intento reportarlo otra vez
    Entonces veo el mensaje "Ya reportaste este contenido."
    Y no se crea un segundo reporte

  Escenario: Comentario propio
    Dado que inicié sesión como estudiante y estoy viendo un comentario mío
    Cuando reviso las acciones del comentario
    Entonces no veo el botón "Reportar"
