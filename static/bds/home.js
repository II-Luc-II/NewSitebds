const showcase = document.querySelector('.showcase');
if (showcase) {
  const slides = showcase.querySelectorAll('.showcase-slide');
  const controls = showcase.querySelector('.showcase-controls');
  let current = 0;
  function showProject(step) {
    slides[current].hidden = true;
    current = (current + step + slides.length) % slides.length;
    slides[current].hidden = false;
    controls.querySelector('.showcase-index').textContent = (current + 1) + ' / ' + slides.length;
  }
  if (slides.length > 1) {
    showcase.classList.add('has-controls');
    controls.hidden = false;
    showProject(0);
    controls.querySelectorAll('button').forEach(button => {
      button.addEventListener('click', () => showProject(Number(button.dataset.step)));
    });
  }
}
