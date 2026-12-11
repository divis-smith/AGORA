# language: es
Característica: Publicaciones de un hashtag
  Como estudiante
  Quiero pulsar un hashtag y ver todas las publicaciones que lo usan
  Para seguir un tema

  # Referencia: Issue #91 (RF-21). Depende de #90. La página es
  # /hashtag/<tema> y las anónimas salen como "Anónimo", igual que en el feed.

  Escenario: Abrir un hashtag
    Dado que estoy viendo una publicación con la etiqueta "#python"
    Cuando pulso "#python"
    Entonces veo solo las publicaciones que tienen "#python", de la más reciente a la más antigua

  Escenario: Hashtag sin publicaciones
    Dado que ninguna publicación tiene "#xyz"
    Cuando abro la página del hashtag "#xyz"
    Entonces veo el mensaje "No hay publicaciones con #xyz."
