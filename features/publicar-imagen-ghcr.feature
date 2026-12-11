# language: es
Característica: Imagen en GHCR
  Como equipo de desarrollo
  Quiero que se publique la imagen en GitHub Container Registry al crear un tag
  Para tener un artefacto versionado que se pueda desplegar

  # Referencia: Issue #133, RNF-02 y RNF-07. Los escenarios son los de la Issue.
  # El workflow es .github/workflows/publicar-imagen.yml. No hay un test de unittest:
  # se verifica creando un tag y mirando la pestaña Actions y la sección Packages (ver el PR).

  Escenario: Tag nuevo
    Dado que creo el tag "sprint-3"
    Cuando corre el workflow
    Entonces se publica la imagen ghcr.io/divis-smith/agora con la etiqueta "sprint-3"

  Escenario: Cambio sin tag
    Dado que se fusiona un cambio en main sin crear un tag
    Cuando corre GitHub Actions
    Entonces no se publica una imagen con versión

  Escenario: El CI está en rojo
    Dado que las pruebas fallan en ese commit
    Cuando creo el tag
    Entonces no se publica la imagen
