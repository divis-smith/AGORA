# language: es
Característica: Editar un proyecto
  Como estudiante
  Quiero editar un proyecto de mi portafolio
  Para mantener su información al día

  # Referencia: Issue #100 y RF-14. Los escenarios son los de la Issue.
  # tests/test_portafolio_editar.py tiene una prueba por escenario (clase EscenariosDelIssue),
  # más las validaciones, la captura y quién puede editar.

  Escenario: Editar mi proyecto
    Dado que estoy en el detalle de un proyecto mío
    Cuando pulso "Editar", cambio la descripción y guardo
    Entonces veo el mensaje "Proyecto actualizado."
    Y el detalle muestra la nueva descripción

  Escenario: Proyecto de otra persona
    Dado que abro la edición de un proyecto que no es mío
    Cuando se carga la página
    Entonces veo el mensaje "Solo quien publicó el proyecto puede editarlo. Puedes dejarle un comentario con tu sugerencia."
    Y soy llevado al detalle

  Escenario: Enlace no válido
    Dado que estoy editando mi proyecto
    Cuando escribo "javascript:alert(1)" en "URL Repositorio" y guardo
    Entonces veo el mensaje "El enlace debe empezar por http:// o https://."
    Y el proyecto no cambia
