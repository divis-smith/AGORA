# language: es
Característica: Menú lateral consistente
  Como estudiante
  Quiero que el menú lateral se vea y se comporte igual en todas las pantallas
  Para navegar con una interfaz coherente

  # Referencia: Issue #83, RNF-01 y RNF-07.

  Escenario: Menú fijo en el detalle de publicación
    Dado que abro una publicación con muchos comentarios
    Cuando bajo por la página
    Entonces el menú lateral queda fijo y ocupa toda la altura de la pantalla
    Y conserva el mismo ancho que en el feed

  Escenario: Menú consistente entre pantallas
    Dado que recorro Inicio, Foros, Perfil, Eventos y el detalle de una publicación
    Cuando comparo el menú lateral
    Entonces tiene el mismo ancho y espaciado
    Y sus estados activo y hover son iguales

  Escenario: Tendencias permanece en el menú lateral
    Dado que inicié sesión
    Cuando miro el menú lateral
    Entonces veo "Tendencias" debajo de "Explorar"
