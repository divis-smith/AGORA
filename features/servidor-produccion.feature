# language: es
Característica: Servidor de producción
  Como equipo de desarrollo
  Necesito ejecutar Ágora con un servidor pensado para producción
  Para no usar el servidor de desarrollo cuando el sitio esté publicado

  # Referencia: Issue #115 y RNF-02.
  # Decisión: gunicorn con un worker de hilos (gthread, 1 worker, 100 hilos).
  # Flask-SocketIO en modo threading necesita un solo worker y usa simple-websocket para WebSocket.

  Escenario: Arrancar con el comando de producción
    Dado que sigo el comando de producción de docs/despliegue.md
    Cuando arranco la aplicación
    Entonces /salud responde 200
    Y no aparece la advertencia del servidor de desarrollo

  Escenario: El tiempo real sigue funcionando
    Dado que dos personas inician sesión en la aplicación desplegada
    Cuando una envía un mensaje a la otra
    Entonces el mensaje llega sin recargar la página
