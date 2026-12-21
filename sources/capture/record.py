# Screen-records a live site while a person-like hand scrolls it (wheel flicks, the site's own smoothing, pauses to look),
# so its scroll animations run as they would for a visitor. Chrome's screencast hands over every rendered frame with a
# timestamp; they're laid onto a steady 30 fps clip.
# python -I record.py <url> <out.mp4> [--secs 60] [--pace 1.0] [--wait 4] [--headed]
#   --pace scales the flick size (1 = an unhurried reader); --headed uses a visible window. Headless on the GPU with a
#   1280 px screencast keeps ~25 fps even on heavy 3D sites (the headed window and 1920 px frames drop to 10-15).
import time, subprocess, base64, random, re, argparse
from playwright.sync_api import sync_playwright

FFMPEG = r'C:\Users\tusha\AppData\Local\Programs\Python\Python311\Lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe'
ap = argparse.ArgumentParser()
ap.add_argument('url'); ap.add_argument('out')
ap.add_argument('--secs', type=float, default=60); ap.add_argument('--pace', type=float, default=1.0)
ap.add_argument('--wait', type=float, default=4); ap.add_argument('--headed', action='store_true')
a = ap.parse_args()
FPS = 30
rnd = random.Random(7)

frames = []   # (timestamp, jpeg bytes)
with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome', headless=not a.headed,
                          args=['--window-size=1920,1080', '--window-position=0,0'] if a.headed else
                               ['--enable-gpu', '--ignore-gpu-blocklist', '--use-angle=d3d11'])   # headless on the real GPU, not software GL
    pg = b.new_page(viewport={'width': 1920, 'height': 1080}, device_scale_factor=1)
    pg.goto(a.url, wait_until='networkidle', timeout=90000)
    try: pg.get_by_role('button', name=re.compile(r'^(decline|reject|reject all)$', re.I)).first.click(timeout=3000)   # cookie banner: the privacy choice
    except Exception: pass
    W, H = pg.evaluate('[innerWidth, innerHeight]')
    cdp = pg.context.new_cdp_session(pg)
    def got(e):
        frames.append((e['metadata']['timestamp'], e['data']))
        cdp.send('Page.screencastFrameAck', {'sessionId': e['sessionId']})
    cdp.on('Page.screencastFrame', got)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 88, 'maxWidth': 1280, 'maxHeight': 720, 'everyNthFrame': 1})
    pg.mouse.move(W / 2, H * .55)
    t0 = time.time()
    pg.wait_for_timeout(a.wait * 1000)                       # the landing screen, untouched
    while time.time() - t0 < a.wait + a.secs:
        # one flick: a few wheel notches in quick succession, like a finger on a wheel or trackpad
        for _ in range(rnd.randint(2, 5)):
            pg.mouse.wheel(0, rnd.uniform(70, 120) * a.pace)
            pg.wait_for_timeout(rnd.randint(25, 60))
        # then look: mostly short, sometimes a long look, now and then a small nudge back up
        r = rnd.random()
        if r < .12: pg.wait_for_timeout(rnd.randint(1800, 3000))
        elif r < .18:
            pg.wait_for_timeout(500); pg.mouse.wheel(0, -rnd.uniform(60, 110) * a.pace); pg.wait_for_timeout(700)
        else: pg.wait_for_timeout(rnd.randint(450, 1100))
        pg.mouse.move(W / 2 + rnd.randint(-120, 120), H * .55 + rnd.randint(-80, 80), steps=8)   # the hand drifts a little
    pg.wait_for_timeout(1500)
    cdp.send('Page.stopScreencast')
    b.close()

assert frames, 'no frames captured'
frames.sort(key=lambda f: f[0])
start, end = frames[0][0], frames[-1][0]
print(f'{len(frames)} frames over {end - start:.1f}s = {len(frames) / max(end - start, 1e-6):.1f} fps captured')
ff = subprocess.Popen([FFMPEG, '-y', '-loglevel', 'error', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], stdin=subprocess.PIPE)
k = 0
for i in range(int((end - start) * FPS) + 1):     # each output tick shows the newest frame drawn by then
    t = start + i / FPS
    while k + 1 < len(frames) and frames[k + 1][0] <= t: k += 1
    ff.stdin.write(base64.b64decode(frames[k][1]))
ff.stdin.close(); ff.wait()
print('wrote', a.out)
