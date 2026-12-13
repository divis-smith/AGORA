# language: es
Característica: Explorar, Tendencias y Foros con el estilo nuevo
  Como estudiante
  Quiero que Explorar, Tendencias y Foros se vean igual que el feed
  Para sentir que es una sola aplicación

  # Referencia: Issues #245 y #298, épica #71, cambio #239, RNF-01, RNF-10.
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

  Escenario: Buscador seleccionado
    Dado que abro Explorar
    Cuando el buscador está seleccionado
    Entonces conserva su fondo claro y un borde visible muestra que está seleccionado

  Escenario: Tarjetas
    Dado que veo publicaciones, foros o proyectos en Explorar
    Entonces cada uno es una tarjeta de 16 px de radio, como en el feed
    Y al pasar el mouse el título no pierde color

  Escenario: Todo se puede abrir
    Dado que veo un foro o una persona en Explorar
    Cuando hago clic en su tarjeta
    Entonces voy a ese foro o a ese perfil

  Escenario: Conteos bien escritos
    Dado que una publicación tiene una sola reacción
    Entonces dice «1 reacción» y no «1 reacciones»
