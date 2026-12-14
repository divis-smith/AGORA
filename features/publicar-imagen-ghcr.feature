# language: es
Característica: Imagen en GHCR
  Como equipo de desarrollo
  Quiero que se publique la imagen en GitHub Container Registry al fusionar en main y al crear un tag
  Para tener siempre la última versión y una por cada sprint

  # Referencia: Issues #133 y #327, RNF-02 y RNF-07.
  # El workflow es .github/workflows/publicar-imagen.yml. No hay un test de unittest:
  # se verifica fusionando o creando un tag y mirando la pestaña Actions y la sección Packages (ver el PR).

  Escenario: Tag nuevo
    Dado que creo el tag "sprint-3"
    Cuando corre el workflow
    Entonces se publica la imagen ghcr.io/divis-smith/agora con las etiquetas "sprint-3" y "latest"

  Escenario: Cambio sin tag
    Dado que se fusiona un cambio en main sin crear un tag
    Cuando corre GitHub Actions
    Entonces se actualiza la imagen con la etiqueta "latest"
    Y no se publica una imagen con versión

  Escenario: Dos fusiones seguidas
    Dado que se fusionan dos cambios en main, uno detrás del otro
    Cuando corre GitHub Actions
    Entonces "latest" queda con el último cambio

  Escenario: El CI está en rojo
    Dado que las pruebas fallan en ese commit
    Cuando se fusiona en main o creo el tag
    Entonces no se publica la imagen
