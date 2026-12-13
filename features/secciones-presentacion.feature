# language: es
Característica: Secciones de la presentación
  Como visitante
  Quiero entender qué puedo hacer en Ágora y cómo empezar
  Para registrarme sabiendo qué voy a encontrar

  # Referencia: Issue #279 (épica #71), RNF-09.
  # Pruebas: tests/test_secciones_presentacion.py.

  Escenario: Secciones completas
    Dado que estoy en la página de presentación
    Entonces veo «Todo lo de tu campus, en un solo lugar», «Empieza en tres pasos» y «Preguntas frecuentes»
    Y el cierre «Tu campus ya está hablando. Únete a la conversación.» con el botón «Crear mi cuenta»

  Escenario: Textos fieles a la app
    Dado que leo la página
    Entonces ningún texto pide correo institucional ni semestre
    Y cada función que se menciona existe en Ágora (#156)
