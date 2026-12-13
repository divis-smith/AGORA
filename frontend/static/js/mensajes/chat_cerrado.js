/* Chat de solo lectura: la otra persona eliminó su cuenta (Issue #286).
   Al abrirlo se ve lo último que se escribieron, como en un chat normal. */
const mensajesDelChat = document.getElementById('chat-mensajes');
mensajesDelChat.scrollTo({ top: mensajesDelChat.scrollHeight, behavior: 'instant' });
