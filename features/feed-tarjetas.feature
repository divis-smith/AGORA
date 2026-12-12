# language: es
Característica: Feed
  Como estudiante
  Quiero un feed con tarjetas legibles y la imagen de cada publicación bien recortada
  Para encontrar rápido lo que me interesa

  # Referencia: Issue #243, registro del cambio #239, RNF-01 y RNF-10.
  # Pruebas: tests/test_feed_tarjetas.py.

  Escenario: Publicación con imagen
    Dado que una publicación tiene imagen
    Cuando la veo en el feed
    Entonces la imagen ocupa todo el ancho de la tarjeta, recortada a 16:9 con esquinas de 12 px

  Escenario: Ancho de la pantalla
    Dado que abro el feed en una pantalla de 1440 px
    Entonces las tarjetas usan el ancho disponible y no queda una franja vacía a la derecha

  Escenario: Etiqueta de categoría
    Dado que veo una tarjeta
    Entonces la categoría va en la píldora compartida y el autor y la hora sin mayúsculas
