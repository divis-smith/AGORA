# Definition of Done

Una historia, ya sea de usuario o técnica, está terminada cuando se cumple todo esto:

- [ ] Cumple los criterios de aceptación en Gherkin que están en el Issue.
- [ ] Los escenarios Gherkin del Issue están también en `features/`, en un archivo `.feature` por funcionalidad hecho a partir de `features/_plantilla.feature`.
- [ ] El código está en un Pull Request enlazado al Issue (`Closes #N`).
- [ ] Los tests pasan: `python -m unittest discover -s tests` en local. Si la historia agrega comportamiento, agrega también sus tests.
- [ ] El CI está en verde con todos sus checks: pruebas (`test`, que además exige un mínimo de cobertura), estilo (`lint`, con `ruff check .`), auditoría de dependencias (`audit`) y construcción de la imagen de Docker (`docker`). Si uno falla, se arregla antes de fusionar.
- [ ] Si el cambio modifica la base de datos, el PR agrega una migración en `scripts/migraciones/` (el siguiente número, `NNN_nombre.sql`) y el mismo cambio en `scripts/esquema.sql`, para que las bases ya creadas se actualicen (#126).
- [ ] Un Code Owner revisó y aprobó el PR.
- [ ] Probamos a mano cada escenario Gherkin y en el PR explicamos cómo.
- [ ] No hay claves, contraseñas reales ni datos personales en el código ni en el SQL. Las cuentas de `scripts/datos_demo.py` son solo de demostración.
- [ ] Si el cambio altera el diseño, los diagramas (`docs/diagramas/`), los requerimientos (`docs/requerimientos/`), los escenarios (`features/`) y `scripts/esquema.sql` quedaron actualizados en el mismo PR.
- [ ] El código respeta la estructura por capas: las rutas (`backend/rutas/`) solo manejan HTTP, las consultas y reglas van en `backend/servicios/`, y cada módulo tiene su carpeta en `frontend/templates/` y `frontend/static/`.
- [ ] La rama quedó fusionada en `main` y el Issue cerrado.
- [ ] La tarjeta está en Done.

## Para el sprint completo

- [ ] El acta de Sprint Planning, con el Sprint Goal y todo el Sprint Backlog, se subió antes de empezar el sprint.
- [ ] Lo que quedó en `main` funciona siguiendo el README (crear la base, arrancar la app y entrar con una cuenta de prueba).
- [ ] Se hizo la Sprint Review y se subió su acta, comparada con la de Planning.
- [ ] Se hizo la retrospectiva y se subió su acta.
