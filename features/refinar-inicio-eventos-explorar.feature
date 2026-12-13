# language: es
Característica: Refinamiento de Inicio, Eventos y Explorar
  Como estudiante
  Quiero que el Inicio no deje huecos, que las fechas se lean bien y que los filtros de Explorar filtren
  Para encontrar lo que busco sin que la página parezca dañada

  # Referencia: Issue #300, épica #71, cambio #239, RNF-01, RF-19, RF-20.
  # Pruebas: tests/test_refinamiento.py.

  Escenario: Tarjetas sin huecos
    Dado que una publicación con imagen está al lado de una más corta
    Cuando veo el Inicio o un hashtag en dos columnas
    Entonces la tarjeta siguiente sube a llenar el espacio que deja la más corta

  Escenario: Día del evento en una sola línea
    Dado que un evento es un día de dos cifras, como el 20
    Cuando veo la lista de eventos
    Entonces el día se lee «20» en una sola línea, con un texto más pequeño que antes

  Escenario: Filtrar sin buscar
    Dado que abro Explorar y no escribí nada en el buscador
    Cuando elijo «Personas»
    Entonces veo solo personas
    Y lo mismo pasa con «Publicaciones», «Foros» y «Proyectos»
