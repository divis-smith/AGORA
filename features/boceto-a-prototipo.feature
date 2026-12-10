# language: es
Característica: Del boceto al prototipo
  Como equipo de desarrollo
  Necesito mostrar el boceto inicial de las pantallas y qué cambió hasta el prototipo
  Para explicar las decisiones de diseño con evidencia

  # Referencia: Issue #158, RNF-07 (relacionado: RNF-01).

  Escenario: Los bocetos están en el repositorio
    Dado que abro docs/diseno/
    Cuando reviso la carpeta
    Entonces veo el boceto inicial de al menos cinco pantallas (inicio de sesión, registro, feed, foros y eventos)

  Escenario: Tabla de cambios
    Dado que abro docs/diseno/cambios.md
    Cuando leo la tabla
    Entonces cada fila tiene la pantalla, qué cambió y por qué
    Y hay al menos 3 cambios

  Escenario: Cada cambio tiene respaldo
    Dado que miro una fila de la tabla
    Cuando busco su evidencia
    Entonces enlaza a un commit, una Issue o un PR, o al boceto original
