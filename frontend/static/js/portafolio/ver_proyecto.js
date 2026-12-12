async function aplaudir(proyId) {
  const btn = document.getElementById('btn-aplaudir');
  const num = document.getElementById('num-aplausos');
  const palabra = document.getElementById('palabra-aplausos');

  btn.disabled = true;
  const data = await enviarAccion(`/portafolio/${proyId}/aplaudir`, {
    headers: { 'Content-Type': 'application/json' }
  });
  btn.disabled = false;
  if (!data) return;  // falló: el contador no cambia y ya se mostró el aviso

  num.textContent  = data.total;
  palabra.textContent = data.total === 1 ? 'aplauso' : 'aplausos';
  btn.classList.toggle('activo', data.activo);
  btn.setAttribute('aria-pressed', data.activo);
}

delegar('click', '[data-aplaudir]', function (el) {
  aplaudir(Number(el.dataset.aplaudir));
});
