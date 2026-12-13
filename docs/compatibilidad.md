# Compatibilidad de navegadores

Recorrido de los flujos principales en cada navegador (Issue #146, RNF-06).

- **Fecha:** 2026-12-13, sobre `main` en `e9c41c2`.
- **Dónde:** en el sitio desplegado, https://agora-rgtd.onrender.com. La administración se probó en local con el mismo código, para no usar la cuenta real del administrador.
- **Cómo:** un script de Playwright abrió cada navegador e hizo los pasos como una persona: escribir, hacer clic y esperar el resultado. Equipo con Windows 11.
- **Tamaños:** computador a 1366 × 768 px; celular emulado como Pixel 7, o como iPhone 13 en WebKit.

## Resultado

Todos los flujos pasan, sin desplazamiento horizontal ni errores de JavaScript. Cada celda vale para computador y celular.

| Flujo | Chrome 160 | Edge 159 | Brave 159 | Firefox 162 | WebKit 27.2 (motor de Safari) |
|---|---|---|---|---|---|
| Inicio de sesión | Pasa | Pasa | Pasa | Pasa | Pasa |
| Feed y menú | Pasa | Pasa | Pasa | Pasa | Pasa |
| Publicar con imagen | Pasa | Pasa | Pasa | Pasa | Pasa |
| Chat en tiempo real | Pasa | Pasa | Pasa | Pasa | Pasa |
| Eventos: crear e inscribirse | Pasa | Pasa | Pasa | Pasa | Pasa |
| Administración (en local) | Pasa | Pasa | Pasa | Pasa | Pasa |

Versiones completas: Chrome for Testing 160.0.8195.19, Edge 159.0.4402.55, Brave 159.0.8154.59, Firefox 162.0 y WebKit 27.2.

## Qué se comprobó en cada flujo

- **Feed y menú:** carga la letra del sitio y, en el celular, el menú se abre y se cierra con Escape.
- **Publicar con imagen:** se ve la vista previa al elegirla y la imagen en el feed después de publicar.
- **Chat:** dos personas con la conversación abierta reciben los mensajes sin recargar, en los dos sentidos y por WebSocket.
- **Administración:** panel, usuarios, estadísticas, foros, solicitudes de soporte y moderación, más un cambio de rol.

## Lo que falta o tiene límites

- **Safari real:** sin un Mac ni un iPhone se usó WebKit para Windows, que comparte el motor con Safari, pero no es el mismo navegador. Falta repetir el recorrido en un iPhone.
- **Celulares reales:** se emularon el tamaño, la pantalla táctil y la identificación del navegador. No se probó el teclado en pantalla de un teléfono.
- **Reinicio del sitio:** durante la prueba, hacia las 11:03 a. m., el sitio de Render volvió con la base vacía y las cuentas de prueba desaparecieron. Los navegadores que faltaban fallaron al entrar por eso; se repitieron con cuentas nuevas y pasaron. En el plan gratis la base se crea de nuevo en cada reinicio (`docs/despliegue.md`).

Ningún flujo falló por el navegador, así que no hizo falta abrir issues.
