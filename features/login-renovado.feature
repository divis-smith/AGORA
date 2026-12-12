# language: es
Característica: Login renovado
  Como estudiante
  Quiero una pantalla de entrada clara y atractiva
  Para reconocer Ágora como la plaza de mi universidad desde el primer momento

  # Referencia: Issue #242, registro del cambio #239, RNF-01 y RNF-10.
  # Pruebas: tests/test_login_renovado.py.

  Escenario: Dos paneles en escritorio
    Dado que abro /login en un computador
    Entonces veo a la izquierda la marca, «Qué bueno verte de nuevo», el formulario y las cifras
    Y a la derecha el titular y tres tarjetas de ejemplo (tendencia, evento y foro)

  Escenario: Celular
    Dado que abro /login con menos de 1100 px de ancho
    Entonces solo veo el panel del formulario, sin desplazamiento horizontal

  Escenario: Un solo acento
    Dado que veo el login
    Entonces el botón «Entrar», la borla del logo y la segunda línea del titular usan el acento sólido, sin degradados
