async function toggleSeguir(usuarioId, yaSiguiendo, btn) {
  const ruta = yaSiguiendo ? `/dejar-seguir/${usuarioId}` : `/seguir/${usuarioId}`;
  btn.disabled = true;
  const data = await enviarAccion(ruta, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
  btn.disabled = false;
  if (!data) return;  // falló: el botón no cambia y ya se mostró el aviso

  yaSiguiendo       = data.siguiendo;
  btn.textContent   = data.siguiendo ? 'Siguiendo' : '+ Seguir';
  btn.className     = 'btn-seg' + (data.siguiendo ? ' siguiendo' : '');
  btn.dataset.siguiendo = yaSiguiendo;
}

delegar('click', '[data-alternar-seguir]', function (el) {
  toggleSeguir(Number(el.dataset.alternarSeguir), el.dataset.siguiendo === 'true', el);
});
