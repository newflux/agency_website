# Tempo and beat times of a music file: onset envelope -> autocorrelation for the period -> best phase. python -I beats.py <ffmpeg> <file> [start] [dur]
import sys, subprocess, numpy as np
ff, f = sys.argv[1], sys.argv[2]; ss = float(sys.argv[3]) if len(sys.argv) > 3 else 0; du = float(sys.argv[4]) if len(sys.argv) > 4 else 60
sr = 11025
pcm = subprocess.run([ff, '-v', 'error', '-ss', str(ss), '-t', str(du), '-i', f, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(float) / 32768
hop = 256; n = len(x) // hop
e = np.array([np.sum(x[i*hop:(i+1)*hop] ** 2) for i in range(n)])
on = np.maximum(0, np.diff(np.log(e + 1e-9), prepend=0))           # rises in loudness
fps = sr / hop
ac = np.correlate(on - on.mean(), on - on.mean(), 'full')[n-1:]
lo, hi = int(fps * 60 / 180), int(fps * 60 / 70)                     # 70..180 BPM
lag = lo + int(np.argmax(ac[lo:hi])); bpm = 60 * fps / lag
phase = max(range(lag), key=lambda p: on[p::lag].sum())
beats = [round(ss + (phase + k * lag) / fps, 3) for k in range((n - phase) // lag)]
rms = [round(float(np.sqrt(np.mean(x[int(i*sr):int((i+1)*sr)]**2))), 3) for i in range(int(len(x)/sr))]
print('bpm', round(bpm, 1)); print('beat', round(lag / fps, 3), 'first', beats[:4]); print('rms per s', rms)
