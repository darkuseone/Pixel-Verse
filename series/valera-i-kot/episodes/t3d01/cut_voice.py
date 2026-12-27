"""voice/t3d01/C.mp3 (the whole live take) + V6_3 -> voice/t3d01_t/<key>.mp3: one file per line, dead air out, one loudness"""
import json, pathlib, subprocess, numpy as np
R = pathlib.Path(__file__).resolve().parents[2]; D = R / 'voice/t3d01'; O = R / 'voice/t3d01_t'; SR = 44100


def load(n): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D / f'{n}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').copy()


def env(x, h=441): return np.array([np.sqrt((x[i:i + 2 * h] ** 2).mean() + 1e-12) for i in range(0, len(x) - h, h)])


HEAD = {'v1': 1.58}                                  # «Всё… (вздох)» is out: the hook starts with the line
KEEP = {'c4': 0.42, 'v6': 0.3, 'v1': 0.13}          # the longest pause a line may keep, s (default 0.1)
for take, only in (('C', None), ('V6_3', 'v6')):
    X = load(take)
    for s in json.load(open(D / f'{take}.json')):
        k = s['key']
        if (only and k != only) or (take == 'C' and k == 'v6'): continue
        x = X[int(HEAD.get(k, s['t0']) * SR):int(s['t1'] * SR)]; e = env(x); th = max(0.006, e.max() * 0.045); on = np.where(e > th)[0]
        a, b = max(0, on[0] - 4), min(len(e), on[-1] + 12); mx = int(KEEP.get(k, 0.1) * 100); keep = []; gap = 0
        for i in range(a, b):
            gap = 0 if e[i] > th else gap + 1
            if gap <= mx + 6: keep.append(i)
        runs = np.split(np.array(keep), np.where(np.diff(keep) > 1)[0] + 1); y = np.zeros(0, 'f4'); n = 220
        for r in runs:
            seg = x[r[0] * 441:(r[-1] + 1) * 441].copy()
            if len(seg) < 2 * n: continue
            w = np.linspace(0, 1, n); seg[:n] *= w; seg[-n:] *= w[::-1]
            y = np.concatenate([y[:-n], y[-n:] + seg[:n], seg[n:]]) if len(y) else seg
        v = env(y); rms = np.sqrt((v[v > v.max() * 0.15] ** 2).mean()); tgt = {'v7': 0.17, 'c4': 0.1, 'v6': 0.1, 'v8': 0.09}.get(k, 0.125); y = np.tanh(y * tgt / rms * 1.0)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'atempo=1.06', '-b:a', '160k', str(O / f'{k}.mp3')], input=y.astype('f4').tobytes(), check=True)
        print(k, round(len(x) / SR, 2), '->', round(len(y) / SR, 2))
