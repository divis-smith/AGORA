// ── Tarjetas sin huecos (Issue #300) ─────────────────
// En dos columnas, una tarjeta corta al lado de una con imagen dejaba un espacio vacío.
// Aquí se mide cada tarjeta y se le dan tantas filas de 1 px como su alto; ver .posts-grid--ajustada.
// El orden en el HTML no cambia: el teclado y los lectores de pantalla siguen igual.
(function () {
  const grid = document.querySelector('.posts-grid');
  if (!grid || !('ResizeObserver' in window)) return;

  const SEPARACION = 16;  // igual al gap de .posts-grid
  const dosColumnas = window.matchMedia('(min-width: 901px)');  // igual que en feed.css

  function medir(tarjeta) {
    const alto = Math.ceil(tarjeta.getBoundingClientRect().height);
    tarjeta.style.gridRowEnd = dosColumnas.matches ? 'span ' + (alto + SEPARACION) : '';
  }

  // Avisa también cuando carga una imagen o la letra, o cuando cambia el ancho de la ventana.
  const tamanos = new ResizeObserver(function (cambios) {
    cambios.forEach(function (cambio) { medir(cambio.target); });
  });

  function observar(nodo) {
    if (!(nodo instanceof Element) || !nodo.matches('.post-card')) return;
    medir(nodo);
    tamanos.observe(nodo);
  }

  Array.from(grid.children).forEach(observar);
  grid.classList.add('posts-grid--ajustada');

  // «Ver más publicaciones» agrega tarjetas al final.
  new MutationObserver(function (cambios) {
    cambios.forEach(function (cambio) { cambio.addedNodes.forEach(observar); });
  }).observe(grid, { childList: true });
})();
