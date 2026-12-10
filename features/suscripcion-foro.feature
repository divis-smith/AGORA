# language: es
Característica: Suscripción a un foro
  Como estudiante
  Quiero suscribirme a un foro
  Para marcar los temas que me interesan

  # Referencia: Issue #97 (RF-18). Avisar de preguntas nuevas a los
  # suscritos queda para otra historia.

  Escenario: Suscribirme
    Dado que estoy en un foro al que no estoy suscrito
    Cuando pulso "Suscribirme"
    Entonces el botón dice "Suscrito ✓"
    Y sigue así al recargar la página

  Escenario: Cancelar la suscripción
    Dado que estoy suscrito a un foro
    Cuando pulso "Suscrito ✓"
    Entonces el botón vuelve a decir "Suscribirme"

  Escenario: Foro que no existe
    Dado que un foro fue eliminado
    Cuando intento suscribirme
    Entonces veo el mensaje "No encontramos ese foro. Puede que lo hayan eliminado."
