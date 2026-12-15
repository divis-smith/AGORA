# Acta de Sprint Planning, Sprint 3

| | |
|---|---|
| Sprint | 3 |
| Fecha y hora de la reunión | 2026-12-04, 11:00pm |
| Duración del sprint | 2026-12-02 a no definido |
| Lugar o medio | meet |
| Scrum Master | José David Vergara Zapata |
| Product Owner | Divis Smith Ramírez |
| Participantes | Johan Andrés Vallecilla, Divis Smith Ramírez, Carlos Enrique Lizarazo, Michael Stivens Calderón Ulloa y José David Vergara Zapata |
| Ausentes y motivo | |

## Sprint Goal

Al terminar el sprint, Ágora está desplegada y en línea en un servidor, con una base de datos limpia, migraciones y copias de seguridad; cada cambio pasa por un pipeline de CI/CD que prueba, revisa el estilo, audita las dependencias y despliega; y la interfaz es consistente, accesible y usable desde el celular.

## Sprint Backlog

| Issue | Tipo | Título | RF o RNF | Story points | Responsable | Gherkin listo |
|---|---|---|---|---:|---|---|
| 120 | HT | CI en Python 3.13 y 3.14 | RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 121 | HT | CI obligatorio para fusionar | RNF-07 | 7 | Johan Andrés Vallecilla | Sí |
| 122 | HT | Dependabot | RNF-03, RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 123 | HT | Cobertura de pruebas en el CI | RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 124 | HT | Revisión de estilo (lint) en el CI | RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 125 | HT | Auditoría de dependencias en el CI | RNF-03 | 5 | Johan Andrés Vallecilla | Sí |
| 131 | HT | CD: desplegar al fusionar en main | RNF-02, RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 132 | HT | Construir la imagen Docker en el CI | RNF-07 | 5 | Johan Andrés Vallecilla | Sí |
| 133 | HT | Publicar la imagen en GHCR al crear un tag | RNF-02, RNF-07 | 5 | Johan Andrés Vallecilla | Sí |
| 134 | HT | Release automático al crear el tag sprint-N | RNF-07 | 3 | Johan Andrés Vallecilla | Sí |
| 135 | HT | Monitoreo programado de /salud | RNF-02 | 3 | Johan Andrés Vallecilla | Sí |
| 136 | HT | Documentar el pipeline CI/CD con diagrama | RNF-07 | 5 | Johan Andrés Vallecilla | Sí |
| 137 | HT | Actualizar el DoD y la plantilla de PR con los checks nuevos | RNF-07 | 2 | Johan Andrés Vallecilla | Sí |
| 100 | HU | Editar mi proyecto | RF-14 | 5 | Johan Andrés Vallecilla | Sí |
| 11 | HT | Prueba que visite todas las páginas con cada rol | RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 101 | HU | Validar fecha, hora y cupos de un evento | RF-27 | 3 | Johan Andrés Vallecilla | Sí |
| 102 | HT | /tendencias responde error 500 | RNF-07; relacionado RF-21 | 3 | Johan Andrés Vallecilla | Sí |
| 103 | HT | Chat: mensajes leídos y contador del menú | RF-43, RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 104 | HT | Paginación del feed | RF-05, RNF-04 | 8 | Johan Andrés Vallecilla | Sí |
| 105 | HT | Índices en la base de datos | RNF-04 | 5 | Johan Andrés Vallecilla | Sí |
| 106 | HT | Pruebas del registro y el inicio de sesión | RF-01, RF-02, RNF-07 | 5 | Johan Andrés Vallecilla | Sí |
| 107 | HT | Pruebas de foros | RF-15 a RF-17, RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 108 | HT | Pruebas de eventos | RF-27 a RF-31, RNF-07 | 8 | Johan Andrés Vallecilla | Sí |
| 82 | HU | Menú de navegación en el celular | RNF-01 | 8 | José David Vergara Zapata | Sí |
| 83 | HT | El menú lateral se ve distinto en el detalle de publicación | RNF-01, RNF-07 | 5 | José David Vergara Zapata | Sí |
| 84 | HU | Ver el foco al navegar con el teclado | RNF-01 | 5 | José David Vergara Zapata | Sí |
| 85 | HU | Evitar envíos dobles de formularios | RNF-01; relacionados RF-06 y RF-09 | 3 | José David Vergara Zapata | Sí |
| 111 | HU | Mostrar u ocultar la contraseña | RF-02, RNF-01 | 2 | José David Vergara Zapata | Sí |
| 112 | HU | Cifras reales en el inicio de sesión | RF-02 | 2 | José David Vergara Zapata | Sí |
| 114 | HU | Avisar cuando falla una acción sin recargar | RNF-01, RNF-07 | 8 | José David Vergara Zapata | Sí |
| 138 | HT | Guía de estilos y tokens de diseño | RNF-01 | 5 | José David Vergara Zapata | Sí |
| 139 | HT | Un solo componente de modal, formulario y estado vacío | RNF-01, RNF-07 | 8 | José David Vergara Zapata | Sí |
| 140 | HU | Texto legible: tamaños y contraste | RNF-10 | 8 | José David Vergara Zapata | Sí |
| 141 | HU | Pantallas de administración en el celular | RNF-01 | 5 | José David Vergara Zapata | Sí |
| 142 | HT | Revisión responsive de todas las pantallas a 375 px | RNF-01, RNF-06 | 8 | José David Vergara Zapata | Sí |
| 143 | HU | Vista previa de la imagen antes de subirla | RNF-01 | 3 | José David Vergara Zapata | Sí |
| 144 | HU | Identidad visual: favicon, logo y metadatos | RNF-01 | 3 | José David Vergara Zapata | Sí |
| 145 | HU | Estructura semántica y etiquetas accesibles | RNF-01 | 8 | José David Vergara Zapata | Sí |
| 146 | HT | Revisión de compatibilidad de navegadores | RNF-06 | 5 | José David Vergara Zapata | Sí |
| 96 | HU | Ver las solicitudes de soporte desde el panel | RF-25 | 3 | José David Vergara Zapata | Sí |
| 99 | HU | Ver el contenido reportado en el panel de moderación | RF-34 | 5 | José David Vergara Zapata | Sí |
| 77 | HT | Cookie de sesión con marcas de seguridad | RNF-03 | 3 | José David Vergara Zapata | Sí |
| 78 | HT | Limitar intentos de inicio de sesión | RNF-03; relacionado RF-02 | 8 | José David Vergara Zapata | Sí |
| 79 | HT | Restringir los orígenes de Socket.IO | RNF-03; relacionado RF-44 | 5 | José David Vergara Zapata | Sí |
| 80 | HT | Solo enlaces http y https en los proyectos | RNF-03; relacionado RF-13 | 5 | José David Vergara Zapata | Sí |
| 81 | HT | No mostrar detalles técnicos de los errores | RNF-03, RNF-07 | 8 | José David Vergara Zapata | Sí |
| 109 | HT | Cabeceras de seguridad HTTP | RNF-03 | 3 | José David Vergara Zapata | Sí |
| 110 | HT | Validar textos y correo en el servidor | RNF-03; relacionados RF-01, RF-16 y RF-22 | 8 | José David Vergara Zapata | Sí |
| 94 | HU | Elegir qué notificaciones recibo | RF-24 | 8 | Carlos Enrique Lizarazo | Sí |
| 95 | HU | Enviar una solicitud de soporte | RF-25 | 5 | Carlos Enrique Lizarazo | Sí |
| 97 | HU | Suscribirse a un foro | RF-18 | 5 | Carlos Enrique Lizarazo | Sí |
| 113 | HU | Elegir tema claro u oscuro | RF-24 | 8 | Carlos Enrique Lizarazo | Sí |
| 90 | HU | Agregar hashtags a una publicación | RF-10 | 5 | Carlos Enrique Lizarazo | Sí |
| 91 | HU | Ver las publicaciones de un hashtag | RF-21 | 5 | Carlos Enrique Lizarazo | Sí |
| 92 | HU | Guardar y quitar una publicación | RF-45 | 5 | Carlos Enrique Lizarazo | Sí |
| 93 | HU | Ver mis publicaciones guardadas | RF-45 | 5 | Carlos Enrique Lizarazo | Sí |
| 98 | HU | Notificar cuando reaccionan a mi publicación | RF-40 | 5 | Carlos Enrique Lizarazo | Sí |
| 148 | RNF | Contenido claro y con una sola voz | RNF-09 | 1 | Carlos Enrique Lizarazo | N/A (requisito) |
| 149 | RNF | Legibilidad: tamaño del texto, contraste y móvil | RNF-10 | 1 | Carlos Enrique Lizarazo | N/A (requisito) |
| 150 | RNF | Paleta con función y sin depender solo del color | RNF-11 | 1 | Carlos Enrique Lizarazo | N/A (requisito) |
| 89 | RF | Guardar publicaciones | RF-45 | 1 | Carlos Enrique Lizarazo | N/A (requisito) |
| 25 | RNF | Anonimato de las publicaciones | RNF-08 | 1 | Carlos Enrique Lizarazo | N/A (requisito) |
| 72 | HT | Guía de despliegue | RNF-02 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 73 | HT | Base de datos de producción sin datos de demostración | RNF-02, RNF-03 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 74 | HT | Copias de seguridad de la base de datos | RNF-02 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 75 | HT | Endpoint de salud /salud | RNF-02 | 3 | Michael Stivens Calderón Ulloa | Sí |
| 76 | HT | Diagrama de despliegue | RNF-02, RNF-07 | 2 | Michael Stivens Calderón Ulloa | Sí |
| 115 | HT | Servidor de producción | RNF-02 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 116 | HT | Dockerfile | RNF-02, RNF-07 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 117 | HT | Cargar el archivo .env automáticamente | RNF-02 | 3 | Michael Stivens Calderón Ulloa | Sí |
| 118 | HT | Registro (logs) a archivo con rotación | RNF-02, RNF-07 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 119 | HT | Prueba de humo posterior al despliegue | RNF-02, RNF-07 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 126 | HT | Migraciones de la base de datos | RNF-07 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 127 | HT | docker-compose | RNF-02 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 128 | HT | Proxy inverso con HTTPS | RNF-02, RNF-03 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 129 | HT | Primer despliegue en el servidor | RNF-02 | 9 | Michael Stivens Calderón Ulloa | Sí |
| 130 | HT | Restaurar una copia de seguridad | RNF-02 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 151 | HU | Escribir la guía de voz, tono y glosario de Ágora | RNF-09 | 3 | Michael Stivens Calderón Ulloa | Sí |
| 152 | HU | Aplicar la guía: botones, textos y términos de la interfaz | RNF-09 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 153 | HU | Permisos y confirmaciones que explican qué pasa | RNF-09 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 154 | HU | Cada pantalla dice dónde estás y qué sigue | RNF-09, RNF-01 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 155 | HU | Formularios con ayuda y errores junto al campo | RNF-09, RNF-01 | 8 | Michael Stivens Calderón Ulloa | Sí |
| 156 | HU | Alinear la ayuda con lo que existe | RF-25, RNF-09 | 3 | Michael Stivens Calderón Ulloa | Sí |
| 157 | HT | Documentar y justificar la paleta de color | RNF-11 | 5 | Michael Stivens Calderón Ulloa | Sí |
| 158 | HT | Documentar el boceto inicial y los cambios hasta el prototipo | RNF-07; relacionado RNF-01 | 3 | Michael Stivens Calderón Ulloa | Sí |
| 159 | HT | Decidir el framework del backend con el profe | RNF-05, RNF-07 | 2 | Michael Stivens Calderón Ulloa | Sí |
| 160 | HT | Preparar la evidencia de la exposición | RNF-07 | 8 | Michael Stivens Calderón Ulloa | Sí |

**Issues seleccionados:** 87  
**Story points por responsable:** Johan: 136; José David: 134; Carlos: 56; Michael: 140.  
**Total de story points propuestos:** 466  
**Capacidad estimada del equipo:** en el sprint 2 se completaron 107 story points, la capacidad del equipo para este sprint no sera fija, debido a que 466 es un numero muy alto, sin embargo se espera que se pueda completar en un gran  porcentaje, pero no se compromete a entregar todo el backlog, debido nuevamente a la cantidad de issues seleccionados y story points estimados.

## Criterio de terminado

Aplica [`docs/DoD.md`](../DoD.md). Excepciones acordadas: ninguna.

## Dependencias, riesgos e impedimentos

### Dependencias

- **Despliegue:** 129 depende de 72, 73, 75, 115, 116, 117, 119, 126, 127 y 128. 131 depende de 129 y 121; si el flujo usa la imagen, también de 133. 132 depende de 116 y 75; 133 depende de 132 y 116; 135 depende de 75 y 129.
- **CI/CD:** 136 se documenta después de que existan los workflows de 120–125 y 131–135. 137 depende de que estén definidos los checks y las migraciones.
- **Proyecto:** 100 depende de 34 y 80.
- **Calidad:** 11 necesita el panel de 18 y corregir tendencias en 102. 103 y 104 requieren validación transversal de sus pantallas y consultas.
- **Diseño:** 82 requiere primero 83; 84 comparte estilos y conviene hacerlo después de 83. 157 depende de 138. 153 y 155 dependen de 139 y 151; 152 y 156 dependen de 151. 146 requiere el despliegue de 129 y la revisión responsive de 142.
- **Seguridad:** 77 comparte configuración con 39; 80 debe estar listo antes de 100. 81 afecta mensajes y rutas de varios módulos.
- **Decisión de arquitectura:** resolver 159 al inicio.

### Riesgos

- El alcance propuesto suma **466 SP en 15 días**. Frente a los 107 SP planificados en el Sprint 2, hay un riesgo alto de sobrecompromiso; los 87 issues no deben considerarse una predicción de entrega.
- La entrega depende de una decisión sobre el framework (159), la plataforma/servidor y el acceso a secretos de producción.
- Despliegue, seguridad, migraciones y respaldos se cruzan en configuración y archivos compartidos; una integración tardía puede dejar poco tiempo para probar restauración y disponibilidad.
- Varias historias de diseño modifican CSS y plantillas comunes; el trabajo paralelo puede causar conflictos y regresiones.

### Impedimentos

- **Activos informados:** ninguno.
- **Por confirmar:** decisiones sobre (159), plataforma/dominio/servidor de producción y disponibilidad de credenciales/secretos. Si alguno bloquea el camino crítico, informar al PO de inmediato.

## Acuerdos de la reunión

1. Si hay dudas de alcance, consultar al Product Owner.
2. Las dailys se realizarán a la misma hora habitual: 10:30 p. m.

## Cambios al Sprint Backlog durante el sprint

Registrar cada cambio sin borrar el compromiso original: fecha, issue, aprobación y motivo.

| Fecha | Cambio (agregar, quitar o modificar) | Issue | Aprobado por | Motivo |
|---|---|---|---|---|
| 2026-12-11 | Agregar: Rediseño visual con la paleta Piedra y rojo Univalle (3 SP, José David) | 239 | El equipo (#239) | Registro general del rediseño: el texto era muy pequeño, los temas cansaban la vista y los botones e íconos no eran consistentes. |
| 2026-12-11 | Agregar: Paleta Piedra y rojo Univalle en las variables de color (2 SP, Carlos) | 240 | El equipo (#239) | Mejorar el contraste y usar un solo color de marca. Reemplaza la paleta documentada en #157. |
| 2026-12-11 | Agregar: Tipografía global: Plus Jakarta Sans y escala legible (3 SP, Michael) | 224 | El equipo (#239) | Una sola fuente y ningún texto menor de 12 px (RNF-10). |
| 2026-12-11 | Agregar: Componentes base redondeados (2 SP, Carlos) | 241 | El equipo (#239) | Que botones, filtros, campos y modales se vean igual en todas las pantallas. |
| 2026-12-11 | Agregar: Login y registro renovados (4 SP, Carlos) | 242 | El equipo (#239) | Aplicar el estilo nuevo al login y al registro. |
| 2026-12-11 | Agregar: Feed con tarjetas e imágenes 16:9 (4 SP, Carlos) | 243 | El equipo (#239) | Aplicar el estilo nuevo al feed. |
| 2026-12-11 | Agregar: Detalle y edición de publicación más legibles (5 SP, Johan) | 244 | El equipo (#239) | Aplicar el estilo nuevo al detalle y a la edición de publicaciones. |
| 2026-12-11 | Agregar: Explorar, Tendencias y Foros con el estilo nuevo (5 SP, Johan) | 245 | El equipo (#239) | Aplicar el estilo nuevo a esas pantallas. |
| 2026-12-11 | Agregar: Eventos, Portafolio y Perfil con el estilo nuevo (4 SP, Johan) | 246 | El equipo (#239) | Aplicar el estilo nuevo a esas pantallas. |
| 2026-12-11 | Agregar: Mensajes, Notificaciones, Ajustes y Guardados con el estilo nuevo (3 SP, Johan) | 247 | El equipo (#239) | Aplicar el estilo nuevo a esas pantallas. |
| 2026-12-11 | Agregar: Moderación, administración, reportes y Ayuda con el estilo nuevo (3 SP, Michael) | 248 | El equipo (#239) | Aplicar el estilo nuevo a esas pantallas. |
| 2026-12-11 | Agregar: Rediseñar el menú deslizante (5 SP, José David) | 226 | El equipo (#239) | Animación suave e íconos nuevos. En espera hasta definir la navegación. |
| 2026-12-11 | Agregar: Mejorar barras deslizantes (sliders y scroll) (3 SP, José David) | 225 | El equipo (#239) | Que todas las barras se vean igual. Se hace al final del rediseño. |
| 2026-12-11 | Modificar el orden: la revisión responsive pasa al cierre del rediseño | 142 | El equipo (#239) | Revisar las pantallas cuando ya tengan el estilo nuevo, para no hacerlo dos veces. |
| 2026-12-12 | Agregar: Página de presentación pública en / (5 SP, José David) | 277 | José David (SM); issue creado por Divis (PO) | Que quien llega sin sesión vea qué es Ágora antes de registrarse. Es parte de #71. |
| 2026-12-12 | Agregar: Cifras reales en la página de presentación (sin estimar, Johan) | 278 | José David (SM); issue creado por Divis (PO) | Mostrar en la presentación cuánta actividad hay. Empieza cuando #277 esté en `main`. |
| 2026-12-12 | Agregar: Secciones de la presentación: campus, tres pasos y preguntas frecuentes (sin estimar, Carlos) | 279 | José David (SM); issue creado por Divis (PO) | Completar el contenido de la presentación. Empieza cuando #277 esté en `main`. |
| 2026-12-12 | Agregar: Invalidar las sesiones al salir y al cambiar la contraseña (4 SP, José David) | 284 | José David (SM); issue creado por Divis (PO) | Revisión de seguridad: una copia de la cookie seguía sirviendo después de salir. |
| 2026-12-12 | Agregar: El chat acepta avisos de «está escribiendo» de quien no participa (3 SP, José David) | 285 | José David (SM); issue creado por Divis (PO) | Revisión de seguridad: cualquiera podía enviar un aviso falso a un chat ajeno. |
| 2026-12-12 | Agregar: Registro de cambios de rol (2 SP, José David) | 288 | José David (SM); issue creado por Divis (PO) | Revisión de seguridad: no quedaba registro de quién cambiaba los permisos. |
| 2026-12-12 | Agregar: Reforzar el acceso (3 SP, José David) | 289 | José David (SM); issue creado por Divis (PO) | Revisión de seguridad. Se hace después de #284, porque tocan el mismo código. |
| 2026-12-12 | Agregar: Agregar la cabecera Content-Security-Policy (1 SP, José David) | 290 | José David (SM); issue creado por Divis (PO) | Revisión de seguridad: segunda barrera contra scripts no autorizados. |
| 2026-12-12 | Agregar: Vista previa de la presentación con contenido real (3 SP, José David) | 280 | José David (SM); issue creado por Divis (PO) | Completar la página de presentación (#277) con contenido real. |
| 2026-12-12 | Agregar: Pruebas, responsive y accesibilidad de la página de presentación (3 SP, José David) | 281 | José David (SM); issue creado por Divis (PO) | Revisar la calidad de la presentación. Empieza cuando #305 esté en `main`. |
| 2026-12-12 | Agregar: Términos, política de privacidad y aceptación en el registro (2 SP, José David) | 283 | José David (SM); issue creado por Divis (PO) | Privacidad y datos personales (#282). Se fusiona después de la revisión del profesor. |
| 2026-12-12 | Agregar: Eliminar mi cuenta (6 SP, José David) | 286 | José David (SM); issue creado por Divis (PO) | Privacidad y datos personales (#282). |
| 2026-12-12 | Agregar: Verificar el correo y recuperar la contraseña (5 SP, José David) | 287 | José David (SM); issue creado por Divis (PO) | RF-03 y RF-04. Necesita un servicio externo de correo; se propuso dejarlo como opcional. |
| 2026-12-12 | Agregar: Pulir la pantalla Explorar (1 SP, José David) | 298 | Divis (PO); issue creado por José David (SM) | Refinar lo que ya existía. |
| 2026-12-12 | Agregar: Refinar Inicio, Eventos y los filtros de Explorar (2 SP, José David) | 300 | Divis (PO); issue creado por José David (SM) | Refinar lo que ya existía. |
| 2026-12-13 | Agregar: Cambiar entre tema claro y oscuro en la página de presentación (5 SP, Carlos) | 305 | José David (SM); issue creado por Divis (PO) | Que la presentación tenga el mismo cambio de tema que el resto de Ágora. |
| 2026-12-13 | Agregar: La foto de perfil no se ve en el perfil ni en las listas de personas (1 SP, José David) | 310 | Divis (PO); issue creado por José David (SM) | Error encontrado al probar Ágora en Render con una persona externa. |
| 2026-12-13 | Agregar: Ver y recuperar las conversaciones archivadas (2 SP, José David) | 311 | Divis (PO); issue creado por José David (SM) | Refinamiento encontrado al probar Ágora en Render con una persona externa. |
| 2026-12-13 | Agregar: Reservar el perfil de los administradores (1 SP, José David) | 312 | Divis (PO); issue creado por José David (SM) | Refinamiento encontrado al probar Ágora en Render. El PO lo aceptó con un ajuste: cada administrador solo ve su propio perfil. |
| 2026-12-13 | Agregar: Refinar el registro y el aviso de cambio de rol (1 SP, José David) | 313 | Divis (PO); issue creado por José David (SM) | Refinamiento encontrado al probar Ágora en Render con una persona externa. |
| 2026-12-13 | Agregar: La hora sale adelantada y «en línea» no muestra el estado real (1 SP, José David) | 316 | Divis (PO); issue creado por José David (SM) | Error encontrado al probar Ágora en Render con una persona externa. |
| 2026-12-14 | Agregar: Publicar la imagen en GHCR al fusionar en main (3 SP, José David) | 327 | Divis (PO); issue creado por José David (SM) | Que la imagen `latest` de GHCR esté al día con `main`, como pide la checklist del profesor. Michael, que configuró Render, estuvo de acuerdo. |

**Agregados después de la reunión:** 35 issues y 100 story points; #278 y #279 están sin estimar.  
**Sprint Backlog actual:** 122 issues y 566 story points (Johan: 153; José David: 194; Carlos: 73; Michael: 146).
