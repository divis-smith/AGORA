# language: es
Característica: Enlaces seguros en proyectos
  Como equipo de desarrollo
  Necesito que el repositorio y la demo de un proyecto solo acepten enlaces http o https
  Para que nadie guarde un enlace con un esquema que se ejecute al pulsarlo

  # Referencia: Issue #80, RNF-03 y RF-13.

  Escenario: Enlace con esquema no permitido
    Dado que estoy creando un proyecto
    Cuando escribo "javascript:alert(1)" en "URL Repositorio" y envío
    Entonces veo el mensaje "El enlace debe empezar por http:// o https://."
    Y el proyecto no se crea

  Escenario: Enlace válido
    Dado que estoy creando un proyecto
    Cuando escribo "https://github.com/usuario/proyecto" en "URL Repositorio" y envío
    Entonces el proyecto se publica con su enlace

  Escenario: Sin enlaces
    Dado que dejo vacías las dos URL
    Cuando envío el formulario
    Entonces el proyecto se publica sin enlaces

  Escenario: Enlace no permitido guardado antes del arreglo
    Dado que existe un proyecto cuyo repo_url tiene un esquema no permitido
    Cuando abro el portafolio
    Entonces ese enlace no se muestra
