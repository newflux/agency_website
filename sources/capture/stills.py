# Walks a live site like a reader and takes a sharp 2x still of each screen it rests on, for the case pages.
# python -I stills.py <url> <out dir> [--shots 40] [--step 700] [--wait 4]
import argparse, os, re
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('url'); ap.add_argument('out')
ap.add_argument('--shots', type=int, default=40); ap.add_argument('--step', type=float, default=700)
ap.add_argument('--wait', type=float, default=4)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', args=['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11'])
    pg = b.new_page(viewport={'width': 1440, 'height': 900}, device_scale_factor=2)
    pg.goto(a.url, wait_until='networkidle', timeout=90000)
    try: pg.get_by_role('button', name=re.compile(r'^(decline|reject|reject all)$', re.I)).first.click(timeout=3000)   # privacy choice
    except Exception: pass
    pg.mouse.move(720, 500)
    pg.wait_for_timeout(a.wait * 1000)
    for i in range(a.shots):
        pg.screenshot(path=f'{a.out}/s{i:02d}.jpg', type='jpeg', quality=88)
        for _ in range(4):                                  # one unhurried flick, in notches the site can smooth
            pg.mouse.wheel(0, a.step / 4); pg.wait_for_timeout(60)
        pg.wait_for_timeout(1400)                           # let it settle before the next still
    b.close()
print('done', a.out)
