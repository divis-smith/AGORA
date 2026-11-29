# language: es
Característica: Filtro de categorías de foros
  Como estudiante
  Quiero filtrar la lista de foros por categoría
  Para encontrar foros por tema

  # Referencia: Issue #41, RNF-07 y RF-15.
  # Pruebas automáticas: tests/test_filtro_categorias_foros.py

  Escenario: Filtrar por una categoría
    Dado que inicié sesión como estudiante y estoy en Foros
    Cuando pulso la categoría "Sistemas"
    Entonces veo solo los foros de esa categoría
    Y el botón "Sistemas" aparece marcado

  Escenario: Volver a ver todos
    Dado que estoy filtrando por la categoría "Sistemas"
    Cuando pulso "Todos"
    Entonces veo todos los foros
    Y los botones de categoría siguen disponibles
