# language: es
Característica: Guía de voz y tono
  Como estudiante que usa Ágora
  Quiero que todos los textos suenen como una misma voz
  Para entender qué pasa y qué hacer sin dudar

  # Referencia: Issue #151 y RNF-09. La guía está en docs/guia-voz-y-tono.md.

  Escenario: La guía existe y se puede consultar
    Dado que abro docs/guia-voz-y-tono.md
    Cuando leo la página
    Entonces encuentro la voz de Ágora, el tono para éxito, error, duda y urgencia, y ejemplos "así sí / así no"

  Escenario: Un solo término por concepto
    Dado que abro el glosario de la guía
    Cuando reviso la tabla
    Entonces cada concepto tiene un único término aprobado
    Y hay una lista de términos que no se usan (por ejemplo "Post", "Posts", "upvote" y "downvote")

  Escenario: Los botones dicen qué va a pasar
    Dado que abro la sección de botones
    Cuando leo la regla
    Entonces dice "verbo + objeto" con ejemplos ("Enviar reporte", no "Enviar")
