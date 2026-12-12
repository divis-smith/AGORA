# language: es
Característica: Componentes compartidos redondeados
  Como equipo de desarrollo
  Necesito que botones, filtros, campos, modales, estados vacíos, etiquetas y el marco de las páginas estén en componentes.css
  Para que todas las pantallas compartan la misma forma y se vean modernas

  # Referencia: Issue #241, registro del cambio #239, RNF-01 y RNF-10.
  # Pruebas: tests/test_componentes.py (ComponentesRedondeados).

  Escenario: Botones
    Dado que veo cualquier botón principal o secundario
    Entonces tiene esquinas de 12 px, texto de 14 px sin mayúsculas y al menos 42 px de alto

  Escenario: Filtros
    Dado que estoy en el feed, foros o eventos
    Cuando veo los filtros
    Entonces son píldoras y el activo se distingue sin depender del color de marca

  Escenario: Etiquetas compartidas
    Dado que veo una categoría o un hashtag en cualquier pantalla
    Entonces van en una píldora con fondo --acento-suave definida una sola vez en componentes.css

  Escenario: Estilos en un solo lugar
    Dado que corro tests/test_componentes.py
    Entonces ninguna hoja de módulo redefine un componente compartido
