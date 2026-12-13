# language: es
Característica: Cifras de la comunidad en la presentación
  Como visitante
  Quiero ver cuánta gente y actividad hay en Ágora
  Para saber que la comunidad está viva antes de registrarme

  # Referencia: Issue #278, épica #71, RNF-09. Reutiliza las cifras del inicio de sesión (#112).

  Escenario: Cifras reales
    Dado que estoy en la página de presentación
    Entonces veo cuatro cifras reales: estudiantes, foros activos, publicaciones y eventos próximos

  Escenario: Foros activos
    Dado que un foro no tiene preguntas ni respuestas en los últimos 30 días
    Entonces ese foro no cuenta en «foros activos»

  Escenario: Eventos próximos
    Dado que un evento ya pasó
    Entonces no cuenta en «eventos próximos»

  Escenario: Si el conteo falla
    Dado que la consulta de las cifras da error
    Cuando abro /
    Entonces las cifras se ocultan y el resto de la página carga normal
