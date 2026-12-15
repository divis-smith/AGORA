# language: es
Característica: Calidad de la página de presentación
  Como equipo
  Necesito probar y revisar la página de presentación
  Para que funcione en celular, sea accesible y no se rompa con cambios futuros

  # Referencia: Issue #281, RNF-10 y RNF-11.
  # Pruebas automáticas: tests/test_calidad_presentacion.py, más las que ya cubren
  # el primer escenario: test_pagina_presentacion.py, test_cifras_presentacion.py
  # y test_vista_previa_presentacion.py.

  Escenario: Pruebas automáticas
    Dado que corro las pruebas
    Entonces se verifica que / sin sesión responde 200 y con sesión redirige a /feed
    Y que las cifras se ocultan si falla el conteo
    Y que la vista previa no muestra nombres de estudiantes

  Escenario: Celular
    Dado que abro / con 375 px de ancho
    Entonces no hay desplazamiento horizontal y los botones se pueden tocar

  Escenario: Accesibilidad
    Dado que recorro la página con el teclado
    Entonces veo el foco, los encabezados van en orden y los enlaces tienen etiquetas claras (#145)

  Escenario: Ambos temas
    Dado que reviso la página en tema claro y en oscuro
    Entonces el texto se lee bien en los dos (#140)
