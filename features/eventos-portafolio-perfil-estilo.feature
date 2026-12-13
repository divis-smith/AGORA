# language: es
Característica: Eventos, Portafolio y Perfil con el estilo nuevo
  Como estudiante
  Quiero que Eventos, Portafolio y los perfiles tengan el mismo ancho, títulos y tarjetas que el resto
  Para que nada se vea a medio terminar

  # Referencia: Issue #246, épica #71, cambio #239, RNF-01, RNF-10.
  # El ancho es el del marco de página de #241 con el ajuste de #266 (hasta 1600 px, centrado);
  # el detalle de un evento o de un proyecto y sus formularios de edición quedan a 960 px.

  Escenario: Mismo marco
    Dado que abro Eventos, Portafolio, mi perfil, el perfil de otra persona o sus seguidores
    Entonces el título tiene 26 px, el contenido usa el marco de página y las tarjetas tienen 16 px de radio

  Escenario: Botones sin mayúsculas
    Dado que veo «Inscribirse», «Cancelar», «Nuevo proyecto» o «Guardar perfil»
    Entonces van sin mayúsculas y con al menos 13 px

  Escenario: Formularios de edición
    Dado que edito un evento o un proyecto
    Entonces los campos y botones usan los componentes compartidos

  Escenario: Eventos
    Dado que veo la lista de eventos
    Entonces el día tiene 24 px y cada categoría conserva su color (azul, ámbar, verde, morado)
