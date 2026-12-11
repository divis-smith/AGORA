# language: es
Característica: Mensajes leídos con el chat abierto
  Como persona que conversa en Ágora
  Quiero que un mensaje que recibo con el chat a la vista quede leído
  Para que el contador de mensajes del menú no me avise de algo que ya vi

  # Referencia: Issue #103, RF-44.

  Escenario: Recibir un mensaje con el chat abierto
    Dado que tengo abierto el chat con Beto
    Cuando Beto me envía un mensaje
    Entonces el mensaje aparece en el chat
    Y queda marcado como leído
    Y el contador de mensajes del menú no sube

  Escenario: Recibir un mensaje de otra persona
    Dado que tengo abierto el chat con Beto
    Cuando Cami me envía un mensaje
    Entonces el contador de mensajes del menú sube en uno
    Y el mensaje de Cami sigue sin leer

  Escenario: Chats con números parecidos
    Dado que tengo abierto el chat con la persona número 21
    Cuando me escribe la persona número 2
    Entonces el contador de mensajes del menú sube en uno
