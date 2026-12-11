async function toggleIns(id, inscrito) {
  const btn = document.getElementById('btn-ins');
  btn.disabled = true;
  const data = await enviarAccion(`/eventos/${id}/inscribir`);
  btn.disabled = false;
  if (!data) return;  // falló: el botón no cambia y ya se mostró el aviso

  inscrito = data.inscrito;
  btn.textContent = inscrito ? 'Cancelar inscripción' : 'Inscribirse';
  btn.className = 'btn-inscribir' + (inscrito ? ' cancelar' : '');
  btn.dataset.inscrito = inscrito;
}

delegar('click', '[data-alternar-inscripcion]', function (el) {
  toggleIns(Number(el.dataset.alternarInscripcion), el.dataset.inscrito === 'true');
});
