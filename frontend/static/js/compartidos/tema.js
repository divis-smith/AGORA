/* Tema claro u oscuro (Issue #113).
 * Se carga en el <head> antes de pintar la página para que no parpadee.
 * La elección se guarda en este navegador (localStorage); si nunca se eligió,
 * queda el tema oscuro de siempre. */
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

  aplicar(leer());

  // Ajustes → Apariencia: marca la opción guardada y aplica el cambio al elegir.
  document.addEventListener('DOMContentLoaded', function () {
    var actual = leer();
    var opciones = document.querySelectorAll('[data-elegir-tema]');
    for (var i = 0; i < opciones.length; i++) {
      opciones[i].checked = opciones[i].value === actual;
    }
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
