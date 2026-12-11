# language: es
Característica: Monitoreo de disponibilidad
  Como equipo de desarrollo
  Quiero que un workflow consulte /salud cada cierto tiempo
  Para enterarnos si el sitio se cae

  # Referencia: Issue #135 y RNF-02. Los escenarios son los de la Issue.
  # El workflow es .github/workflows/monitoreo.yml y usa la variable URL_SITIO. No hay un test
  # de unittest: se verifica en la pestaña Actions (ver el PR y docs/despliegue.md, 8.4).

  Escenario: El sitio está sano
    Dado que el sitio está en línea
    Cuando corre el workflow programado cada 15 minutos
    Entonces termina en verde

  Escenario: El sitio está caído
    Dado que /salud no responde o devuelve 503
    Cuando corre el workflow
    Entonces termina en rojo
    Y GitHub notifica a los responsables del repositorio

  Escenario: Falta la dirección del sitio
    Dado que la variable URL_SITIO no está definida
    Cuando corre el workflow
    Entonces termina con el aviso "Define URL_SITIO"
    Y no se marca como caída
