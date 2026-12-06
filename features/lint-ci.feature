# language: es
Característica: Lint en el CI
  Como equipo de desarrollo
  Quiero que el CI revise el estilo del código
  Para detectar importaciones sin usar y errores simples antes de revisar el PR

  # Referencia: Issue #124 y RNF-07. La configuración está en ruff.toml y el
  # paso corre en .github/workflows/lint.yml.

  Escenario: Código con un error de estilo
    Dado que un PR tiene una importación sin usar
    Cuando corre el CI
    Entonces el paso de lint falla y señala el archivo y la línea

  Escenario: Código limpio
    Dado que un PR no tiene errores de estilo
    Cuando corre el CI
    Entonces el paso de lint pasa
