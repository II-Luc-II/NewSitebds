(() => {
  const dialog = document.querySelector('dialog.quick-contact');
  if (!dialog || typeof dialog.showModal !== 'function') return;

  document.querySelector('.quick-launch').addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    dialog.showModal();
  });
  dialog.querySelector('.quick-heading button').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target === dialog) dialog.close();
  });
})();
