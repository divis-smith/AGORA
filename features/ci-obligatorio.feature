# language: es
Característica: CI obligatorio
  Como equipo de desarrollo
  Quiero que GitHub no deje fusionar un PR con un check obligatorio en rojo
  Para que main siempre funcione

  # Referencia: Issue #121 y RNF-07. El ruleset proteger-main se configura en
  # Settings; los checks que exige están en docs/configuracion-github.md.

  Escenario: PR con un check obligatorio en rojo
    Dado que un PR tiene un check obligatorio en rojo y la aprobación de un Code Owner
    Cuando intento fusionarlo
    Entonces el botón de fusionar está bloqueado

  Escenario: Un check obligatorio no corrió
    Dado que un PR tiene la aprobación de un Code Owner y el check "lint" no se ejecutó
    Cuando intento fusionarlo
    Entonces el botón de fusionar queda bloqueado esperando ese check

  Escenario: Checks en verde pero sin aprobación
    Dado que un PR tiene los cuatro checks en verde y ninguna aprobación de un Code Owner
    Cuando intento fusionarlo
    Entonces el botón de fusionar está bloqueado

  Escenario: PR en verde y aprobado
    Dado que un PR tiene los cuatro checks en verde y la aprobación de un Code Owner
    Cuando lo fusiono
    Entonces la fusión se permite
