# language: es
Característica: Solicitud de soporte
  Como estudiante
  Quiero enviar una solicitud de soporte desde la sección de ayuda
  Para pedir ayuda sin salir de Ágora

  # Referencia: Issue #95 (RF-25). El asunto admite hasta 100 caracteres.

  Escenario: Enviar una solicitud
    Dado que estoy en Ayuda
    Cuando escribo un asunto y un mensaje y pulso "Enviar solicitud"
    Entonces veo el mensaje "Solicitud enviada. El equipo la revisará."
    Y la solicitud queda registrada con estado "pendiente"

  Escenario: Campos vacíos
    Dado que estoy en Ayuda
    Cuando envío la solicitud sin asunto o sin mensaje
    Entonces veo el mensaje "Escribe el asunto y el mensaje."
    Y no se guarda nada

  Escenario: Mensaje demasiado largo
    Dado que estoy en Ayuda
    Cuando envío un mensaje de más de 1000 caracteres
    Entonces veo el mensaje "El mensaje no puede superar 1000 caracteres."
