# language: es
Característica: Detalle y edición de publicación más legibles
  Como estudiante
  Quiero leer una publicación y sus comentarios con letra cómoda, y editarla en una pantalla con el mismo estilo
  Para no cansarme leyendo textos largos

  # Referencia: Issue #244, épica #71, cambio #239, RNF-10.
  # El detalle y la edición quedan a 960 px, el ancho de lectura que dejaron #265 y #266.

  Escenario: Lectura
    Dado que abro una publicación
    Entonces el título tiene 30 px, el cuerpo 16 px con interlineado 1.7 y los comentarios 15 px
    Y la categoría usa la píldora compartida y la imagen grande tiene 16 px de radio

  Escenario: Acciones
    Dado que veo los botones de reaccionar, guardar, editar y eliminar
    Entonces tienen esquinas de 10 px, al menos 40 px de alto y texto sin mayúsculas
    Y la reacción o el guardado activos usan el acento suave

  Escenario: Edición
    Dado que edito una publicación
    Entonces los campos y botones usan los componentes compartidos y el título de página tiene 26 px
