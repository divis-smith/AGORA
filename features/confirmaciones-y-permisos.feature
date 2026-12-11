# language: es
Característica: Confirmaciones y permisos claros
  Como estudiante
  Quiero que antes de borrar algo me digan qué se borra y que no se puede deshacer,
  y que si no tengo permiso me expliquen por qué
  Para decidir con tranquilidad y saber qué hacer

  # Referencia: Issue #153, RNF-09 y docs/guia-voz-y-tono.md (tono de urgencia).

  Escenario: Eliminar con confirmación
    Dado que pulso "Eliminar" en mi publicación
    Cuando aparece la confirmación
    Entonces el texto dice que la publicación, sus comentarios y sus reacciones dejarán de verse y que no se puede deshacer
    Y "Cancelar" se ve con claridad y recibe el foco

  Escenario: Cancelar
    Dado que apareció una confirmación
    Cuando pulso "Cancelar", pulso fuera del cuadro o presiono Escape
    Entonces no se elimina nada
    Y sigo en la misma pantalla con el foco en el botón que pulsé

  Escenario: Confirmaciones de otras acciones
    Dado que pulso "Suspender" a un usuario, "Archivar" una conversación o "Salir"
    Cuando aparece la confirmación
    Entonces es un cuadro de Ágora, no el aviso del navegador
    Y explica las consecuencias de esa acción con el tono de la guía
    Y el botón de confirmar dice la acción, por ejemplo "Suspender cuenta"

  Escenario: Sin permiso
    Dado que un estudiante intenta editar un evento ajeno
    Cuando envía la petición
    Entonces ve "Solo quien creó el evento puede editarlo. Si ves un error, escríbele un mensaje."
    Y no ve solo "Sin permiso."
