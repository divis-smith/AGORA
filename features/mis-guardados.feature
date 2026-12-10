# language: es
Característica: Mis guardados
  Como estudiante
  Quiero ver la lista de publicaciones que guardé
  Para volver a ellas cuando las necesite

  # Referencia: Issue #93 (RF-45). Depende de #92 (guardar y quitar).
  # Las publicaciones anónimas muestran "Anónimo" como autor (RNF-08).

  Escenario: Ver mis guardados
    Dado que guardé dos publicaciones
    Cuando abro "Guardados" desde el menú
    Entonces veo esas dos publicaciones, la última que guardé primero

  Escenario: Todavía no guardé nada
    Dado que no tengo publicaciones guardadas
    Cuando abro "Guardados"
    Entonces veo el mensaje "Aún no has guardado publicaciones."

  Escenario: Una publicación guardada fue eliminada
    Dado que guardé una publicación y su autor la eliminó
    Cuando abro "Guardados"
    Entonces esa publicación ya no aparece
