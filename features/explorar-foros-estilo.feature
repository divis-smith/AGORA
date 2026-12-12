# language: es
Característica: Explorar, Tendencias y Foros con el estilo nuevo
  Como estudiante
  Quiero que Explorar, Tendencias y Foros se vean igual que el feed
  Para sentir que es una sola aplicación

  # Referencia: Issue #245, épica #71, cambio #239, RNF-01, RNF-10.
  # El ancho es el del marco de página de #241 con el ajuste de #266 (hasta 1600 px, centrado);
  # la pregunta de un foro queda a 960 px, como el detalle de publicación (#244).

  Escenario: Encabezado
    Dado que abro Explorar, Tendencias o Foros
    Entonces el título de la página tiene 26 px, sin mayúsculas, y el contenido usa el marco de página

  Escenario: Búsqueda
    Dado que estoy en Explorar
    Entonces el campo de búsqueda tiene 48 px de alto y el botón «Buscar» usa el acento
    Y las pestañas son las píldoras compartidas

  Escenario: Foros
    Dado que veo la lista de foros
    Entonces cada foro es una tarjeta de 16 px de radio con su ícono sobre el acento suave

  Escenario: Dentro de un foro
    Dado que abro un foro o una pregunta
    Entonces las preguntas son tarjetas y las respuestas usan los mismos botones y tamaños de letra que el detalle de publicación
