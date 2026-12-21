// Centred headline set as a pixel grid (cream squares); its tail breaks off and drifts into the network.
// On load the pixels fly in and assemble the words; the cursor dissolves whatever it passes over.
// Four registration marks frame it like a printed sheet.
const TYPE = (() => {
  const cv = document.getElementById('type'), g = cv.getContext('2d');
  const CREAM = '#fff4e8';
  let C = 7;
  const rand = s => () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
  let W, H, dpr, off, cells = [], strays = [], spec = null;

  function fitFont(o, font, text, maxW, maxH) {
    o.font = font(100);
    const s = Math.min(100 * maxW / o.measureText(text).width, maxH);
    o.font = font(s);
    return s;
  }

  function build() {
    dpr = Math.min(devicePixelRatio || 1, 2);
    W = cv.clientWidth; H = cv.clientHeight;
    C = 4; // a fine grid keeps the italic readable at any size
    cv.width = W * dpr; cv.height = H * dpr;
    off = document.createElement('canvas'); off.width = W; off.height = H;
    const o = off.getContext('2d');
    o.fillStyle = CREAM; o.textBaseline = 'alphabetic';
    const narrow = W < 760;
    // one family: Instrument Serif, upright then italic; small enough to leave room to breathe
    const [t1, t2] = ['Everything', 'compounds.'];
    o.letterSpacing = '-0.02em';
    const s1 = fitFont(o, s => `${s}px "Instrument Serif", serif`, t1, W * (narrow ? .9 : .64), H * .26);
    const w1 = o.measureText(t1).width, x1 = W / 2 - w1 / 2, y1 = H * .34;
    o.fillText(t1, x1, y1);
    o.letterSpacing = '0px';
    const s2 = fitFont(o, s => `italic ${s}px "Instrument Serif", serif`, t2, W * (narrow ? .9 : .6), H * .26);
    const w2 = o.measureText(t2).width, x2 = W / 2 - w2 / 2, y2 = y1 + s2 * .82;
    o.fillText(t2, x2, y2);
    spec = { top: y1 - s1 * .72, left: Math.min(x1, x2) - 40, right: Math.max(x1 + w1, x2 + w2) + 40, bottom: y2 + s2 * .25 };

    // sample the type into a cell grid; line 2 cells know how far along the word they are
    const d = o.getImageData(0, 0, W, H).data, r = rand(5);
    cells = []; strays = [];
    const top = y1 - s1, bot = y2 + s2 * .3;
    for (let y = Math.max(0, top | 0); y < Math.min(H - C, bot); y += C) for (let x = 0; x < W - C; x += C) {
      const a = d[((y + (C >> 1)) * W + x + (C >> 1)) * 4 + 3];
      let any = a > 0;
      for (let k = 0; k < C * C && !any; k += 3) any = d[((y + ((k / C) | 0)) * W + x + k % C) * 4 + 3] > 0;
      if (!any) continue;
      const line2 = y > y1 + s2 * .05;
      cells.push({ x, y, on: a > 120, p: line2 ? (x - x2) / w2 : -1, r: r(), sx: r() * W, sy: r() * H });
    }
    // the settled headline IS the pixel grid (user's pick): bake it once, tail thinning out,
    // so frames only redraw cells near the cursor
    o.clearRect(0, 0, W, H);
    for (const c of cells) {
      c.tail = c.p > .82 + c.r * .12;
      if (c.on && !(c.tail && c.r > .82)) o.fillRect(c.x, c.y, C - 1, C - 1);
    }
    const tail = cells.filter(c => c.on && c.p > .7);
    for (let i = 0; i < 50 && tail.length; i++) {
      const c = tail[(r() * tail.length) | 0], reach = Math.pow(r(), 1.8);
      strays.push({ x: c.x + reach * W * .2, y: c.y + (r() - .5) * reach * H * .5, s: r() < .15 ? 2 : 1, ph: r() * 6 });
    }
  }

  function marks(a) {
    const { top, left, right, bottom } = spec;
    g.globalAlpha = a * .6;
    g.strokeStyle = CREAM; g.fillStyle = CREAM; g.lineWidth = 1;
    // registration marks at the corners of the type block
    for (const [x, y] of [[left, top - 30], [right, top - 30], [left, bottom + 20], [right, bottom + 20]]) {
      g.beginPath(); g.arc(x, y, 6, 0, 7); g.moveTo(x - 11, y); g.lineTo(x + 11, y); g.moveTo(x, y - 11); g.lineTo(x, y + 11); g.stroke();
      g.beginPath(); g.arc(x, y, 2.5, 0, 7); g.fill();
    }
    g.globalAlpha = 1;
  }

  // the intro's pixels fly out of the network's nodes (points = their screen positions)
  function seed(points) {
    const r = rand(17);
    for (const c of cells) { const p = points[(r() * points.length) | 0]; c.sx = p[0]; c.sy = p[1]; }
  }

  // out: 0 = headline set, 1 = fully dissolved back into the nodes (scroll-driven)
  function frame(t, mx, my, reduce, out = 0) {
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    g.fillStyle = CREAM;
    if (!reduce && t < .3) return;
    if (out > 0) {
      if (out >= 1) return;
      g.globalAlpha = 1 - out;
      for (const c of cells) {
        if (!c.on) continue;
        const e = Math.min(1, out * (1 + c.r));
        g.fillRect(Math.round((c.x + (c.sx - c.x) * e) / C) * C, Math.round((c.y + (c.sy - c.y) * e) / C) * C, C - 1, C - 1);
      }
      g.globalAlpha = 1;
      return;
    }
    // intro: pixels fly in from across the screen and lock into the grid
    const ip = reduce ? 1 : Math.min(1, Math.max(0, (t - .3) / 1.8));
    if (ip < 1) {
      for (const c of cells) {
        if (!c.on) continue;
        const k = Math.min(1, Math.max(0, (ip - c.r * .35) / .65)), e = 1 - Math.pow(1 - k, 4);
        const x = Math.round((c.sx + (c.x - c.sx) * e) / C) * C, y = Math.round((c.sy + (c.y - c.sy) * e) / C) * C;
        g.fillRect(x, y, C - 1, C - 1);
      }
      return;
    }
    const settle = Math.min(1, (t - 2.1) / .6);
    g.globalAlpha = Math.max(0, settle);
    g.drawImage(off, 0, 0, W, H);
    g.globalAlpha = 1;
    const R = 120;
    for (const c of cells) {
      const dm = mx == null ? 1e9 : Math.hypot(c.x - mx, c.y - my);
      const tailCut = c.tail, hit = dm < R * (.55 + .45 * c.r);
      if (!hit && settle >= 1) continue;
      g.clearRect(c.x, c.y, C, C);
      if (!c.on || (tailCut && c.r > .82)) continue;
      let dx = 0, dy = 0;
      if (hit) { // push pixels away from the cursor, snapped to the grid
        const k = (1 - dm / R) * 3;
        dx = Math.round((c.x - mx) / (dm + 1) * k) * C; dy = Math.round((c.y - my) / (dm + 1) * k) * C;
      }
      g.fillRect(c.x + dx, c.y + dy, C - 1, C - 1);
    }
    for (const s of strays) {
      const x = Math.round((s.x + Math.sin(t * .4 + s.ph) * 10) / C) * C, y = Math.round(s.y / C) * C;
      g.fillRect(x, y, s.s * C - 1, s.s * C - 1);
    }
    marks(Math.min(1, (t - 2.3) / .8));
  }
  return { build, frame, seed };
})();
