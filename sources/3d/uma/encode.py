# Cuts the rendered frames into the walk's clips, grades them, and encodes 60 fps H.264 for the site.
# Clips: intro (frame 1 to pose 0), mN (pose N to N+1) and mNr (the same move reversed).
# Run: python -I encode.py <frames_dir> <out_dir> [only_clip]
import sys, subprocess, numpy as np
from pathlib import Path
from PIL import Image
import imageio_ffmpeg

FR, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ONLY = sys.argv[3] if len(sys.argv) > 3 else None
INTRO, MOVE, POSES = 120, 132, 7                 # must match build_walk.py
POSE_AT = [INTRO + MOVE * i for i in range(POSES)]
CREAM = np.array([255, 244, 232], np.float32) / 255   # the site's cream

def grade(path):
    a = np.asarray(Image.open(path).convert('RGB'), np.float32) / 255
    lum = a @ np.array([.2126, .7152, .0722], np.float32)
    hi = np.clip((lum - .55) / .45, 0, 1)[..., None]
    a = a + (CREAM - a) * (hi * hi * (3 - 2 * hi)) * .3      # the brightest bronze rolls towards cream
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)

def encode(name, frames):
    first = grade(frames[0]); h, w = first.shape[:2]
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}',
           '-r', '60', '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', '-an', str(OUT / f'{name}.mp4')]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    p.stdin.write(first.tobytes())
    for f in frames[1:]: p.stdin.write(grade(f).tobytes())
    p.stdin.close(); assert p.wait() == 0, name
    print(name, len(frames), 'frames', round((OUT / f'{name}.mp4').stat().st_size / 1e6, 2), 'MB')

frame = lambda i: FR / f'f_{i:04d}.png'
clips = {'intro': list(range(1, INTRO + 1))}
for n in range(POSES - 1):
    r = list(range(POSE_AT[n], POSE_AT[n + 1] + 1))
    clips[f'm{n}'] = r; clips[f'm{n}r'] = r[::-1]
OUT.mkdir(parents=True, exist_ok=True)
for name, idx in clips.items():
    if ONLY and name != ONLY: continue
    if all(frame(i).exists() for i in idx): encode(name, [frame(i) for i in idx])
    else: print('skip', name, '(frames missing)')
