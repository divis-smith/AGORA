# language: es
Característica: Textos que siguen la guía
  Como estudiante
  Quiero que cada botón y cada texto diga qué va a pasar con el mismo vocabulario
  Para no dudar al usar Ágora

  # Referencia: Issue #152 y RNF-09. Sigue docs/guia-voz-y-tono.md (#151).

  Escenario: Botones que dicen qué van a hacer
    Dado que recorro todas las plantillas
    Cuando busco botones y enlaces con texto genérico («Enviar», «Cambiar», «Todo», o solo «✕»)
    Entonces no queda ninguno
    Y todos tienen un verbo y un objeto claros

  Escenario: Un mismo concepto se llama igual
    Dado que el glosario define "publicación"
    Cuando recorro feed, perfil, Explorar y ayuda
    Entonces no aparece "Post", "Posts", "upvote" ni "downvote"

  # Los dos escenarios anteriores también se revisan en las pantallas ya renderizadas,
  # porque Jinja arma textos con {{ }} y con listas de {% for %} (revisión del PR #198).
  Escenario: Las pestañas de Explorar usan el glosario
    Dado que abro Explorar
    Entonces las pestañas dicen "Todos", "Publicaciones", "Personas", "Foros" y "Proyectos"

  Escenario: Los mensajes del servidor siguen el tono
    Dado que reviso los mensajes flash de las rutas
    Cuando los comparo con la guía
    Entonces cada uno cumple el tono definido para su momento
