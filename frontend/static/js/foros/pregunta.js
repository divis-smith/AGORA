/* ── Votar respuesta (AJAX) ────────────────────────── */
async function votar(respId, valor, btnClicado) {
  btnClicado.disabled = true;
  const data = await enviarAccion(`/foros/respuesta/${respId}/votar`, {
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ valor })
  });
  btnClicado.disabled = false;
  if (!data) return;  // falló: el contador no cambia y ya se mostró el aviso

  /* Actualiza el contador */
  document.getElementById(`votos-${respId}`).textContent = data.total;

  /* Actualiza clases activas en los dos botones del grupo */
  const card  = btnClicado.closest('.resp-card');
  const upBtn = card.querySelector('.voto-btn.up');
  const dnBtn = card.querySelector('.voto-btn.down');
  upBtn.classList.toggle('activo', data.mi_voto === 1);
  dnBtn.classList.toggle('activo', data.mi_voto === -1);
  upBtn.setAttribute('aria-pressed', data.mi_voto === 1);
  dnBtn.setAttribute('aria-pressed', data.mi_voto === -1);
}

delegar('click', '[data-votar-respuesta]', function (el) {
  votar(Number(el.dataset.votarRespuesta), Number(el.dataset.voto), el);
});
