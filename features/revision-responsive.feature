# language: es
Característica: Revisión responsive
  Como estudiante que entra desde el celular
  Quiero que todas las pantallas quepan en la mía
  Para usar Ágora sin desplazarme hacia los lados

  # Referencia: Issue #142, RNF-01 y RNF-10. Registro: docs/revision-responsive.md
  # Pruebas automáticas: tests/test_revision_responsive.py

  Escenario: Recorrido completo
    Dado que abro cada pantalla de la aplicación con un ancho de 375 px
    Cuando la reviso
    Entonces no hay desplazamiento horizontal, texto cortado ni botones fuera de la pantalla

  Escenario: Chat y formularios
    Dado que estoy en el chat o en la ventana de un formulario largo en el celular
    Cuando escribo
    Entonces el campo de escribir y el botón de enviar siempre están visibles

  Escenario: Registro de resultados
    Dado que termino la revisión
    Cuando abro docs/revision-responsive.md
    Entonces cada pantalla aparece con su resultado
    Y todas las que fallaron quedaron corregidas
