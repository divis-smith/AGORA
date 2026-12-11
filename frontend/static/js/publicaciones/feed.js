// ── Filtro de categoría ──────────────────────────────
function filtrar(cat) {
  const url = new URL(window.location.href);
  url.searchParams.set('f', cat);
  window.location.href = url.toString();
}

// ── Ver más (Issue #104) ─────────────────────────────
// Pide la siguiente página y agrega las tarjetas al final, sin perder las anteriores.
async function verMas(boton) {
  const pagina = Number(boton.dataset.pagina);
  const params = new URLSearchParams({ f: boton.dataset.filtro || 'todo', pagina });
  const aviso = document.getElementById('feed-mas-error');
  aviso.hidden = true;
  boton.disabled = true;
  try {
    const res = await fetch('/feed/mas?' + params.toString());
    const data = await res.json();
    if (!res.ok || !data.ok) throw new Error('Respuesta no válida');
    document.getElementById('posts-grid').insertAdjacentHTML('beforeend', data.html);
    if (data.hay_mas) {
      boton.dataset.pagina = pagina + 1;
      boton.disabled = false;
    } else {
      boton.closest('.feed-mas').remove();
    }
  } catch (e) {
    boton.disabled = false;
    aviso.hidden = false;
  }
}

// Los contadores de caracteres los maneja compartidos/formularios.js (data-contar, Issue #155).

delegar('click', '[data-filtrar]', function (el) {
  filtrar(el.dataset.filtrar);
});

delegar('click', '[data-abrir-modal="modal-post"]', function () {
  document.getElementById('titulo').focus();
});

delegar('click', '[data-ver-mas]', verMas);
