# language: es
Característica: Reportar a un usuario
  Como estudiante
  Quiero reportar a un usuario desde su perfil
  Para que los moderadores revisen su conducta

  # Referencia: Issue #22 y RF-32.

  Escenario: Reportar a otro usuario
    Dado que inicié sesión como estudiante y estoy en el perfil de otra persona
    Cuando pulso "Reportar", elijo un motivo y envío el reporte
    Entonces veo el mensaje "Reporte enviado. Los moderadores lo revisarán."
    Y el reporte aparece en la pantalla de moderación como reporte de usuario

  Escenario: Mi propio perfil
    Dado que inicié sesión como estudiante y estoy en mi propio perfil
    Cuando reviso los botones del perfil
    Entonces no veo el botón "Reportar"

  Escenario: Reporte duplicado
    Dado que ya reporté a esa persona y mi reporte sigue abierto
    Cuando intento reportarla otra vez
    Entonces veo el mensaje "Ya reportaste este contenido."
    Y no se crea un segundo reporte
