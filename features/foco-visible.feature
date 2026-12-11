# language: es
Característica: Foco visible
  Como estudiante que navega con el teclado
  Quiero ver qué elemento tiene el foco
  Para usar Ágora sin mouse

  # Referencia: Issue #84 y RNF-01.

  Escenario: Navegar el inicio de sesión con Tab
    Dado que estoy en la pantalla de inicio de sesión
    Cuando pulso Tab para pasar por correo, contraseña y botón
    Entonces cada uno muestra un contorno visible mientras tiene el foco

  Escenario: Navegar el menú lateral con el teclado
    Dado que estoy en el feed
    Cuando recorro los enlaces del menú con Tab
    Entonces el enlace con foco se distingue de los demás

  Escenario: Imágenes de publicaciones con texto alternativo
    Dado que una publicación del feed tiene imagen
    Cuando reviso la imagen en la página
    Entonces tiene un texto alternativo, por ejemplo el título de la publicación
