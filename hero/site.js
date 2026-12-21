// Shared by every page: the menu panel, smooth scroll on inner pages (the home page's page.js makes its own),
// reveal-on-scroll, loops that play only while on screen, and the contact form.
(() => {
  const btn = document.querySelector('.top .menu'), nav = document.getElementById('nav');
  if (btn && nav) {
    const set = open => {
      nav.classList.toggle('open', open); btn.setAttribute('aria-expanded', open);
      btn.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
      nav.inert = !open;
      if (open) document.querySelector('.top')?.classList.remove('hide');   // the close button has to be on screen
      if (window.lenis) open ? window.lenis.stop() : window.lenis.start();
      if (open) [...nav.querySelectorAll('a')].find(a => a.offsetParent)?.focus({ preventScroll: true });
    };
    nav.inert = true;
    btn.addEventListener('click', () => set(!nav.classList.contains('open')));
    nav.querySelector('.nav__shade').addEventListener('click', () => set(false));
    addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { set(false); btn.focus(); } });
    // a link to a section of the page we're on just closes the panel and scrolls
    nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
  }

  // the header steps out of the way while reading down, and comes back on the way up
  const top = document.querySelector('.top');
  if (top) {
    let last = scrollY;
    addEventListener('scroll', () => {
      const y = scrollY;
      if (Math.abs(y - last) < 6) return;
      top.classList.toggle('hide', y > last && y > 120 && !nav?.classList.contains('open'));
      top.classList.toggle('solid', y > 120);
      last = y;
    }, { passive: true });
    top.addEventListener('focusin', () => top.classList.remove('hide'));
  }

  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (document.body.classList.contains('inner')) {
    if (!reduce && window.Lenis) { const l = window.lenis = new Lenis({ lerp: .09 }); (function raf(t) { l.raf(t); requestAnimationFrame(raf); })(performance.now()); }
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -10% 0px' });
    document.querySelectorAll('.rv').forEach(el => io.observe(el));
  }

  // ---------- micro-animations ----------
  // headlines rise word by word behind a mask (keeps <em> and <br>; words stay readable to search and screen readers)
  const split = (el, unit) => {
    const walk = node => [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(unit === 'char' ? '' : /(\s+)/).forEach(t => {
          if (!t) return;
          if (/^\s+$/.test(t)) { frag.append(t); return; }
          const o = document.createElement('span'), i = document.createElement('span');
          o.className = 'w'; i.textContent = t; o.append(i); frag.append(o);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
    });
    walk(el);
    el.querySelectorAll('.w > span').forEach((s, k) => s.style.setProperty('--k', k));
    el.classList.add('split');
  };
  if (!reduce) {
    document.querySelectorAll('.inner h1, .seq__line, .next__text h2').forEach(el => split(el));
    const sio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('go'); sio.unobserve(e.target); } }), { threshold: .3 });
    document.querySelectorAll('.split').forEach(el => sio.observe(el));
  }

  // the footer's name, set as a pixel grid like the hero's headline: the pixels fly in and lock into "Mohini" when the
  // footer comes into view, and the cursor pushes them aside
  document.querySelectorAll('.foot__word canvas').forEach(cv => {
    const g = cv.getContext('2d'), CREAM = '#fff4e8';
    let W, H, C, dpr, cells = [], off, t0 = null, mx = null, my = null, raf = 0, seen = false;
    const build = () => {
      dpr = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight;
      cv.width = W * dpr; cv.height = H * dpr;
      const o = (off = document.createElement('canvas')).getContext('2d'); off.width = W; off.height = H;
      o.font = '100px "Instrument Serif", serif'; o.letterSpacing = '-2px';
      const S = 100 * H / o.measureText('Mohini').actualBoundingBoxAscent * .97;   // cap height fills the box
      o.font = `${S}px "Instrument Serif", serif`; o.letterSpacing = `${-S * .03}px`; o.fillStyle = CREAM;
      const x0 = Math.round((W - o.measureText('Mohini').width) / 2);   // centred; "Sri" sits over the M
      o.fillText('Mohini', x0, H - 1);
      const sri = cv.parentElement.querySelector('.foot__sri'); if (sri) sri.style.left = x0 + 'px';
      C = Math.max(3, Math.round(S / 70));
      const d = o.getImageData(0, 0, W, H).data; cells = [];
      let s = 7; const r = () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
      for (let y = 0; y < H - C; y += C) for (let x = 0; x < W - C; x += C)
        if (d[((y + (C >> 1)) * W + x + (C >> 1)) * 4 + 3] > 120) cells.push({ x, y, r: r(), sx: r() * W, sy: (r() - .5) * H * 3 });
      o.clearRect(0, 0, W, H);
      for (const c of cells) o.fillRect(c.x, c.y, C - 1, C - 1);
    };
    const draw = now => {
      raf = 0;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.fillStyle = CREAM;
      const p = reduce || t0 == null ? 1 : Math.min(1, (now - t0) / 1600);
      if (p < 1) {   // fly in
        for (const c of cells) {
          const k = Math.min(1, Math.max(0, (p - c.r * .35) / .65)), e = 1 - (1 - k) ** 4;
          g.fillRect(Math.round((c.sx + (c.x - c.sx) * e) / C) * C, Math.round((c.sy + (c.y - c.sy) * e) / C) * C, C - 1, C - 1);
        }
        raf = requestAnimationFrame(draw); return;
      }
      g.drawImage(off, 0, 0, W, H);
      if (mx == null) return;
      const R = Math.max(90, H * .4);
      for (const c of cells) {
        const dm = Math.hypot(c.x - mx, c.y - my); if (dm > R * (.55 + .45 * c.r)) continue;
        const k = (1 - dm / R) * 3;
        g.clearRect(c.x, c.y, C, C);
        g.fillRect(c.x + Math.round((c.x - mx) / (dm + 1) * k) * C, c.y + Math.round((c.y - my) / (dm + 1) * k) * C, C - 1, C - 1);
      }
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(draw); };
    document.fonts.ready.then(() => {
      build(); kick();
      new IntersectionObserver(es => { if (es[0].isIntersecting && !seen) { seen = true; t0 = performance.now(); kick(); } }, { threshold: .4 }).observe(cv);
      addEventListener('resize', () => { build(); kick(); });
    });
    cv.addEventListener('pointermove', e => { mx = e.offsetX; my = e.offsetY; kick(); });
    cv.addEventListener('pointerleave', () => { mx = null; kick(); });
  });

  // arrows at the end of a link nudge toward where it goes
  document.querySelectorAll('a, button').forEach(a => {
    const t = [...a.childNodes].pop();
    if (t && t.nodeType === 3 && /[→↗]\s*$/.test(t.textContent)) {
      const m = t.textContent.match(/^([\s\S]*?)([→↗])\s*$/), s = document.createElement('span');
      s.className = m[2] === '↗' ? 'arr arr--out' : 'arr'; s.setAttribute('aria-hidden', 'true'); s.textContent = m[2];
      t.textContent = m[1]; a.append(s);
    } else { const s = a.querySelector(':scope > span[aria-hidden]'); if (s && /[→↗]/.test(s.textContent)) s.classList.add('arr'); }
  });

  // the round buttons lean toward the pointer a little
  if (!reduce && matchMedia('(pointer: fine)').matches) document.querySelectorAll('.pill, .menu').forEach(b => {
    b.addEventListener('pointermove', e => { const r = b.getBoundingClientRect(); b.style.translate = `${((e.clientX - r.left) / r.width - .5) * 8}px ${((e.clientY - r.top) / r.height - .5) * 8}px`; });
    b.addEventListener('pointerleave', () => { b.style.translate = ''; });
  });

  // figures count up the first time they come into view ("100+", "~15k", "245K"); words like "Live" stay as they are
  const fio = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return; fio.unobserve(e.target);
    const el = e.target, m = el.textContent.match(/^(\D*)(\d+)(.*)$/); if (!m) return;
    const end = +m[2], t0 = performance.now();
    (function step(now) {
      const k = Math.min(1, (now - t0) / 1400); el.textContent = m[1] + Math.round(end * (1 - (1 - k) ** 3)) + m[3];
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }), { threshold: .6 });
  if (!reduce) document.querySelectorAll('.facts b, .svc__stat b').forEach(b => fio.observe(b));

  // loops: load and play only while visible
  const vio = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target;
    if (e.isIntersecting) { if (v.preload === 'none') { v.preload = 'auto'; v.load(); } v.play().catch(() => {}); } else v.pause();
  }), { rootMargin: '200px' });
  if (!reduce) document.querySelectorAll('video[data-loop]').forEach(v => vio.observe(v));
  // work index: the still gives way to the site playing while the pointer is on the card
  document.querySelectorAll('.work-card video').forEach(v => {
    const card = v.closest('.work-card');
    card.addEventListener('pointerenter', () => { if (reduce) return; v.preload = 'auto'; v.play().then(() => v.classList.add('ready')).catch(() => {}); });
    card.addEventListener('pointerleave', () => v.pause());
  });

  // the strip above the home reel shows the top of the film itself: each frame of the film is painted into it, so
  // the two can never drift apart (a second copy of the video, kept in sync by seeking, could stall on another shot).
  // On desktop the strip is the film's top edge (one continuous picture); on phones it shows the film cover-fitted.
  const peek = document.querySelector('.how__peek canvas'), film = document.querySelector('.reel--open .reel__media');
  if (peek && film && !reduce) {
    const g = peek.getContext('2d'), phone = matchMedia('(max-width: 760px)');
    let on = false, raf = 0;
    const draw = () => {
      raf = on ? requestAnimationFrame(draw) : 0;
      if (film.readyState < 2 || !film.videoWidth) return;
      const p = peek.getBoundingClientRect(), dpr = Math.min(devicePixelRatio || 1, 2);
      const W = Math.round(p.width * dpr), H = Math.round(p.height * dpr);
      if (peek.width !== W || peek.height !== H) { peek.width = W; peek.height = H; }
      const bh = phone.matches ? p.height : film.getBoundingClientRect().height;   // the box the picture covers
      const s = Math.max(p.width / film.videoWidth, bh / film.videoHeight), dw = film.videoWidth * s, dh = film.videoHeight * s;
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.drawImage(film, (p.width - dw) / 2, (bh - dh) / 2, dw, dh);
    };
    // the film plays while the strip or the film itself is near the screen (it has no data-loop of its own)
    const near = new Set(), io2 = new IntersectionObserver(es => {
      es.forEach(e => e.isIntersecting ? near.add(e.target) : near.delete(e.target));
      on = near.has(peek);
      if (near.size) {
        if (film.preload === 'none') { film.preload = 'auto'; film.load(); }
        film.play().catch(() => {}); if (on && !raf) raf = requestAnimationFrame(draw);
      } else film.pause();
    }, { rootMargin: '200px' });
    io2.observe(peek); io2.observe(film);
  }

  // "0K → 245K" drawn as a pixel grid in lava red, counting up once
  function count(cv) {
    const dpr = Math.min(devicePixelRatio || 1, 2), W = cv.clientWidth, H = cv.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    const g = cv.getContext('2d'), o = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
    o.canvas.width = W; o.canvas.height = H;
    const C = W < 760 ? 8 : 12, t0 = performance.now();
    (function step(now) {
      const k = reduce ? 1 : Math.min(1, (now - t0) / 1800), n = Math.round(245 * (1 - (1 - k) ** 3));
      o.clearRect(0, 0, W, H); o.font = `700 ${H * .95}px "Instrument Sans"`; o.textBaseline = 'middle';
      o.fillText(`${n}K`, 0, H * .52);
      const d = o.getImageData(0, 0, W, H).data;
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H); g.fillStyle = getComputedStyle(cv).color;
      for (let y = C >> 1; y < H; y += C) for (let x = C >> 1; x < W; x += C) if (d[(y * W + x) * 4 + 3] > 128) g.fillRect(x - (C >> 1), y - (C >> 1), C - 1, C - 1);
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }
  const cio = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { cio.unobserve(e.target); count(e.target); } }), { threshold: .4 });
  document.querySelectorAll('canvas.counter').forEach(c => cio.observe(c));

  // contact form: posts to /api/contact (a serverless function that sends through Resend)
  const form = document.querySelector('form.form');
  if (form) form.addEventListener('submit', async e => {
    e.preventDefault();
    const status = form.querySelector('.form__status'), send = form.querySelector('button[type=submit]');
    const data = Object.fromEntries(new FormData(form));
    data.services = [...form.querySelectorAll('[name=services]:checked')].map(i => i.value);
    send.disabled = true; status.className = 'form__status'; status.textContent = 'Sending…';
    try {
      const r = await fetch('/api/contact', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
      if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || r.status);
      form.reset(); status.textContent = "Sent. We'll write back soon.";
    } catch (err) {
      status.className = 'form__status err';
      status.innerHTML = `That didn't go through. Write to us directly at <a href="mailto:${form.dataset.email}">${form.dataset.email}</a>.`;
    } finally { send.disabled = false; }
  });
})();
