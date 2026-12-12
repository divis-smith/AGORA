/* Comportamiento común declarado con atributos data-* en las plantillas.
   Se carga en <head>: los eventos delegados funcionan aunque el HTML aún no exista. */

function delegar(evento, selector, manejador) {
  document.addEventListener(evento, function (e) {
    const elemento = e.target.closest(selector);
    if (elemento) manejador(elemento, e);
  });
}

/* ── Modales ──
   Al abrir, el foco entra al cuadro; Tab no sale de él; al cerrar vuelve al
   botón que lo abrió. Escape o pulsar fuera lo cierran (Issue #153). */
const ENFOCABLES = 'button:not([disabled]), [href], input:not([disabled]):not([type="hidden"]), ' +
  'select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

function abrirModal(modal, origen) {
  modal._origen = origen || document.activeElement;
  modal.classList.add('visible');
  const inicial = modal.querySelector('[data-foco-inicial]') || modal.querySelector(ENFOCABLES);
  if (inicial) setTimeout(function () { inicial.focus(); }, 0);
}

function cerrarModal(modal) {
  if (!modal.classList.contains('visible')) return;
  modal.classList.remove('visible');
  if (modal._alCerrar) {
    const alCerrar = modal._alCerrar;
    modal._alCerrar = null;
    alCerrar();
  }
  if (modal._origen && document.contains(modal._origen)) modal._origen.focus();
  modal._origen = null;
}

delegar('click', '[data-abrir-modal]', function (el) {
  abrirModal(document.getElementById(el.dataset.abrirModal), el);
});

delegar('click', '[data-cerrar-modal]', function (el) {
  cerrarModal(document.getElementById(el.dataset.cerrarModal));
});

delegar('click', '.modal-overlay', function (el, e) {
  if (e.target === el) cerrarModal(el);
});

document.addEventListener('keydown', function (e) {
  const abiertos = document.querySelectorAll('.modal-overlay.visible');
  if (!abiertos.length) return;
  const modal = abiertos[abiertos.length - 1];

  if (e.key === 'Escape') {
    cerrarModal(modal);
    return;
  }
  if (e.key !== 'Tab') return;
  const enfocables = Array.from(modal.querySelectorAll(ENFOCABLES))
    .filter(function (el) { return el.offsetParent !== null; });
  if (!enfocables.length) return;
  const primero = enfocables[0];
  const ultimo = enfocables[enfocables.length - 1];
  if (e.shiftKey && document.activeElement === primero) {
    e.preventDefault();
    ultimo.focus();
  } else if (!e.shiftKey && document.activeElement === ultimo) {
    e.preventDefault();
    primero.focus();
  } else if (!modal.contains(document.activeElement)) {
    e.preventDefault();
    primero.focus();
  }
});

/* ── Confirmaciones ──
   Reemplazan el aviso nativo del navegador por un cuadro de Ágora que dice qué
   pasa y si se puede deshacer. Se declaran en la plantilla:
     data-confirmar          pregunta (título del cuadro)
     data-confirmar-detalle  consecuencias
     data-confirmar-boton    texto del botón que confirma
     data-confirmar-peligro  el botón se ve rojo (acciones que no se deshacen) */
function crearCuadroConfirmacion() {
  const modal = document.createElement('div');
  modal.className = 'modal-overlay';
  modal.id = 'modal-confirmar';
  modal.setAttribute('role', 'alertdialog');
  modal.setAttribute('aria-modal', 'true');
  modal.setAttribute('aria-labelledby', 'modal-confirmar-titulo');
  modal.setAttribute('aria-describedby', 'modal-confirmar-detalle');
  modal.innerHTML =
    '<div class="modal-box">' +
      '<div class="modal-header">' +
        '<h2 class="modal-titulo" id="modal-confirmar-titulo"></h2>' +
      '</div>' +
      '<p class="modal-sub" id="modal-confirmar-detalle"></p>' +
      '<div class="modal-footer">' +
        '<button type="button" class="btn-secondary" data-confirmar-cancelar data-foco-inicial>Cancelar</button>' +
        '<button type="button" class="btn-primary" data-confirmar-aceptar></button>' +
      '</div>' +
    '</div>';
  document.body.appendChild(modal);
  return modal;
}

/* Muestra el cuadro y resuelve true si la persona confirma. */
function confirmarAccion(opciones) {
  const modal = document.getElementById('modal-confirmar') || crearCuadroConfirmacion();
  const detalle = modal.querySelector('#modal-confirmar-detalle');
  const aceptar = modal.querySelector('[data-confirmar-aceptar]');

  modal.querySelector('#modal-confirmar-titulo').textContent = opciones.pregunta;
  detalle.textContent = opciones.detalle || '';
  detalle.hidden = !opciones.detalle;
  detalle.classList.toggle('modal-sub--danger', Boolean(opciones.peligro));
  aceptar.textContent = opciones.boton || 'Confirmar';
  aceptar.classList.toggle('u-boton-peligro', Boolean(opciones.peligro));

  return new Promise(function (resolver) {
    let confirmado = false;
    aceptar.onclick = function () {
      confirmado = true;
      cerrarModal(modal);
    };
    modal.querySelector('[data-confirmar-cancelar]').onclick = function () {
      cerrarModal(modal);
    };
    modal._alCerrar = function () { resolver(confirmado); };
    abrirModal(modal, opciones.origen);
  });
}
window.confirmarAccion = confirmarAccion;

function opcionesDe(el) {
  return {
    pregunta: el.dataset.confirmar,
    detalle: el.dataset.confirmarDetalle,
    boton: el.dataset.confirmarBoton,
    peligro: el.hasAttribute('data-confirmar-peligro'),
  };
}

/* Botón o enlace con confirmación: se detiene el clic y, si confirma, se repite la acción. */
delegar('click', 'a[data-confirmar], button[data-confirmar]', function (el, e) {
  if (el.dataset.confirmado) {
    delete el.dataset.confirmado;
    return;
  }
  e.preventDefault();
  const opciones = opcionesDe(el);
  opciones.origen = el;
  confirmarAccion(opciones).then(function (ok) {
    if (!ok) return;
    if (el.form && el.type !== 'button') {
      el.dataset.confirmado = '1';
      el.form.requestSubmit(el);
      delete el.dataset.confirmado;
    } else if (el.href) {
      window.location.href = el.href;
    }
  });
});

/* Formulario con confirmación: se detiene el envío y, si confirma, se envía con el mismo botón. */
delegar('submit', 'form[data-confirmar]', function (el, e) {
  if (el.dataset.confirmado) {
    delete el.dataset.confirmado;
    return;
  }
  e.preventDefault();
  const boton = e.submitter;
  const opciones = opcionesDe(el);
  opciones.origen = boton;
  confirmarAccion(opciones).then(function (ok) {
    if (!ok) return;
    el.dataset.confirmado = '1';
    if (boton) el.requestSubmit(boton);
    else el.requestSubmit();
  });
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

/* ── Imágenes: vista previa de la que se eligió (#143) ──
   Va al final del campo. Ajustes no la usa: muestra la foto en su propio círculo. */
function quitarVistaPrevia(campo) {
  const previa = campo.parentElement.querySelector('.imagen-previa');
  if (!previa) return;
  URL.revokeObjectURL(previa.querySelector('img').src);
  previa.remove();
}

function mostrarVistaPrevia(campo, archivo, alFallar) {
  const previa = document.createElement('div');
  previa.className = 'imagen-previa';
  previa.innerHTML =
    '<img alt="Vista previa de la imagen elegida">' +
    '<div class="imagen-previa-pie">' +
      '<span class="imagen-previa-nombre"></span>' +
      '<button type="button" class="imagen-previa-quitar">Quitar imagen</button>' +
    '</div>';
  const nombre = previa.querySelector('.imagen-previa-nombre');
  nombre.textContent = archivo.name;
  nombre.title = archivo.name;
  previa.querySelector('.imagen-previa-quitar').addEventListener('click', function () {
    campo.value = '';
    quitarVistaPrevia(campo);
    campo.focus();
  });
  const img = previa.querySelector('img');
  // Si ya se eligió otra, el fallo de esta no importa.
  img.addEventListener('error', function () { if (previa.isConnected) alFallar(); });
  img.src = URL.createObjectURL(archivo);
  campo.parentElement.appendChild(previa);
}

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
  quitarVistaPrevia(el);

  const archivo = el.files[0];
  if (!archivo) return;

  const FORMATO = 'Formato no permitido. Usa JPG, PNG o WebP.';
  let error = '';
  if (!TIPOS.includes(archivo.type)) {
    error = FORMATO;
  } else if (archivo.size > MAX_BYTES) {
    error = 'La imagen supera los 2 MB.';
  }
  if (error) {
    aviso.textContent = error;
    el.value = '';
    return;
  }
  if (el.hasAttribute('data-previsualizar-avatar')) return;
  mostrarVistaPrevia(el, archivo, function () {
    // Otro tipo de archivo con la extensión de una imagen: el navegador no puede abrirlo.
    quitarVistaPrevia(el);
    aviso.textContent = FORMATO;
    el.value = '';
  });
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
   el aviso y devuelve null, para que la página no cambie botones ni contadores.
   Con estadosAceptados (por ejemplo [404]) esos códigos no avisan: devuelve { ok: false }. */
const AVISO_ACCION_FALLIDA = 'No se pudo completar la acción. Revisa tu conexión.';

/* Hace que un lector de pantalla lea un texto sin mover el foco (#145). La región ya está en
   base.html y se llena un momento después: si no, muchos lectores no lo anuncian. */
function anunciar(texto) {
  setTimeout(function () {
    const region = document.getElementById('anuncio');
    if (region) region.textContent = texto;
  }, 150);
}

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

async function enviarAccion(url, opciones, estadosAceptados = []) {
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
  if (estadosAceptados.includes(respuesta.status)) return { ok: false };
  // Un 4xx puede traer un motivo claro ("Ya no quedan cupos"); un 5xx nunca muestra detalles técnicos.
  const motivo = respuesta.status < 500 && datos && datos.error;
  mostrarAviso(motivo || AVISO_ACCION_FALLIDA, 'error');
  return null;
}
