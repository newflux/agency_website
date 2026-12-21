# Grades the event photos for /about into the site's lamp-lit look: desaturated, warm, darker edges, grain.
# python -I grade_about.py <capture/santosh dir> <hero/img/about dir>
import sys
import numpy as np
from PIL import Image

src, out = sys.argv[1].rstrip('/') + '/', sys.argv[2].rstrip('/') + '/'
for f, name in [('projects_Covers_4.jpeg', 'exhibition.jpg'), ('projects_Covers_6.jpeg', 'workshop.jpg')]:
    a = np.asarray(Image.open(src + f).convert('RGB')).astype(float)
    h, w = a.shape[:2]
    g = a.mean(2, keepdims=True)
    a = g + (a - g) * .45                                   # pull the colour back
    a = 255 * (a / 255) ** 1.25 * np.array([1.06, .97, .86])  # darker mids, warm
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt(((x / w - .5)) ** 2 + ((y / h - .42) * 1.1) ** 2) / .75
    a *= (.25 + .75 * np.clip(1 - d ** 2, 0, 1) ** 1.2)[..., None]
    a += np.random.default_rng(2).normal(0, 6, (h, w))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out + name, quality=82)
    print(name)
