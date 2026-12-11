# language: es
Característica: Guía de estilos y tokens
  Como equipo de desarrollo
  Necesito documentar y centralizar los colores, las tipografías y los componentes
  Para que la interfaz se mantenga coherente y se pueda cambiar de tema

  # Referencia: Issue #138, RNF-01 y RNF-07.

  Escenario: Consultar la guía de estilos
    Dado que abro docs/guia-de-estilos.md
    Cuando se muestra la página
    Entonces veo la paleta con sus códigos, las tipografías, los tamaños de texto, los botones, los campos y los modales con su clase CSS

  Escenario: Tokens de diseño centralizados
    Dado que reviso frontend/static/css/
    Cuando busco las variables de color y tipografía
    Entonces están definidas en compartidos/base.css y ninguna otra hoja las redefine

  Escenario: Colores de estado con variable
    Dado que busco en las hojas de estilo los colores #cf6f6f, #6fcf6f y #cfb96f
    Cuando termino de buscar los colores literales fuera de las variables de tema
    Entonces no aparecen
    Y se usan var(--peligro), var(--exito) y var(--aviso)
