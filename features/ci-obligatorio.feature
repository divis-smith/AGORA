# language: es
Característica: CI obligatorio
  Como equipo de desarrollo
  Quiero que GitHub no deje fusionar un PR con las pruebas en rojo
  Para que main siempre funcione

  # Referencia: Issue #121 y RNF-07. El ruleset proteger-main se configura en
  # Settings; los checks que exige están en docs/configuracion-github.md.

  Escenario: PR con pruebas en rojo
    Dado que un PR tiene las pruebas en rojo y la aprobación de un Code Owner
    Cuando intento fusionarlo
    Entonces el botón de fusionar está bloqueado

  Escenario: PR en verde
    Dado que un PR tiene las pruebas en verde y la aprobación de un Code Owner
    Cuando lo fusiono
    Entonces la fusión se permite
