(function () {
  const usuarioId = Number(document.currentScript.dataset.usuarioId);
  const notifBadge = document.getElementById('notif-badge');
  const msgsBadge  = document.getElementById('msgs-badge');
  let conteoNotif  = 0;
  let conteoMsgs   = 0;

  const socket = io({ transports: ['websocket', 'polling'] });

  /* ── Al conectar: cargar conteos iniciales ── */
  socket.on('connect', function () {
    // Badge notificaciones
    fetch('/notificaciones/no-leidas')
      .then(r => r.json())
      .then(d => setBadgeNotif(d.total))
      .catch(() => {});

    // Badge mensajes
    fetch('/mensajes/no-leidos')
      .then(r => r.json())
      .then(d => setBadgeMsgs(d.total))
      .catch(() => {});
  });

  /* ── Notificación genérica (like, comentario, etc.) ── */
  socket.on('notificacion', function (data) {
    conteoNotif++;
    setBadgeNotif(conteoNotif);
    mostrarToast('🔔 ' + data.mensaje, data.url);
    anunciar('Notificación nueva: ' + data.mensaje);
  });

  /* ── Mensaje privado nuevo ── */
  socket.on('mensaje_nuevo', function (data) {
    // Solo incrementar si no estoy ya en esa conversación. Se compara la ruta completa:
    // con includes(), el chat /mensajes/21 contaría como el chat /mensajes/2.
    const mismoConv = window.location.pathname === '/mensajes/' + data.otro_id;
    if (!mismoConv && data.autor_id !== usuarioId) {
      conteoMsgs++;
      setBadgeMsgs(conteoMsgs);
    }
  });

  function setBadgeNotif(n) {
    conteoNotif = n;
    notifBadge.textContent   = n > 99 ? '99+' : n;
    notifBadge.style.display = n > 0 ? 'flex' : 'none';
  }

  function setBadgeMsgs(n) {
    conteoMsgs = n;
    msgsBadge.textContent   = n > 99 ? '99+' : n;
    msgsBadge.style.display = n > 0 ? 'flex' : 'none';
  }

  function mostrarToast(texto, url) {
    const t = document.createElement('a');
    t.href  = url || '#';
    t.className = 'sidebar-toast';
    t.textContent = texto;
    document.body.appendChild(t);
    setTimeout(() => t.remove(), 4000);
  }

  /* La página de notificaciones avisa el nuevo total al marcar o eliminar una */
  window.addEventListener('notificaciones:no-leidas', function (e) {
    setBadgeNotif(e.detail);
  });

  /* El chat abierto avisa cuántos mensajes quedan sin leer después de marcar los recibidos */
  window.addEventListener('mensajes:no-leidos', function (e) {
    setBadgeMsgs(e.detail);
  });

  /* Limpiar badge de mensajes al entrar a /mensajes o /mensajes/* */
  if (window.location.pathname.startsWith('/mensajes')) setBadgeMsgs(0);
})();
