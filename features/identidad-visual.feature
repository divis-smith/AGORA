# language: es
Característica: Identidad visual
  Como visitante
  Quiero reconocer Ágora en la pestaña del navegador y al compartir un enlace
  Para identificar el sitio con facilidad

  # Referencia: Issue #144 y RNF-01.

  Escenario: Pestaña del navegador
    Dado que abro cualquier página
    Cuando miro la pestaña del navegador
    Entonces veo el favicon de Ágora
    Y el título tiene el formato "<página> — Ágora"

  Escenario: Compartir un enlace
    Dado que comparto la dirección del inicio de sesión en un chat
    Cuando se muestra la vista previa
    Entonces veo el título, una descripción y una imagen de Ágora

  Escenario: Pantalla de inicio del celular
    Dado que agrego el sitio a la pantalla de inicio del celular
    Cuando aparece el acceso directo
    Entonces muestra el ícono de Ágora
