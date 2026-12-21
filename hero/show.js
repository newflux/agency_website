// The showcase: each project card is sticky, so the next one slides up over it. For every card this sets --in (0..1,
// how far it has risen into the screen: its text fades up and its devices tilt into place) and --out (0..1, how far
// the next card has covered it: it sinks back and darkens). Reduced motion: everything simply in place.
(() => {
  const cards = [...document.querySelectorAll('.show__card')];
  if (!cards.length || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const clamp = x => Math.min(1, Math.max(0, x));
  const sec = document.getElementById('show');
  (function frame() {
    const r = sec.getBoundingClientRect(), H = innerHeight;
    if (r.bottom > 0 && r.top < H) {
      // a stuck card reports its stuck position, so measure arrival by where it sits in the flow: the heights before it
      let flow = r.top;
      const tops = cards.map(c => { const t = flow; flow += c.offsetHeight; return t; });
      cards.forEach((c, i) => {
        c.style.setProperty('--in', clamp((H - tops[i]) / (H * .8)).toFixed(3));
        c.style.setProperty('--out', i + 1 < cards.length ? clamp((H - tops[i + 1]) / H).toFixed(3) : '0');
      });
    }
    requestAnimationFrame(frame);
  })();
})();
