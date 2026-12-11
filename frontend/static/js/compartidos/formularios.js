/* Formularios claros (Issue #155, RNF-09 y RNF-01).
   - Contador: un campo con data-contar y maxlength muestra cuántos caracteres quedan.
   - Error junto al campo: cuando el navegador rechaza un campo al enviar, el mensaje
     aparece debajo de ese campo (no en una burbuja) y se queda hasta corregirlo.
   - Borrador: un formulario con data-conservar guarda lo escrito al enviarlo. Si el
     servidor lo rechaza, al volver se rellena, se abre su modal y el error queda
     junto al campo que nombra el mensaje.
   Se carga en <head> después de interaccion.js, que define delegar(). */

/* ── Contador de caracteres ── */
function contadorDe(campo) {
  const id = campo.id ? campo.id + '-contador' : '';
  let contador = (id && document.getElementById(id)) || null;
  if (!contador) {
    contador = document.createElement('div');
    contador.className = 'char-count';
    if (id) contador.id = id;
    campo.insertAdjacentElement('afterend', contador);
    if (id) describir(campo, id);
  }
  return contador;
}

function actualizarContador(campo) {
  const maximo = Number(campo.getAttribute('maxlength'));
  if (!maximo) return;
  const quedan = maximo - campo.value.length;
  const contador = contadorDe(campo);
  contador.textContent = quedan === 1 ? 'Queda 1 carácter' : 'Quedan ' + quedan + ' caracteres';
  contador.classList.toggle('over', quedan <= maximo * 0.1);
}

delegar('input', '[data-contar]', actualizarContador);

document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('[data-contar]').forEach(actualizarContador);
});

/* ── Mensajes junto al campo ── */
function describir(campo, id) {
  const actual = (campo.getAttribute('aria-describedby') || '').split(' ').filter(Boolean);
  if (!actual.includes(id)) {
    actual.push(id);
    campo.setAttribute('aria-describedby', actual.join(' '));
  }
}

function nombreDe(campo) {
  const etiqueta = campo.labels && campo.labels[0];
  const texto = etiqueta ? etiqueta.textContent : (campo.getAttribute('aria-label') || campo.name);
  return texto.replace(/\*|\(.*?\)/g, '').trim();
}

function mensajePara(campo) {
  const v = campo.validity;
  const nombre = nombreDe(campo);
  if (v.customError) return campo.validationMessage;
  if (v.valueMissing) {
    if (campo.dataset.errorRequerido) return campo.dataset.errorRequerido;
    if (campo.tagName === 'SELECT') return 'Elige una opción en «' + nombre + '».';
    if (campo.type === 'checkbox' || campo.type === 'radio') return 'Elige una opción para continuar.';
    return nombre ? 'Completa «' + nombre + '».' : 'Completa este campo.';
  }
  if (v.tooShort) {
    return '«' + nombre + '» debe tener al menos ' + campo.getAttribute('minlength') + ' caracteres.';
  }
  if (v.typeMismatch && campo.type === 'email') {
    return 'Escribe un correo completo, por ejemplo ana@universidad.edu.';
  }
  if (v.typeMismatch && campo.type === 'url') {
    return 'Escribe la dirección completa, empezando por https://.';
  }
  if (v.rangeUnderflow) return '«' + nombre + '» debe ser al menos ' + campo.min + '.';
  if (v.rangeOverflow) return '«' + nombre + '» no puede ser mayor que ' + campo.max + '.';
  if (v.badInput) return 'Revisa «' + nombre + '»: el valor no es válido.';
  return campo.validationMessage;
}

function cajaDeError(campo) {
  const id = (campo.id || campo.name) + '-error';
  let caja = document.getElementById(id);
  if (!caja) {
    caja = document.createElement('div');
    caja.id = id;
    caja.className = 'campo-error';
    const contenedor = campo.closest('.campo, .campo-contrasena') || campo;
    const despues = contenedor.classList.contains('campo-contrasena') ? contenedor : campo;
    const contador = campo.id && document.getElementById(campo.id + '-contador');
    (contador && contenedor.contains(contador) ? contador : despues).insertAdjacentElement('afterend', caja);
  }
  return caja;
}

function mostrarError(campo, mensaje) {
  const caja = cajaDeError(campo);
  caja.textContent = mensaje;
  caja.classList.add('campo-error--visible');
  caja.setAttribute('role', 'alert');
  campo.setAttribute('aria-invalid', 'true');
  describir(campo, caja.id);
}

function limpiarError(campo) {
  campo.removeAttribute('aria-invalid');
  const caja = document.getElementById((campo.id || campo.name) + '-error');
  if (caja) {
    caja.textContent = '';
    caja.classList.remove('campo-error--visible');
  }
}

/* Un campo obligatorio con solo espacios cuenta como vacío. */
function revisarEspacios(campo) {
  if (!campo.required || typeof campo.value !== 'string' || campo.type === 'password') return;
  const soloEspacios = campo.value.length > 0 && campo.value.trim() === '';
  campo.setCustomValidity(soloEspacios ? 'Escribe algo más que espacios en «' + nombreDe(campo) + '».' : '');
}

/* El navegador dispara "invalid" en cada campo rechazado antes de enviar.
   Se evita su burbuja y el mensaje va debajo del campo. */
document.addEventListener('invalid', function (e) {
  const campo = e.target;
  e.preventDefault();
  mostrarError(campo, mensajePara(campo));
  const form = campo.form;
  if (form && !form._enfocando) {
    form._enfocando = true;
    setTimeout(function () {
      form._enfocando = false;
      const primero = form.querySelector('[aria-invalid="true"]');
      if (primero) primero.focus();
    }, 0);
  }
}, true);

/* El mensaje sigue ahí hasta que el campo queda bien. */
document.addEventListener('input', function (e) {
  const campo = e.target;
  if (!(campo instanceof HTMLInputElement || campo instanceof HTMLTextAreaElement ||
        campo instanceof HTMLSelectElement)) return;
  revisarEspacios(campo);
  if (campo.getAttribute('aria-invalid') !== 'true') return;
  if (campo.dataset.errorServidor) {
    delete campo.dataset.errorServidor;
    limpiarError(campo);
    return;
  }
  if (campo.checkValidity()) limpiarError(campo);
  else mostrarError(campo, mensajePara(campo));
}, true);

document.addEventListener('change', function (e) {
  if (e.target instanceof HTMLSelectElement && e.target.getAttribute('aria-invalid') === 'true'
      && e.target.checkValidity()) {
    limpiarError(e.target);
  }
}, true);

/* ── Borrador: conservar lo escrito si el servidor rechaza el envío ── */
const CLAVE_BORRADOR = 'agora-borrador';

function camposConservables(form) {
  return Array.from(form.elements).filter(function (campo) {
    return campo.name && campo.name !== 'csrf_token' && !campo.disabled &&
      !['password', 'file', 'hidden', 'submit', 'button'].includes(campo.type);
  });
}

delegar('submit', 'form[data-conservar]', function (form, e) {
  if (e.defaultPrevented) return;
  const valores = {};
  camposConservables(form).forEach(function (campo) {
    if (campo.type === 'checkbox' || campo.type === 'radio') {
      if (campo.checked) valores[campo.name + '=' + campo.value] = true;
    } else {
      valores[campo.name] = campo.value;
    }
  });
  try {
    sessionStorage.setItem(CLAVE_BORRADOR, JSON.stringify({
      formulario: form.dataset.conservar,
      valores: valores,
    }));
  } catch (error) {
    /* Sin almacenamiento (modo privado estricto): solo se pierde el borrador. */
  }
});

/* Busca el campo del que habla el mensaje del servidor: primero por
   data-nombre-error, luego por su etiqueta completa y al final por la
   primera palabra de la etiqueta («El título…» → «Título del evento»). */
function campoNombradoEn(form, mensaje) {
  const texto = mensaje.toLowerCase();
  const campos = camposConservables(form);
  const formas = [
    function (campo) { return (campo.dataset.nombreError || '').toLowerCase(); },
    function (campo) { return nombreDe(campo).toLowerCase(); },
    function (campo) { return nombreDe(campo).toLowerCase().split(' ')[0]; },
  ];
  for (const forma of formas) {
    const campo = campos.find(function (c) {
      const nombre = forma(c).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
      return nombre.length > 2 && new RegExp('(^|[^\\p{L}])' + nombre + '($|[^\\p{L}])', 'u').test(texto);
    });
    if (campo) return campo;
  }
  return null;
}

document.addEventListener('DOMContentLoaded', function () {
  let borrador = null;
  try {
    borrador = JSON.parse(sessionStorage.getItem(CLAVE_BORRADOR) || 'null');
    sessionStorage.removeItem(CLAVE_BORRADOR);
  } catch (error) {
    return;
  }
  const aviso = document.querySelector('.toast--error');
  if (!borrador || !aviso) return;
  const form = document.querySelector('form[data-conservar="' + borrador.formulario + '"]');
  if (!form) return;

  camposConservables(form).forEach(function (campo) {
    if (campo.type === 'checkbox' || campo.type === 'radio') {
      campo.checked = Boolean(borrador.valores[campo.name + '=' + campo.value]);
    } else if (borrador.valores[campo.name] !== undefined) {
      campo.value = borrador.valores[campo.name];
    }
    if (campo.hasAttribute('data-contar')) actualizarContador(campo);
  });

  // Si el mensaje no nombra un campo, se queda como aviso general.
  const mensaje = (aviso.querySelector('.toast-texto') || aviso).textContent.trim();
  const campo = campoNombradoEn(form, mensaje);
  if (campo) {
    mostrarError(campo, mensaje);
    campo.dataset.errorServidor = '1';
    aviso.remove();
  }

  // Si el formulario está en un modal, se abre con su mismo botón (interaccion.js).
  const modal = form.closest('[aria-modal="true"]');
  const abrir = modal && document.querySelector('[data-abrir-modal="' + modal.id + '"]');
  if (abrir) abrir.click();
  if (campo) setTimeout(function () { campo.focus(); }, 0);
});
