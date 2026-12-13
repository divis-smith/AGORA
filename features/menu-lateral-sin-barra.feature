# language: es
Característica: Menú lateral sin segunda barra
  Como estudiante
  Quiero que el menú se adapte al tamaño de mi ventana
  Para navegar sin barras deslizantes de más

  # Referencia: Issue #226. Retoma #82 (features/menu-movil.feature) y #83.
  # Pruebas automáticas: tests/test_menu_lateral.py

  Escenario: Ventana de portátil
    Dado que entro como estudiante en una ventana de 1366 x 600 px
    Cuando miro el menú lateral
    Entonces veo todas las opciones, «Salir» y mi nombre
    Y el menú no tiene barra deslizante propia

  Escenario: Ventana muy baja
    Dado que las opciones no caben en el alto de la ventana
    Cuando miro el menú
    Entonces puedo desplazarlo sin que aparezca una barra
    Y la sección donde estoy queda a la vista

  Escenario: Cambiar el ancho de la ventana
    Dado que reduzco la ventana por debajo de 900 px
    Cuando miro la página
    Entonces el menú queda tras el botón «Menú»
    Y la página no tiene barra deslizante horizontal

  Escenario: Abrir y cerrar
    Dado que el menú está tras el botón «Menú»
    Cuando lo abro
    Entonces entra con una animación suave
    Y se cierra al tocar afuera, con la tecla Escape o con el botón de cerrar

  Escenario: Menos movimiento
    Dado que pedí a mi dispositivo reducir las animaciones
    Cuando abro el menú
    Entonces aparece sin animación
