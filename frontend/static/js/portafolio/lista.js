/* ── Aplaudir proyecto (AJAX) ── */
async function aplaudir(proyId, btn) {
  btn.disabled = true;
  const data = await enviarAccion(`/portafolio/${proyId}/aplaudir`, {
    headers: { 'Content-Type': 'application/json' }
  });
  btn.disabled = false;
  if (!data) return;  // falló: el contador no cambia y ya se mostró el aviso

  document.getElementById(`aplausos-${proyId}`).textContent = data.total;
  /* Actualiza todos los botones de ese proyecto (puede aparecer 2 veces) */
  document.querySelectorAll(`[data-aplaudir="${proyId}"]`).forEach(b => {
    b.classList.toggle('activo', data.activo);
    b.setAttribute('aria-pressed', data.activo);
  });
}

delegar('click', '[data-aplaudir]', function (el) {
  aplaudir(Number(el.dataset.aplaudir), el);
});
