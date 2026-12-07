# language: es
Característica: Cobertura de pruebas
  Como equipo de desarrollo
  Quiero medir qué porcentaje del código cubren las pruebas
  Para saber dónde faltan pruebas y que el porcentaje no baje con el tiempo

  # Referencia: Issue #123 y RNF-07. La configuración está en .coveragerc y los
  # pasos corren en .github/workflows/tests.yml.

  Escenario: El CI muestra la cobertura
    Dado que abro un Pull Request
    Cuando termina el workflow "Tests"
    Entonces veo el porcentaje de cobertura en el resumen del job

  Escenario: La cobertura baja del mínimo
    Dado que un PR hace bajar la cobertura por debajo del mínimo acordado (60 %)
    Cuando termina el workflow
    Entonces el job falla y lo indica
