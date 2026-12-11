// Suscribirse o cancelar la suscripción al foro (Issue #97)
async function alternarSuscripcion(boton) {
  const mensaje = document.getElementById('suscripcion-mensaje');
  mensaje.textContent = '';
  boton.disabled = true;
  try {
    const res = await fetch(`/foros/${boton.dataset.suscribirForo}/suscribir`, {
      method: 'POST',
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    });
    const data = await res.json();
    if (data.ok) {
      boton.classList.toggle('activo', data.suscrito);
      boton.setAttribute('aria-pressed', data.suscrito ? 'true' : 'false');
      boton.textContent = data.suscrito ? 'Suscrito ✓' : 'Suscribirme';
    } else {
      mensaje.textContent = data.error || 'No se pudo cambiar la suscripción.';
    }
  } catch (e) {
    mensaje.textContent = 'No se pudo cambiar la suscripción.';
  } finally {
    boton.disabled = false;
  }
}

delegar('click', '[data-suscribir-foro]', alternarSuscripcion);
