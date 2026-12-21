// The studio's shipped projects, and the network tiles that show them.
// Every tile has its own screenshot and sits under the service that work belongs to.
const BG = (() => {
  const PROJECTS = [
    { name: 'Envisys', type: 'Company website', year: 2026 },
    { name: 'Madhwa Hrudayavaasa', type: 'Web platform', year: 2026 },
    { name: 'Matha App', type: 'Mobile application', year: 2026 },
    { name: 'Aura.exe', type: 'Applications · Windows, iOS, Android', year: 2026 },
    { name: 'Cogniwire', type: 'Brand & website', year: 2025 },
    { name: 'Rehave', type: '3D design · Cogniwire', year: 2026, lab: true },
    { name: 'Language AI', type: 'AI development', year: 2024, lab: true },
    { name: 'Robotics', type: 'AI development', year: 2025, lab: true },
  ];
  // [screenshot, project, service, related project]
  const TILES = [
    ['envisys-1', 0, 'Websites'], ['madhwa-1', 1, 'Websites'], ['cogniwire-1', 4, 'Websites'],
    ['cogniwire-2', 4, 'Branding'], ['envisys-2', 0, 'Branding'],
    ['matha-1', 2, 'Apps'], ['aura-4', 3, 'Apps'], ['matha-3', 2, 'Apps'],
    ['envisys-3', 0, 'Websites'], ['madhwa-2', 1, 'SEO'],
    ['cogniwire-3', 4, 'Ads'],
    ['madhwa-4', 1, 'Marketing'], ['cogniwire-4', 4, 'Marketing'],
    ['madhwa-3', 1, 'Content'], ['aura-2', 3, 'Content'],
    ['aura-1', 3, 'Strategy'],
    ['rehave', 5, 'Lab', 4], ['ai-nlp', 6, 'Lab'], ['ai-robotics', 7, 'Lab'],
  ];
  const imgs = TILES.map(([f]) => Object.assign(new Image(), { src: `img/work/thumb/${f}.jpg` }));   // 480px thumbs: the tiles draw at 240x160
  const ready = Promise.all(imgs.map(i => i.decode().catch(() => {})));
  const thumbs = [];
  function resize() {
    if (thumbs.length) return;
    for (const im of imgs) {
      // zoomed in a little on the centre (top for tall phone screens), so a tile shows one strong frame, not a whole page
      const t = document.createElement('canvas'); t.width = 240; t.height = 160;
      const tall = im.naturalHeight > im.naturalWidth, s = (Math.max(240 / im.naturalWidth, 160 / im.naturalHeight) || 1) * (tall ? 1 : 1.2);
      const g = t.getContext('2d'); g.imageSmoothingQuality = 'high';
      g.drawImage(im, (240 - im.naturalWidth * s) / 2, tall ? 0 : (160 - im.naturalHeight * s) / 2, im.naturalWidth * s, im.naturalHeight * s);
      thumbs.push(t);
    }
  }
  return { ready, resize, thumbs, projects: PROJECTS, tiles: TILES };
})();
