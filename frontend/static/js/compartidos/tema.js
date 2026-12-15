/* Tema claro u oscuro (Issue #113).
 * Se carga en el <head> antes de pintar la página para que no parpadee.
 * La elección se guarda en este navegador (localStorage); si nunca se eligió,
 * queda el tema oscuro de siempre.
 * El botón [data-alternar-tema] de la presentación (#305) usa la misma clave,
 * así que lo elegido ahí pasa a la app y a Ajustes, y al revés. */
(function () {
  var CLAVE = 'agora-tema';
  var TEMAS = ['oscuro', 'claro', 'automatico'];

  function leer() {
    try {
      var guardado = window.localStorage.getItem(CLAVE);
      if (TEMAS.indexOf(guardado) !== -1) return guardado;
    } catch (e) { /* navegador sin almacenamiento: tema por defecto */ }
    return 'oscuro';
  }

  function aplicar(tema) {
    document.documentElement.setAttribute('data-tema', tema);
  }

  function guardar(tema) {
    if (TEMAS.indexOf(tema) === -1) return false;
    aplicar(tema);
    try {
      window.localStorage.setItem(CLAVE, tema);
      return true;
    } catch (e) {
      return false;
    }
  }

  // El tema que se ve: «automatico» depende del modo del dispositivo.
  function visible(tema) {
    if (tema !== 'automatico') return tema;
    var claro = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
    return claro ? 'claro' : 'oscuro';
  }

  // El botón dice a qué tema va a cambiar y muestra el ícono de ese tema.
  function pintarBotones() {
    var ahora = visible(leer());
    var botones = document.querySelectorAll('[data-alternar-tema]');
    for (var i = 0; i < botones.length; i++) {
      botones[i].setAttribute('data-tema-visible', ahora);
      botones[i].setAttribute('aria-label', ahora === 'oscuro' ? 'Cambiar a tema claro' : 'Cambiar a tema oscuro');
    }
  }

  aplicar(leer());

  // Ajustes → Apariencia: marca la opción guardada y aplica el cambio al elegir.
  document.addEventListener('DOMContentLoaded', function () {
    var actual = leer();
    var opciones = document.querySelectorAll('[data-elegir-tema]');
    for (var i = 0; i < opciones.length; i++) {
      opciones[i].checked = opciones[i].value === actual;
    }
    pintarBotones();
    if (window.matchMedia) {
      var consulta = window.matchMedia('(prefers-color-scheme: light)');
      if (consulta.addEventListener) consulta.addEventListener('change', pintarBotones);
    }
  });

  // Botón de la presentación: pasa al tema contrario al que se ve y lo guarda.
  // Si lo guardado era «automatico», queda «claro» u «oscuro».
  document.addEventListener('click', function (evento) {
    var boton = evento.target.closest ? evento.target.closest('[data-alternar-tema]') : null;
    if (!boton) return;
    guardar(visible(leer()) === 'oscuro' ? 'claro' : 'oscuro');
    pintarBotones();
  });

  document.addEventListener('change', function (evento) {
    var opcion = evento.target;
    if (!opcion.matches || !opcion.matches('[data-elegir-tema]')) return;
    var mensaje = document.getElementById('tema-mensaje');
    var ok = guardar(opcion.value);
    if (mensaje) {
      mensaje.textContent = ok
        ? 'Tema guardado en este navegador.'
        : 'Se cambió el tema, pero este navegador no permite guardarlo.';
    }
  });
})();
