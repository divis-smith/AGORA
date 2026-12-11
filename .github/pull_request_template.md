## Qué cambia

Closes #

## ¿Cambia el diseño original?

- [ ] No
- [ ] Sí. Entonces también hicimos esto:
  - [ ] Actualizamos los diagramas (`docs/diagramas/`)
  - [ ] Actualizamos los requerimientos (`docs/requerimientos/`)
  - [ ] Actualizamos los escenarios Gherkin (`features/`)
  - [ ] Actualizamos `scripts/esquema.sql` (si cambia la base de datos)
  - [ ] Issue o acta que explica el cambio: #

## Checklist

- [ ] Cumple los criterios de aceptación del Issue
- [ ] Los tests pasan en local (`python -m unittest discover -s tests`) y, si hace falta, agregamos tests nuevos
- [ ] El CI está en verde: pruebas con cobertura mínima, estilo (`ruff check .`), auditoría de dependencias y construcción de Docker
- [ ] Si cambia la base de datos, agregué una migración en `scripts/migraciones/` y actualicé `scripts/esquema.sql`
- [ ] Lo probamos a mano (abajo explicamos cómo)
- [ ] No hay claves ni datos personales en el código
- [ ] Lo revisó alguien del grupo dueño del repo

## Cómo probarlo

