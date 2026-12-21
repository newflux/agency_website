// Who we are: pinned. Scroll raises the green dome, lines fan from the mark at its peak, and a ring of cropped
// sculpture fragments arrives around the figures; the ring turns as you scroll, and the figures change on their own.
(() => {
  const sec = document.getElementById('how');
  if (!sec) return;
  const svg = sec.querySelector('.how__lines'), ring = sec.querySelector('.how__ring');
  const heads = [...sec.querySelectorAll('.how__band img')];
  const figs = [...sec.querySelectorAll('.how__fig')];
  let shownFig = 0;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const ease = x => 1 - (1 - x) ** 3;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  let lastKey = '';
  (function frame(now) {
    const r = sec.getBoundingClientRect(), H = innerHeight, W = innerWidth;
    if (r.bottom > 0 && r.top < H) {
      // p runs from the section touching the bottom of the screen to its end, so the dome moves as it arrives
      const p = clamp((H - r.top) / r.height);
      const e = ease(clamp(p / .57)), t = clamp((p - .38) / .2); // dome and copy over the first screens of the scroll
      sec.style.setProperty('--e', e.toFixed(4)); sec.style.setProperty('--t', t.toFixed(3));
      // the fragments turn with scroll and drift a little on their own
      const spin = p * 120 + (reduce ? 0 : now / 1000 * 2);
      heads.forEach((im, i) => im.style.setProperty('--a', `${(i / heads.length * 360 + spin).toFixed(2)}deg`));
      // the figures take turns on a clock, so scrolling never has to stop for them
      const f = Math.floor(now / 2400) % figs.length;
      if (f !== shownFig) {
        figs[shownFig].classList.remove('on'); figs[f].classList.add('on'); shownFig = f;
      }

      // lines: from the mark at the dome's peak, a fan down the middle and a few into the ring
      const ax = W / 2, ay = H * (.58 - e * .34);
      const rr = ring.getBoundingClientRect(), cx = rr.left + rr.width / 2, cy = rr.top + rr.height / 2, R = rr.width / 2;
      const key = [W, H, e.toFixed(3), t.toFixed(3), Math.round(cx), Math.round(cy)].join();
      if (key !== lastKey) {
        lastKey = key;
        const k = ease(t);
        let out = '';
        const seg = (x, y) => { out += `<line x1="${ax}" y1="${ay}" x2="${(ax + (x - ax) * k).toFixed(1)}" y2="${(ay + (y - ay) * k).toFixed(1)}"/>`; };
        for (let i = 0; i < 7; i++) seg(W * (.36 + i * .047), H + 40);
        for (let i = 0; i < 4; i++) { const a = (-195 + i * 30) * Math.PI / 180; seg(cx + Math.cos(a) * R, cy + Math.sin(a) * R); }
        svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
        svg.innerHTML = out;
      }
    }
    requestAnimationFrame(frame);
  })(0);
})();
