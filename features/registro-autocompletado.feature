# language: es
Característica: Autocompletado de la universidad
  Como estudiante
  Quiero que el navegador no ponga mi correo en «Universidad»
  Para no guardar un dato equivocado en mi perfil

  # Referencia: Issue #313 (RF-01).

  Escenario: Autocompletado en el registro y en Ajustes
    Dado que el navegador tiene guardado mi correo
    Cuando lleno el registro o edito mi perfil en Ajustes
    Entonces «Universidad» está marcada para el navegador como una organización y no como un usuario o correo
