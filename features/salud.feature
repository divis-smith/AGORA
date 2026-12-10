# language: es
Característica: Endpoint de salud
  Como equipo de desarrollo
  Necesito una dirección que diga si la aplicación y su base de datos responden
  Para monitorear la disponibilidad (RNF-02: 95 %)

  # Referencia: Issue #75 y RNF-02.

  Escenario: La aplicación está sana
    Dado que la base de datos responde
    Cuando abro /salud sin iniciar sesión
    Entonces recibo el código 200
    Y la respuesta dice {"estado": "ok"}

  Escenario: La base de datos no responde
    Dado que la base de datos no se puede abrir
    Cuando abro /salud
    Entonces recibo el código 503
    Y la respuesta dice {"estado": "error"}
    Y no incluye rutas ni mensajes técnicos
