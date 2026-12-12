// Los avisos de éxito desaparecen a los 3.5 segundos. Los de error se quedan
// hasta que la persona los cierra: así alcanza a leer qué corregir (Issue #155).
const toasts = document.querySelectorAll('.toast:not(.toast--error)');
toasts.forEach(toast => {
  setTimeout(() => {
    toast.classList.add('toast--hide');
    // Elimina el nodo del DOM tras la animación
    setTimeout(() => toast.remove(), 400);
  }, 3500);
});

// Los avisos de error se anuncian solos (role="alert"); los demás, por la región de base.html (#145).
if (toasts.length) {
  anunciar([...toasts].map(toast => toast.textContent.trim()).join('. '));
}

document.querySelectorAll('[data-cerrar-aviso]').forEach(function (boton) {
  boton.addEventListener('click', function () {
    boton.closest('.toast').remove();
  });
});
