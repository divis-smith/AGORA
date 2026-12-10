# language: es
Característica: Pruebas de autenticación
  Como equipo de desarrollo
  Necesitamos pruebas automáticas del registro y el inicio de sesión
  Para detectar cuando se rompe el acceso a Ágora

  # Referencia: Issue #106, RNF-07 y relacionados RF-01 y RF-02.
  # Pruebas automáticas: tests/test_registro.py

  Escenario: Las pruebas cubren los escenarios
    Dado que corro "python -m unittest discover -s tests -v"
    Cuando termina la ejecución
    Entonces hay una prueba por cada escenario de features/autenticacion.feature
    Y todas pasan

  Escenario: Una regla rota hace fallar la prueba
    Dado que cambio el código para permitir registrar un correo repetido
    Cuando corro las pruebas
    Entonces falla la prueba de "correo ya registrado"
