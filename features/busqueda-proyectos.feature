# language: es
Característica: Búsqueda de proyectos
  Como estudiante
  Quiero buscar proyectos del portafolio desde Explorar
  Para encontrar trabajos de mi interés y de mi carrera

  # Referencia: Issue #36 y RF-20.

  Escenario: Buscar un proyecto
    Dado que existe el proyecto "Sensor temperatura laboratorio"
    Cuando abro Explorar, elijo la pestaña "Proyectos" y busco "sensor"
    Entonces veo "Sensor temperatura laboratorio" en los resultados
    Y al pulsarlo llego a su detalle

  Escenario: Buscar por tecnología
    Dado que existe un proyecto con la tecnología "Flask"
    Cuando busco "flask" en la pestaña "Proyectos"
    Entonces veo ese proyecto en los resultados

  Escenario: Búsqueda sin resultados
    Dado que ningún proyecto coincide con lo que escribo
    Cuando hago la búsqueda
    Entonces veo el mensaje "Sin resultados para" seguido de lo que escribí
