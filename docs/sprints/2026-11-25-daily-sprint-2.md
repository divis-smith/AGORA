# Acta de Daily, Sprint 2 (Semana 2)

| | |
| --- | --- |
| Ceremonia | Daily (acta semanal, una fila por día) |
| Fecha y hora | Semana del 2026-11-25 al 2026-11-30, todos los días de trabajo a las 10:40 p. m. (15 minutos) |
| Lugar o medio | Meet |
| Scrum Master | José David Vergara Zapata |
| Product Owner | Divis Smith Ramírez |
| Asistentes | Johan Andrés Vallecilla, Carlos Enrique Lizarazo, Michael Stivens Calderón Ulloa y José David Vergara Zapata |
| Ausentes y motivo | No se reportaron ausencias totales. José David tuvo disponibilidad reducida por problemas de conectividad y el fallecimiento de un familiar, sin que esto limitara su productividad. |

## Temas que vimos

| Día | Asistentes | Qué hizo cada uno | Qué sigue | Impedimentos |
| --- | --- | --- | --- | --- |
| mié 2026-11-25 | todos | Michael recibió aprobación y merge del PR #49; el Issue [#19](https://github.com/divis-smith/AGORA/issues/19) quedó terminado. Johan analizó los Issues #35 y #40. Carlos esperó la revisión del PR #50 y analizó el #28. | Michael iniciar los Issues #20 y #32; Johan resolver el #35 y el #40; Carlos programar el #28. | Ninguno reportado. |
| jue 2026-11-26 | todos | Johan abrió los PR #53 para el Issue #35 y #54 para el #40. El PR #50 de Carlos se fusionó y el Issue #24 quedó en Done. Michael completó los Issues #20 y #32; el PR #52 del #32 se fusionó. | Esperar revisión de los PR #53 y #54; Carlos continuar con el #28; Michael continuar con el #33. | Conflictos de integración resueltos al actualizar ramas con `main`. |
| vie 2026-11-27 | todos | Michael resolvió conflictos con `main`, fusionaron el PR #51 y el Issue #20 quedó en Done; avanzó el #33 y abrió el PR #55. Johan analizó los Issues #37 y #36 y revisó como Code Owner un PR de Galezarzal. Carlos arregló el error del Issue #28, abrió el PR #56 (fusionado ese día), y abrió el PR #57 para el #39. José David abrió el PR #58 para el #27. | Michael actualizar el PR #55 y empezar el #29; Johan resolver el #37 y el #36; Carlos esperar revisión del #57; José David esperar revisión del #58. | Ninguno reportado. |
| sáb 2026-11-28 | todos | Michael actualizó y fusionó el PR #55, dejando el #33 en Done; terminó el #29 y abrió el PR #59. Johan abrió los PR #61 para el #37 y #62 para el #36. Carlos esperó la revisión del #57. José David abrió el PR #60 para el #23. | Esperar revisión de los PR abiertos y atender comentarios. | Se acordó no cambiar el conteo de pruebas del README para evitar conflictos entre PR. |
| dom 2026-11-29 | todos | Michael esperó revisión del PR #59. Johan abrió el PR #63 para el #41; con esto completó el desarrollo de sus Issues del sprint. Carlos continuó esperando revisión del #57 y analizó el #38. | Atender las revisiones pendientes; Carlos continuar con el análisis del #38. | Ninguno reportado. |
| lun 2026-11-30 | todos | Michael recibió aprobación y merge del PR #59; el #29 quedó en Done y terminó sus Issues del sprint. Johan recibió aprobación y merge de los PR #62 y #63; terminó sus Issues del sprint. Carlos recibió merge del PR #57 y completó el #39; empezó la protección CSRF del #38. José David recibió merge de los PR #58 (#27), #60 (#23) y #64 (#21), y abrió el PR #66 para el #22. | Revisar el PR #66 de José David y continuar la implementación y pruebas del #38 antes del cierre del sprint. Michael apoyar al equipo en lo necesario. | El PR #66 y el trabajo del #38 aún requerían seguimiento según las últimas actualizaciones disponibles. |

Si un día no hubo Daily, se deja la fila con "No hubo Daily" y el motivo abajo en detalles de la daily.

## Detalles de la Daily

### Daily mié 2026-11-25

- **Michael Stivens Calderón Ulloa:** Juan aprobó y fusionó el PR #49 del Issue [#19](https://github.com/divis-smith/AGORA/issues/19), que quedó en Done. Siguiente: iniciar los Issues #20 y #32. Sin bloqueos.
- **Johan Andrés Vallecilla:** analizó los Issues #35 (comentar un proyecto desde su detalle) y #40 (agenda de eventos), revisando cómo se guardan y muestran los datos y planificando pruebas y escenarios. Siguiente: resolver ambos. Sin dificultades.
- **Carlos Enrique Lizarazo:** siguió esperando la revisión del PR #50 y analizó el Issue #28, reproduciendo el error 500 al abrir un chat con la propia cuenta y revisando la ruta y el servicio de mensajes. Siguiente: programar el arreglo. Sin impedimentos.

### Daily jue 2026-11-26

- **Johan Andrés Vallecilla:** abrió el PR #53 para el Issue [#35](https://github.com/divis-smith/AGORA/issues/35), con comentarios de hasta 1000 caracteres, 12 pruebas y escenarios Gherkin. También abrió el PR #54 para el Issue [#40](https://github.com/divis-smith/AGORA/issues/40), mostrando la agenda como filas de hora y actividad cuando está guardada como lista, o como texto en caso contrario; agregó 16 pruebas y escenarios Gherkin. Siguiente: esperar revisión y seguir con los Issues #37, #36 y #41.
- **Carlos Enrique Lizarazo:** el PR #50 se fusionó y el Issue [#24](https://github.com/divis-smith/AGORA/issues/24) quedó en Done. Siguiente: programar el arreglo del #28.
- **Michael Stivens Calderón Ulloa:** el PR #51 del Issue [#20](https://github.com/divis-smith/AGORA/issues/20) y el PR #52 del #32 se fusionaron tras resolver conflictos con `main`; continuó con el #33.

### Daily vie 2026-11-27

- **Michael Stivens Calderón Ulloa:** el Issue #20 quedó en Done. Avanzó con el Issue [#33](https://github.com/divis-smith/AGORA/issues/33): implementó la pantalla `/admin/estadisticas`, agregó el enlace en el panel y los escenarios Gherkin, y abrió el PR #55. Siguiente: actualizarlo con `main` y la documentación, y empezar el #29.
- **Johan Andrés Vallecilla:** analizó los Issues #37 (contraseñas cortas en el registro) y #36 (búsqueda de proyectos desde Explorar). También probó y comentó, como Code Owner, el PR #78 de Galezarzal. Siguiente: resolver #37 y #36.
- **Carlos Enrique Lizarazo:** corrigió el error 500 al abrir un chat con la propia cuenta, agregó 5 pruebas y escenarios Gherkin; el PR #56 del Issue [#28](https://github.com/divis-smith/AGORA/issues/28) se fusionó ese día. Para el Issue [#39](https://github.com/divis-smith/AGORA/issues/39), agregó la exigencia de una `SECRET_KEY` segura en producción, 9 pruebas, Gherkin y documentación; abrió el PR #57 y resolvió un conflicto del README. Siguiente: esperar revisión. Sin impedimentos.
- **José David Vergara Zapata:** abrió el PR #58 para el Issue [#27](https://github.com/divis-smith/AGORA/issues/27), sobre cómo se muestra la resolución de un reporte. Siguiente: esperar revisión.

### Daily sáb 2026-11-28

- **Michael Stivens Calderón Ulloa:** actualizó el PR #55 con `main` y quedó fusionado; el #33 quedó en Done. Terminó el Issue [#29](https://github.com/divis-smith/AGORA/issues/29): las fechas de los eventos de demostración ahora son relativas a hoy, con Gherkin y README. Abrió el PR #59. Dejó el conteo de pruebas del README como estaba en `main` para evitar conflictos. Siguiente: esperar revisión.
- **Johan Andrés Vallecilla:** abrió el PR #61 para el Issue [#37](https://github.com/divis-smith/AGORA/issues/37), con validación de contraseña mínima, 11 pruebas y escenarios. También abrió el PR #62 para el Issue [#36](https://github.com/divis-smith/AGORA/issues/36), con la pestaña Proyectos en Explorar, búsqueda por título, descripción, tecnologías y materia, enlaces al detalle, 10 pruebas y escenarios. Actualizó el #37 con `main` sin conflictos. Siguiente: esperar revisiones y continuar con el #41.
- **Carlos Enrique Lizarazo:** esperó la revisión del PR #57, sin impedimentos.
- **José David Vergara Zapata:** abrió el PR #60 para el Issue [#23](https://github.com/divis-smith/AGORA/issues/23), sobre notificar cuando alguien responde una pregunta en un foro.

### Daily dom 2026-11-29

- **Michael Stivens Calderón Ulloa:** el PR #59 del Issue #29 seguía esperando la revisión de un Code Owner. Siguiente: atender los comentarios cuando lleguen. Sin bloqueos.
- **Johan Andrés Vallecilla:** abrió el PR #63 para el Issue [#41](https://github.com/divis-smith/AGORA/issues/41), corrigiendo el filtro de categorías de foros y el botón activo; agregó 9 pruebas y escenarios Gherkin. La suite completa dio 243 pruebas en OK. Siguiente: esperar revisión de los PR #62 y #63.
- **Carlos Enrique Lizarazo:** siguió esperando la revisión del PR #57. También analizó el Issue [#38](https://github.com/divis-smith/AGORA/issues/38), revisando la validación de tokens por sesión y la configuración de Socket.IO. Siguiente: programar la protección CSRF. Sin impedimentos.
- **José David Vergara Zapata:** el PR #60 del Issue #23 seguía en revisión; mantuvo el trabajo de sus Issues restantes.

### Daily lun 2026-11-30

- **Michael Stivens Calderón Ulloa:** Juan aprobó y fusionó el PR #59. El Issue #29 quedó en Done y completó los Issues del sprint que tenía asignados: #18, #19, #20, #32, #33 y #29. Siguiente: apoyar al equipo antes del cierre del sprint el 2 de diciembre. Sin bloqueos.
- **Johan Andrés Vallecilla:** los Code Owners aprobaron y fusionaron los PR #62 y #63. Todos sus Issues del Sprint 2 (#34, #35, #36, #37, #40 y #41) quedaron en main. Siguiente: confirmar el cierre de las tarjetas y continuar las revisiones como Code Owner. Sin conflictos ni cambios pendientes.
- **Carlos Enrique Lizarazo:** durante la revisión del PR #57 le pidieron bloquear `FLASK_DEBUG` en producción; agregó esa validación y 3 pruebas, la probó manualmente y el PR se fusionó. El Issue #39 quedó en Done. Empezó la protección CSRF del #38: token en formularios POST y peticiones `fetch`, y Socket.IO acepta solo conexiones del mismo sitio. Siguiente: probar, subir la rama y abrir el PR antes del cierre del sprint (1 de diciembre). Sin impedimentos.
- **José David Vergara Zapata:** se fusionaron los PR #58 (#27), #60 (#23) y #64 (#21). Abrió el PR #66 para el Issue [#22](https://github.com/divis-smith/AGORA/issues/22), completando su implementación. El Issue #26 ya había quedado terminado la semana anterior. Su disponibilidad fue reducida por problemas de conectividad y el fallecimiento de un familiar; aun así, esto no limitó su productividad y completó el trabajo de sus Issues asignados. El PR #66 quedó pendiente de revisión.

## Issues revisados

- Issues del Sprint Backlog mencionados en los reportes de la semana: #18, #19, #20, #21, #22, #23, #24, #26, #27, #28, #29, #32, #33, #34, #35, #36, #37, #38, #39, #40 y #41.

## Acuerdos y decisiones

1. Después de cada Daily, cada integrante deja un comentario corto en su propio Issue con qué hizo, qué sigue y qué lo bloquea. Queda con fecha y hora automáticas.
2. El acta de la Daily se hace una vez por semana, con una fila por día.
3. Las ramas nuevas usan el prefijo `feat/`, como indica `scrum.md`.
4. Se acordó no actualizar el conteo de pruebas del README en ramas con conflictos potenciales; se mantiene como está en `main`.

## Impedimentos o riesgos

- **José David Vergara Zapata:** disponibilidad reducida por problemas de conectividad y el fallecimiento de un familiar; no limitó su productividad ni el avance de sus Issues.
- **Carlos Enrique Lizarazo:** la protección CSRF del Issue #38 seguía en pruebas y pendiente de PR según la última actualización; debía completarse antes del cierre del sprint.
- **Revisiones pendientes:** el PR #66 del Issue #22 quedó abierto para revisión.

## Qué sigue

| Acción | Responsable | Fecha límite |
| --- | --- | --- |
| Revisar el PR #66 del Issue #22 y atender los comentarios. | José David Vergara Zapata | Antes del cierre del sprint |
| Probar y abrir el PR del Issue #38. | Carlos Enrique Lizarazo | 2026-12-01 |
| Apoyar al equipo antes del cierre del sprint. | jose david vergara y divis smith ramirez | 2026-12-01 |
