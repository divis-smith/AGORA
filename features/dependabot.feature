# language: es
Característica: Dependabot
  Como equipo de desarrollo
  Quiero que Dependabot proponga las actualizaciones de dependencias
  Para corregir vulnerabilidades sin revisar versiones a mano

  # Referencia: Issue #122, RNF-03 y RNF-07. La configuración está en
  # .github/dependabot.yml: pip (backend/requirements.txt) y GitHub Actions.

  Escenario: Actualización propuesta
    Dado que existe .github/dependabot.yml para pip y GitHub Actions
    Cuando sale una versión nueva de una dependencia
    Entonces Dependabot abre un Pull Request con la actualización
    Y el CI corre las pruebas sobre él

  Escenario: Pasa por la misma revisión
    Dado que Dependabot abre un Pull Request
    Cuando quiero fusionarlo
    Entonces necesita la aprobación de un Code Owner, como cualquier otro
