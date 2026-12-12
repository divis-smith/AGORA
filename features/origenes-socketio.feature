# language: es
Característica: Orígenes permitidos de Socket.IO
  Como equipo de desarrollo
  Necesitamos que Socket.IO acepte conexiones solo desde los orígenes permitidos
  Para que otro sitio no pueda abrir una conexión en tiempo real con la sesión de un estudiante

  # Referencia: Issue #79, RNF-03 y relacionado RF-44. Pruebas automáticas: tests/test_origenes_socketio.py

  Escenario: Conexión desde el propio sitio
    Dado que ORIGENES_PERMITIDOS incluye "http://localhost:5000"
    Cuando abro la aplicación en http://localhost:5000
    Entonces los contadores de mensajes y notificaciones se actualizan en tiempo real

  Escenario: Conexión desde otro origen
    Dado que ORIGENES_PERMITIDOS no incluye "http://otro-sitio.test"
    Cuando una página de ese origen intenta conectarse a Socket.IO
    Entonces la conexión es rechazada

  Escenario: Sin la variable definida
    Dado que no defino ORIGENES_PERMITIDOS
    Cuando abro la aplicación desde su propia dirección
    Entonces la conexión funciona
    Y solo se acepta ese mismo origen

  Escenario: Un origen mal escrito
    Dado que ORIGENES_PERMITIDOS tiene "*" o una dirección con una ruta
    Cuando arranco la aplicación
    Entonces no arranca
    Y el mensaje explica cómo escribir los orígenes
