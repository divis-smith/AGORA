function toggleSeguir(usuarioId, yaSigniendo) {
  const btn    = document.getElementById('btn-seguir');
  const texto  = document.getElementById('btn-seguir-texto');
  const cont   = document.getElementById('contador-seguidores');
  const ruta   = yaSigniendo
    ? `/dejar-seguir/${usuarioId}`
    : `/seguir/${usuarioId}`;

  btn.disabled = true;

  fetch(ruta, { method: 'POST', headers: { 'X-Requested-With': 'XMLHttpRequest' } })
    .then(r => r.json())
    .then(data => {
      if (!data.ok) { btn.disabled = false; return; }

      yaSigniendo = data.siguiendo;
      texto.textContent      = data.siguiendo ? 'Siguiendo' : '+ Seguir';
      cont.textContent       = data.total_seguidores;
      btn.className          = 'btn-seguir' + (data.siguiendo ? ' siguiendo' : '');
      btn.disabled           = false;

      btn.dataset.siguiendo = yaSigniendo;
    })
    .catch(() => { btn.disabled = false; });
}

delegar('click', '[data-alternar-seguir]', function (el) {
  toggleSeguir(Number(el.dataset.alternarSeguir), el.dataset.siguiendo === 'true');
});

delegar('click', '[data-abrir-modal][data-usuario-reportar]', function () {
  const form = document.getElementById('form-reportar-usuario');
  form.reset();
  form.querySelector('.perfil-reporte-mensaje').textContent = '';
  form.querySelector('.perfil-reporte-mensaje').className = 'perfil-reporte-mensaje';
  form.querySelector('button[type="submit"]').disabled = false;
});

delegar('submit', 'form[data-reportar-usuario]', async function (form, e) {
  e.preventDefault();
  const mensaje = form.querySelector('.perfil-reporte-mensaje');
  const boton = form.querySelector('button[type="submit"]');
  const cuerpo = new URLSearchParams({
    tipo: 'usuario',
    contenido_id: form.dataset.reportarUsuario,
    motivo: form.elements.motivo.value,
  });

  boton.disabled = true;
  mensaje.className = 'perfil-reporte-mensaje';
  mensaje.textContent = '';

  try {
    const respuesta = await fetch('/reporte/nuevo', { method: 'POST', body: cuerpo });
    const datos = await respuesta.json();
    if (datos.ok) {
      mensaje.classList.add('ok');
      mensaje.textContent = 'Reporte enviado. Los moderadores lo revisarán.';
      return;
    }
    mensaje.classList.add('error');
    mensaje.textContent = datos.error || 'No se pudo enviar el reporte.';
  } catch (error) {
    console.error('Error al reportar al usuario:', error);
    mensaje.classList.add('error');
    mensaje.textContent = 'No se pudo conectar con el servidor.';
  }
  boton.disabled = false;
});
