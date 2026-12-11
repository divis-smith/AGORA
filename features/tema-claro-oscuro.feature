# language: es
Característica: Tema de la interfaz
  Como estudiante
  Quiero elegir entre tema claro u oscuro
  Para leer Ágora con comodidad según la luz que tenga

  # Referencia: Issue #113 (RF-24). La elección se guarda en el navegador
  # (localStorage); guardarla en la cuenta queda para otra historia.

  Escenario: Elegir el tema claro
    Dado que estoy en Ajustes, sección "Apariencia"
    Cuando elijo "Claro"
    Entonces la interfaz cambia a colores claros
    Y sigue así al abrir otra pantalla o recargar

  Escenario: Sin elegir tema
    Dado que nunca elegí un tema
    Cuando abro Ágora
    Entonces veo el tema oscuro, como hasta ahora

  Escenario: Tema automático
    Dado que elijo "Automático"
    Cuando mi dispositivo usa modo claro
    Entonces Ágora se muestra en tema claro
