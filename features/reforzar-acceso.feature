# language: es
Característica: Reforzar el acceso
  Como equipo de desarrollo
  Quiero reforzar el registro y el inicio de sesión
  Para que sea más difícil adivinar contraseñas, crear cuentas en masa o bloquear a otra persona

  # Referencia: Issue #289, épica #30, RF-01, RF-02 y RNF-03. Pruebas: tests/test_reforzar_acceso.py

  Escenario: Contraseña mínima más larga
    Dado que me registro
    Cuando uso una contraseña de menos de 8 caracteres
    Entonces el registro la rechaza

  Escenario: Las cuentas de antes siguen entrando
    Dado que mi cuenta tiene una contraseña de 7 caracteres
    Cuando entro con ella
    Entonces se inicia sesión
    Y al cambiarla me pide al menos 8

  Escenario: Límite de registros
    Dado que en la última hora hubo 50 registros desde la misma red
    Cuando alguien intenta registrarse desde ahí
    Entonces ve "Hubo demasiados registros desde tu red. Inténtalo de nuevo en una hora."
    Y desde otra red sí se puede

  Escenario: No bloquear a otra persona
    Dado que alguien falla 5 veces el inicio de sesión con mi correo desde otra red
    Cuando entro con mi contraseña
    Entonces se inicia sesión

  Escenario: No bloquear a otra persona en la misma red
    Dado que ya entré antes desde mi navegador
    Y alguien en la misma wifi falla 5 veces con mi correo
    Cuando entro con mi contraseña desde mi navegador
    Entonces se inicia sesión
