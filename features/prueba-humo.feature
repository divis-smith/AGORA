# language: es
Característica: Prueba de humo
  Como equipo de desarrollo
  Necesito un script que compruebe rápido si Ágora quedó funcionando después de desplegar
  Para detectar un despliegue roto en segundos

  # Referencia: Issue #119 y RNF-02.

  Escenario: La aplicación está funcionando
    Dado que la aplicación está arriba en http://localhost:5000
    Cuando ejecuto "python scripts/prueba_humo.py http://localhost:5000"
    Entonces veo "Prueba de humo: 3/3 correctas"
    Y el comando termina con código 0

  Escenario: La aplicación no responde
    Dado que la aplicación está caída
    Cuando ejecuto el script
    Entonces veo "Prueba de humo: falló /salud"
    Y el comando termina con código 1
