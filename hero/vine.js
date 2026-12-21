// The hand-over from the hero: a vine that compounds. Stems climb from between the heads and hang from the top
// corners; every stem splits as it grows (1 → 2 → 4 …), puts out leaves and tendrils, and the flame lilies and
// butterfly pea cut from 19th-century botanical plates (img/flora, graded like the heads, some with white petals so
// they stand off the red) open where stems arrive, with jasmine florets along the way.
// Growth follows scroll and the canvas only redraws when the growth changes, so scrolling stays smooth.
// The same grower draws the pale vines either side of the puzzle cube, on a fresh random path every visit.
(() => {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const FLORA = ['gloriosa-lih-0', 'gloriosa-lih-0', 'clitoria-blanco2-0', 'gloriosa-lih-0-white'].map(f => Object.assign(new Image(), { src: `img/flora/${f}.webp` }));
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));

  // o: colors, seed, roots(stem, r, W, H) plants the first stems, pick(depth, r) chooses a flower plate,
  // growth() gives 0..1, active() says whether to draw at all; optional depth (how many times stems split, 3) and
  // bloom (flower size, 1)
  function growVine(cv, o) {
  const g = cv.getContext('2d');
  const { STEM, STEM_LIT, LEAF, VEIN, PETAL } = o.colors;
  let W, H, dpr, stems = [], blooms = [];

  function build() {
    dpr = Math.min(devicePixelRatio || 1, 1.5);
    W = cv.clientWidth; H = cv.clientHeight;
    cv.width = W * dpr; cv.height = H * dpr;
    let seed = o.seed;
    const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    stems = []; blooms = [];
    const u = H / 100, step = 1.1 * u;
    // a stem: a noisy walk that keeps leaning toward `bias`; t = when each point is reached (0..1 of the growth)
    function stem(x, y, ang, n, depth, t0, bias) {
      const pts = [], dur = .34 - depth * .04;
      let wob = r() * 6;
      for (let i = 0; i <= n; i++) {
        pts.push({ x, y, t: t0 + i / n * dur, a: ang });
        wob += .35;
        ang += Math.sin(wob) * .09 + (bias - ang) * .05;
        x += Math.cos(ang) * step; y += Math.sin(ang) * step;
      }
      const s = { pts, depth, w: Math.max(1.2, (4.2 - depth * 1.1) * u / 7.3) };
      stems.push(s);
      for (let i = 3; i < n - 2; i++) {
        const p = pts[i];
        // compounding: deeper stems still split, so the count keeps doubling
        if (depth < (o.depth ?? 3) && i % 9 === 4 && r() < .62) {
          const side = r() < .5 ? -1 : 1;
          stem(p.x, p.y, p.a + side * (.55 + r() * .5), Math.round(n * (.55 + r() * .2)), depth + 1, p.t, bias + side * .5);
        }
        if (i % 12 === 5 && depth > 0) blooms.push({ kind: 'jas', x: p.x, y: p.y, a: r() * 6, s: (.55 + r() * .35) * u, t: p.t, s0: s, i });
        if (i % 4 === 0) blooms.push({ kind: 'leaf', x: p.x, y: p.y, a: p.a + (i % 6 ? 1 : -1) * (.8 + r() * .5), s: (1.6 + r() * 1.4) * u, t: p.t, s0: s, i });
      }
      const tip = pts[n];
      if (depth >= 1 && r() < .7) blooms.push({ kind: 'flower', img: o.pick(depth, r), x: tip.x, y: tip.y, a: tip.a + Math.PI / 2, s: (depth === 1 ? 15 : 9) * u * (.8 + r() * .5) * (o.bloom ?? 1), t: tip.t, flip: r() < .5, s0: s, i: n });
      else blooms.push({ kind: 'curl', x: tip.x, y: tip.y, a: tip.a, s: 1.8 * u, dir: r() < .5 ? -1 : 1, t: tip.t, s0: s, i: n });
    }
    o.roots(stem, r, W, H);
    const order = { leaf: 0, jas: 1, curl: 1, flower: 2 };
    blooms.sort((a, b) => order[a.kind] - order[b.kind]); // flowers on top
    last = -1;
  }

  // jasmine: five small white petals and a red eye
  function jas(b, k) {
    const R = b.s * (1 - (1 - k) ** 2);
    g.save(); g.translate(b.x, b.y); g.rotate(b.a);
    g.fillStyle = PETAL;
    for (let j = 0; j < 5; j++) { g.rotate(Math.PI * .4); g.beginPath(); g.ellipse(R * .9, 0, R * .9, R * .42, 0, 0, Math.PI * 2); g.fill(); }
    g.fillStyle = VEIN; g.beginPath(); g.arc(0, 0, R * .28, 0, Math.PI * 2); g.fill();
    g.restore();
  }

  function leaf(b, k, dx) {
    const L = b.s * k;
    g.save(); g.translate(b.x + dx, b.y); g.rotate(b.a);
    g.beginPath(); g.moveTo(0, 0);
    g.quadraticCurveTo(L * .5, -L * .42, L * 1.25, 0); g.quadraticCurveTo(L * .5, L * .42, 0, 0);
    g.fillStyle = LEAF; g.fill();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(L * 1.1, 0); g.strokeStyle = VEIN; g.globalAlpha *= .55; g.lineWidth = .8; g.stroke();
    g.restore();
  }
  function curl(b, k, dx) {
    g.save(); g.translate(b.x + dx, b.y); g.rotate(b.a);
    g.beginPath();
    for (let j = 0; j <= 40 * k; j++) { const th = j / 40 * Math.PI * 3.2, rr = b.s * (1 - j / 48); g.lineTo(Math.sin(th) * rr, b.dir * (rr - Math.cos(th) * rr)); }
    g.strokeStyle = STEM; g.lineWidth = 1.2; g.stroke();
    g.restore();
  }
  function flower(b, k, dx) {
    const im = FLORA[b.img];
    if (!im.complete || !im.naturalWidth) return;
    const e = 1 - (1 - k) ** 3, s = b.s * e, w = s * im.naturalWidth / Math.max(im.naturalWidth, im.naturalHeight), h = s * im.naturalHeight / Math.max(im.naturalWidth, im.naturalHeight);
    g.save(); g.translate(b.x + dx, b.y); g.rotate(b.a * .25 + (1 - e) * .6); g.scale(b.flip ? -1 : 1, 1);
    g.drawImage(im, -w / 2, -h * .5, w, h);
    g.restore();
  }

  let last = -1;
  function draw(G) {
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    if (G <= 0) return;
    g.lineCap = 'round'; g.lineJoin = 'round';
    for (const s of stems) {
      const P = s.pts;
      if (P[0].t > G) continue;
      // tapered stroke in chunks of 8 points (one path each), drawn twice: a dark body and a thin lit edge
      for (const [col, wk, off] of [[STEM, 1, 0], [STEM_LIT, .35, -.3]]) {
        g.strokeStyle = col;
        for (let c = 0; c < P.length - 1 && P[c].t <= G; c += 8) {
          g.lineWidth = Math.max(.6, s.w * wk * (1 - c / P.length * .75));
          g.beginPath(); g.moveTo(P[c].x + off * s.w, P[c].y);
          for (let i = c + 1; i <= c + 8 && i < P.length && P[i].t <= G; i++) g.lineTo(P[i].x + off * s.w, P[i].y);
          g.stroke();
        }
      }
    }
    for (const b of blooms) {
      const k = clamp((G - b.t) / (b.kind === 'flower' ? .12 : .05));
      if (k <= 0) continue;
      if (b.kind === 'leaf') leaf(b, k, 0); else if (b.kind === 'curl') curl(b, k, 0); else if (b.kind === 'jas') jas(b, k); else flower(b, k, 0);
    }
  }

  addEventListener('resize', build); build();
  FLORA.forEach(im => im.decode().then(() => { last = -1; }).catch(() => {}));
  (function frame() {
    const G = Math.round(o.growth() * 1000) / 1000;
    if (o.active() && G !== last) { draw(G); last = G; }
    requestAnimationFrame(frame);
  })();
  }

  // the hero: dark stems, red veins, white petals so they stand off the red light.
  // Flower plates: 0 red lily · 2 butterfly pea · 3 white lily (slot 1 unused: that plate's paper edge shows as a box)
  growVine(document.getElementById('vine'), {
    seed: 23,
    colors: { STEM: '#0a2419', STEM_LIT: '#1f5a41', LEAF: '#0f3a2a', VEIN: '#e42217', PETAL: '#fff8ef' },
    pick: (depth, r) => depth === 1 ? [0, 3, 3][(r() * 3) | 0] : r() < .5 ? 2 : 3,
    // climbers rise from the gaps between the heads; two more hang from the top corners and frame the headline
    roots(stem, r, W, H) {
      for (const fx of [.08, .23, .42, .6, .77, .93]) stem(fx * W, H * 1.02, -Math.PI / 2 + (r() - .5) * .4, Math.round(48 + r() * 18), 0, r() * .12, -Math.PI / 2);
      stem(-.01 * W, H * .02, .5, 52, 0, .05, Math.PI * .42);
      stem(1.01 * W, H * .04, Math.PI - .5, 52, 0, .08, Math.PI * .58);
    },
    // grows over the first screen of scroll; the cream dome of the next section rises over it from ~0.7
    growth: () => { const v = scrollY / innerHeight; return reduce ? (v > .1 ? 1 : 0) : clamp((v - .06) / .8); },
    active: () => scrollY / innerHeight < 1.7,
  });

  // the puzzle cube: pale stems and white flowers climbing in from both edges, framing the dark hall with light.
  // A new seed every visit, so the vines never grow the same way twice. They grow as the section arrives.
  const cubeSec = document.getElementById('cube'), cubeVine = document.getElementById('cubeVine');
  if (cubeSec && cubeVine) growVine(cubeVine, {
    seed: 1 + Math.floor(Math.random() * 2e9),
    colors: { STEM: '#b9b0a0', STEM_LIT: '#fff8ef', LEAF: 'rgba(236,228,212,.5)', VEIN: '#e42217', PETAL: '#fff8ef' },
    pick: (depth, r) => r() < .75 ? 3 : 2,
    depth: 1, bloom: .55,
    // a few stems only, kept to the edges, so the hall stays dark and open in the middle
    roots(stem, r, W, H) {
      for (const side of [-1, 1]) {
        const x0 = side < 0 ? -.005 * W : 1.005 * W, up = -Math.PI / 2 - side * .1;
        stem(x0, H * (1.02 - r() * .05), up, Math.round(30 + r() * 14), 0, r() * .1, up - side * .05); // a climber hugging the edge
        const down = side < 0 ? .9 : Math.PI - .9;
        stem(x0, H * (.02 + r() * .08), down, Math.round(26 + r() * 12), 0, .05 + r() * .1, side < 0 ? Math.PI * .47 : Math.PI * .53); // and one hanging from the corner
      }
    },
    growth: () => { const r = cubeSec.getBoundingClientRect(); return reduce ? 1 : clamp((innerHeight - r.top) / (innerHeight * 1.8)); },
    active: () => { const r = cubeSec.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight; },
  });
})();
