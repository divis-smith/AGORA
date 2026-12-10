# language: es
Característica: Archivo .env
  Como equipo de desarrollo
  Necesito que la aplicación lea el archivo .env si existe
  Para no definir las variables a mano cada vez que abro una terminal

  # Referencia: Issue #117 y RNF-07.

  Escenario: Usar los valores del .env
    Dado que existe un .env con SECRET_KEY=abc
    Cuando arranco la aplicación
    Entonces usa "abc" como SECRET_KEY

  Escenario: La variable del sistema tiene prioridad
    Dado que SECRET_KEY está definida en el sistema y distinta en el .env
    Cuando arranco la aplicación
    Entonces usa la del sistema

  Escenario: Sin archivo .env
    Dado que no existe el .env
    Cuando arranco la aplicación
    Entonces funciona como hasta ahora
