# language: es
Característica: DoD y plantilla de Pull Request actualizados
  Como equipo de desarrollo
  Quiero que el DoD y la plantilla de Pull Request reflejen lo que el CI exige
  Para que el proceso escrito coincida con el proceso real

  # Referencia: Issue #137 y RNF-07. Los escenarios son los de la Issue.
  # Son documentos, así que no hay un test de unittest: se verifica leyendo docs/DoD.md y
  # abriendo un Pull Request nuevo (ver el PR).

  Escenario: DoD actualizado
    Dado que abro docs/DoD.md
    Cuando reviso la lista
    Entonces menciona el CI en verde con pruebas, estilo, cobertura y auditoría
    Y menciona agregar una migración si cambia la base de datos

  Escenario: Plantilla de Pull Request actualizada
    Dado que abro un Pull Request nuevo
    Cuando aparece la plantilla
    Entonces el checklist incluye los checks nuevos
    Y incluye "Si cambia la base de datos, agregué una migración"
