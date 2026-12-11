# language: es
Característica: Documentación del pipeline de CI/CD
  Como integrante del equipo
  Necesito entender cómo viaja un cambio hasta producción y qué hacer cuando un check falla
  Para corregir el problema sin depender de quien armó los workflows

  # Referencia: Issue #136, RNF-07.

  Escenario: Ver el recorrido de un cambio
    Dado que abro docs/devops.md
    Cuando miro el diagrama
    Entonces veo el recorrido desde el Pull Request hasta el despliegue y el monitoreo
    Y veo que la etiqueta sprint-N publica la imagen y crea el release

  Escenario: Entender qué hace cada workflow
    Dado que abro la tabla de workflows de docs/devops.md
    Cuando busco un workflow de .github/workflows/
    Entonces veo cuándo corre y qué revisa

  Escenario: Arreglar un check en rojo
    Dado que un check de mi Pull Request salió en rojo
    Cuando busco su nombre en la tabla de docs/devops.md
    Entonces veo qué significa y cómo corregirlo
