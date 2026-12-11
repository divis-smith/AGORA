/* ── Inscribirse / cancelar inscripción (AJAX) ── */
async function inscribirse(eventoId, btn) {
  btn.disabled = true;
  const data = await enviarAccion(`/eventos/${eventoId}/inscribir`, {
    headers: { 'Content-Type': 'application/json' }
  });
  btn.disabled = false;
  if (!data) return;  // falló: los cupos no cambian y ya se mostró el aviso

  btn.classList.toggle('inscrito', data.inscrito);
  btn.querySelector('.lbl-normal').textContent =
    data.inscrito ? '✓ Inscrito' : 'Inscribirse';

  /* Actualiza cupos libres si están en el DOM */
  const cuposEl = btn.closest('.evento-accion').querySelector('.evento-cupos strong');
  if (cuposEl && data.cupos_libres !== undefined) {
    cuposEl.textContent = data.cupos_libres;
  }
}

delegar('click', '[data-inscribir-evento]', function (el) {
  inscribirse(Number(el.dataset.inscribirEvento), el);
});
