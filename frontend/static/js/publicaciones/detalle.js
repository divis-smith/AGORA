// ── Reacción AJAX (toggle sin recargar página) ──────────
async function reaccionar(postId) {
  const btn = document.getElementById('btn-reaccion');
  const total = document.getElementById('total-reacciones');

  btn.disabled = true;
  const data = await enviarAccion(`/reaccionar/${postId}`, {
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({})
  });
  btn.disabled = false;
  if (!data) return;  // falló: el contador no cambia y ya se mostró el aviso

  total.textContent = data.total;
  btn.classList.toggle('activa', data.activa);
  btn.setAttribute('aria-pressed', data.activa);
}

// ── Guardar / quitar de guardados (Issue #92) ────────────
async function guardar(postId) {
  const btn = document.getElementById('btn-guardar');
  const texto = document.getElementById('texto-guardar');
  const mensaje = document.getElementById('guardar-mensaje');
  mensaje.textContent = '';
  btn.disabled = true;

  try {
    const res = await fetch(`/guardar/${postId}`, {
      method: 'POST',
      headers: { 'X-Requested-With': 'XMLHttpRequest' }
    });
    const data = await res.json();

    if (data.ok) {
      btn.classList.toggle('activa', data.guardado);
      btn.setAttribute('aria-pressed', data.guardado ? 'true' : 'false');
      texto.textContent = data.guardado ? 'Guardado' : 'Guardar';
    } else {
      mensaje.textContent = data.error || 'No se pudo guardar la publicación.';
    }
  } catch (e) {
    mensaje.textContent = 'No se pudo guardar la publicación.';
  } finally {
    btn.disabled = false;
  }
}

// ── Reportar contenido (AJAX) ────────────────────────────
async function enviarReporte(form, tipo, contenidoId) {
  const mensaje = form.querySelector('.reporte-mensaje');
  const boton = form.querySelector('button[type="submit"]');
  const cuerpo = new URLSearchParams({
    tipo,
    contenido_id: contenidoId,
    motivo: form.elements.motivo.value
  });

  boton.disabled = true;
  mensaje.className = 'reporte-mensaje';
  mensaje.textContent = '';

  try {
    const res = await fetch('/reporte/nuevo', { method: 'POST', body: cuerpo });
    const data = await res.json();

    if (data.ok) {
      mensaje.classList.add('ok');
      mensaje.textContent = 'Reporte enviado. Los moderadores lo revisarán.';
      return;  // el botón queda desactivado para no repetir el envío
    }
    mensaje.classList.add('error');
    mensaje.textContent = data.error || 'No se pudo enviar el reporte.';
  } catch (e) {
    console.error('Error al reportar:', e);
    mensaje.classList.add('error');
    mensaje.textContent = 'No se pudo conectar con el servidor.';
  }
  boton.disabled = false;
}

delegar('click', '[data-abrir-modal][data-reportar-comentario]', function (boton) {
  const form = document.getElementById('form-reportar-comentario');
  form.dataset.reportarComentario = boton.dataset.reportarComentario;
  form.reset();
  form.querySelector('.reporte-mensaje').textContent = '';
  form.querySelector('.reporte-mensaje').className = 'reporte-mensaje';
  form.querySelector('button[type="submit"]').disabled = false;
});

delegar('click', '[data-reaccionar]', function (el) {
  reaccionar(Number(el.dataset.reaccionar));
});

delegar('click', '[data-guardar]', function (el) {
  guardar(Number(el.dataset.guardar));
});


delegar('submit', 'form[data-reportar-publicacion]', function (form, e) {
  e.preventDefault();
  enviarReporte(form, 'publicacion', form.dataset.reportarPublicacion);
});

delegar('submit', 'form[data-reportar-comentario]', function (form, e) {
  e.preventDefault();
  enviarReporte(form, 'comentario', form.dataset.reportarComentario);
});
