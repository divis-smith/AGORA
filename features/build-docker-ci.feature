# language: es
Característica: Build de Docker en el CI
  Como equipo de desarrollo
  Quiero que el CI construya la imagen Docker en cada Pull Request
  Para detectar un Dockerfile roto antes de fusionar

  # Referencia: Issue #132 y RNF-07. Los escenarios son los de la Issue.
  # El workflow es .github/workflows/docker.yml. No hay un test de unittest para esto:
  # se verifica abriendo un Pull Request y mirando el check "docker" (ver el PR).

  Escenario: Dockerfile correcto
    Dado que abro un Pull Request
    Cuando corre el CI
    Entonces el job "Docker" construye la imagen sin errores

  Escenario: Dockerfile roto
    Dado que un Pull Request rompe el Dockerfile
    Cuando corre el CI
    Entonces el job falla
    Y el Pull Request queda en rojo

  Escenario: La imagen responde
    Dado que la imagen se construyó
    Cuando el job la ejecuta con variables de prueba
    Entonces /salud responde 200
