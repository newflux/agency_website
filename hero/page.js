// Page-level motion: Lenis smooth scroll and statue and image parallax.
// The case studies are their own pages now (/work/<project>/, built by sources/build_pages.py).
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const lenis = !reduce && window.Lenis ? new Lenis({ lerp: .09 }) : null;
  window.lenis = lenis;
  if (lenis) (function raf(t) { lenis.raf(t); requestAnimationFrame(raf); })(performance.now());



  // jump to a section (the hero's network links to the lab)
  window.scrollToWork = el => {
    const to = el;
    lenis ? lenis.scrollTo(to) : to.scrollIntoView({ behavior: 'smooth' });
  };

  // scroll-linked pieces, read once per frame
  const crowd = document.querySelector('.crowd');
  let mx = 0, tmx = 0;
  addEventListener('pointermove', e => { tmx = (e.clientX / innerWidth - .5) * -28; });
  const speeds = [...document.querySelectorAll('[data-speed]')];
  const reels = [...document.querySelectorAll('.reel')];
  // the header reads what is behind each of its pieces (clock, mark, buttons) and inks each one to suit: dark ink over
  // light ground, cream over dark. Grounds are checked topmost first; the green dome is a circle, so the mark can sit on
  // the dome while the corners are still on cream. Anything unlisted (the hero) counts as dark.
  const top = document.querySelector('.top');
  const inks = [top.querySelector(':scope > .label'), top.querySelector('.mark'), ...top.querySelector('.top__right').children];
  const GROUNDS = [['.more', 0], ['.how__dome', 0, true], ['.contact', 0], ['.foot', 0], ['.walk', 0], ['.reel', 0], ['.cube', 0], ['.how', 1], ['.info', 1]]
    .flatMap(([sel, light, round]) => [...document.querySelectorAll(sel)].map(el => ({ el, light, round })));
  const lightAt = (x, y, rects) => {
    for (let i = 0; i < GROUNDS.length; i++) {
      const r = rects[i];
      if (x < r.left || x > r.right || y < r.top || y > r.bottom) continue;
      if (GROUNDS[i].round && Math.hypot(x - (r.left + r.width / 2), y - (r.top + r.height / 2)) > r.width / 2) continue;
      return GROUNDS[i].light;
    }
    return 0;
  };
  (function loop() {
    // reels open to full screen over the first half of their scroll
    for (const el of reels) { if (el.classList.contains('reel--behind')) continue; const r = el.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) el.style.setProperty('--r', Math.min(1, Math.max(0, (innerHeight - r.top) / (r.height * .7))).toFixed(3)); }
    const rects = GROUNDS.map(g => g.el.getBoundingClientRect());
    for (const el of inks) { const r = el.getBoundingClientRect(); el.classList.toggle('on-light', !top.classList.contains('solid') && !!lightAt(r.left + r.width / 2, r.top + r.height / 2, rects)); }
    if (!reduce) {
      // the heads lean away from the cursor (nearer ones more) and rise a little as you scroll on
      mx += (tmx - mx) * .05;
      crowd.style.setProperty('--mx', mx.toFixed(2));
      crowd.style.setProperty('--sy', (Math.min(scrollY, innerHeight) * .14).toFixed(1));
      for (const el of speeds) {
        const r = el.getBoundingClientRect();
        if (r.bottom < -200 || r.top > innerHeight + 200) continue;
        el.style.transform = `translateY(${((r.top + r.height / 2 - innerHeight / 2) * +el.dataset.speed).toFixed(1)}px)`;
      }
    }
    requestAnimationFrame(loop);
  })();
})();
