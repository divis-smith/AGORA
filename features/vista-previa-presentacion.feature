# language: es
Característica: Vista previa con contenido real
  Como visitante
  Quiero ver una muestra de lo que se publica en Ágora
  Para hacerme una idea de la comunidad antes de registrarme

  # Referencia: Issue #280, épica #71, RNF-08.

  Escenario: Tarjetas con datos reales
    Dado que estoy en la página de presentación
    Entonces veo la publicación más reciente, el próximo evento, la publicación en tendencia y una pregunta reciente de un foro

  Escenario: Sin datos personales
    Dado que soy un visitante sin sesión
    Entonces las tarjetas muestran solo título, categoría o foro, fecha o lugar y contadores
    Y no aparece el nombre de ningún estudiante

  Escenario: Contenido completo solo con cuenta
    Dado que soy un visitante sin sesión
    Cuando hago clic en una tarjeta
    Entonces se me pide iniciar sesión o crear una cuenta

  Escenario: Solo contenido publicado
    Dado que una publicación fue eliminada o no está publicada
    Entonces no aparece en la vista previa

  Escenario: Sin datos
    Dado que no hay eventos próximos
    Cuando abro /
    Entonces la tarjeta del evento no aparece y la página no se rompe
