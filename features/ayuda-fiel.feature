# language: es
Característica: Ayuda fiel a la aplicación
  Como estudiante
  Quiero que la ayuda solo explique cosas que puedo hacer
  Para no perder tiempo buscando funciones que no existen

  # Referencia: Issue #156, RF-25 y RNF-09. Sigue docs/guia-voz-y-tono.md (#151).

  Escenario: Cada respuesta corresponde a una función real
    Dado que abro Ayuda
    Cuando sigo los pasos de cada pregunta frecuente
    Entonces la función existe y está donde la ayuda dice

  Escenario: Funciones que todavía no existen
    Dado que una función no está disponible (por ejemplo los hashtags, si #90 no se terminó)
    Cuando reviso Ayuda
    Entonces no la menciona o dice "Próximamente"

  Escenario: Los nombres coinciden con la pantalla
    Dado que la ayuda nombra un botón o una sección
    Cuando lo busco en la aplicación
    Entonces se llama exactamente igual
