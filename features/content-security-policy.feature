# language: es
Característica: Content-Security-Policy
  Como equipo de desarrollo
  Quiero que el navegador solo ejecute los scripts de Ágora
  Para tener una segunda barrera contra scripts no autorizados

  # Referencia: Issue #290 y RNF-03. Complementa features/cabeceras-seguridad.feature (#109).
  # Pruebas automáticas: tests/test_content_security_policy.py

  Escenario: Cabecera presente
    Dado que abro cualquier página de Ágora
    Cuando reviso las cabeceras de la respuesta
    Entonces incluye Content-Security-Policy

  Escenario: Script no autorizado
    Dado que una página tiene un script que no es de Ágora
    Cuando la abro
    Entonces el navegador no lo ejecuta

  Escenario: Nada se rompe
    Dado que la cabecera está activa
    Cuando uso Ágora
    Entonces la letra de Google, el chat y la vista previa de imágenes siguen funcionando
