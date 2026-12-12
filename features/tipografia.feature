# language: es
Característica: Texto legible
  Como estudiante
  Quiero que toda la interfaz use una sola fuente con tamaños cómodos
  Para leer sin esfuerzo en el computador y en el celular

  # Referencia: Issue #224, RNF-10, #140, #149 y docs/guia-de-estilos.md.

  Escenario: Tamaño mínimo
    Dado que reviso las hojas de estilo
    Cuando busco font-size
    Entonces no hay texto menor a 12 px
    Y el texto de lectura y los botones tienen al menos 14 px
    Y el título de cada página tiene 26 px y el del detalle 30 px

  Escenario: Una sola fuente
    Dado que abro cualquier pantalla
    Cuando reviso títulos, botones y texto
    Entonces todos usan Plus Jakarta Sans

  Escenario: Mayúsculas solo en etiquetas
    Dado que miro botones, fechas y autores
    Entonces van en minúscula normal
    Y las mayúsculas quedan para etiquetas cortas como la categoría o el estado
