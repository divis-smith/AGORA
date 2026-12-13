# language: es
Característica: Texto legible
  Como estudiante
  Quiero leer cada texto de la interfaz sin forzar la vista
  Para usar Ágora cómodamente, sobre todo desde el celular

  # Referencia: Issue #140 (épica #71), RNF-01 y RNF-10. Los tamaños los definió #224
  # (features/tipografia.feature) y los colores, #240. Mediciones: docs/paleta-de-color.md.
  # Pruebas automáticas: tests/test_texto_legible.py, tests/test_tipografia.py y tests/test_paleta.py

  Escenario: Tamaño mínimo
    Dado que recorro la aplicación
    Cuando reviso etiquetas, botones y datos secundarios
    Entonces ninguna etiqueta tiene menos de 12 px
    Y el texto de lectura y los botones tienen al menos 14 px

  Escenario: Contraste suficiente
    Dado que reviso el texto gris secundario sobre los fondos de los dos temas
    Cuando lo mido con una herramienta de contraste
    Entonces cumple al menos 4.5 a 1
    Y también cumple al pasar el cursor y en el texto de ejemplo de los campos

  Escenario: Nada se desborda
    Dado que subieron los tamaños de texto
    Cuando abro tarjetas, tablas y el menú
    Entonces ningún texto se corta ni se sale de su contenedor
