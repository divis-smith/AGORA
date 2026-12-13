function toggleFaq(btn) {
  const abierta = btn.closest('.faq-item').classList.toggle('open');
  btn.setAttribute('aria-expanded', abierta);
}

delegar('click', '[data-faq-alternar]', toggleFaq);
