# language: es
Característica: Términos y política de privacidad
  Como estudiante
  Quiero saber qué datos guarda Ágora y para qué
  Para decidir si creo mi cuenta

  # Referencia: Issue #283, épica #282, RF-01.

  Escenario: Páginas públicas
    Dado que no he iniciado sesión
    Cuando abro la página de términos o la de privacidad
    Entonces se abren sin pedir sesión

  Escenario: Contenido de la política de privacidad
    Dado que abro la página de privacidad
    Entonces dice qué datos se guardan, para qué, quién los ve, cómo corregirlos o borrarlos, qué pasa al eliminar la cuenta y qué cookie se usa

  Escenario: Aceptación en el registro
    Dado que estoy en el registro
    Entonces veo una casilla sin marcar con enlaces a los términos y a la privacidad
    Cuando intento crear la cuenta sin marcarla
    Entonces la cuenta no se crea
    Y el servidor también lo revisa, aunque el formulario se salte esa validación

  Escenario: Registro de la aceptación
    Dado que acepté y creé mi cuenta
    Entonces queda guardada la fecha y la versión de los términos que acepté

  Escenario: Enlaces
    Entonces los enlaces a términos y privacidad aparecen en el inicio de sesión, el registro y Ayuda
