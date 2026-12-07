# language: es
Característica: CI con varias versiones de Python
  Como equipo de desarrollo
  Quiero que el CI corra las pruebas en las versiones de Python que usamos
  Para detectar fallas que solo aparecen en una de ellas

  # Referencia: Issue #120 y RNF-07. La matriz está en .github/workflows/tests.yml.

  Escenario: Un PR corre las pruebas en las dos versiones
    Dado que abro un Pull Request
    Cuando se ejecuta el workflow "Tests"
    Entonces corre las pruebas en Python 3.13 y en Python 3.14

  Escenario: Falla en una versión
    Dado que una prueba falla solo en Python 3.14
    Cuando termina el workflow
    Entonces el PR queda en rojo
