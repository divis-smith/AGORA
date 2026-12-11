# language: es
Característica: Formularios claros
  Como estudiante
  Quiero ver qué se espera de cada campo y qué corregir justo donde me equivoqué
  Para completar el formulario sin intentos fallidos

  # Referencia: Issue #155, RNF-09 y RNF-01. Alcance: registro, publicación,
  # evento, proyecto, pregunta de foro, comentarios y respuestas.

  Escenario: Regla visible antes de escribir
    Dado que estoy en "Crear cuenta"
    Cuando miro el campo Contraseña
    Entonces veo debajo la regla "Mínimo 6 caracteres."

  Escenario: Error junto al campo
    Dado que dejé el título de la publicación vacío
    Cuando pulso "Publicar"
    Entonces veo "Completa «Título»." debajo del campo Título
    Y conservo lo que ya había escrito en los demás campos

  Escenario: Contador de caracteres
    Dado que el comentario de un proyecto, la pregunta de un foro y la descripción de un evento tienen un límite
    Cuando escribo en ellos
    Entonces veo cuántos caracteres me quedan, por ejemplo "Quedan 796 caracteres"

  Escenario: El error no desaparece solo
    Dado que el servidor rechazó un campo, por ejemplo la fecha de un evento anterior a hoy
    Cuando vuelvo al formulario
    Entonces se abre de nuevo con lo que había escrito
    Y el mensaje sigue debajo de ese campo hasta que lo corrijo

  Escenario: El registro conserva lo escrito
    Dado que intento crear una cuenta con un correo que ya existe
    Cuando el servidor la rechaza
    Entonces el mensaje aparece debajo del campo Correo
    Y mi nombre, carrera y universidad siguen escritos
