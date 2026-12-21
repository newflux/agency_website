// The network: the services, wired to each other the way real work crosses over, with the projects hanging off them.
// Intro: one pixel doubles (1→2→4…, V ∝ n² ticking) into the network, then seeds the pixel headline.
// Physics: springs pull each project to its service (Hooke), every node pushes the others away (Coulomb),
// and a slow wander keeps the whole thing breathing.
const cv = document.getElementById('net'), g = cv.getContext('2d');
const card = document.getElementById('card');
const CREAM = '#fff4e8', INK = '#081910', LIME = '#a9ed3d';
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const rng = s => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
const r = rng(11);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

// services and how many nodes each grows (counts are visual weight, not claims)
// where a click on the network goes: projects in bg.js order, then each service node
const PAGE_OF = ['/work/envisys/', '/work/madhwa-hrudayavaasa/', '/work/matha-app/', '/work/aura/', '/work/cogniwire/', '/lab/rehave/', '/lab/ai/', '/lab/ai/'];
const SERVICE_OF = { Websites: '/services/web-design/', Branding: '/services/branding/', Apps: '/services/app-development/', SEO: '/services/seo/', Ads: '/services/ads/',
  Marketing: '/services/social-media-video/', Content: '/services/social-media-video/', Strategy: '/services/idea-sessions/', Video: '/services/social-media-video/', Lab: '/lab/' };
const HUBS = [['Websites', 10], ['Branding', 8], ['Apps', 7], ['SEO', 8], ['Ads', 6], ['Marketing', 8], ['Content', 6], ['Strategy', 5], ['Video', 6], ['Lab', 5]];
// how the services feed each other: a site needs SEO to be found, ads need marketing to land, and so on
const LINKS = [['Websites', 'SEO'], ['Websites', 'Branding'], ['Websites', 'Apps'], ['Websites', 'Marketing'], ['SEO', 'Content'], ['SEO', 'Ads'],
  ['Ads', 'Marketing'], ['Marketing', 'Content'], ['Branding', 'Marketing'], ['Branding', 'Content'], ['Strategy', 'Websites'],
  ['Strategy', 'Marketing'], ['Strategy', 'Branding'], ['Apps', 'Ads'], ['Lab', 'Apps'], ['Lab', 'Strategy'],
  ['Video', 'Content'], ['Video', 'Ads'], ['Video', 'Marketing'], ['Video', 'Branding']];

const N = [], E = [];
const hubOf = name => N[HUBS.findIndex(h => h[0] === name)];
HUBS.forEach(([name, count], h) => {
  const a = h / HUBS.length * Math.PI * 2;
  N.push({ x: Math.cos(a) * 420, y: Math.sin(a) * 260, vx: 0, vy: 0, hub: true, name, count, h, f: 0, kr: r() });
});
for (const [a, b] of LINKS) E.push({ a: hubOf(a), b: hubOf(b), L: 360, kind: 'link' });
HUBS.forEach(([name, count], h) => {
  const hub = N[h], tiles = BG.tiles.map((t, i) => [t, i]).filter(([t]) => t[2] === name);
  for (let i = 0; i < count; i++) {
    const leaf = { x: hub.x + (r() - .5) * 90, y: hub.y + (r() - .5) * 90, vx: 0, vy: 0, h, f: 0, kr: r() };
    if (tiles[i]) Object.assign(leaf, { photo: tiles[i][1], proj: tiles[i][0][1], rel: tiles[i][0][3] });
    N.push(leaf);
    E.push({ a: hub, b: leaf, L: 45 + r() * 110 });
  }
});
// one project across several services: its tiles are chained together
const tilesN = N.filter(n => n.photo != null);
tilesN.forEach((n, i) => { const m = tilesN.slice(i + 1).find(o => o.proj === n.proj); if (m) E.push({ a: n, b: m, L: 300, kind: 'proj' }); });
// a lab project tied to shipped work (Rehave is Cogniwire's headset)
for (const n of tilesN) if (n.rel != null) E.push({ a: n, b: tilesN.find(o => o.proj === n.rel), L: 300, kind: 'proj' });

let mouse = null, alpha = 1, avoid = null, hoverN = null, grab = null, clockT = 0;
function tick(k) {
  for (let i = 0; i < N.length; i++) {
    const a = N[i];
    for (let j = i + 1; j < N.length; j++) {
      const b = N[j], dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy + .01;
      if (d2 > 120000) continue;
      const d = Math.sqrt(d2), f = (a.hub && b.hub ? 9000 : a.hub || b.hub ? 1400 : 500) / d2 * k;
      a.vx -= dx / d * f; a.vy -= dy / d * f; b.vx += dx / d * f; b.vy += dy / d * f;
    }
  }
  for (const e of E) {
    const dx = e.b.x - e.a.x, dy = e.b.y - e.a.y, d = Math.hypot(dx, dy) || 1;
    const f = (d - e.L) * (e.kind === 'link' ? .006 : e.kind === 'proj' ? .002 : .04) * k;
    e.a.vx += dx / d * f * (e.a.hub ? .2 : 1); e.a.vy += dy / d * f * (e.a.hub ? .2 : 1);
    e.b.vx -= dx / d * f; e.b.vy -= dy / d * f;
  }
  for (const n of N) {
    // the node under the cursor holds still, so it is easy to catch
    if (n === hoverN || (grab && n === grab.n)) { n.vx = n.vy = 0; continue; }
    // gravity is wider than tall so the graph spreads across a landscape screen
    if (!(avoid && n.hub)) { n.vx -= n.x * .0011 * k; n.vy -= n.y * .0022 * k; }
    // wander: every node drifts on its own slow orbit, so the network is never still
    n.vx += Math.sin(clockT * .5 + n.kr * 40) * .06; n.vy += Math.cos(clockT * .41 + n.kr * 31) * .06;
    if (avoid && n.hub) { // services sit evenly on a ring around the headline, so the graph frames the words
      const ang = (n.h + .5) / HUBS.length * Math.PI * 2;
      n.vx += (avoid.x + Math.cos(ang) * avoid.rx * .78 - n.x) * .05 * k; n.vy += (avoid.y + Math.sin(ang) * avoid.ry * 1.08 - n.y) * .05 * k;
    }
    if (avoid && (n.hub || n.photo != null)) { // hubs and project tiles keep clear of the headline
      const dx = (n.x - avoid.x) / avoid.rx, dy = (n.y - avoid.y) / avoid.ry, d = Math.hypot(dx, dy) + .01;
      if (d < 1) { n.vx += dx / d * (1 - d) * 14 * k; n.vy += dy / d * (1 - d) * 14 * k; }
    }
    if (mouse && !hoverN) { // the cursor parts the network
      const dx = n.x - mouse.x, dy = n.y - mouse.y, d2 = dx * dx + dy * dy;
      if (d2 < 3600) { const f = (1 - d2 / 3600) * 1.2; n.vx += dx / Math.sqrt(d2 + 1) * f; n.vy += dy / Math.sqrt(d2 + 1) * f; }
    }
    n.vx *= .82; n.vy *= .82; n.x += n.vx; n.y += n.vy;
  }
}
for (let i = 0; i < 500; i++) tick(1);

// camera: fixed to the screen; the graph sits in the upper part, above the sculptures
let W, H, dpr;
const cam = { x: 0, y: 0, s: 1 }, CY = .38; // screen height fraction where the graph and headline centre
const toScreen = n => [(n.x - cam.x) * cam.s + W / 2, (n.y - cam.y) * cam.s + H / 2];
const toWorld = (x, y) => ({ x: (x - W / 2) / cam.s + cam.x, y: (y - H / 2) / cam.s + cam.y });
function resize() {
  dpr = Math.min(devicePixelRatio || 1, 2);
  W = cv.clientWidth; H = cv.clientHeight;
  cv.width = W * dpr; cv.height = H * dpr;
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const n of N) { x0 = Math.min(x0, n.x); x1 = Math.max(x1, n.x); y0 = Math.min(y0, n.y); y1 = Math.max(y1, n.y); }
  const s = Math.min((W < 760 ? W - 40 : W * .68) / (x1 - x0), (H * .6) / (y1 - y0));
  Object.assign(cam, { x: (x0 + x1) / 2, y: (y0 + y1) / 2 + H * (.5 - CY) / s, s });
  const c = toWorld(W / 2, H * CY), first = !avoid;
  avoid = { x: c.x, y: c.y, rx: W * .42 / s, ry: H * .26 / s };
  if (first) for (let i = 0; i < 300; i++) tick(1);
  BG.resize(); TYPE.build();
}
// nodes near the headline step back so the type stays readable
const quiet = (x, y) => { const d = Math.hypot((x - W / 2) / (W * .38), (y - H * CY) / (H * .25)); return d < 1 ? .3 + .7 * d * d : 1; };

// interaction
let hover = null, hoverLeaf = null, sx = null, sy = null;
function pick(mx, my) {
  let best = null, bd = 1e9;
  for (const n of N) {
    if (n.dx == null) continue;
    // generous, magnetic hit areas: you catch the nearest node within reach
    const d = Math.hypot(n.dx - mx, n.dy - my), lim = n.hub ? 50 : n.photo != null ? 46 : 30;
    if (d < lim && d < bd) { best = n; bd = d; }
  }
  return best;
}
function point(e) { sx = e.offsetX; sy = e.offsetY; mouse = toWorld(sx, sy); }
cv.addEventListener('pointermove', e => {
  point(e);
  if (grab) { // pull a node; springs drag its neighbours along
    grab.n.x = mouse.x; grab.n.y = mouse.y; grab.moved ||= Math.hypot(sx - grab.x, sy - grab.y) > 4; alpha = Math.max(alpha, .5);
    return;
  }
  hoverN = pick(sx, sy);
  hover = hoverN ? N[hoverN.h] : null;
  hoverLeaf = hoverN && hoverN.photo != null ? hoverN : null;
  cv.style.cursor = hoverN ? 'grab' : '';
  if (hoverLeaf) {
    const p = BG.projects[hoverLeaf.proj];
    card.innerHTML = `<b>${p.name}</b><br>${HUBS[hoverLeaf.h][0]} · ${p.year}<br>Click to see it`;
    card.style.transform = `translate(${sx + 18}px,${sy + 18}px)`;
  }
  else if (hoverN) {
    card.innerHTML = `<b>${HUBS[hoverN.h][0]}</b><br>Click to open`;
    card.style.transform = `translate(${sx + 18}px,${sy + 18}px)`;
  }
  card.style.opacity = hoverN ? 1 : 0;
});
cv.addEventListener('pointerleave', () => { if (!grab) { mouse = hover = hoverN = hoverLeaf = sx = sy = null; card.style.opacity = 0; } });
cv.addEventListener('pointerdown', e => {
  point(e);
  const n = pick(sx, sy);
  if (!n) return;
  grab = { n, moved: false, x: sx, y: sy }; cv.setPointerCapture(e.pointerId); cv.style.cursor = 'grabbing';
});
cv.addEventListener('pointerup', () => {
  if (grab && !grab.moved) { // a click opens a project, or pins a service
    // a project tile opens its page; a service node opens that service
    location.href = grab.n.photo != null ? PAGE_OF[grab.n.proj] : SERVICE_OF[HUBS[grab.n.h][0]];
  }
  grab = null; cv.style.cursor = '';
});

const stats = document.getElementById('stats'), clock = document.getElementById('clock');
let t0 = null, lastVis = -1, seeded = false;

function frame(now) {
  if (t0 == null) t0 = now;
  const t = (now - t0) / 1000;
  clockT = t;
  const d = new Date();
  clock.textContent = `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
  // scroll, in screen heights: the cream dome has covered the stage by 1.6
  const v = scrollY / innerHeight;
  if (v > 1.7) { requestAnimationFrame(frame); return; }
  if (!reduce) { alpha = Math.max(.12, alpha * .995); tick(alpha); }
  const out = clamp((v - .1) / .6), hl = 1 - out;
  cv.style.opacity = 1 - clamp((v - .35) / .35); // the vine takes over from the network

  // intro: nodes are revealed by doubling; each new node splits off its parent
  const vis = reduce ? N.length : t < .3 ? 0 : Math.min(N.length, 2 ** Math.floor((t - .3) / .2));
  N.forEach((n, i) => {
    if (i >= vis || n.dx != null) return;
    const p = i ? N[(i - 1) >> 1] : { dx: W / 2, dy: H * CY };
    n.dx = p.dx; n.dy = p.dy;
  });
  if (vis !== lastVis) { lastVis = vis; stats.textContent = `n = ${vis} · V ≈ ${(vis * vis).toLocaleString('en')}`; }
  if (!seeded && (reduce || t > 1.9)) { seeded = true; TYPE.seed(N.map(n => [n.dx, n.dy])); }

  for (const n of N) {
    if (n.dx == null) continue;
    const [px, py] = toScreen(n), k = reduce || (grab && grab.n === n) ? 1 : t < 2.5 ? .12 : .3;
    n.dx += (px - n.dx) * k; n.dy += (py - n.dy) * k;
  }

  // focus: a service lights up its own projects and the services it feeds
  const focus = hover;
  const near = focus ? new Set(E.filter(e => e.kind === 'link' && (e.a === focus || e.b === focus)).map(e => e.a === focus ? e.b : e.a)) : null;
  for (const n of N) n.f += ((focus && (n.h === focus.h || (n.hub && near.has(n))) ? 1 : 0) - n.f) * .12;

  TYPE.frame(t - 1.6, sx, sy, reduce, out);

  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, W, H);
  const q0 = (x, y) => 1 - hl + hl * quiet(x, y);

  for (const e of E) {
    if (e.a.dx == null || e.b.dx == null) continue;
    const ax = e.a.dx, ay = e.a.dy, bx = e.b.dx, by = e.b.dy, q = q0((ax + bx) / 2, (ay + by) / 2);
    const f = e.kind ? Math.min(e.a.f, e.b.f) : e.b.f;
    g.setLineDash(e.kind === 'proj' ? [3, 5] : []);
    if (e.kind === 'link') { g.strokeStyle = f > .02 ? `rgba(169,237,61,${.35 + .65 * f})` : `rgba(255,244,232,${(focus ? .12 : .42) * q})`; g.lineWidth = 1 + f; }
    else if (e.kind === 'proj') { g.strokeStyle = `rgba(169,237,61,${(focus ? .1 : .35) * q})`; g.lineWidth = 1; }
    else { g.strokeStyle = f > .02 ? `rgba(169,237,61,${.3 + .7 * f})` : `rgba(255,244,232,${(focus ? .08 : .26) * q})`; g.lineWidth = .8 + f; }
    g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
    // signals: some always travel between services, all of a focused service's do
    if (!reduce && e.kind !== 'proj' && (f > .5 || (e.kind === 'link' && !focus) || (!e.kind && e.b.kr < .08))) {
      const p = (t * (.15 + (e.b.kr + e.a.kr) * .2) + e.b.kr * 7) % 1;
      g.fillStyle = LIME; g.fillRect(ax + (bx - ax) * p - 2.5, ay + (by - ay) * p - 2.5, 5, 5);
    }
  }
  g.setLineDash([]);

  for (const n of N) {
    if (n.dx == null || n.hub) continue;
    const x = n.dx, y = n.dy;
    g.globalAlpha = Math.max(n.f, q0(x, y));
    if (n.photo != null) {
      const s = 1 + n.f * .25 + (n === hoverLeaf ? 1.3 : 0), k = W < 760 ? .7 : 1, w = 46 * s * k, h = 30 * s * k;   // smaller tiles on phones, so the headline stays readable
      g.fillStyle = n === hoverLeaf || n.f > .5 ? LIME : CREAM; g.fillRect(x - w / 2 - 2, y - h / 2 - 2, w + 4, h + 4);
      if (BG.thumbs[n.photo]) g.drawImage(BG.thumbs[n.photo], x - w / 2, y - h / 2, w, h);
    } else {
      const s = 4 + n.f * 3;
      g.fillStyle = n.f > .5 ? LIME : CREAM; g.fillRect(x - s / 2, y - s / 2, s, s);
      if (n === hoverN) { g.strokeStyle = LIME; g.lineWidth = 1; g.strokeRect(x - 10, y - 10, 20, 20); }
    }
  }
  g.globalAlpha = 1;

  // hubs: labels; the focused one becomes a serif headline
  for (const n of N) {
    if (!n.hub || n.dx == null) continue;
    const x = n.dx, y = n.dy, f = n.f, main = focus === n;
    g.globalAlpha = Math.max(f, q0(x, y));
    g.fillStyle = f > .5 ? LIME : CREAM;
    g.fillRect(x - 5, y - 5, 10, 10);
    const big = main && f > .3, size = big ? 15 + 18 * f : 12;
    g.font = big ? `italic ${size * 1.4}px "Instrument Serif"` : `600 ${size}px "Instrument Sans"`;
    const label = big ? n.name : n.name.toUpperCase(), lw = g.measureText(label).width;
    if (big) { g.fillStyle = LIME; g.fillRect(x + 14, y - 10 - size * 1.15, lw + 14, size * 1.5); g.fillStyle = INK; }
    g.fillText(label, x + 20, y - 10 - (big ? size * .12 : 0));
  }
  g.globalAlpha = 1;
  requestAnimationFrame(frame);
}

addEventListener('resize', resize);
Promise.all([BG.ready, document.fonts.load('100px "Instrument Serif"'), document.fonts.load('italic 100px "Instrument Serif"'), document.fonts.load('600 13px "Instrument Sans"')])
  .then(() => { resize(); requestAnimationFrame(frame); });
