# language: es
Característica: Administración en el celular
  Como administrador
  Quiero usar las pantallas de administración desde el celular
  Para gestionar la plataforma sin necesitar un computador

  # Referencia: Issue #141 y RNF-01

  Escenario: Lista de usuarios
    Dado que soy administrador y abro "Gestión de usuarios" en una pantalla de 375 px
    Cuando se carga la página
    Entonces veo cada usuario con su nombre, correo, rol, estado y acciones
    Y no tengo que desplazarme horizontalmente

  Escenario: Foros y estadísticas
    Dado que abro "Gestión de foros" y "Estadísticas" en una pantalla de 375 px
    Cuando se cargan las páginas
    Entonces se leen completas sin desplazamiento horizontal

  Escenario: Escritorio sin cambios
    Dado que abro esas pantallas en 900 px o más
    Cuando se cargan
    Entonces veo las tablas como hasta ahora
