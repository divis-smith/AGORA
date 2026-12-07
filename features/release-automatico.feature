# language: es
Característica: Release automático
  Como equipo de desarrollo
  Quiero que se cree un release con sus notas al crear un tag sprint-N
  Para no hacerlo a mano en cada Sprint Review

  # Referencia: Issue #134 y RNF-07. El workflow está en
  # .github/workflows/release.yml.

  Escenario: Se crea el release
    Dado que creo el tag "sprint-3"
    Cuando corre el workflow
    Entonces aparece un release "Sprint 3"
    Y sus notas listan los Pull Requests fusionados desde el tag anterior

  Escenario: Tag con otro nombre
    Dado que creo un tag que no empieza por "sprint-"
    Cuando corre GitHub Actions
    Entonces no se crea ningún release

  Escenario: El release ya existe
    Dado que ya existe el release de ese tag
    Cuando vuelve a correr el workflow
    Entonces no se duplica
