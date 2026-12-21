// The walk: a Blender-rendered camera move around Uma (sources/3d/uma/build_walk.py) cut into clips, one per move.
// The page scrolls normally. Each pose owns a stretch of scroll (a zone) where she holds still to be looked at;
// crossing into the next zone plays the whole move to the next pose, so the picture only ever rests on a pose.
// Scroll back and the move plays in reverse. Scrolled several zones at once, it cuts to the last move into that pose.
// The last screen is left for the more-work band to rise over her (.more's -100vh).
(() => {
  const walk = document.getElementById('work');
  if (!walk) return;
  const POSES = 7;                                   // intro, five project stops, outro
  // portrait phones see only a slice of the frame: they get clips cropped to that slice at 30 fps (img/walk/p/),
  // about a fifth of the decoding, which is what made the walk stutter there
  const slim = matchMedia('(orientation: portrait) and (max-aspect-ratio: 3/4)').matches;
  const clip = n => `img/walk/${slim ? 'p/' : ''}${n}.mp4`;
  const box = walk.querySelector('.walk__clips');
  const stops = [...walk.querySelectorAll('.stop')];
  const intro = walk.querySelector('.walk__intro'), outro = walk.querySelector('.walk__outro');
  const clamp = x => Math.min(1, Math.max(0, x));
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // clips: 'intro' (dark to pose 0), 'mN' (pose N to N+1) and 'mNr' (back from N+1 to N)
  const vids = {};
  const make = name => {
    const v = document.createElement('video');
    Object.assign(v, { muted: true, playsInline: true, preload: 'none', src: clip(name) });
    v.setAttribute('aria-hidden', 'true');
    box.appendChild(v);
    return (vids[name] = v);
  };
  make('intro');
  for (let i = 0; i < POSES - 1; i++) { make('m' + i); make('m' + i + 'r'); }
  // load forward moves first, the reverse ones after; start once the page above has had its turn
  // start while the visitor rests within six screens of the walk (a decoder starting up costs a frame or two, unseen when
  // nothing moves); if they never pause, start a screen and a half out, after the cube's glass is gone
  let started = false, idle;
  const near = m => walk.getBoundingClientRect().top < innerHeight * (1 + m);
  const check = () => {
    if (started) return;
    if (near(.5)) return start();
    clearTimeout(idle); idle = setTimeout(() => { if (near(6)) start(); }, 250);
  };
  addEventListener('scroll', check, { passive: true }); check();
  function start() {
    started = true; clearTimeout(idle); removeEventListener('scroll', check);
    const order = ['intro', ...Array.from({ length: POSES - 1 }, (_, i) => 'm' + i), ...Array.from({ length: POSES - 1 }, (_, i) => 'm' + i + 'r')];
    // one at a time: starting 13 decoders at once froze the page for ~0.3s, right as the cube's glass breaks
    const next = () => {
      const v = vids[order.shift()]; if (!v) return;
      v.addEventListener('loadeddata', next, { once: true }); v.addEventListener('error', next, { once: true });
      v.preload = 'auto'; if (v.paused) v.load();   // load() would abort a clip already playing
      if (v.readyState >= 2) { v.removeEventListener('loadeddata', next); next(); }
    };
    next();
  }

  let shown = null;
  const show = v => { if (shown !== v) { v.classList.add('on'); if (shown) shown.classList.remove('on'); shown = v; } };

  let pose = -1, playing = false;          // pose -1: the intro hasn't played yet
  const range = () => walk.offsetHeight - 2 * innerHeight;
  const zone = () => Math.min(POSES - 1, Math.floor(clamp(-walk.getBoundingClientRect().top / range()) * POSES));

  function play(name, to, rate) {
    const v = vids[name];
    playing = true;
    v.currentTime = 0;
    v.playbackRate = rate;
    let last = -1, dog;
    const done = () => { clearInterval(dog); v.onended = null; playing = false; pose = to; step(); };
    // watchdog: a decoder that stalls mid-clip (Chrome does at high rates) would freeze the walk, so finish the move
    const loaded = () => v.buffered.length && v.buffered.end(v.buffered.length - 1) >= v.duration - .05;   // still downloading is not a stall
    dog = setInterval(() => { if (!v.paused && v.currentTime === last && loaded()) { v.pause(); if (v.duration) v.currentTime = v.duration; done(); } last = v.currentTime; }, 700);
    // a refused play (interrupted load, power saver) jumps to the clip's last frame instead of stalling the walk
    const skip = () => { show(v); v.onloadedmetadata = () => { v.currentTime = v.duration; }; if (v.duration) v.currentTime = v.duration; done(); };
    // show it only once its first frame is up, so the old pose never blinks out
    v.play().then(() => show(v)).catch(() => v.play().then(() => show(v)).catch(skip));
    v.onended = done;
  }
  function step() {
    if (playing) return;
    const r = walk.getBoundingClientRect();
    if (r.top > innerHeight * .5 || r.bottom < 0) return;   // not on screen yet
    const want = zone();
    if (pose < 0 && want === 0) return play('intro', 0, 1);
    if (want === pose) return;
    // one pose away: play the move (~1.5 s). Further, or arriving from below: cut straight to the last move into the
    // wanted pose, so the camera never replays the poses in between, whichever way the page is scrolled
    const from = pose < 0 || Math.abs(want - pose) > 1 ? (want > pose ? want - 1 : want + 1) : pose;
    want > from ? play('m' + from, want, 1.5) : play('m' + want + 'r', want, 1.5);
  }

  // the hero's network links straight to a project's stop (pose n + 1)
  window.walkTo = n => {
    const y = walk.getBoundingClientRect().top + scrollY + range() * (n + 1.5) / POSES;
    window.lenis ? window.lenis.scrollTo(y) : scrollTo({ top: y, behavior: 'smooth' });
  };

  // dust in the lamp light, drifting up; it shifts a touch with the mouse for depth (the picture stays put)
  const dcv = walk.querySelector('#dust'), dg = dcv.getContext('2d');
  let dpr = 1;
  const size = () => { dpr = Math.min(devicePixelRatio, 2); dcv.width = dcv.clientWidth * dpr; dcv.height = dcv.clientHeight * dpr; };
  addEventListener('resize', size); size();
  const dust = Array.from({ length: 70 }, () => ({ x: Math.random(), y: Math.random(), r: .5 + Math.random() * 1.6, v: .00015 + Math.random() * .0004, z: .3 + Math.random() }));
  const mouse = { x: 0, y: 0, sx: 0, sy: 0 };
  addEventListener('pointermove', e => { mouse.x = e.clientX / innerWidth - .5; mouse.y = e.clientY / innerHeight - .5; });

  (function tick() {
    const r = walk.getBoundingClientRect();
    if (r.bottom > 0 && r.top < innerHeight) {
      step();
      mouse.sx += (mouse.x - mouse.sx) * .06; mouse.sy += (mouse.y - mouse.sy) * .06;
      dg.clearRect(0, 0, dcv.width, dcv.height);
      for (const p of dust) {
        p.y -= p.v; if (p.y < -.02) { p.y = 1.02; p.x = Math.random(); }
        const x = (p.x + mouse.sx * .02 * p.z) * dcv.width, y = (p.y + mouse.sy * .015 * p.z) * dcv.height;
        dg.fillStyle = `rgba(255,214,160,${.18 * p.z})`;
        dg.beginPath(); dg.arc(x, y, p.r * dpr, 0, 7); dg.fill();
      }
      // words appear once the camera has landed, and leave as soon as it moves off
      const rest = playing ? -2 : pose;
      intro.classList.toggle('on', rest === 0);
      outro.classList.toggle('on', rest === POSES - 1);   // the pool of light: what they just saw
      stops.forEach((el, n) => {
        const on = rest === n + 1, v = el.querySelector('video');
        el.classList.toggle('on', on);
        if (v && on && v.paused && !reduce) v.play().catch(() => {}); else if (v && !on && !v.paused) v.pause();   // the site plays only while its stop is up
      });
    }
    requestAnimationFrame(tick);
  })();
})();
