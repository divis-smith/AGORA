# language: es
Característica: Foto de perfil visible
  Como estudiante
  Quiero que mi foto de perfil se vea en mi perfil y en las listas de personas
  Para que los demás me reconozcan

  # Referencia: Issue #310 (RF-11).

  Escenario: Mi perfil
    Dado que subí una foto de perfil
    Cuando abro Perfil
    Entonces veo mi foto en la tarjeta y no la inicial

  Escenario: El perfil que ven los demás
    Dado que otra persona subió una foto
    Cuando abro su perfil
    Entonces veo su foto

  Escenario: Listas de personas
    Dado que una persona con foto aparece en Explorar, en una lista de seguidores o en los participantes de un evento
    Entonces veo su foto

  Escenario: Sin foto
    Dado que una persona no tiene foto, o la imagen no carga
    Entonces veo la inicial de su nombre
