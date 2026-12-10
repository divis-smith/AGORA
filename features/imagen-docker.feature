# language: es
Característica: Imagen de Docker
  Como equipo de desarrollo
  Necesito una imagen de Docker de Ágora
  Para ejecutarla igual en cualquier computador o servidor

  # Referencia: Issue #116 y RNF-02.
  # La imagen corre en producción, así que SECRET_KEY debe tener 32 caracteres o más (#39),
  # y en el primer arranque crea la base sin demostración con ADMIN_CORREO y ADMIN_PASSWORD (#73).

  Escenario: Construir y ejecutar la imagen
    Dado que existe el Dockerfile en la raíz
    Cuando ejecuto "docker build -t agora ."
    Y ejecuto "docker run -e SECRET_KEY=<clave de 64 caracteres> -e ADMIN_CORREO=<correo> -e ADMIN_PASSWORD=<contraseña> -p 5000:5000 agora"
    Entonces /salud responde 200

  Escenario: Falta la clave secreta
    Dado que ejecuto la imagen sin SECRET_KEY
    Cuando arranca el contenedor
    Entonces falla con el mensaje definido en #39
