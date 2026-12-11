/* Comportamiento común declarado con atributos data-* en las plantillas.
   Se carga en <head>: los eventos delegados funcionan aunque el HTML aún no exista. */

function delegar(evento, selector, manejador) {
  document.addEventListener(evento, function (e) {
    const elemento = e.target.closest(selector);
    if (elemento) manejador(elemento, e);
  });
}

/* ── Modales ── */
delegar('click', '[data-abrir-modal]', function (el) {
  document.getElementById(el.dataset.abrirModal).classList.add('visible');
});

delegar('click', '[data-cerrar-modal]', function (el) {
  document.getElementById(el.dataset.cerrarModal).classList.remove('visible');
});

delegar('click', '.modal-overlay', function (el, e) {
  if (e.target === el) el.classList.remove('visible');
});

document.addEventListener('keydown', function (e) {
  if (e.key !== 'Escape') return;
  document.querySelectorAll('.modal-overlay.visible').forEach(function (modal) {
    modal.classList.remove('visible');
  });
});

/* ── Confirmaciones ── */
delegar('click', 'a[data-confirmar], button[data-confirmar]', function (el, e) {
  if (!confirm(el.dataset.confirmar)) e.preventDefault();
});

delegar('submit', 'form[data-confirmar]', function (el, e) {
  if (!confirm(el.dataset.confirmar)) e.preventDefault();
});

delegar('submit', 'form:not([data-sin-bloqueo])', function (el, e) {
  if (e.defaultPrevented || !el.checkValidity()) return;

  const submitter = e.submitter;
  if (submitter && submitter.name) {
    const accion = document.createElement('input');
    accion.type = 'hidden';
    accion.name = submitter.name;
    accion.value = submitter.value;
    accion.dataset.accionEnvio = '';
    el.appendChild(accion);
  }

  el.querySelectorAll(
    'button:not([type]), button[type="submit"], input[type="submit"], input[type="image"]'
  ).forEach(function (boton) {
    boton.disabled = true;
    boton.dataset.bloqueadoEnvio = '';
  });
});

window.addEventListener('pageshow', function () {
  document.querySelectorAll('[data-bloqueado-envio]').forEach(function (boton) {
    boton.disabled = false;
    delete boton.dataset.bloqueadoEnvio;
  });
  document.querySelectorAll('[data-accion-envio]').forEach(function (accion) {
    accion.remove();
  });
});

/* ── Avatares rotos: el evento error no burbujea, se captura ── */
document.addEventListener('error', function (e) {
  const img = e.target;
  if (!(img instanceof HTMLImageElement) || !img.dataset.avatarAlterno) return;
  const alterno = img.dataset.avatarAlterno === 'siguiente'
    ? img.nextElementSibling
    : document.getElementById(img.dataset.avatarAlterno);
  img.style.display = 'none';
  if (alterno) alterno.style.display = 'flex';
}, true);

/* ── Barras cuyo ancho calcula el servidor ── */
document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-ancho]').forEach(function (el) {
    el.style.width = el.dataset.ancho + '%';
  });
});

/* ── Imágenes: avisar de tipo o tamaño no válido antes de enviar ──
   El servidor vuelve a validar; esto solo evita esperar a que suba un archivo inútil. */
delegar('change', 'input[type="file"][data-validar-imagen]', function (el) {
  const TIPOS = ['image/jpeg', 'image/png', 'image/webp'];
  const MAX_BYTES = 2 * 1024 * 1024;

  let aviso = el.parentElement.querySelector('.img-error');
  if (!aviso) {
    aviso = document.createElement('div');
    aviso.className = 'img-error';
    el.insertAdjacentElement('afterend', aviso);
  }
  aviso.textContent = '';

  const archivo = el.files[0];
  if (!archivo) return;

  let error = '';
  if (!TIPOS.includes(archivo.type)) {
    error = 'Formato no permitido. Usa JPG, PNG o WebP.';
  } else if (archivo.size > MAX_BYTES) {
    error = 'La imagen supera los 2 MB.';
  }
  if (error) {
    aviso.textContent = error;
    el.value = '';
  }
});

/* ── Contraseñas: mostrar u ocultar lo escrito (#111) ── */
delegar('click', '[data-ver-contrasena]', function (boton) {
  const campo = document.getElementById(boton.dataset.verContrasena);
  if (!campo) return;
  const mostrar = campo.type === 'password';
  campo.type = mostrar ? 'text' : 'password';
  boton.textContent = mostrar ? 'Ocultar' : 'Mostrar';
  boton.setAttribute('aria-label', mostrar ? 'Ocultar contraseña' : 'Mostrar contraseña');
});

/* Al enviar, se vuelven a ocultar: así el navegador no guarda la contraseña
   como texto en su historial de autocompletado. */
delegar('submit', 'form', function (form) {
  form.querySelectorAll('[data-ver-contrasena]').forEach(function (boton) {
    const campo = document.getElementById(boton.dataset.verContrasena);
    if (!campo || campo.type === 'password') return;
    campo.type = 'password';
    boton.textContent = 'Mostrar';
    boton.setAttribute('aria-label', 'Mostrar contraseña');
  });
});

/* ── Aviso cuando falla una acción sin recargar (#114) ──
   mostrarAviso crea un toast como los de base.html (mismas clases .toast).
   enviarAccion hace el POST y devuelve los datos si salió bien; si no, muestra
   el aviso y devuelve null, para que la página no cambie botones ni contadores. */
const AVISO_ACCION_FALLIDA = 'No se pudo completar la acción. Revisa tu conexión.';

function mostrarAviso(texto, categoria) {
  let contenedor = document.getElementById('toast-container');
  if (!contenedor) {
    contenedor = document.createElement('div');
    contenedor.className = 'toast-container';
    contenedor.id = 'toast-container';
    document.body.appendChild(contenedor);
  }
  const tipo = categoria || 'error';
  const aviso = document.createElement('div');
  aviso.className = 'toast toast--' + tipo;
  // Los lectores de pantalla lo anuncian sin mover el foco.
  aviso.setAttribute('role', tipo === 'error' ? 'alert' : 'status');
  aviso.textContent = texto;
  contenedor.appendChild(aviso);
  setTimeout(function () {
    aviso.classList.add('toast--hide');
    setTimeout(function () { aviso.remove(); }, 400);
  }, 5000);
}

async function enviarAccion(url, opciones) {
  let respuesta;
  try {
    respuesta = await fetch(url, Object.assign({ method: 'POST' }, opciones));
  } catch (e) {
    mostrarAviso(AVISO_ACCION_FALLIDA, 'error');  // sin conexión
    return null;
  }
  let datos = null;
  try { datos = await respuesta.json(); } catch (e) { datos = null; }
  if (respuesta.ok && datos && datos.ok) return datos;
  // Un 4xx puede traer un motivo claro ("Ya no quedan cupos"); un 5xx nunca muestra detalles técnicos.
  const motivo = respuesta.status < 500 && datos && datos.error;
  mostrarAviso(motivo || AVISO_ACCION_FALLIDA, 'error');
  return null;
}
