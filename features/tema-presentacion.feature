# language: es
Característica: Tema claro u oscuro en la presentación
  Como visitante
  Quiero cambiar entre tema claro y oscuro en la página de presentación
  Para leerla cómodamente sin tener que crear una cuenta ni entrar a Ajustes

  # Referencia: Issue #305 (épica #71), RNF-10.
  # Pruebas: tests/test_tema_presentacion.py.

  Escenario: Cambiar el tema
    Dado que estoy en la página de presentación sin sesión
    Cuando pulso el botón de tema en la cabecera
    Entonces la página cambia de oscuro a claro, o de claro a oscuro, sin recargar

  Escenario: La elección se recuerda
    Dado que elegí el tema claro en la presentación
    Cuando recargo la página, o inicio sesión y entro a la app
    Entonces sigue en tema claro

  Escenario: Respeta lo elegido en Ajustes
    Dado que en Ajustes → Apariencia elegí un tema
    Cuando cierro sesión y abro /
    Entonces la presentación se ve con ese tema y el botón lo refleja

  Escenario: Accesible
    Dado que recorro la cabecera con el teclado o un lector de pantalla
    Entonces el botón se puede enfocar y activar con Enter o Espacio
    Y su nombre dice a qué tema va a cambiar, por ejemplo «Cambiar a tema claro»

  Escenario: Celular
    Dado que abro / con 375 px de ancho
    Entonces el botón cabe en la cabecera sin desplazamiento horizontal y se puede tocar
