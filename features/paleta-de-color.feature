# language: es
Característica: Paleta documentada
  Como equipo de desarrollo
  Necesito documentar y justificar la paleta de Ágora y comprobar que no depende solo del color
  Para poder explicar por qué se eligieron esos colores y que son accesibles

  # Referencia: Issue #157, RNF-11 y docs/paleta-de-color.md.

  Escenario: La paleta está explicada
    Dado que abro docs/paleta-de-color.md
    Cuando leo la página
    Entonces veo cada color con su código, el nombre de su variable, dónde se usa y por qué se eligió
    Y la explicación del esquema monocromático con acentos de estado, para el tema oscuro y el claro

  Escenario: Contraste medido
    Dado que la página tiene la tabla de contraste
    Cuando reviso cada combinación de texto y fondo que usa la interfaz
    Entonces cada una tiene su razón de contraste en los dos temas y cumple 4.5 a 1
    Y la única excepción, las comillas decorativas del inicio de sesión, está explicada

  Escenario: El estado no depende solo del color
    Dado que simulo daltonismo con la herramienta del navegador
    Cuando miro avisos de éxito y error y los estados de reportes y eventos
    Entonces cada estado se distingue por su texto o su ícono
    Y los avisos de éxito y error, que solo cambiaban de color, ahora llevan ✓ y ⚠
