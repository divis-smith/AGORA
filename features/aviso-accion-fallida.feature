# language: es
Característica: Aviso de acciones fallidas
  Como estudiante
  Quiero ver un aviso cuando una acción como reaccionar o seguir no se pudo completar
  Para saber que debo intentarlo de nuevo

  # Referencia: Issue #114 y RNF-01

  Escenario: Sin conexión
    Dado que perdí la conexión a internet
    Cuando pulso el botón de reaccionar, aplaudir o seguir
    Entonces veo el aviso "No se pudo completar la acción. Revisa tu conexión."
    Y los contadores no cambian

  Escenario: El servidor responde con error
    Dado que el servidor responde con un error a una acción
    Cuando pulso el botón
    Entonces veo el mismo aviso
