# Rehave, shown only in close-up: tight crops of our renders that read as "worn on the head" without giving away
# the headset's overall form. Lamp-lit grade to match the site. Also writes the film's wide crops.
# python -I grade_rehave.py <renders/stills dir> <hero dir> <scratch dir for the film crops>
import sys, os
import numpy as np
from PIL import Image

src, hero, scratch = (a.rstrip('/') + '/' for a in sys.argv[1:4])

def grade(im, cx=.5, cy=.42):
    W, H = im.size; a = np.asarray(im, dtype=np.float32) / 255
    a = np.clip((a - .5) * 1.25 + .47, 0, 1) ** 1.35            # contrast, deeper shadows
    a = a * np.array([1.0, .95, .86])                            # light warmth
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt((x / W - cx) ** 2 + ((y / H - cy) * 1.1) ** 2) / .75
    a = a * (.06 + .94 * np.clip(1 - d ** 2, 0, 1)[..., None] ** 1.6) * 255
    a += np.random.default_rng(1).normal(0, 6, (H, W))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def cut(still, box, size, out, c=(.5, .42), **kw):
    im = Image.open(src + still).convert('RGB').crop(box).resize(size, Image.LANCZOS)
    grade(im, *c).save(out, **kw); print(os.path.basename(out))

R = hero + 'img/rehave/'
cut('close_crown.png', (150, 420, 1830, 1365), (1920, 1080), R + 'arc.webp', (.55, .45), quality=82)   # the band over the crown
cut('hero_profile.png', (900, 120, 1650, 682), (1600, 1200), R + 'bar.webp', quality=82)             # top bar, pins on the head
cut('close_seal.png', (1250, 420, 2050, 1020), (1600, 1200), R + 'seal.webp', (.35, .5), quality=82)  # a slice of the seal
cut('hero_profile.png', (300, 450, 1600, 1181), (1920, 1080), R + 'temple.webp', (.45, .35), quality=82)  # band at the temple
cut('hero_profile.png', (100, 320, 1650, 1353), (1080, 720), hero + 'img/work/rehave.jpg', (.5, .45), quality=82)  # band tile + hero node: the band at the temple reads as worn
# the film's frames (2.4:1), pushed in slowly by reels.py
cut('close_crown.png', (150, 560, 1830, 1260), (2400, 1000), scratch + 'film-arc.png', (.55, .45))
cut('hero_profile.png', (450, 560, 1450, 977), (2400, 1000), scratch + 'film-temple.png', (.45, .35))
cut('close_seal.png', (1150, 480, 2350, 980), (2400, 1000), scratch + 'film-seal.png', (.35, .5))
