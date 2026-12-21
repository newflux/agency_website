// The work mosaic. Every project panel carries its name; on its own, one panel at a time glows as if a lamp were
// brought to it, and the line under the heading names it (01 / 05 · Envisys). Hovering a panel holds it and brings in
// the preview on the right: the project's main screen, a note and links; leaving hands it back to the loop. The panels
// assemble as the section arrives, the mosaic tilts a little with the mouse, and "View project" follows the cursor.
// Clicking a project panel scrolls to its card in the showcase below; the lab and under-wraps panels are plain links.
// On touch, the first tap lights, the second goes.
(() => {
  const sec = document.getElementById('work');
  if (!sec) return;
  const inner = sec.querySelector('.work__inner'), mosaic = sec.querySelector('.mosaic'), now = sec.querySelector('.work__now');
  const preview = sec.querySelector('.preview'), meta = preview.querySelector('.preview__meta');
  const shots = [...preview.querySelectorAll('.preview__screen img')], note = preview.querySelector('.note');
  const live = preview.querySelector('.plate__live'), story = preview.querySelector('.plate__case');
  const cursor = sec.querySelector('.work__cursor');
  const tiles = [...sec.querySelectorAll('.tile[data-note]')];
  const loop = ['work-0', 'work-1', 'work-2', 'work-3', 'work-4'].map(id => document.getElementById(id));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const STEP = 4200;
  let on = null, shot = 0, timer = 0, away = 0, visible = false, held = false, touch = false;

  function light(t) {
    if (on === t) return;
    on?.classList.remove('on');
    on = t;
    t.classList.add('on');
    now.textContent = t.dataset.n ? `${t.dataset.n} / 0${loop.length} · ${t.dataset.title}` : t.dataset.title;
    // the preview is filled every time, so it is ready the moment a hover shows it
    meta.textContent = [t.dataset.n, t.dataset.type].filter(Boolean).join(' · ');
    note.innerHTML = `<b>${t.dataset.title}</b>${t.dataset.note}`;
    if (t.dataset.img) { shot ^= 1; shots[shot].src = t.dataset.img; shots[shot].classList.add('on'); shots[shot ^ 1].classList.remove('on'); }
    else shots.forEach(s => s.classList.remove('on'));
    live.hidden = !t.dataset.live;
    if (t.dataset.live) live.href = t.dataset.live;
    story.hidden = !t.dataset.case;
    if (t.dataset.case) story.dataset.case = t.dataset.case; else delete story.dataset.case;
  }
  // the loop: next project, only while in view and nobody is pointing at anything
  function tick() {
    clearTimeout(timer);
    if (!visible || held || reduce) return;
    timer = setTimeout(() => { light(loop[(loop.indexOf(on) + 1) % loop.length]); tick(); }, STEP);
  }
  function hold(t) {
    clearTimeout(away);
    held = true; clearTimeout(timer);
    mosaic.classList.add('is-held'); preview.classList.add('on');
    light(t);
  }
  // leaving waits a moment, so the pointer can cross from a panel to the preview's links
  function release() {
    clearTimeout(away);
    away = setTimeout(() => { held = false; mosaic.classList.remove('is-held'); preview.classList.remove('on'); tick(); }, 320);
  }

  tiles.forEach(t => {
    t.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') hold(t); });
    t.addEventListener('focus', () => hold(t));
  });
  mosaic.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') release(); });
  preview.addEventListener('pointerenter', () => clearTimeout(away));
  preview.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') release(); });
  sec.addEventListener('focusout', e => { if (!sec.contains(e.relatedTarget)) release(); });

  // touch: the first tap on a panel only lights it (caught before page.js's case opener or the link)
  sec.addEventListener('pointerdown', e => { touch = e.pointerType !== 'mouse'; });
  sec.addEventListener('click', e => {
    const t = e.target.closest('.tile[data-note]');
    if (t && touch && on !== t) { e.preventDefault(); e.stopPropagation(); hold(t); return; }
    // a project panel goes to its card below (stopped here, so page.js doesn't open the case instead)
    const card = t?.dataset.case && document.getElementById(`show-${t.dataset.case}`);
    if (card) { e.preventDefault(); e.stopPropagation(); window.lenis ? window.lenis.scrollTo(card) : card.scrollIntoView({ behavior: 'smooth' }); }
  }, true);

  // the mouse: a slight tilt of the whole mosaic, and the "Open case" label over project panels
  inner.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse') return;
    if (!reduce) {
      const r = inner.getBoundingClientRect();
      mosaic.style.setProperty('--ry', `${((e.clientX - r.left) / r.width - .5) * 6}deg`);
      mosaic.style.setProperty('--rx', `${((e.clientY - r.top) / r.height - .5) * -4}deg`);
    }
    cursor.classList.toggle('on', !!e.target.closest('.tile[data-case]'));
    cursor.style.translate = `${e.clientX + 16}px ${e.clientY + 16}px`;
  });
  inner.addEventListener('pointerleave', () => { cursor.classList.remove('on'); mosaic.style.setProperty('--rx', '0deg'); mosaic.style.setProperty('--ry', '0deg'); });

  // arriving: the panels assemble one by one, then the loop starts; it pauses whenever the section is off screen
  sec.querySelectorAll('.mosaic .tile').forEach((t, k) => t.style.setProperty('--k', k));
  new IntersectionObserver(([en]) => {
    visible = en.isIntersecting;
    if (visible && !mosaic.classList.contains('is-in')) {
      mosaic.classList.add('is-in');
      setTimeout(() => mosaic.classList.add('is-done'), 1800); // entrance delays off, so hover stays instant
      setTimeout(() => { if (!held) light(loop[0]); tick(); }, 900);
    } else tick();
  }, { threshold: .35 }).observe(sec);
})();
