# language: es
Característica: Vista previa de imagen
  Como estudiante
  Quiero ver la imagen que elegí antes de enviarla
  Para estar seguro de que es la correcta

  # Referencia: Issue #143, RNF-01. Pruebas automáticas: tests/test_vista_previa_imagen.py

  Escenario: Elegir una imagen válida
    Dado que estoy creando o editando una publicación o un proyecto
    Cuando elijo una imagen JPG, PNG o WebP de hasta 2 MB
    Entonces veo una vista previa antes de enviar

  Escenario: Cambiar o quitar la selección
    Dado que ya elegí una imagen
    Cuando elijo otra o pulso "Quitar imagen"
    Entonces la vista previa cambia o desaparece

  Escenario: Archivo no válido
    Dado que elijo un PDF o una imagen de más de 2 MB
    Cuando termina la selección
    Entonces veo el mensaje de error de siempre
    Y no hay vista previa

  Escenario: Archivo que no es una imagen aunque lo parezca
    Dado que elijo un documento con el nombre terminado en ".jpg"
    Cuando termina la selección
    Entonces veo "Formato no permitido. Usa JPG, PNG o WebP."
    Y no hay vista previa
