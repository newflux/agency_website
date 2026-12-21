// The puzzle: a headless Gandhara bust with a carved-stone 3x3 puzzle cube for a head, standing on the road of an
// endless hall of identical statues that keeps gliding past him.
// Every visit scrambles it with 3 fresh random moves. Scrolling undoes them one by one (3 scroll steps, solved).
// Visitors can drag a face to twist it, or drag anywhere else to spin the whole cube and see its back;
// scrolling on still solves whatever they did. Solved, it spins once; scroll on and the scene shatters like glass.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const sec = document.getElementById('cube');
const stage = sec.querySelector('.cube__stage'), cv = sec.querySelector('#cube3d'), glass = sec.querySelector('#glass');
const ui = { num: sec.querySelector('.cube__num') };
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2;
const BEAN = 0x081910;

// renderer, scene, camera
const renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true });
renderer.setClearColor(BEAN);
renderer.outputColorSpace = THREE.SRGBColorSpace;
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(BEAN, 14, 75); // the far end of the hall melts into the dark
const camera = new THREE.PerspectiveCamera(36, 1, .1, 120);
const loader = new THREE.TextureLoader();
const tex = src => new Promise(res => loader.load(src, t => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; res(t); }));

// red light behind the bust, same as the hero's glow
{
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  gr.addColorStop(0, 'rgba(228,34,23,.95)'); gr.addColorStop(.45, 'rgba(160,12,8,.5)'); gr.addColorStop(1, 'rgba(92,6,6,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const m = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: false }));
  m.position.set(0, 1, -4); scene.add(m);
}

// the hall: two rows of the same standing statue face each other across a road that runs to a vanishing point
// behind him. The hall glides toward us without end: each statue that passes the camera re-enters at the far end,
// hidden in the fog. It moves on its own, faster as you scroll, and spinning the cube walks it forward or back.
const HALL = { n: 30, gap: 4.2, x: 5.2, h: 10.5, floor: -4.2 };
const HALL_L = HALL.n * HALL.gap;
let walk = 0, hall = null;
const road = new THREE.Mesh(new THREE.PlaneGeometry(2 * HALL.x - 1.4, HALL_L), new THREE.MeshBasicMaterial({ color: 0x1d3328 }));
{ // joints across the road every statue, so it reads as paving moving under us
  const c = document.createElement('canvas'); c.width = 8; c.height = 64; const g = c.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, 8, 64); g.fillStyle = '#7d8a83'; g.fillRect(0, 0, 8, 3);
  const t = new THREE.CanvasTexture(c); t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, HALL.n);
  road.material.map = t;
}
road.rotation.x = -Math.PI / 2; scene.add(road);
tex('img/statue/side.webp').then(t => {
  const mat = new THREE.MeshBasicMaterial({ map: t, transparent: true, alphaTest: .35, side: THREE.DoubleSide, color: 0x767676 }); // dimmer than the bust, so he stays the subject
  hall = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), mat, HALL.n * 2);
  hall.frustumCulled = false; // instances move every frame, so a cached bounding sphere would be wrong
  hall.userData.w = HALL.h * t.image.width / t.image.height;
  scene.add(hall);
});
const dummy = new THREE.Object3D();
function placeHall() {
  const near = camera.position.z + 2, far = near - HALL_L, off = ((walk % HALL.gap) + HALL.gap) % HALL.gap;
  road.position.set(0, HALL.floor, near - HALL_L / 2);
  road.material.map.offset.y = -off / HALL.gap / HALL.n;
  if (!hall) return;
  for (let i = 0; i < HALL.n; i++) {
    const z = far + ((i * HALL.gap + walk) % HALL_L + HALL_L) % HALL_L;
    for (const side of [-1, 1]) { // left row faces right (the photo), right row is its mirror
      dummy.position.set(side * HALL.x, HALL.floor + HALL.h / 2, z);
      dummy.scale.set(hall.userData.w * -side, HALL.h, 1);
      dummy.updateMatrix(); hall.setMatrixAt(i * 2 + (side > 0), dummy.matrix);
    }
  }
  hall.instanceMatrix.needsUpdate = true;
}

// the bust: headless; the cube sits on its neck
const BUST_H = 7.6;
const bust = new THREE.Mesh(new THREE.PlaneGeometry(BUST_H * 713 / 1100, BUST_H), new THREE.MeshBasicMaterial({ transparent: true, alphaTest: .2 }));
tex('img/statue/bust.webp').then(t => { bust.material.map = t; bust.material.needsUpdate = true; });
const CUBE_Y = 1.35;
bust.position.set(0, CUBE_Y - (.5 - .275) * BUST_H, -.9); // the cube's centre sits 27.5% down the image, on the neck
scene.add(bust);

// the cube: 27 cubies of carved, weathered stone with chipped mineral-pigment stickers, lit so it turns in real light.
// Six clearly different pigments, so solved still reads at a glance from any side.
const cube = new THREE.Group();
cube.position.set(0, CUBE_Y, 0); cube.scale.setScalar(.7);
scene.add(cube);
const FACES = [ // normal, pigment (bone, ochre, cinnabar, terracotta, malachite, verdigris)
  { n: [0, 0, 1], c: 0xe6d8bc }, { n: [0, 0, -1], c: 0xd6a234 },
  { n: [1, 0, 0], c: 0xb3301c }, { n: [-1, 0, 0], c: 0xd2692a },
  { n: [0, 1, 0], c: 0x9dc46a }, { n: [0, -1, 0], c: 0x2e7a57 },
];
// stone texture: blotchy weathering (a tiny random grid scaled up smooth) times fine grain; stickers get worn,
// chipped edges cut out of a rounded square
function stone(hex, chipped) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const b = document.createElement('canvas'); b.width = b.height = 8; const bg = b.getContext('2d');
  for (let i = 0; i < 64; i++) { const l = 175 + Math.random() * 80 | 0; bg.fillStyle = `rgb(${l},${l},${l})`; bg.fillRect(i % 8, i >> 3, 1, 1); }
  g.fillStyle = '#' + hex.toString(16).padStart(6, '0'); g.fillRect(0, 0, 128, 128);
  g.globalCompositeOperation = 'multiply'; g.drawImage(b, 0, 0, 128, 128);
  const im = g.getImageData(0, 0, 128, 128), d = im.data;
  for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - .5) * 34; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
  g.putImageData(im, 0, 0);
  if (chipped) {
    g.globalCompositeOperation = 'destination-in'; g.beginPath(); g.roundRect(3, 3, 122, 122, 16); g.fill();
    g.globalCompositeOperation = 'destination-out';
    for (let i = 0; i < 14; i++) { // chips knocked out of the edges
      const t = Math.random() * 128, e = Math.random() * 4 | 0, r = 2 + Math.random() * 6;
      g.beginPath(); g.arc([t, 125, t, 3][e], [3, t, 125, t][e], r, 0, 7); g.fill(); // top, right, bottom, left edge
    }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}
const bodyTex = stone(0x4a3d33);
const bodyMat = new THREE.MeshStandardMaterial({ map: bodyTex, bumpMap: bodyTex, bumpScale: 2, roughness: .95 });
const bodyGeo = new RoundedBoxGeometry(.97, .97, .97, 2, .08), stickerGeo = new THREE.PlaneGeometry(.84, .84);
const stickerMats = FACES.map(f => { const t = stone(f.c, true); return new THREE.MeshStandardMaterial({ map: t, bumpMap: t, bumpScale: 1.5, roughness: .85, alphaTest: .5 }); });
// light only the cube (everything else is unlit photo): warm key from the front, red rim from the glow behind him
scene.add(new THREE.HemisphereLight(0xffe9d6, 0x2a0a06, 1.3));
{
  const key = new THREE.DirectionalLight(0xfff0dc, 2.6); key.position.set(-4, 6, 8); scene.add(key);
  const rim = new THREE.DirectionalLight(0xff3a1c, 4); rim.position.set(3, 2, -6); scene.add(rim);
}
const cubies = [], pickables = [];
for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) {
  const c = new THREE.Group(); c.position.set(x, y, z); c.userData.home = c.position.clone();
  const body = new THREE.Mesh(bodyGeo, bodyMat); c.add(body); pickables.push(body);
  FACES.forEach((f, i) => {
    if (x * f.n[0] + y * f.n[1] + z * f.n[2] !== 1) return; // only faces on the outside
    const s = new THREE.Mesh(stickerGeo, stickerMats[i]);
    s.position.set(...f.n.map(k => k * .487));
    if (f.n[0]) s.rotation.y = f.n[0] * Math.PI / 2; else if (f.n[2] === -1) s.rotation.y = Math.PI; else if (f.n[1]) s.rotation.x = -f.n[1] * Math.PI / 2;
    c.add(s); pickables.push(s);
  });
  c.traverse(o => { o.userData.cubie = c; });
  cube.add(c); cubies.push(c);
}
// how the whole cube is held: the visitor can spin it freely; it starts turned to show three faces
const hold = new THREE.Quaternion().setFromEuler(new THREE.Euler(.45, -.65, 0));
const spinV = { x: 0, y: 0 };

// moves: { axis, layer, dir }; a turn rotates one layer a quarter turn about its axis
const AX = { x: new THREE.Vector3(1, 0, 0), y: new THREE.Vector3(0, 1, 0), z: new THREE.Vector3(0, 0, 1) };
const inv = m => ({ ...m, dir: -m.dir });
const pivot = new THREE.Object3D(); cube.add(pivot);
const queue = []; let anim = null;
function apply(m, dur) {
  const layer = cubies.filter(c => Math.round(c.position[m.axis]) === m.layer);
  layer.forEach(c => pivot.attach(c));
  anim = { m, layer, t0: performance.now(), dur };
}
function settle() {
  const q = new THREE.Matrix4();
  anim.layer.forEach(c => {
    cube.attach(c);
    c.position.set(Math.round(c.position.x), Math.round(c.position.y), Math.round(c.position.z));
    q.makeRotationFromQuaternion(c.quaternion); q.elements = q.elements.map(Math.round); c.quaternion.setFromRotationMatrix(q);
  });
  pivot.rotation.set(0, 0, 0); anim = null;
}
const solved = () => cubies.every(c => c.position.equals(c.userData.home) && Math.abs(c.quaternion.w) > .999);

// a fresh 3-move scramble every visit: no layer twice in a row, no axis three times in a row
const history = [], redo = [];
{
  const axes = ['x', 'y', 'z'];
  while (history.length < 3) {
    const m = { axis: axes[(Math.random() * 3) | 0], layer: [-1, 1][(Math.random() * 2) | 0], dir: Math.random() < .5 ? 1 : -1 };
    const a = history.at(-1), b = history.at(-2);
    if (a && a.axis === m.axis && a.layer === m.layer) continue;
    if (a && b && a.axis === m.axis && b.axis === m.axis) continue;
    history.push(m); apply(m, 0); pivot.rotation[m.axis] = m.dir * Math.PI / 2; pivot.updateMatrixWorld(true); settle();
  }
}
console.assert(!solved(), 'scramble left the cube solved');

// scroll solves: from the base point, the remaining moves shrink in step with the solve window
let base = { s0: 0, n0: history.length };
const solveS = p => clamp((p - .1) / .6);

// pointer: drag a face to twist that layer; drag anywhere else to spin the whole cube
const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
let drag = null;
const toScreen = v => { const p = v.clone().project(camera); return new THREE.Vector2((p.x + 1) / 2 * cv.clientWidth, (1 - p.y) / 2 * cv.clientHeight); };
const hitAt = e => { ndc.set(e.offsetX / cv.clientWidth * 2 - 1, -(e.offsetY / cv.clientHeight) * 2 + 1); ray.setFromCamera(ndc, camera); return ray.intersectObjects(pickables, false)[0]; };
cv.addEventListener('pointerdown', e => {
  if (glassOn) return;
  const hit = hitAt(e);
  if (e.pointerType === 'touch' && !hit) return;   // on a phone, off the cube is for scrolling
  cv.setPointerCapture(e.pointerId); cv.style.cursor = 'grabbing';
  if (!hit) { drag = { spin: true, x: e.clientX, y: e.clientY }; return; }
  const nL = hit.face.normal.clone().transformDirection(hit.object.matrixWorld).applyQuaternion(cube.quaternion.clone().invert());
  const k = ['x', 'y', 'z'].reduce((a, b) => Math.abs(nL[b]) > Math.abs(nL[a]) ? b : a);
  drag = { x: e.clientX, y: e.clientY, k, p: cube.worldToLocal(hit.point.clone()), c: hit.object.userData.cubie };
});
cv.addEventListener('pointermove', e => {
  if (!drag) { cv.style.cursor = glassOn ? '' : 'grab'; return; }
  if (drag.spin) { // turn the cube about the screen's axes, like holding it in your hand
    spinV.y += (e.clientX - drag.x) * .008; spinV.x += (e.clientY - drag.y) * .008;
    drag.x = e.clientX; drag.y = e.clientY;
    return;
  }
  if (drag.done) return;
  const d = new THREE.Vector2(e.clientX - drag.x, e.clientY - drag.y);
  if (d.length() < 14) return;
  d.normalize();
  let best = null;
  for (const a of ['x', 'y', 'z']) {
    if (a === drag.k) continue;
    const t = AX[a].clone().cross(drag.p).normalize(); // where a +90° turn about `a` carries the grabbed point
    const s0 = toScreen(cube.localToWorld(drag.p.clone())), s1 = toScreen(cube.localToWorld(drag.p.clone().addScaledVector(t, .4)));
    const dot = s1.sub(s0).normalize().dot(d);
    if (!best || Math.abs(dot) > Math.abs(best.dot)) best = { a, dot };
  }
  const m = { axis: best.a, layer: Math.round(drag.c.position[best.a]), dir: Math.sign(best.dot) };
  history.push(m); redo.length = 0; queue.push({ m, dur: 220 });
  base = { s0: solveS(prog), n0: history.length }; // scrolling on from here solves what they did too
  drag.done = true;
});
const end = () => { if (drag?.spin) drag.release = true; drag = null; cv.style.cursor = 'grab'; };
cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
// a finger that starts on the cube holds the page still, so the drag twists a layer instead of scrolling
cv.addEventListener('touchstart', e => {
  if (glassOn || e.touches.length !== 1) return;
  const t = e.touches[0], b = cv.getBoundingClientRect();
  if (hitAt({ offsetX: t.clientX - b.left, offsetY: t.clientY - b.top })) e.preventDefault();
}, { passive: false });

// glass: the frame is snapshotted, cut into shards round the cube, and they fall away with scroll
const gg = glass.getContext('2d');
let glassOn = false, shards = null, snap = null, prog = 0;
function cutGlass() {
  const W = glass.width, H = glass.height, c = toScreen(cube.getWorldPosition(new THREE.Vector3())).multiplyScalar(W / cv.clientWidth);
  snap = document.createElement('canvas'); snap.width = W; snap.height = H; snap.getContext('2d').drawImage(cv, 0, 0, W, H);
  const rays = 14, rings = [0, .07, .17, .32, .55, 1.6].map(k => k * Math.max(W, H)), ang = [];
  for (let i = 0; i < rays; i++) ang.push((i + Math.random() * .6) / rays * Math.PI * 2);
  const pt = (i, j) => { const a = ang[i % rays], rr = rings[j] * (j ? .85 + Math.random() * .3 : 0); return [c.x + Math.cos(a) * rr, c.y + Math.sin(a) * rr]; };
  const grid = ang.map((_, i) => rings.map((_, j) => pt(i, j)));
  shards = [];
  for (let i = 0; i < rays; i++) for (let j = 0; j < rings.length - 1; j++) {
    const P = [grid[i][j], grid[(i + 1) % rays][j], grid[(i + 1) % rays][j + 1], grid[i][j + 1]];
    const cx = P.reduce((s, p) => s + p[0], 0) / 4, cy = P.reduce((s, p) => s + p[1], 0) / 4;
    const out = Math.atan2(cy - c.y, cx - c.x);
    // the shard's box inside the frame: each frame copies only this much of the snapshot, not the whole screen
    const xs = P.map(p => p[0]), ys = P.map(p => p[1]);
    const bx = Math.max(0, Math.floor(Math.min(...xs))), by = Math.max(0, Math.floor(Math.min(...ys)));
    const bw = Math.min(W, Math.ceil(Math.max(...xs))) - bx, bh = Math.min(H, Math.ceil(Math.max(...ys))) - by;
    if (bw <= 0 || bh <= 0) continue;              // outer-ring pieces that lie wholly off screen
    shards.push({ P, bx, by, bw, bh, cx, cy, vx: Math.cos(out) * (.2 + Math.random() * .3) * W, vy: (Math.sin(out) * .2 - .1 - Math.random() * .2) * H, spin: (Math.random() - .5) * 3, delay: j * .06 + Math.random() * .05 });
  }
}
function drawGlass(k) {
  const W = glass.width, H = glass.height;
  gg.clearRect(0, 0, W, H);
  for (const s of shards) {
    // the first moment only cracks; then the pieces go, inner rings first
    const t = clamp((k - .12 - s.delay) / (.88 - s.delay)), fall = t * t, a = 1 - clamp((t - .55) / .45);
    if (a <= 0) continue;                          // gone before the next section arrives
    gg.save();
    gg.globalAlpha = a;
    gg.translate(s.cx + s.vx * t, s.cy + s.vy * t + fall * H * 1.4); gg.rotate(s.spin * t); gg.translate(-s.cx, -s.cy);
    gg.beginPath(); s.P.forEach(([x, y], i) => i ? gg.lineTo(x, y) : gg.moveTo(x, y)); gg.closePath();
    gg.save(); gg.clip(); gg.drawImage(snap, s.bx, s.by, s.bw, s.bh, s.bx, s.by, s.bw, s.bh); gg.restore();
    gg.strokeStyle = `rgba(255,244,232,${.55 * (1 - t * .7)})`; gg.lineWidth = 1.2; gg.stroke(); // the cracks
    gg.restore();
  }
}

// sizing and the loop
let camZ = 14;
function resize() {
  const w = stage.clientWidth, h = stage.clientHeight, dpr = Math.min(devicePixelRatio || 1, 1.5);
  renderer.setPixelRatio(dpr); renderer.setSize(w, h, false);
  glass.width = w * dpr; glass.height = h * dpr;
  camera.aspect = w / h; camera.updateProjectionMatrix();
  camZ = w / h < 1 ? 18 : 14; // phones: step back so the cube and bust fit
  shards = null;
}
addEventListener('resize', resize); resize();

const mouse = { x: 0, y: 0, tx: 0, ty: 0 };
addEventListener('pointermove', e => { mouse.tx = e.clientX / innerWidth - .5; mouse.ty = e.clientY / innerHeight - .5; });
const qx = new THREE.Quaternion(), qy = new THREE.Quaternion();
let sLast = null, shown = '', wasDone = false, party = 0, lastT = performance.now();
// warm-up: shaders compiled and textures sent to the GPU before the cube is on screen, so its first frame costs nothing
// new. Done while the visitor rests within four screens (unseen), or a screen away if they never stop scrolling.
let lastScroll = 0, warmN = 0;
addEventListener('scroll', () => { lastScroll = performance.now(); }, { passive: true });
const sent = new Set();
function warm() {
  camera.position.set(0, 1.1, camZ); camera.lookAt(0, 1, 0); camera.updateMatrixWorld();
  if (hall) placeHall();
  renderer.compile(scene, camera);
  scene.traverse(o => { const t = o.material?.map; if (t?.image && !sent.has(t)) { renderer.initTexture(t); sent.add(t); } });
  renderer.render(scene, camera);
}
renderer.setAnimationLoop(now => {
  const r = sec.getBoundingClientRect();
  if (r.bottom < 0 || r.top > innerHeight) {
    const near = r.bottom > -innerHeight && (r.top < innerHeight * 2 || (r.top < innerHeight * 5 && now - lastScroll > 200));
    if (near && warmN++ % 30 === 0) warm();   // twice a second at most: textures still loading are caught on a later pass
    return;
  }
  const dt = Math.min(.05, (now - lastT) / 1000); lastT = now;
  prog = clamp(-r.top / (r.height - innerHeight));
  const s = solveS(prog);

  // the moves scroll asks for: undo toward solved going down, redo the scramble coming back up
  if (!anim && !queue.length) {
    const want = s <= base.s0 ? base.n0 : Math.ceil(base.n0 * (1 - (s - base.s0) / (1 - base.s0)));
    // a fast scroll mustn't outrun the solve: turns speed up when behind, and snap once the glass is near
    const dur = prog > .76 ? 0 : Math.abs(history.length - want) > 1 ? 150 : 380;
    if (history.length > want) { const m = history.pop(); redo.push(m); queue.push({ m: inv(m), dur }); }
    else if (history.length < want && redo.length) { const m = redo.pop(); history.push(m); queue.push({ m, dur }); }
  }
  if (!anim && queue.length) { const q = queue.shift(); apply(q.m, reduce ? 0 : q.dur); }
  if (anim) {
    const k = anim.dur && prog <= .76 ? clamp((now - anim.t0) / anim.dur) : 1;
    pivot.rotation[anim.m.axis] = anim.m.dir * Math.PI / 2 * ease(k);
    if (k >= 1) settle();
  }

  const done = !anim && !queue.length && solved(), left = done ? 0 : Math.max(1, history.length);
  if (left + String(done) !== shown) {
    shown = left + String(done);
    ui.num.textContent = String(left).padStart(2, '0');
    sec.classList.toggle('is-solved', done);
  }
  if (done && !wasDone && !reduce) party = 1; // solved: one celebratory turn
  wasDone = done;

  // the whole cube: spun by the visitor; it follows the pointer while held and coasts to a stop after
  qy.setFromAxisAngle(AX.y, spinV.y + party * dt * Math.PI * 2.2); qx.setFromAxisAngle(AX.x, spinV.x);
  // the hall walks on its own, faster while scrolling; spinning the cube walks it forward or back
  const sNow = s - (sLast ?? s); sLast = s;
  walk += (reduce ? 0 : dt * 1.1) + sNow * 60 + (spinV.y + party * dt * Math.PI * 2.2) * 4;
  hold.premultiply(qy).premultiply(qx);
  const coast = drag?.spin ? 0 : .9;
  spinV.x *= coast; spinV.y *= coast;
  party = Math.max(0, party - dt / .9);
  cube.quaternion.copy(hold);

  // camera: leans with the cursor for depth and pushes in as you scroll
  mouse.x += (mouse.tx - mouse.x) * .05; mouse.y += (mouse.ty - mouse.y) * .05;
  camera.position.set(mouse.x * 1.6, 1.1 - mouse.y * .8, camZ - s * 2);
  camera.lookAt(0, 1, 0); camera.updateMatrixWorld();
  placeHall();
  bust.lookAt(camera.position.x, bust.position.y, camera.position.z);

  // after the solve, the glass goes
  const k = clamp((prog - .8) / .18);
  sec.style.setProperty('--k', k.toFixed(3));
  if (k > 0 && done) {
    // (also after a resize mid-shatter, which throws the shards away: they are cut again)
    if (!glassOn || !shards) { renderer.render(scene, camera); if (!shards) cutGlass(); glassOn = true; cv.style.visibility = 'hidden'; sec.classList.add('is-glass'); }
    drawGlass(k);
    return;
  }
  if (glassOn) { glassOn = false; cv.style.visibility = ''; sec.classList.remove('is-glass'); gg.clearRect(0, 0, glass.width, glass.height); shards = null; }
  renderer.render(scene, camera);
});
