# language: es
Característica: Protección CSRF en los formularios y peticiones
  Como estudiante con la sesión iniciada
  Quiero que otra página no pueda mandar formularios a Ágora a mi nombre
  Para que nadie publique, borre o cambie cosas en mi cuenta sin que yo lo haga

  # Referencia: Issue #38 (RNF-03).

  Escenario: Mandar un formulario desde Ágora
    Dado que abrí una página de Ágora con un formulario
    Cuando lo envío
    Entonces el formulario lleva el token de mi sesión
    Y la acción se hace normalmente

  Escenario: Otra página intenta mandar un formulario a mi nombre
    Dado que tengo la sesión iniciada en Ágora
    Cuando otra página manda un formulario a Ágora sin el token de mi sesión
    Entonces Ágora no hace la acción
    Y me muestra "El formulario expiró. Recarga la página e inténtalo de nuevo."

  Escenario: Una acción con JavaScript sin el token
    Cuando llega una petición que cambia datos sin la cabecera X-CSRFToken o con un token equivocado
    Entonces Ágora responde con error 400
    Y no cambia nada

  Escenario: Las páginas que solo se leen
    Cuando abro cualquier página con GET
    Entonces no se pide el token

  Escenario: Un token con caracteres raros
    Cuando llega una petición con un token que tiene tildes o eñes
    Entonces Ágora responde con error 400 sin fallar

  Escenario: Cerrar sesión
    Dado que tengo la sesión iniciada
    Cuando le doy "Salir" en el menú o "Cerrar sesión" en mi perfil
    Entonces se manda un formulario POST con el token y se cierra mi sesión
    Pero si otra página abre /logout con un enlace o una imagen, mi sesión sigue abierta
