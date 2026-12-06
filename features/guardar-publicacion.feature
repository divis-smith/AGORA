# language: es
Característica: Guardar publicaciones
  Como estudiante
  Quiero guardar una publicación
  Para encontrarla fácilmente después

  # Referencia: Issue #92 (RF-45).

  Escenario: Guardar una publicación
    Dado que estoy viendo el detalle de una publicación que no he guardado
    Cuando pulso "Guardar"
    Entonces el botón cambia a "Guardado"
    Y sigue así al recargar la página

  Escenario: Quitar una publicación guardada
    Dado que tengo guardada una publicación
    Cuando pulso "Guardado"
    Entonces el botón vuelve a decir "Guardar"

  Escenario: Publicación que no existe
    Dado que una publicación fue eliminada
    Cuando intento guardarla
    Entonces recibo un error de que la publicación no existe
    Y no se guarda nada
