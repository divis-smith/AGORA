# language: es
Característica: Compatibilidad de navegadores
  Como equipo de desarrollo
  Quiero comprobar que Ágora funciona en los navegadores actuales
  Para cumplir el RNF-06 con evidencia

  # Referencia: Issue #146, épica #71, RNF-06. Resultado: docs/compatibilidad.md

  Escenario: Recorrido en cada navegador
    Dado que uso Chrome, Firefox, Edge y Safari, o sus equivalentes en celular
    Cuando recorro inicio de sesión, feed, publicar con imagen, chat en tiempo real, eventos y administración
    Entonces cada flujo funciona

  Escenario: Registro de resultados
    Dado que termino la revisión
    Cuando abro docs/compatibilidad.md
    Entonces veo una tabla de navegador por flujo con su resultado y su versión

  Escenario: Fallas atendidas
    Dado que un flujo falló en algún navegador
    Cuando reviso el registro
    Entonces tiene un Issue abierto o quedó corregido
