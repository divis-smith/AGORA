# language: es
Característica: Solicitudes de soporte en el panel
  Como administrador
  Quiero ver las solicitudes de soporte y marcarlas como atendidas
  Para responder a lo que piden los estudiantes

  # Referencia: Issue #96 y RF-25. Pruebas automáticas: tests/test_solicitudes_panel.py
  # El mensaje de acceso es el de #153, que reemplazó a «Acceso denegado.» en toda la app.

  Escenario: Ver las solicitudes
    Dado que soy administrador y hay solicitudes enviadas
    Cuando abro "Solicitudes de soporte" desde el panel
    Entonces veo el asunto, quién escribió, la fecha y el estado de cada una, las pendientes primero

  Escenario: Marcar una solicitud como atendida
    Dado que veo una solicitud pendiente
    Cuando pulso "Marcar atendida"
    Entonces veo el mensaje "Solicitud marcada como atendida."
    Y su estado cambia a "atendida"

  Escenario: Un estudiante intenta entrar
    Dado que inicié sesión como estudiante
    Cuando intento abrir la lista de solicitudes
    Entonces veo el mensaje "Esta sección es solo para administradores."
    Y soy llevado al feed
