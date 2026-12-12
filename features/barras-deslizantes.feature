# language: es
Característica: Barras deslizantes
  Como estudiante
  Quiero que las barras deslizantes combinen con Ágora
  Para que todas las páginas se vean iguales

  # Referencia: Issue #225. Pruebas automáticas: tests/test_barras_deslizantes.py

  Escenario: Mismo estilo en todas las páginas
    Dado que uso la aplicación en el computador
    Cuando una página, el chat, el menú o una ventana tiene barra deslizante
    Entonces el riel, la barra y el grosor son los mismos

  Escenario: Al pasar el cursor
    Dado que veo una barra deslizante
    Cuando paso el cursor sobre ella
    Entonces la barra cambia de tono
    Y no usa el rojo de la marca

  Escenario: Tema claro y tema oscuro
    Dado que cambio el tema en Ajustes
    Cuando vuelvo a cualquier página
    Entonces la barra deslizante usa los colores de ese tema

  Escenario: En el celular
    Dado que entro desde un celular
    Cuando deslizo la página
    Entonces la barra no le quita ancho al contenido
