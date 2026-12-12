(function () {
  const menu = document.getElementById('main-sidebar');
  const toggle = document.getElementById('mobile-menu-toggle');
  const closeButton = menu.querySelector('.sidebar-close');
  const backdrop = document.getElementById('sidebar-backdrop');
  const nav = menu.querySelector('.sidebar-nav');
  const mobileViewport = window.matchMedia('(max-width: 899px)');

  // Con el menú abierto, el foco no se va a lo que queda detrás (Issue #226).
  function bloquearContenido(bloquear) {
    const contenido = document.querySelector('main');
    if (contenido) contenido.inert = bloquear;
  }

  function closeMenu(returnFocus) {
    menu.classList.remove('is-open');
    backdrop.classList.remove('is-open');
    bloquearContenido(false);
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'Abrir menú de navegación');
    document.body.classList.remove('mobile-menu-open');

    if (returnFocus) toggle.focus();
  }

  function openMenu() {
    if (!mobileViewport.matches) return;

    document.body.classList.add('menu-animado');
    menu.classList.add('is-open');
    backdrop.classList.add('is-open');
    bloquearContenido(true);
    toggle.setAttribute('aria-expanded', 'true');
    toggle.setAttribute('aria-label', 'Cerrar menú de navegación');
    document.body.classList.add('mobile-menu-open');
    closeButton.focus();
  }

  toggle.addEventListener('click', function () {
    if (menu.classList.contains('is-open')) {
      closeMenu(true);
    } else {
      openMenu();
    }
  });

  closeButton.addEventListener('click', function () {
    closeMenu(true);
  });

  backdrop.addEventListener('click', function () {
    closeMenu(true);
  });

  menu.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', function () {
      if (mobileViewport.matches) closeMenu(false);
    });
  });

  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && menu.classList.contains('is-open')) {
      closeMenu(true);
    }
  });

  mobileViewport.addEventListener('change', function (event) {
    document.body.classList.remove('menu-animado');
    if (!event.matches) closeMenu(false);
  });

  // Si el menú no cabe entero, la sección actual queda a la vista (Issue #226).
  const activa = nav.querySelector('.nav-item.active');
  if (activa) {
    const sobra = activa.getBoundingClientRect().bottom - nav.getBoundingClientRect().bottom;
    if (sobra > 0) nav.scrollTop = sobra + 40;
  }
})();
