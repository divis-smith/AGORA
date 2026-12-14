# Pipeline de CI/CD de Ágora

Cómo viaja un cambio desde que se abre un Pull Request hasta que está en línea y vigilado, qué hace cada workflow y qué hacer cuando un check sale en rojo (Issue #136, RNF-07). Los workflows están en `.github/workflows/`.

## El recorrido de un cambio

```mermaid
flowchart LR
    A[Rama feat/...] --> B[Pull Request a main]
    B --> C{Checks del PR}
    C -->|test 3.13 y 3.14| D[Pruebas y cobertura]
    C -->|lint| E[Estilo con ruff]
    C -->|audit| F[Vulnerabilidades]
    C -->|docker| G[Imagen y prueba de humo]
    D & E & F & G --> H[Revisión de un Code Owner]
    H --> I[Fusión a main]
    I --> J[Tests en main]
    J -->|verde| K[Desplegar: Render]
    I --> P[Publicar imagen en GHCR: latest]
    K --> L[Prueba de humo en línea]
    L --> M[Monitoreo cada 15 minutos]
    I -.->|etiqueta sprint-N| N[Imagen sprint-N en GHCR y Release]
```

En palabras: cada rama corre cuatro checks al subirse y al abrir el PR. Con los checks en verde y la aprobación de un Code Owner se fusiona. Al fusionar, el workflow **Tests** vuelve a correr sobre `main`; si termina en verde, **Desplegar** publica en Render y comprueba que el sitio responda. A la vez, **Publicar imagen** repite las pruebas y actualiza la imagen `latest` en GHCR. Desde entonces **Monitoreo** pregunta cada 15 minutos si el sitio sigue en pie. Al cerrar un sprint, una etiqueta `sprint-N` publica la imagen con ese nombre y crea el release.

## Qué hace cada workflow

| Workflow | Check | Cuándo corre | Qué revisa |
|---|---|---|---|
| `tests.yml` | `test (3.13)` y `test (3.14)` | Push a `main` y a las ramas `feat/`, `fix/`, `chore/`, `refactor/`; PR a `main` | Corre `python -m unittest discover -s tests` con Python 3.13 y 3.14, muestra la cobertura en el resumen del job y falla si baja del mínimo de `.coveragerc` (60 %) |
| `lint.yml` | `lint` | Igual que Tests | `ruff check .`: estilo e imports del código |
| `auditoria.yml` | `audit` | Igual que Tests | `pip-audit` sobre `backend/requirements.txt`: dependencias con vulnerabilidades conocidas |
| `docker.yml` | `docker` | Igual que Tests | Construye la imagen, la arranca con una clave de prueba, espera a que `/salud` responda y pasa `scripts/prueba_humo.py` |
| `desplegar.yml` | `desplegar` | Cuando Tests termina en verde sobre `main`, o a mano desde Actions | Llama al Deploy Hook de Render, espera a `/salud` y pasa la prueba de humo (`docs/despliegue.md`, 8.3) |
| `monitoreo.yml` | `monitoreo` | Cada 15 minutos, o a mano | Pregunta a `/salud` del sitio en línea y falla si no responde `ok` (8.4) |
| `publicar-imagen.yml` | `pruebas` y `publicar` | Push a `main` (al fusionar) y al subir una etiqueta `sprint-N` | Repite las pruebas y publica la imagen en `ghcr.io/divis-smith/agora` como `latest`; con una etiqueta, también con el nombre del sprint (8.2) |
| `release.yml` | `release` | Al subir una etiqueta `sprint-N` | Crea el release de GitHub con la lista de PR fusionados desde el sprint anterior |

Los cuatro primeros son los checks del PR. Los nombres de `test (3.13)`, `test (3.14)`, `lint` y `audit` están en el ruleset `proteger-main` (ver `docs/configuracion-github.md`); si cambia el nombre de un job, hay que actualizar el ruleset. Dependabot abre cada lunes PR para las dependencias de Python y las acciones de GitHub, y pasan por estos mismos checks.

## Qué hacer cuando un check sale en rojo

Entra al PR, pulsa **Details** junto al check en rojo y abre el paso que falló. Después de corregir, haz un commit nuevo en la misma rama y súbelo: el CI corre otra vez solo.

| Check en rojo | Qué significa | Cómo se arregla |
|---|---|---|
| `test (3.13)` o `test (3.14)`, falla una prueba | Un test no pasa. El registro muestra su nombre y el error | Córrela en local: `python -m unittest tests.test_archivo.Clase.test_nombre`. Si falla en una sola versión de Python, busca una diferencia entre ambas |
| `test`, falla el paso «Check minimum coverage» | Las pruebas pasan, pero cubren menos del 60 % de `backend/` | Agrega pruebas al código nuevo. Mide en local con `coverage run -m unittest discover -s tests` y `coverage report` |
| `lint` | ruff encontró un problema de estilo | `ruff check .` en local muestra los mismos errores. `ruff check . --fix` arregla los sencillos; revisa el cambio antes de subirlo |
| `audit` | Una dependencia de `backend/requirements.txt` tiene una vulnerabilidad conocida | El registro dice el paquete y la versión que la corrige. Súbela en `requirements.txt`, corre las pruebas y súbela en el mismo PR. Si no hay versión corregida, avisa al grupo antes de ignorarla |
| `docker` | La imagen no construye, el contenedor no arranca o `/salud` no responde | El registro del job imprime los logs del contenedor. Reproduce en local con `docker build -t agora .` y `docker run` (`docs/despliegue.md`, sección 2) |
| `desplegar` | Render rechazó la orden o el sitio no respondió en 10 minutos | Mira **Events** y **Logs** del servicio en Render. El sitio sigue con la versión anterior. Si hace falta volver atrás: **Rollback** en Render o **Revert** del PR en GitHub (8.3) |
| `monitoreo` | `/salud` no respondió `ok` después de 3 intentos | Mira si es una caída real o si el sitio solo estaba despertando (plan gratis). Si está caído, revisa Render como en el caso anterior (8.4) |
| `desplegar` o `monitoreo` en verde con la advertencia «Falta…» o «Define URL_SITIO» | No es una falla: falta el secreto `RENDER_DEPLOY_HOOK` o la variable `URL_SITIO` | Quien administra el repositorio los crea en **Settings → Secrets and variables → Actions** |

## Cosas que conviene saber

- **El despliegue solo parte de `main`.** Una rama no despliega nada, aunque sus checks estén en verde.
- **`/salud` no dice qué versión está en línea.** Si Render falla al construir y deja la versión anterior, el despliegue puede salir en verde. Después de una fusión importante, abre el sitio y comprueba el cambio.
- **El monitoreo programado** solo corre desde `main` y GitHub lo desactiva tras 60 días sin actividad en el repositorio. Se reactiva en la pestaña **Actions** con **Enable workflow**.
- **El paquete en GHCR** es público: cualquiera lo descarga con `docker pull ghcr.io/divis-smith/agora:latest`. Render no lo usa, construye su imagen desde el repositorio (`docs/despliegue.md`, 8.2).

## Dónde seguir

- Variables, Docker, Render, despliegue continuo y monitoreo con todos sus detalles: [guía de despliegue](despliegue.md).
- Qué debe cumplir un cambio antes de fusionarse: [Definition of Done](DoD.md).
- Cómo está protegida la rama `main`: [configuración de GitHub](configuracion-github.md).
