// Independent galleries: arrows on pointer hover, keyboard while gallery is focused.
document.querySelectorAll('.gallery').forEach((gallery) => {
  const slides = [...gallery.querySelectorAll('.gallery-slide')];
  if (slides.length < 2) return;
  const count = gallery.querySelector('.gallery-count');
  let index = 0;
  function show(next) {
    index = (next + slides.length) % slides.length;
    slides.forEach((slide, i) => {
      slide.classList.toggle('is-active', i === index);
      slide.setAttribute('aria-hidden', String(i !== index));
    });
    if (count) count.textContent = `${index + 1} / ${slides.length}`;
  }
  gallery.querySelector('.gallery-prev')?.addEventListener('click', () => { show(index - 1); gallery.focus(); });
  gallery.querySelector('.gallery-next')?.addEventListener('click', () => { show(index + 1); gallery.focus(); });
  gallery.addEventListener('keydown', (event) => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      show(index + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
  show(0);
});
