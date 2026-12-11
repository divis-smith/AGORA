# language: es
Característica: Cookie de sesión segura
  Como equipo de desarrollo
  Quiero que la cookie de sesión lleve las marcas de seguridad
  Para que no se pueda leer desde JavaScript ni enviar desde otros sitios

  # Referencia: Issue #77 y RNF-03. La marca Secure depende de SITIO_HTTPS (#128),
  # que está activo por defecto en producción y apagado en desarrollo.

  Escenario: Cookie con marcas de seguridad
    Dado que la aplicación corre fuera del modo desarrollo
    Cuando inicio sesión
    Entonces la cookie de sesión tiene HttpOnly, SameSite=Lax y Secure

  Escenario: Trabajo local sin HTTPS
    Dado que FLASK_DEBUG está en 1 y entro por http://localhost:5000
    Cuando inicio sesión
    Entonces el inicio de sesión funciona
    Y la cookie no lleva la marca Secure
