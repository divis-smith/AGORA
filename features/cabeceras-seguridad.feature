# language: es
Característica: Cabeceras de seguridad
  Como equipo de desarrollo
  Quiero que cada respuesta lleve las cabeceras de seguridad básicas
  Para evitar que Ágora se muestre dentro de otro sitio o que el navegador adivine tipos de archivo

  # Referencia: Issue #109 y RNF-03. Strict-Transport-Security se agrega en #128.

  Escenario: Páginas de la aplicación
    Dado que abro /login
    Cuando reviso las cabeceras de la respuesta
    Entonces incluye X-Content-Type-Options "nosniff", X-Frame-Options "DENY" y Referrer-Policy "same-origin"

  Escenario: Archivos estáticos e imágenes subidas
    Dado que abro una imagen de frontend/static/uploads/
    Cuando reviso las cabeceras de la respuesta
    Entonces también incluye X-Content-Type-Options "nosniff"
