# Favicons from the seal logo: cleans the stray specks around it, crops to the seal, writes the tab icon (.ico),
# a 512 px PNG and the iOS home-screen icon (on the site's dark ground; iOS fills transparency with black).
# python -I favicon.py <logo.png> <hero dir>
import sys
from PIL import Image
src, hero = sys.argv[1], sys.argv[2].rstrip('/') + '/'
im = Image.open(src).convert('RGBA')
a = im.getchannel('A').point(lambda v: 0 if v < 60 else v)        # specks and noise in the background
im.putalpha(a)
im = im.crop(a.getbbox())
s = max(im.size); sq = Image.new('RGBA', (s, s)); sq.paste(im, ((s - im.width) // 2, (s - im.height) // 2)); im = sq
im.resize((512, 512), Image.LANCZOS).save(hero + 'icon.png', optimize=True)
# at tab size the cream fill washes the star out: deepen the lines before shrinking
from PIL import ImageEnhance
rgb = ImageEnhance.Color(ImageEnhance.Contrast(im.convert('RGB')).enhance(1.45)).enhance(1.05).convert('RGBA'); rgb.putalpha(im.getchannel('A'))
small = [rgb.resize((n, n), Image.LANCZOS) for n in (16, 32, 48)]
small[2].save(hero + 'favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=small[:2])
t = Image.new('RGBA', (180, 180), (7, 5, 4, 255)); t.alpha_composite(im.resize((150, 150), Image.LANCZOS), (15, 15))
t.convert('RGB').save(hero + 'apple-touch-icon.png', optimize=True)
print('favicon.ico, icon.png, apple-touch-icon.png')
