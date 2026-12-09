# language: es
Característica: Diagrama de despliegue
  Como equipo de desarrollo
  Necesito un diagrama que muestre dónde corre cada parte de Ágora
  Para completar los diagramas en código y entender el despliegue

  # Referencia: Issue #76, RNF-02 y RNF-07.

  Escenario: Ver el diagrama
    Dado que abro docs/diagramas/despliegue.md en GitHub
    Cuando se muestra la página
    Entonces el diagrama Mermaid se dibuja sin errores
    Y muestra el navegador, el servidor de la aplicación, el archivo SQLite y la carpeta de imágenes subidas

  Escenario: Coincide con la guía
    Dado que existe docs/despliegue.md
    Cuando comparo la guía con el diagrama
    Entonces los componentes y las variables de entorno coinciden
