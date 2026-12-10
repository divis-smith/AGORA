# language: es
Característica: Evidencia de la exposición
  Como equipo de Ágora
  Quiero tener la evidencia de cada punto de la checklist en un solo documento
  Para mostrar en la exposición solo lo que de verdad está en la aplicación

  Escenario: Cada punto tiene evidencia
    Dado que abro docs/checklist-evidencias.md
    Cuando recorro los 30 puntos
    Entonces cada uno dice la pantalla o el archivo donde se muestra y la Issue o el PR que lo resolvió

  Escenario: Puntos orales
    Dado que los puntos 1, 14 y 30 se responden hablando
    Cuando reviso el documento
    Entonces cada uno tiene un guion de 3 a 5 líneas con ejemplos reales de la aplicación
    Y el punto 30 incluye 3 aprendizajes y 3 cambios que haríamos

  Escenario: Ensayo y pendientes
    Dado que el equipo hizo un recorrido de la exposición
    Cuando termina
    Entonces los puntos que no se pudieron mostrar quedan anotados con su Issue pendiente o con la decisión de no hacerlos
