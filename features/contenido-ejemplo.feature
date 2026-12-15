# language: es
Característica: Contenido de ejemplo en el sitio publicado
  Como equipo de desarrollo
  Necesito que la base de producción se cree con contenido de ejemplo
  Para que el sitio no quede vacío cuando Render borra la base

  # Referencia: Issue #334, RNF-02 y RNF-03. Guía: docs/despliegue.md, sección 8.5.

  Escenario: La base nueva trae contenido
    Dado que EJEMPLO_PASSWORD está definida y la base no existe
    Cuando arranca el contenedor
    Entonces hay publicaciones, foros, proyectos y eventos próximos
    Y puedo entrar con una cuenta de ejemplo y esa contraseña

  Escenario: No aparece ninguna cuenta de prueba del repositorio
    Dado que la base se creó con contenido de ejemplo
    Cuando reviso las cuentas
    Entonces no está ninguna de las de scripts/datos_demo.py
    Y ninguna acepta las contraseñas publicadas en el README

  Escenario: Sin la variable todo sigue igual
    Dado que EJEMPLO_PASSWORD no está definida
    Cuando arranca el contenedor sin base
    Entonces solo existe la cuenta de administrador

  Escenario: Una contraseña corta no tumba el sitio
    Dado que EJEMPLO_PASSWORD tiene menos de 8 caracteres
    Cuando arranca el contenedor sin base
    Entonces el sitio arranca solo con el administrador
    Y el registro explica por qué no se cargó el contenido

  Escenario: No toca una base que ya existe
    Dado que la base ya existe
    Cuando el contenedor vuelve a arrancar
    Entonces no se agrega contenido de ejemplo
