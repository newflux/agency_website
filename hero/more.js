// More work: a diagonal band of tiles that slides along its own axis as the page scrolls. Within each step the slide is
// eased, so the band settles on every tile for a moment without holding the scroll. The tile at the centre is lit and
// its words are shown large at the left. Click a tile to open its page.
(() => {
  const sec = document.getElementById('lab');
  if (!sec) return;
  const band = sec.querySelector('.more__band'), tiles = [...band.children], texts = [...sec.querySelectorAll('.more__text')];
  const N = tiles.length;
  const range = () => sec.offsetHeight - innerHeight;
  let on = -1;
  (function frame() {
    const r = sec.getBoundingClientRect();
    if (r.bottom > 0 && r.top < innerHeight) {
      const p = Math.min(1, Math.max(0, -r.top / range())) * (N - 1);
      const f = Math.min(Math.floor(p), N - 2), t = p - f;
      band.style.setProperty('--i', (f + t * t * (3 - 2 * t)).toFixed(4));   // smoothstep: lingers at each tile
      const i = Math.round(p);
      if (i !== on) {
        tiles.forEach((el, k) => el.classList.toggle('on', k === i));
        texts.forEach((el, k) => el.classList.toggle('on', k === i));
        on = i;
      }
    }
    requestAnimationFrame(frame);
  })();
  tiles.forEach(el => el.addEventListener('click', () => { if (el.dataset.href) location.href = el.dataset.href; }));
})();
