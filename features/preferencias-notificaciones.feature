# language: es
Característica: Preferencias de notificaciones
  Como estudiante
  Quiero elegir qué tipos de notificaciones recibo
  Para no recibir avisos que no me interesan

  # Referencia: Issue #94 (RF-24). Tipos: nuevos seguidores, comentarios en
  # mis publicaciones y respuestas a mis preguntas en los foros.

  Escenario: Desactivar un tipo de notificación
    Dado que estoy en Ajustes, sección "Notificaciones"
    Cuando desactivo "Comentarios" y pulso "Guardar preferencias"
    Entonces veo el mensaje "Preferencias guardadas."
    Y cuando otra persona comenta mi publicación no recibo notificación

  Escenario: Sin preferencias guardadas
    Dado que nunca guardé preferencias
    Cuando alguien comenta mi publicación
    Entonces recibo la notificación como hasta ahora

  Escenario: Volver a activar
    Dado que desactivé "Comentarios"
    Cuando lo activo y guardo
    Entonces vuelvo a recibir esas notificaciones
