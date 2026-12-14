# language: es
Característica: Guía de despliegue
  Como equipo de desarrollo
  Necesito una guía paso a paso para publicar Ágora en un servidor
  Para que cualquiera del equipo pueda desplegar sin depender de una sola persona

  # Referencia: Issue #72 y RNF-02. La guía está en docs/despliegue.md.

  Escenario: Desplegar siguiendo la guía
    Dado que tengo una máquina limpia con Python y Git
    Cuando sigo `docs/despliegue.md` paso a paso
    Entonces la aplicación responde en /login
    Y puedo iniciar sesión con la cuenta de administrador que creé

  Escenario: Falta una variable de entorno
    Dado que sigo la guía pero no defino SECRET_KEY
    Cuando arranco la aplicación
    Entonces la guía ya me explicó qué mensaje veo y cómo corregirlo

  Escenario: Publicar en Render
    Dado que el Dockerfile está en la rama main
    Cuando sigo la sección 8 de `docs/despliegue.md`
    Entonces el sitio de Render responde 200 en /salud
    Y el chat en tiempo real funciona por HTTPS
