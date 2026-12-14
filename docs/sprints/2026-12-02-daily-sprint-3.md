# Acta de Daily, Sprint 3 (Semana 1)

| | |
| --- | --- |
| Ceremonia | Daily (acta semanal, una fila por día) |
| Fecha y hora | Semana del 2026-12-02 al 2026-12-08, todos los días de trabajo a las 10:30 p. m. (15 minutos) |
| Lugar o medio | Meet |
| Scrum Master | José David Vergara Zapata |
| Product Owner | Divis Smith Ramírez |
| Asistentes | Johan Andrés Vallecilla, Carlos Enrique Lizarazo, Michael Stivens Calderón Ulloa y José David Vergara Zapata |
| Ausentes y motivo | Ninguno |

## Temas que vimos

| Día | Asistentes | Qué hizo cada uno | Qué sigue | Impedimentos |
| --- | --- | --- | --- | --- |
| mié 2026-12-02 | No hubo Daily | No hubo Daily. | — | |
| jue 2026-12-03 | No hubo Daily | No hubo Daily. | — | |
| vie 2026-12-04 | No hubo Daily | No hubo Daily. Ese día se realizó el Sprint Planning a las 11:00 p. m. | | |
| sáb 2026-12-05 | Todos | Johan analizó sus Issues y resolvió el #102, Tendencias. José David coordinó con Johan el cruce entre el #83 y el menú lateral; se publicó y fusionó el acta de Sprint Planning (#161), se corrigió la fecha del archivo del planning (#163) y se publicaron las actas de Sprint Review y retrospectiva del Sprint 2 (#164 y #165). Carlos terminó los Issues #92 y #89; el PR #162 se fusionó. Michael estudió sus Issues de despliegue, voz y tono, y documentación. | Johan: espera revisión del PR #166 y seguir con #124 y #120. José David: continuar con el #83 según el orden priorizado. Carlos: seguir con el siguiente Issue del acta de planning. Michael: seguir estudiando las Issues de despliegue. | Se coordinó el cruce entre el #83 y los cambios de Tendencias. Para el Issue #159 se acordó conservar el framework actual, ya que cambiar de plataforma o framework retrasaría el trabajo y exigiría modificar varias partes. Quedó pendiente que el PO decida el servidor y el dominio para #128 y #129. |
| dom 2026-12-06 | Todos | Johan atendió cambios y se fusionaron los PR #166 (#102), #168 (#124) y #169 (#120). José David abrió el PR #167 para el Issue #83 y se fusionó, unificando el menú lateral y corrigiendo su posición en el detalle de publicación. Carlos abrió y fusionó el PR #171 del #94 (preferencias de notificaciones). Johan abrió el PR #170 para el #125 y midió la cobertura del #123. Michael estudió despliegue y base de datos, y revisó cómo se crea la base y arranca la aplicación. | Johan: esperar revisión del #170, implementar el #123 y continuar con el #121. José David: seguir con sus Issues del sprint. Carlos: continuar según el orden del backlog. Michael: estudiar las Issues de voz y tono y la documentación. | `pip-audit` encontró vulnerabilidades en Flask y Werkzeug; se actualizaron dependencias. Flask-SocketIO también tuvo que actualizarse para resolver fallos de pruebas. Michael mantuvo las decisiones del PO sobre plataforma y dominio. |
| lun 2026-12-07 | Todos | Se fusionaron los PR #174 (#122) y #172 (#123). Johan actualizó el PR #173 (#121) con los cambios solicitados. José David estuvo analizando sus otros Issues para continuar con el desarrollo. Carlos abrió el PR #179 para el Issue #95 (solicitud de soporte). Michael estudió las Issues de voz, tono y documentación, y anotó dependencias con los Issues #138 y #139 de José David. | Johan: esperar la nueva revisión del #173 y continuar con sus siguientes Issues. José David: seguir con sus Issues del sprint. Carlos: esperar revisión del #179. Michael: terminar el análisis y definir el orden de trabajo. | El PR #173 quedó pendiente de revisión; el PR #175 (#134) seguía esperando revisión. Michael señaló dependencias con #138 y #139 y la necesidad de coordinar cambios en varias plantillas para el #152. |
| mar 2026-12-08 | Todos | Johan recibió aprobación y merge del PR #175 (#134); también se fusionó el PR #173 (#121), con los cambios pedidos. Abrió los PR #180 (#101), #181 (#106) y #182 (#108). Carlos recibió el merge del PR #179 (#95) y abrió los PR #184 (#97), #185 (#93) y #186 (RNF-08 a RNF-11, relacionados con #25, #148, #149 y #150). Michael terminó de estudiar sus Issues y definió su orden de trabajo, empezando por #75 y #151. José David abrió el PR #187 con el menú de navegación en el celular (#82). | Johan: esperar revisiones de los PR #180, #181 y #182; continuar con el #107. José David: esperar la revisión del PR #187. Carlos: atender revisiones de los PR #184, #185 y #186. Michael: empezar a desarrollar. | Johan reportó que el conteo de pruebas del README podría quedar desactualizado si se fusionan antes los PR #180 y #182, y que un `git push` con más de tres tags no dispara el workflow de release. Los PR #184, #185 y #186 quedaron esperando revisión. Para el #159 se mantiene el framework actual; siguen pendientes las decisiones del PO para #128 y #129, y los Issues #138 y #139 para trabajo dependiente. |

## Detalles de la Daily

### Daily mié 2026-12-02

No hubo Daily.

### Daily jue 2026-12-03

No hubo Daily.

### Daily vie 2026-12-04

No hubo Daily. Ese día se realizó el Sprint Planning a las 11:00 p. m.

### Daily sáb 2026-12-05

- **Johan Andrés Vallecilla:** analizó sus 23 Issues (136 puntos) de las épicas de DevOps y automatización, Portafolio y descubrimiento, y Calidad y pruebas automáticas. Ordenó el trabajo según dependencias y archivos compartidos. En el Issue [#102](https://github.com/divis-smith/AGORA/issues/102), encontró que la ruta enviaba `posts` mientras la plantilla leía `top_posts`, y que se usaban filtros y un endpoint inexistentes. Corrigió Tendencias para mostrar publicaciones populares de la semana, incluidas las anónimas como «Anónimo», agregó el enlace al menú lateral y creó 12 pruebas y escenarios Gherkin. La suite completa dio 321 pruebas en OK y probó manualmente cinco casos. Sigue esperar la revisión del PR #166 y continuar con los Issues #124 y #120.
- **José David Vergara Zapata:** analizó sus Issues y el orden de implementación, y coordinó con Johan la solución al cruce entre el Issue [#83](https://github.com/divis-smith/AGORA/issues/83), el menú lateral y Tendencias. También publicó y fusionó el PR #161 con el acta del Sprint Planning 3, corrigió la fecha del archivo del planning en el PR #163 y publicó las actas de Sprint Review y retrospectiva del Sprint 2 en los PR #164 y #165; los cuatro PR se fusionaron ese día.
- **Carlos Enrique Lizarazo:** implementó el botón Guardar/Guardado en el detalle de una publicación para los Issues [#92](https://github.com/divis-smith/AGORA/issues/92) y [#89](https://github.com/divis-smith/AGORA/issues/89), agregó 9 pruebas, Gherkin y la fila RF-45. El PR #162 se fusionó y ambos Issues quedaron en Done. Siguiente: continuar con el siguiente Issue según el orden del acta de planning. Sin impedimentos.
- **Michael Stivens Calderón Ulloa:** después del Planning, estudió sus 25 Issues (140 SP) de despliegue, voz y tono, y documentación. Revisó dependencias: el #129 depende de buena parte del trabajo de despliegue y Johan necesita los Issues #75 y #116 para su CI/CD. Sigue estudiando las Issues de despliegue. Para el #159 se acordó conservar el framework actual, porque cambiarlo retrasaría el trabajo y exigiría modificar varias partes. El PO debe decidir el servidor y el dominio para #128 y #129.

### Daily dom 2026-12-06

- **Johan Andrés Vallecilla:** atendió los cambios solicitados en la revisión del PR #166 (#102), que fue aprobado y fusionado. El PR #168 del Issue [#124](https://github.com/divis-smith/AGORA/issues/124) y el PR #169 del #120 también fueron aprobados y fusionados. Para el Issue [#125](https://github.com/divis-smith/AGORA/issues/125), abrió el PR #170 y agregó el workflow de auditoría; `pip-audit` detectó 11 vulnerabilidades en Flask 3.1.0 y Werkzeug 3.1.3, por lo que actualizó Flask, Werkzeug y Flask-SocketIO. Para el Issue [#123](https://github.com/divis-smith/AGORA/issues/123), midió una cobertura real del 76 % en Python 3.13 y 3.14 y dejó preparado un mínimo de 60 %. A la hora de la Daily el PR #170 seguía en revisión; se fusionó esa misma noche, a las 10:43 p. m. Sigue esperar la revisión del #125, implementar el #123 y continuar con el #121.
- **José David Vergara Zapata:** abrió y fusionó el PR #167 para el Issue [#83](https://github.com/divis-smith/AGORA/issues/83). Unificó los estilos del menú lateral y corrigió su posición en el detalle de publicación, manteniendo «Tendencias» debajo de «Explorar». El PR actualizó diagramas y escenarios Gherkin; la suite reportada fue de 322 pruebas. Sin impedimentos reportados.
- **Carlos Enrique Lizarazo:** abrió y fusionó el PR #171 del Issue [#94](https://github.com/divis-smith/AGORA/issues/94), agregando preferencias para notificaciones de seguidores, comentarios y respuestas en foros. Añadió 12 pruebas; la suite dio 334 pruebas en OK. Sigue con los siguientes Issues del sprint.
- **Michael Stivens Calderón Ulloa:** continuó estudiando las Issues de despliegue y base de datos; revisó en el código cómo se crea la base y cómo arranca la aplicación (`crear_db.py`, `configuracion.py` y `app.py`). Sigue estudiar las Issues de voz y tono y la documentación. Se mantiene el acuerdo de conservar el framework actual para el #159; siguen pendientes las decisiones del PO para el servidor y el dominio.

### Daily lun 2026-12-07

- **Johan Andrés Vallecilla:** los PR #174 del Issue [#122](https://github.com/divis-smith/AGORA/issues/122) y #172 del #123 fueron aprobados y fusionados. En el PR #173 del Issue [#121](https://github.com/divis-smith/AGORA/issues/121), incorporó los ajustes pedidos en `docs/configuracion-github.md`: los checks `lint` y `audit` en minúscula, y la cobertura mínima del 60 % según `.coveragerc`. El PR quedó pendiente de nueva revisión. El PR #175 del Issue [#134](https://github.com/divis-smith/AGORA/issues/134) también estaba pendiente de revisión de los Code Owners. Sigue esperar ambas revisiones y continuar con los siguientes Issues del sprint.
- **José David Vergara Zapata:** estuvo analizando sus otros Issues para continuar con el desarrollo. Sigue con sus Issues del sprint.
- **Carlos Enrique Lizarazo:** abrió el PR #179 del Issue [#95](https://github.com/divis-smith/AGORA/issues/95), que agrega un formulario de solicitud de soporte con validación de asunto y mensaje, persistencia y mensajes de error. Añadió 10 pruebas y escenarios Gherkin. El PR quedó esperando revisión. Sigue con los siguientes Issues y atender las revisiones pendientes.
- **Michael Stivens Calderón Ulloa:** estudió las Issues de voz, tono y textos (#151–#156), además de documentación (#157, #158 y #160). Identificó que #153 y #155 dependen del modal común del #139, y que #157 depende de los tokens del #138, ambos de José David. El #152 toca muchas plantillas, por lo que requiere coordinación para evitar conflictos. Sigue terminar el análisis y definir el orden de trabajo; persisten los bloqueos del PO.

### Daily mar 2026-12-08

- **Johan Andrés Vallecilla:** el PR #175 del Issue [#134](https://github.com/divis-smith/AGORA/issues/134) fue aprobado y fusionado. Juan pidió limitar la búsqueda del tag anterior a tags `sprint-N`, usando `v1.0-baseline` como referencia inicial. Johan probó el workflow en un repositorio de prueba: `sprint-1` generó el changelog `v1.0-baseline...sprint-1` y `sprint-2`, `sprint-1...sprint-2`, sin usar `borrador-2`. También se aprobó y fusionó el PR #173 del #121, con los cambios que había pedido la revisión. Abrió el PR #180 del Issue [#101](https://github.com/divis-smith/AGORA/issues/101), con un método `validar` para crear y editar eventos, sus tres mensajes, 25 pruebas y su `.feature`; el PR #181 del Issue [#106](https://github.com/divis-smith/AGORA/issues/106), con 16 pruebas (una por escenario de `features/autenticacion.feature`), comprobadas al romper una regla, además de actualizar RNF-07 y el conteo del README; y el PR #182 del Issue [#108](https://github.com/divis-smith/AGORA/issues/108), con 28 pruebas para crear, editar, eliminar e inscribirse a eventos, incluido el cupo lleno. Al desarrollar el #108 corrigió el contador de cupos y el aviso de evento sin cupos. Probó los cambios manualmente en el navegador. Sigue esperar las revisiones de los PR #180, #181 y #182, y continuar con el #107. Señaló que el conteo de pruebas del README podría quedar desactualizado si se fusionan primero #180 y #182, y que GitHub no dispara workflows si se suben más de tres tags en un `git push`.
- **José David Vergara Zapata:** desarrolló el menú de navegación compartido para el celular y abrió el PR #187 del Issue [#82](https://github.com/divis-smith/AGORA/issues/82), con su documentación. Sigue esperar la revisión.
- **Carlos Enrique Lizarazo:** recibió el merge del PR #179 del Issue [#95](https://github.com/divis-smith/AGORA/issues/95). Abrió el PR #184 del Issue [#97](https://github.com/divis-smith/AGORA/issues/97), para suscribirse y cancelar la suscripción a foros, con 9 pruebas; el PR #185 del Issue [#93](https://github.com/divis-smith/AGORA/issues/93), para listar publicaciones guardadas, con 9 pruebas; y el PR #186 para documentar la línea base de los RNF-08 a RNF-11 y probar el anonimato del Issue #25, con 6 pruebas. Los tres quedaron esperando revisión. Los PR #184 y #185 se fusionaron el 2026-12-09, por eso su cierre aparece en el acta de la semana 2. Sin impedimentos nuevos reportados.
- **Michael Stivens Calderón Ulloa:** terminó de estudiar sus Issues y definió el orden: primero #75; después base de datos (#73, #74, #130 y #126), configuración y logs (#117 y #118), prueba de humo (#119), servidor y Docker (#115, #116 y #127), y finalmente guía y diagrama de despliegue (#72 y #76). Para voz y tono, empezará con el #151. Sigue empezar el desarrollo. Se mantiene el acuerdo de conservar el framework actual para el #159. Siguen pendientes las decisiones del PO sobre plataforma y dominio para #128 y #129, y los Issues #138 y #139 para trabajo dependiente.

## Issues y PR revisados

- Issues: #25, #72–#76, #82, #83, #89, #92–#95, #97, #101, #102, #106–#108, #115–#130, #134, #138, #139, #148–#150 y #151–#160.
- PR: #161–#175, #179–#182 y #184–#187.

## Acuerdos y decisiones

1. Se coordinó el trabajo compartido entre el #83 y el menú lateral para evitar conflictos con la corrección del #102.
2. Se mantuvo el orden de trabajo según las dependencias del acta de Sprint Planning y los archivos compartidos.
3. La falta de un reporte para un día no se registra como ausencia ni como confirmación de que no hubo Daily.

## Impedimentos o riesgos

- Los PR #180, #181, #182, #184, #185, #186 y #187 esperaban revisión al cierre de la semana.
- Se identificaron vulnerabilidades en las versiones existentes de Flask y Werkzeug; las dependencias se actualizaron en el PR #170.
- Los cambios del menú lateral se cruzaban con el trabajo de más de un Issue; se coordinó la solución antes de continuar.

## Qué sigue

| Acción | Responsable | Fecha límite |
| --- | --- | --- |
| Atender las revisiones de los PR #180, #181 y #182, y continuar con el #107 | Johan Andrés Vallecilla | sin definir |
| Atender la revisión del PR #187 y seguir con sus Issues | José David Vergara Zapata | sin definir |
| Atender las revisiones de los PR #184, #185 y #186 | Carlos Enrique Lizarazo | sin definir |
| Empezar el desarrollo por los Issues #75 y #151 | Michael Stivens Calderón Ulloa | 2026-12-09 |
| Definir la plataforma y el dominio para los Issues #128 y #129 | Product Owner | sin definir |
