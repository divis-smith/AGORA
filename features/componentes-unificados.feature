# language: es
Característica: Componentes de interfaz unificados
  Como equipo de desarrollo
  Necesito compartir los componentes de modal, campo y estado vacío
  Para que se vean y se comporten igual en toda la aplicación

  # Referencia: Issue #139, RNF-01 y RNF-07.

  Escenario: Los formularios de creación usan el mismo modal
    Dado que abro los modales de publicación, evento, proyecto y pregunta
    Cuando comparo su presentación
    Entonces comparten fondo, tamaño, animación y botón para cerrar

  Escenario: Cerrar el modal desde el fondo
    Dado que hay un modal abierto
    Cuando pulso fuera de su contenido
    Entonces el modal se cierra

  Escenario: Cerrar el modal con Escape o Cancelar
    Dado que hay un modal abierto
    Cuando pulso Escape o el botón Cancelar
    Entonces el modal se cierra

  Escenario: Campos y estados vacíos consistentes
    Dado que recorro los formularios y las pantallas sin datos
    Cuando comparo sus campos y avisos de "sin resultados"
    Entonces comparten borde, tamaño de texto, foco, icono, título y texto
