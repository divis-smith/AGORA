# language: es
Característica: Primer despliegue
  Como equipo de desarrollo
  Quiero desplegar Ágora completa en un servidor siguiendo la guía
  Para comprobar que el sitio se puede publicar de punta a punta

  # Referencia: Issue #129 y RNF-02. Los escenarios son los de la Issue.
  # El servidor es Render (docs/despliegue.md, sección 8, y render.yaml).
  # tests/test_render.py comprueba que render.yaml coincide con el Dockerfile, la app y la guía.
  # Los escenarios se verifican a mano en el sitio publicado y se anotan en la sección 9 de la guía.

  Escenario: Desplegar siguiendo la guía
    Dado que tengo acceso al servidor y las variables de producción
    Cuando sigo docs/despliegue.md paso a paso
    Entonces https://<dominio>/salud responde 200
    Y /login carga

  Escenario: Administrador sin datos de demostración
    Dado que creé la base con "python scripts/crear_db.py --sin-demo"
    Cuando inicio sesión con la cuenta de administrador que definí
    Entonces entro como administrador
    Y no existe ninguna cuenta de demostración

  Escenario: Funciones principales en línea
    Dado que el sitio está desplegado
    Cuando publico con imagen, comento y envío un mensaje a otra cuenta
    Entonces todo funciona
    Y la imagen se sigue viendo al recargar
