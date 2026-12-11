// ── Modal eliminar ───────────────────────────────────
// Se usa data-id y data-titulo en lugar de onclick con comillas anidadas
document.querySelectorAll('.js-eliminar').forEach(function(btn) {
  btn.addEventListener('click', function() {
    var postId  = this.dataset.id;
    var titulo  = this.dataset.titulo;
    document.getElementById('eliminar-titulo-preview').textContent = '"' + titulo + '"';
    document.getElementById('form-eliminar').action = '/eliminar/' + postId;
  });
});
