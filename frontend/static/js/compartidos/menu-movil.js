(function () {
  const menu = document.getElementById('main-sidebar');
  const toggle = document.getElementById('mobile-menu-toggle');
  const closeButton = menu.querySelector('.sidebar-close');
  const backdrop = document.getElementById('sidebar-backdrop');
  const mobileViewport = window.matchMedia('(max-width: 640px)');

  function closeMenu(returnFocus) {
    menu.classList.remove('is-open');
    backdrop.hidden = true;
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'Abrir menú de navegación');
    document.body.classList.remove('mobile-menu-open');

    if (returnFocus) toggle.focus();
  }

  function openMenu() {
    if (!mobileViewport.matches) return;

    menu.classList.add('is-open');
    backdrop.hidden = false;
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
    if (!event.matches) closeMenu(false);
  });
})();
