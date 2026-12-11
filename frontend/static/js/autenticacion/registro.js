// ── Las contraseñas deben coincidir ──────────────────
// El aviso sale debajo de «Confirmar contraseña» con el mecanismo común de
// formularios.js, apenas se escribe algo distinto (Issue #155).
const pass      = document.getElementById('password');
const confirmar = document.getElementById('confirmar');

function validarPasswords() {
  const distintas = confirmar.value.length > 0 && pass.value !== confirmar.value;
  confirmar.setCustomValidity(distintas ? 'Las contraseñas no coinciden.' : '');
  if (distintas) confirmar.reportValidity();
  else if (confirmar.getAttribute('aria-invalid') === 'true' && confirmar.checkValidity()) limpiarError(confirmar);
}

pass.addEventListener('input', validarPasswords);
confirmar.addEventListener('input', validarPasswords);
