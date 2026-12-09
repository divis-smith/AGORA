# language: es
Característica: Registro de la aplicación
  Como equipo de desarrollo
  Necesito que la aplicación escriba sus errores en un archivo que rote
  Para poder revisar qué falló sin llenar el disco

  # Referencia: Issue #118, RNF-02 y RNF-07.

  Escenario: Un error queda registrado
    Dado que la aplicación corre con LOG_LEVEL=INFO
    Cuando ocurre un error interno
    Entonces queda en logs/agora.log con fecha, hora y detalle

  Escenario: El archivo rota
    Dado que logs/agora.log supera 1 MB
    Cuando se escribe otro registro
    Entonces se crea un archivo nuevo y el anterior se guarda como agora.log.1

  Escenario: La carpeta no existe
    Dado que la carpeta logs/ no existe
    Cuando arranco la aplicación
    Entonces la carpeta se crea sola
