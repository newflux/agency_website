# Grades the lab pictures into the walk's look: dark room, warm lamp from above, site-red rim, film grain.
# python -I grade_lab.py <hero/img/work dir>
import sys
import numpy as np
from PIL import Image, ImageFilter

d = sys.argv[1].rstrip('/') + '/'
OUT = 900   # square: the band's tiles are square

def square(im):
    w, h = im.size; s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s)).resize((OUT, OUT), Image.LANCZOS)

def lamp(a, cx=.5, cy=.42, r=.62, floor=.08):
    # pool of light: 1 at the centre falling to `floor` at the edges
    y, x = np.mgrid[0:OUT, 0:OUT] / OUT
    d2 = np.sqrt((x - cx) ** 2 + ((y - cy) * 1.1) ** 2) / r
    return a * (floor + (1 - floor) * np.clip(1 - d2 ** 2, 0, 1)[..., None] ** 1.4)

def grain(a, amt=7):
    return a + np.random.default_rng(1).normal(0, amt, a.shape[:2])[..., None]

def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(d + name, quality=82)
    print(name)

# NLP: the script chart turned into cream glyphs glowing in the dark; the red transliteration stays red
im = Image.open(d + 'kharosthi.jpg').convert('RGB')
w, h = im.size
im = im.crop((int(w * .15), 0, int(w * .15) + h, h))        # a square on the glyphs, past the script names on the left
a = np.asarray(square(im)).astype(float)
ink = 1 - a.mean(2, keepdims=True) / 255                   # 0 paper .. 1 ink
red = np.clip((a[..., :1] - a[..., 1:2]) / 120, 0, 1)      # the reddish romanisation
cream, rd = np.array([255, 238, 214]), np.array([228, 34, 23])
base = np.array([10, 7, 6])
col = base + ink * ((1 - red) * cream + red * rd - base)
glow = np.asarray(Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))).astype(float)
save(grain(lamp(col + glow * .55, cy=.45, r=.7, floor=.18)), 'ai-nlp.jpg')

# Robotics: crush the room into the dark, warm key on the robot, red rim from the right
im = Image.open(d + 'yanam.jpg').convert('RGB')
w, h = im.size
# the whole robot, fitted to the square's width on the dark; the lamp's falloff blends the edges
im = im.resize((OUT, round(OUT * h / w)), Image.LANCZOS)
sq = Image.new('RGB', (OUT, OUT), (10, 7, 6))
fy, fx = np.mgrid[0:im.height, 0:im.width]
feather = np.minimum.reduce([fx, im.width - 1 - fx, fy, im.height - 1 - fy]) / 140   # 0 at the photo's edge, 1 inside
mask = Image.fromarray((np.clip(feather, 0, 1) ** 1.5 * 255).astype(np.uint8))
sq.paste(im, (0, (OUT - im.height) // 2 + 40), mask)                                 # the wall fades out instead of ending
a = np.asarray(sq).astype(float) / 255
a = a ** 1.6                                               # deeper shadows, keeps the bright parts
lum = a.mean(2, keepdims=True)
a = lum + (a - lum) * .5                                   # calmer colour (the yellow wheels shout)
a = a * np.array([1.08, .95, .82])                         # warm lamp
y, x = np.mgrid[0:OUT, 0:OUT] / OUT
rim = np.clip((x - .62) / .38, 0, 1)[..., None] ** 2 * lum * .9
a = a + rim * np.array([.9, .1, .06])
save(grain(lamp(a * 255, cx=.5, cy=.52, r=.6, floor=.05), amt=9), 'ai-robotics.jpg')

# PCB: the board on a cloth; the lamp keeps the board and its blue LEDs, the cloth sinks into the dark
im = Image.open(__file__.replace('grade_lab.py', 'capture/santosh/projects_Covers_5.jpeg')).convert('RGB')   # a project cover from the capture folder
a = np.asarray(square(im)).astype(float) / 255
a = a ** 1.45
lum = a.mean(2, keepdims=True)
a = lum + (a - lum) * .8
a = a * np.array([1.05, .97, .9])
y, x = np.mgrid[0:OUT, 0:OUT] / OUT
a = a + np.clip((x - .6) / .4, 0, 1)[..., None] ** 2 * lum * .7 * np.array([.9, .1, .06])
save(grain(lamp(a * 255, cx=.42, cy=.55, r=.62, floor=.06), amt=8), 'pcb.jpg')
