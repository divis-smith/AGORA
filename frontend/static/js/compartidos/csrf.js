/* Agrega el token CSRF a cada fetch que cambia datos (POST, PUT, PATCH, DELETE)
   y que va al mismo sitio. El token sale de <meta name="csrf-token"> (Issue #38). */
(function () {
  const meta = document.querySelector('meta[name="csrf-token"]');
  if (!meta || !window.fetch) return;

  const token = meta.content;
  const METODOS_SEGUROS = ['GET', 'HEAD', 'OPTIONS', 'TRACE'];
  const fetchOriginal = window.fetch.bind(window);

  window.fetch = function (recurso, opciones = {}) {
    const metodo = (opciones.method || (recurso instanceof Request ? recurso.method : 'GET')).toUpperCase();
    const url = new URL(recurso instanceof Request ? recurso.url : recurso, window.location.href);

    if (!METODOS_SEGUROS.includes(metodo) && url.origin === window.location.origin) {
      const cabeceras = new Headers(opciones.headers || (recurso instanceof Request ? recurso.headers : {}));
      cabeceras.set('X-CSRFToken', token);
      opciones = { ...opciones, headers: cabeceras };
    }
    return fetchOriginal(recurso, opciones);
  };
})();
