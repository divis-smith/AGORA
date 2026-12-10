# language: es
Característica: Paginación del feed
  Como equipo de desarrollo
  Necesito que el feed cargue las publicaciones por partes
  Para que siga respondiendo en menos de 3 segundos cuando haya muchas

  # Referencia: Issue #104 y RNF-04.
  # Pruebas automáticas: tests/test_feed_paginacion.py
  # El Issue lo llama "Ver más"; el botón dice "Ver más publicaciones" (verbo + objeto, guía de voz).
  # Decisión: páginas de 20 publicaciones con ?pagina=N (LIMIT/OFFSET), de la más reciente
  # a la más antigua, con desempate por id para que el orden sea estable. El botón "Ver más publicaciones"
  # pide la página siguiente a /feed/mas y agrega las tarjetas sin recargar la página.

  Escenario: Cargar más publicaciones
    Dado que hay 45 publicaciones
    Cuando abro el feed
    Entonces veo las 20 más recientes y el botón "Ver más publicaciones"
    Y al pulsarlo veo las siguientes 20 sin perder las anteriores

  Escenario: Pocas publicaciones
    Dado que hay 12 publicaciones
    Cuando abro el feed
    Entonces veo las 12 y no veo el botón "Ver más publicaciones"

  Escenario: Filtro de categoría
    Dado que filtro por "Académico" y hay 25 publicaciones de esa categoría
    Cuando abro el feed
    Entonces veo 20 y el botón "Ver más publicaciones" conserva el filtro

  Escenario: Última página
    Dado que hay 45 publicaciones y ya vi 40
    Cuando pulso "Ver más publicaciones"
    Entonces veo las 5 restantes y el botón desaparece

  Escenario: Publicaciones con la misma fecha
    Dado que varias publicaciones se crearon en el mismo instante
    Cuando recorro todas las páginas
    Entonces ninguna se repite y ninguna se salta
