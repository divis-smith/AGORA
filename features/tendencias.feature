# language: es
Característica: Página de tendencias
  Como estudiante
  Quiero ver las publicaciones más populares de la semana
  Para saber de qué se está hablando en Ágora

  # Referencia: Issue #102, RNF-07 y RF-21.

  Escenario: Hay publicaciones populares esta semana
    Dado que hay publicaciones de los últimos 7 días con reacciones y comentarios
    Cuando abro /tendencias
    Entonces veo las publicaciones ordenadas de más a menos populares
    Y la página no responde error

  Escenario: No hay publicaciones esta semana
    Dado que no hay publicaciones en los últimos 7 días
    Cuando abro /tendencias
    Entonces veo el mensaje "No hay tendencias esta semana: aquí aparecen las publicaciones de los últimos 7 días con más reacciones y comentarios."
    Y veo un enlace "Ir al feed"
    Y la página no responde error

  Escenario: Llegar a tendencias desde el menú
    Dado que inicié sesión
    Cuando miro el menú lateral
    Entonces veo el enlace "Tendencias" justo debajo de "Explorar"
    Y al pulsarlo llego a /tendencias con ese enlace marcado como activo
