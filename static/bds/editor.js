// Synchroniser les champs avant la validation native et les requêtes HTMX.
if (typeof window.ckeditorRegisterCallback === 'function') {
  document.querySelectorAll('textarea.django_ckeditor_5').forEach(field => {
    window.ckeditorRegisterCallback(field.id, editor => {
      editor.model.document.on('change:data', () => editor.updateSourceElement());
      field.addEventListener('invalid', event => {
        event.preventDefault();
        editor.editing.view.focus();
        const editable = editor.ui.getEditableElement();
        editable.setAttribute('aria-invalid', 'true');
        const feedback = document.createElement('div');
        feedback.className = 'errorlist';
        feedback.setAttribute('role', 'alert');
        feedback.textContent = field.validationMessage;
        const container = field.closest('.ck-editor-container');
        if (container.querySelector('[role="alert"]')) return;
        container.appendChild(feedback);
        editor.model.document.once('change:data', () => {
          feedback.remove();
          editable.removeAttribute('aria-invalid');
        });
      });
    });
  });
}
