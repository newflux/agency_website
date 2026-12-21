# The home reel, "Inside the studio": a calm cut of real moving footage, 3-4 beats a shot (99.4 BPM), hard cuts,
# no stills, text, faces, logos or client products. Generic details from footage we shot (eye, fan, code, gauge,
# handle, racks) between slow push-ins on close-ups of our headset (never its whole form); one warm, muted grade over all of it to match the site.
# 1920x800 (2.4:1, the film's frame), so it fills a desktop window with almost no crop.
# python -I reels.py <ffmpeg> <repo root>
import sys, os, subprocess, shutil
FF, R = sys.argv[1], sys.argv[2].rstrip('/') + '/'
OUT = R + 'hero/img/reel/'
FILM, SHOOT = R + 'sources/video/envisys-film-1080.mp4', 'D:/real_envisys/frontend/public/videos/C0512.mp4'
CU = R + 'sources/video/rehave/'   # close-up stills from grade_rehave.py
PUSH = "zoompan=z='1+0.0007*in':d=1:x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':s=1920x800:fps=30,"
W, H, FPS = 1920, 800, 30
LB = 'crop=1920:800:0:140,'        # the film's letterbox (its subtitles sit in the bars)
# lamp-lit: colour pulled back, shadows and highlights nudged warm, blacks kept deep, edges a touch darker
GRADE = ('eq=saturation=0.62:contrast=1.06:gamma=0.97,'
         'colorbalance=rs=0.05:gs=0.01:bs=-0.06:rm=0.04:bm=-0.04:rh=0.05:gh=0.02:bh=-0.05,vignette=angle=0.5')

def render(shots, out, music, music_ss, tail=.6):
    """shots: (dur, src, start, speed, prefilter). Each is cut to an exact frame count so cuts stay on the beat."""
    tmp = out + '.parts'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    t, f0, lst = 0.0, 0, []
    for i, (d, src, ss, sp, pre) in enumerate(shots):
        t += d; n = round(t * FPS) - f0; f0 += n     # frames land on the grid, no drift
        part = os.path.join(tmp, f'{i:02d}.mp4')
        slow = ',minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc' if sp < 1 else ''   # slow motion without stutter
        vf = (f'{pre}setpts=PTS/{sp}{slow},fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,'
              f'crop={W}:{H},setsar=1,{GRADE}')
        still = ['-loop', '1'] if src.endswith('.png') else []
        subprocess.run([FF, '-v', 'error', '-y', *still, '-ss', str(ss), '-i', src, '-vf', vf, '-frames:v', str(n), '-an',
                        '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p', part], check=True)
        lst.append(f"file '{part}'")
    open(os.path.join(tmp, 'list.txt'), 'w').write('\n'.join(lst))
    total = f0 / FPS
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'list.txt'),
                    '-ss', str(music_ss), '-t', str(total), '-i', music,
                    '-af', f'afade=t=in:d=0.3,afade=t=out:st={total - tail}:d={tail}',
                    '-vf', f'fade=t=in:d=0.4,fade=t=out:st={total - tail}:d={tail}',
                    '-c:v', 'libx264', '-crf', '24', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                    '-movflags', '+faststart', '-shortest', out], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(os.path.basename(out), round(total, 2), 's', os.path.getsize(out) // 1024, 'KB')

# film windows sit inside one take each (cuts found with ffmpeg's scene score) and clear of on-screen text
B3, B4 = .604 * 3, .604 * 4
studio = [(B3, SHOOT, 3.4, .55, ''),     # an eye, slowed (its take cuts away at 4.45 s)
          (B4, CU + 'film-arc.png', 0, 1.0, PUSH),     # our headset: the band over the crown
          (B3, FILM, 86.4, 1.0, LB),     # a fan
          (B3, FILM, 178.06, .74, LB),   # code, eased before its title comes in
          (B4, FILM, 210.2, 1.0, LB),    # a gauge
          (B4, CU + 'film-temple.png', 0, 1.0, PUSH),  # the band at the temple
          (B4, FILM, 75.7, 1.0, LB),     # a hand on a handle
          (B4, FILM, 65.5, 1.0, LB),     # racks
          (B4, CU + 'film-seal.png', 0, 1.0, PUSH)]    # the seal, close
render(studio, OUT + 'studio.mp4', R + 'sources/audio/studio-music.mp3', .139)
subprocess.run([FF, '-v', 'error', '-y', '-ss', '1', '-i', OUT + 'studio.mp4', '-frames:v', '1', '-q:v', '3', OUT + 'studio.jpg'], check=True)
