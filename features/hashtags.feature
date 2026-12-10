# language: es
Característica: Hashtags en publicaciones
  Como estudiante
  Quiero agregar hashtags escribiendo #tema en mi publicación
  Para que otras personas la encuentren por tema

  # Referencia: Issue #90 (RF-10). Máximo 5 hashtags por publicación, de
  # hasta 30 caracteres. Se guardan en minúscula y sin repetir.

  Escenario: Publicar con hashtags
    Dado que estoy creando una publicación
    Cuando escribo "Apuntes de #cálculo y #python" en el contenido y publico
    Entonces veo la publicación con las etiquetas "#cálculo" y "#python"

  Escenario: Etiquetas repetidas o ausentes
    Dado que escribo "#python #python" en una publicación
    Cuando la publico
    Entonces veo una sola etiqueta "#python"
    Y una publicación sin # no muestra etiquetas

  Escenario: Editar una etiqueta
    Dado que edito mi publicación y cambio "#python" por "#flask"
    Cuando guardo
    Entonces la etiqueta de la publicación es "#flask"
