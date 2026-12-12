# language: es
Característica: Estructura accesible
  Como estudiante que usa un lector de pantalla
  Quiero que las páginas tengan regiones claras y botones con nombre
  Para navegar Ágora sin ver la pantalla

  # Referencia: Issue #145 (épica #71), RNF-01. Pruebas automáticas: tests/test_estructura_accesible.py

  Escenario: Regiones de la página
    Dado que abro cualquier página con menú
    Cuando un lector de pantalla lista las regiones
    Entonces encuentra una región de navegación y una región principal, cada una una sola vez

  Escenario: Botones solo con icono
    Dado que recorro los botones que solo tienen un icono, como votar una respuesta o aplaudir un proyecto
    Cuando el lector de pantalla los lee
    Entonces cada uno tiene un nombre accesible

  Escenario: Archivar sin mouse
    Dado que recorro mis conversaciones con el teclado o desde el celular
    Cuando llego a una conversación
    Entonces encuentro el botón para archivarla, con el nombre de la persona

  Escenario: Avisos automáticos
    Dado que aparece un aviso o llega una notificación
    Cuando el lector de pantalla está activo
    Entonces el aviso se anuncia sin mover el foco

  Escenario: Campos de formulario
    Dado que abro cualquier formulario
    Cuando recorro los campos
    Entonces cada uno tiene su etiqueta asociada

  Escenario: Tarjetas de Explorar
    Dado que una publicación tiene autor conocido
    Cuando pulso su tarjeta o el nombre del autor
    Entonces llego a la publicación o al perfil del autor
