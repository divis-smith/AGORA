# language: es
Característica: Despliegue continuo
  Como equipo de desarrollo
  Quiero que cada fusión en main despliegue la versión nueva automáticamente
  Para no desplegar a mano y que lo que está en main sea lo que está en línea

  # Referencia: Issue #131, RNF-02 y RNF-07. Los escenarios son los de la Issue.
  # El workflow es .github/workflows/desplegar.yml y usa el secreto RENDER_DEPLOY_HOOK y la
  # variable URL_SITIO. No hay un test de unittest: se verifica con una fusión en main y se
  # anota en la sección 8.3 de docs/despliegue.md.

  Escenario: Despliegue al fusionar
    Dado que un Pull Request con el CI en verde se fusiona en main
    Cuando termina el workflow "Desplegar"
    Entonces el servidor ejecuta la versión nueva
    Y /salud responde 200

  Escenario: El despliegue falla la comprobación
    Dado que el despliegue termina pero /salud no responde
    Cuando termina el workflow
    Entonces el workflow queda en rojo
    Y GitHub avisa a los responsables del repositorio

  Escenario: Solo se despliega main
    Dado que se sube un cambio a otra rama
    Cuando corre GitHub Actions
    Entonces no se despliega
