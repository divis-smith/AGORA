# language: es
Característica: Página de presentación pública
  Como visitante que todavía no tiene sesión
  Quiero ver qué es Ágora antes de entrar
  Para decidir si me registro

  # Referencia: Issue #277, RNF-10.
  # Pruebas automáticas: tests/test_pagina_presentacion.py

  Escenario: Visitante sin sesión
    Dado que no he iniciado sesión
    Cuando abro /
    Entonces veo la página de presentación con la cabecera (Qué es · Cómo funciona · Preguntas)
    Y los botones «Iniciar sesión» y «Crear cuenta»

  Escenario: Usuario con sesión
    Dado que ya inicié sesión
    Cuando abro /
    Entonces voy directo a /feed

  Escenario: Anclas de la cabecera
    Dado que estoy en la página de presentación
    Cuando hago clic en «Preguntas»
    Entonces la página baja hasta las preguntas frecuentes

  Escenario: Botones de entrada
    Dado que estoy en la página de presentación
    Cuando hago clic en «Crear mi cuenta» o en «Ya tengo cuenta»
    Entonces voy a /registro o a /login

  Escenario: Tema claro u oscuro
    Dado que elegí el tema claro en este navegador
    Cuando abro /
    Entonces la página se ve en tema claro, igual que el resto de la app (#113)
