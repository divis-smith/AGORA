# language: es
Característica: Perfil de administrador reservado
  Como administrador
  Quiero que mi perfil solo lo vean los administradores
  Para que la cuenta de administración no se mezcle con la comunidad

  # Referencia: Issue #312 (RF-11, RF-12 y RF-19).

  Escenario: No sale en las listas de personas
    Dado que soy estudiante o moderador
    Cuando abro Explorar → Personas o busco a un administrador por su nombre
    Entonces no aparece

  Escenario: No se puede abrir ni seguir
    Dado que soy estudiante o moderador
    Cuando abro la dirección del perfil de un administrador o intento seguirlo
    Entonces veo «No encontramos a esa persona.» y no se sigue a nadie

  Escenario: Entre administradores
    Dado que soy administrador
    Cuando busco o abro el perfil de otro administrador, o el mío
    Entonces lo veo con normalidad

  Escenario: Alguien a quien ya siguen pasa a ser administrador
    Dado que sigo a una persona
    Cuando esa persona pasa a ser administradora
    Entonces deja de salir en mis listas, y vuelve a salir si pierde ese rol

  Escenario: Datos sin llenar
    Dado que una persona no tiene carrera o universidad
    Cuando veo su tarjeta o su nombre en el menú
    Entonces ese espacio queda vacío y no dice «None»
