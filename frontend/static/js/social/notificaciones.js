/* Marcar como leída y eliminar notificaciones (RF-41 y RF-42). */

/* Devuelve null si falló: enviarAccion ya mostró el aviso (#114). */
async function enviarAccionNotificacion(ruta, estadosAceptados) {
  const data = await enviarAccion(ruta, { headers: { 'X-Requested-With': 'XMLHttpRequest' } }, estadosAceptados);
  if (data && data.ok) {
    // El sidebar escucha este evento para actualizar el contador.
    window.dispatchEvent(new CustomEvent('notificaciones:no-leidas', { detail: data.no_leidas }));
  }
  return data;
}

function quitarMarcaNoLeida(tarjeta) {
  tarjeta.classList.remove('no-leida');
  const boton = tarjeta.querySelector('[data-marcar-leida]');
  if (boton) boton.remove();
}

function actualizarBotonLeerTodas() {
  const boton = document.querySelector('[data-leer-todas]');
  if (boton && !document.querySelector('.notif-card.no-leida')) boton.remove();
}

delegar('click', '[data-marcar-leida]', async function (boton) {
  const tarjeta = boton.closest('[data-notificacion]');
  boton.disabled = true;
  const data = await enviarAccionNotificacion(`/notificaciones/${boton.dataset.marcarLeida}/leida`);
  if (!data) { boton.disabled = false; return; }
  quitarMarcaNoLeida(tarjeta);
  actualizarBotonLeerTodas();
});

delegar('click', '[data-eliminar-notificacion]', async function (boton) {
  const tarjeta = boton.closest('[data-notificacion]');
  boton.disabled = true;
  // Un 404 significa que ya no existe: también se quita de la lista.
  const data = await enviarAccionNotificacion(
    `/notificaciones/${boton.dataset.eliminarNotificacion}/eliminar`, [404]);
  if (!data) { boton.disabled = false; return; }
  tarjeta.remove();
  actualizarBotonLeerTodas();
  if (!document.querySelector('[data-notificacion]')) {
    document.getElementById('notif-vacio').hidden = false;
  }
});

delegar('click', '[data-leer-todas]', async function (boton) {
  boton.disabled = true;
  const data = await enviarAccionNotificacion('/notificaciones/leer-todas');
  if (!data) { boton.disabled = false; return; }
  document.querySelectorAll('.notif-card.no-leida').forEach(quitarMarcaNoLeida);
  boton.remove();
});

/* Al abrir una notificación no leída, se marca como leída antes de ir a su enlace. */
delegar('click', '[data-abrir-notificacion]', function (enlace) {
  const tarjeta = enlace.closest('[data-notificacion]');
  if (!tarjeta.classList.contains('no-leida')) return;
  fetch(`/notificaciones/${enlace.dataset.abrirNotificacion}/leida`, {
    method: 'POST',
    headers: { 'X-Requested-With': 'XMLHttpRequest' },
    keepalive: true,
  }).catch(() => {});
  quitarMarcaNoLeida(tarjeta);
});
