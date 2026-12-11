# language: es
Característica: Recorrido de todas las páginas por rol
  Como equipo de desarrollo
  Necesito saber que ninguna página de Ágora se rompe, sea cual sea el rol de quien la abre
  Para detectar un error 500 antes de fusionar un cambio

  # Referencia: Issue #11, RNF-07.

  Escenario: Cada rol abre todas las páginas sin error
    Dado que la base de demostración tiene datos en cada módulo
    Cuando una persona con rol estudiante, moderador o administrador abre cada ruta GET de la app
    Entonces ninguna responde con un error 500

  Escenario: El error dice dónde ocurrió
    Dado que una página responde con un error 500 para un rol
    Cuando la prueba falla
    Entonces el mensaje nombra la ruta y el rol

  Escenario: Una página nueva entra sola en la prueba
    Dado que alguien agrega una ruta GET nueva
    Cuando se corre la prueba
    Entonces la ruta se abre con cada rol sin editar la prueba
    Y si la ruta usa un parámetro que la prueba no conoce, la prueba pide agregar su dato de ejemplo

  Escenario: Cada rol ve solo lo suyo
    Dado que un estudiante abre Moderación o Administración
    Cuando se carga la página
    Entonces es llevado a otra pantalla
    Pero un moderador abre Moderación y un administrador abre las dos
