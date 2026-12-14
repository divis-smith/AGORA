# language: es
Característica: Eliminar mi cuenta
  Como estudiante
  Quiero eliminar mi cuenta
  Para que Ágora deje de guardar mis datos si ya no quiero usarla

  # Referencia: Issue #286, épica #282, RF-23.
  # El Product Owner decidió en el issue que el contenido se queda, firmado como «Cuenta eliminada».

  Escenario: Eliminar la cuenta
    Dado que inicié sesión
    Cuando pido eliminar mi cuenta y lo confirmo
    Entonces mi cuenta se elimina y salgo de Ágora

  Escenario: Aviso antes de eliminar
    Dado que estoy en Ajustes → Eliminar mi cuenta
    Entonces leo qué se borra, qué se queda firmado como «Cuenta eliminada» y que no se puede deshacer

  Escenario: Contraseña incorrecta
    Dado que inicié sesión
    Cuando pido eliminar mi cuenta con una contraseña que no es la mía
    Entonces la cuenta no se elimina y veo por qué

  Escenario: Lo que publiqué se queda sin mi nombre
    Dado que eliminé mi cuenta
    Cuando otra persona abre mis publicaciones, respuestas o la conversación que tuvimos
    Entonces las ve firmadas como «Cuenta eliminada»
    Y no encuentra mi nombre, mi correo ni mi perfil

  Escenario: Todos los dispositivos
    Dado que tengo la sesión abierta en dos dispositivos
    Cuando elimino mi cuenta en uno
    Entonces la sesión del otro también se cierra

  Escenario: Único administrador
    Dado que soy el único administrador
    Cuando pido eliminar mi cuenta
    Entonces no se elimina y se me pide darle ese rol a otra persona
