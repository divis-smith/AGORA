# language: es
Característica: Menú en el celular
  Como estudiante que entra desde el celular
  Quiero abrir el menú de navegación en pantallas pequeñas
  Para moverme por Ágora sin escribir direcciones

  # Referencia: Issue #82 y RNF-01.

  Escenario: Abrir el menú en el celular
    Dado que inicié sesión desde una pantalla de 375 px de ancho
    Cuando abro el feed y pulso el botón de menú
    Entonces veo los enlaces de Inicio, Explorar, Foros, Portafolio, Eventos, Perfil, Notificaciones y Mensajes

  Escenario: Cerrar el menú
    Dado que el menú está abierto en el celular
    Cuando pulso fuera del menú o el botón de cerrar
    Entonces el menú se oculta

  Escenario: Escritorio sin cambios
    Dado que abro Ágora en una pantalla de 900 px de ancho o más
    Cuando veo el feed
    Entonces veo el menú lateral fijo como hasta ahora
    Y no veo el botón de menú
