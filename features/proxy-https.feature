# language: es
Característica: Proxy inverso con HTTPS
  Como equipo de desarrollo
  Quiero publicar Ágora detrás de un proxy inverso con HTTPS
  Para cifrar el tráfico y que la cookie de sesión pueda llevar la marca Secure

  # Referencia: Issue #128, RNF-02 y RNF-03. Los escenarios son los de la Issue.
  # En Render el proxy es el de la plataforma (docs/despliegue.md, sección 8).
  # tests/test_https.py prueba la parte de la app: cookie Secure, cabeceras del proxy,
  # HSTS y el origen https:// que acepta Socket.IO. Los escenarios se verifican a mano
  # en el sitio publicado y se anotan en la sección 9 de la guía.

  Escenario: Acceso por HTTPS
    Dado que el sitio está publicado en https://<dominio>
    Cuando abro https://<dominio>/login
    Entonces el navegador muestra el candado
    Y la página carga

  Escenario: Redirección desde HTTP
    Dado que abro http://<dominio>/
    Cuando termina la carga
    Entonces soy llevado a https://<dominio>/

  Escenario: El tiempo real funciona a través del proxy
    Dado que dos personas inician sesión en el sitio publicado
    Cuando una envía un mensaje a la otra
    Entonces el mensaje llega sin recargar la página
