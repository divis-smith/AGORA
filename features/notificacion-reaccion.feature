# language: es
Característica: Notificación por reacción
  Como estudiante
  Quiero que me avisen cuando alguien reacciona a mi publicación
  Para saber que mi contenido le interesa a la comunidad

  # Referencia: Issue #98 (RF-40). El tipo de la notificación es "reaccion".
  # Se puede desactivar en Ajustes → Notificaciones (#94).

  Escenario: Alguien reacciona a mi publicación
    Dado que publiqué algo
    Cuando otro estudiante reacciona a mi publicación
    Entonces recibo una notificación que dice "<nombre> reaccionó a tu publicación."

  Escenario: Reacciono a mi propia publicación
    Dado que publiqué algo
    Cuando yo reacciono a mi propia publicación
    Entonces no recibo ninguna notificación

  Escenario: Quitar la reacción
    Dado que otro estudiante había reaccionado a mi publicación
    Cuando quita su reacción
    Entonces no recibo ninguna notificación nueva
