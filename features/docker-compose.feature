# language: es
Característica: docker-compose
  Como equipo de desarrollo
  Necesito un archivo docker-compose que levante la aplicación con sus datos e imágenes en volúmenes
  Para que reiniciar o actualizar el contenedor no borre la base ni las fotos

  # Referencia: Issue #127 y RNF-02.

  Escenario: Levantar la aplicación
    Dado que existe un .env con las variables de producción
    Cuando ejecuto "docker compose up -d"
    Entonces la aplicación responde en /salud con código 200

  Escenario: Los datos sobreviven a un reinicio
    Dado que creé una publicación con imagen
    Cuando ejecuto "docker compose down" y luego "docker compose up -d"
    Entonces la publicación y su imagen siguen ahí

  Escenario: Falta una variable obligatoria
    Dado que el .env no define SECRET_KEY
    Cuando ejecuto "docker compose up"
    Entonces el contenedor no arranca
    Y el registro muestra el mensaje de la configuración
