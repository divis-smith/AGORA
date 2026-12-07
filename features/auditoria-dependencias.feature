# language: es
Característica: Auditoría de dependencias
  Como equipo de desarrollo
  Quiero que el CI avise si una dependencia tiene una vulnerabilidad conocida
  Para no desplegar librerías inseguras

  # Referencia: Issue #125 y RNF-03. El job está en .github/workflows/auditoria.yml
  # y revisa backend/requirements.txt con pip-audit.

  Escenario: Dependencia vulnerable
    Dado que backend/requirements.txt fija una versión con una vulnerabilidad conocida
    Cuando corre el CI
    Entonces el job de auditoría falla y lista la dependencia y la versión corregida

  Escenario: Todo al día
    Dado que ninguna dependencia tiene vulnerabilidades conocidas
    Cuando corre el CI
    Entonces el job de auditoría pasa
