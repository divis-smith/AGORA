# language: es
Característica: Cifras del inicio de sesión
  Como visitante
  Quiero ver cifras reales de la comunidad en el inicio de sesión
  Para que lo que Ágora muestra sea verdad

  # Referencia: Issue #112, RNF-01. Pruebas automáticas: tests/test_cifras_login.py
  # La etiqueta dice "Publicaciones" y no "Posts", por la guía de voz y tono (RNF-09).

  Escenario: Cifras reales
    Dado que hay 10 usuarios activos, 5 foros y 20 publicaciones
    Cuando abro /login
    Entonces veo "10 Estudiantes", "5 Foros" y "20 Publicaciones"

  Escenario: Lo que no cuenta
    Dado que hay cuentas suspendidas y publicaciones eliminadas
    Cuando abro /login
    Entonces las cifras no las incluyen

  Escenario: Base vacía
    Dado que la base no tiene usuarios, foros ni publicaciones
    Cuando abro /login
    Entonces veo 0 en cada cifra
    Y la página no responde error

  Escenario: No se pueden contar
    Dado que la consulta de las cifras falla
    Cuando abro /login
    Entonces veo el formulario sin las cifras
