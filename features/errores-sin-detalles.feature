# language: es
Característica: Errores sin detalles técnicos
  Como equipo de desarrollo
  Necesitamos que los errores internos muestren un mensaje genérico y queden registrados en el servidor
  Para no revelar rutas, consultas ni mensajes de la base de datos a quien use la aplicación

  # Referencia: Issue #81, RNF-03 y RNF-07. Pruebas automáticas: tests/test_errores.py

  Escenario: Página que no existe
    Dado que inicié sesión
    Cuando abro /ruta-que-no-existe
    Entonces veo "Página no encontrada" y un enlace al feed
    Y la respuesta es 404

  Escenario: Error interno al guardar algo
    Dado que la base de datos falla al crear un evento
    Cuando envío el formulario
    Entonces veo "No se pudo crear el evento. Inténtalo de nuevo."
    Y no veo el texto del error técnico
    Y el detalle queda en el registro del servidor

  Escenario: Error interno en una acción AJAX
    Dado que la base de datos falla al reaccionar a una publicación
    Cuando pulso el botón de reaccionar
    Entonces la respuesta no incluye el mensaje de la excepción

  Escenario: Error interno al abrir una página
    Dado que la base de datos no responde
    Cuando abro el feed
    Entonces veo "Algo salió mal" con el diseño de Ágora
    Y la respuesta es 500
