"""Shared kit of the toy-3D episodes: timeline, voices, camera helpers, film loop. No scene code here.
timeline.py of an episode:  from toy.kit import timeline; globals().update(timeline(slug, ep, BEATS, CAP))
<ep>.py of an episode:      class Film(kit.Film): …; kit.cli(Film, TL, sys.argv[1:])"""
import json, math, os, pathlib, re, subprocess, sys, time
import numpy as np
import paths as P

ROOT = pathlib.Path(__file__).resolve().parents[2]; sin, cos = math.sin, math.cos
RADIO = 'highpass=f=240,lowpass=f=3400,equalizer=f=1500:t=q:w=0.8:g=-4'                         # a song from an old radio behind the wall


# ------------------------------------------------------------ time
def _dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout)


def timeline(slug, ep, beats, cap, fps=24):
    """beats: ('L', line key, shot | [(shot, sec), …, (shot, None)]) — a spoken line; ('P', sec, shot) — a silent beat. Lines: voice/<ep>_t/<key>.mp3"""
    who = {k: w for k, w, _ in json.load(open(ROOT / 'series' / slug / 'voice' / ep / 'dialogue.json'))}; vep = f'{ep}_t'
    clip = {b[1]: _dur(ROOT / 'series' / slug / 'voice' / vep / f'{b[1]}.mp3') - .05 for b in beats if b[0] == 'L'}; shots, voice, t = [], [], 0.0
    for b in beats:
        d = clip[b[1]] if b[0] == 'L' else b[1]; tt = t
        if b[0] == 'L': voice.append((b[1], vep, b[1], round(t, 3), 0.0, clip[b[1]], who[b[1]], cap[b[1]]))
        for name, sec in ([(b[2], None)] if isinstance(b[2], str) else b[2]):
            dd = sec if sec is not None else t + d - tt; assert dd > .04, (b, dd)
            if shots and shots[-1]['name'] == name: shots[-1]['t1'] = tt + dd
            else: shots.append(dict(name=name, t0=tt, t1=tt + dd))
            tt += dd
        t += d
    N = round(t * fps)
    for q in shots: q['f0'], q['f1'] = round(q['t0'] * fps), round(q['t1'] * fps)
    return dict(SLUG=slug, EP=ep, FPS=fps, VEP=vep, LUFS=-14.0, SHOTS=shots, VOICE=voice, N=N, DUR=N / fps, T0={q['name']: q['f0'] / fps for q in shots}, T1={q['name']: q['f1'] / fps for q in shots}, V0={v[0]: v[3] for v in voice})


def show(T, twist):
    for i, s in enumerate(T['SHOTS']): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['f0']:4d}-{s['f1']:4d} {s['name']}")
    print('N', T['N'], 'DUR', T['DUR'], 'twist', f"{twist / T['DUR']:.0%}")


# ------------------------------------------------------------ easing, places, cameras
def s01(a, b, x): k = min(max((x - a) / (b - a), 0), 1); return k * k * (3 - 2 * k)
def lerp(a, b, k): return tuple(np.asarray(a, 'f8') * (1 - k) + np.asarray(b, 'f8') * k)
def pop(a, b, x): k = min(max((x - a) / (b - a), 0), 1); return 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2 if k > 0 else 0       # overshoot
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))
def loc(pos, yaw, w): d = np.asarray(w, 'f8') - (pos[0], pos[1], pos[2] if len(pos) > 2 else 0); a = -math.radians(yaw); return (d[0] * cos(a) - d[1] * sin(a), d[0] * sin(a) + d[1] * cos(a), d[2])
def blink(t, seed=0): p = (t * .43 + seed) % 1; return max(0, 1 - abs(p - .5) / .035)


def front(pos, yaw, off, d, h, th, fov, roll=0, dx=0):
    """a camera d metres in front of a hero who looks to yaw, off degrees to the side; h / th = camera / target height"""
    a = math.radians(yaw + off); return ((pos[0] + d * sin(a), pos[1] - d * cos(a), h), (pos[0] + dx * cos(a), pos[1] + dx * sin(a), th), fov, roll)


class Voices:
    """loudness of a speaker -> mouth shapes"""
    def __init__(s, TL):
        s.TL, s.env = TL, {}
        for v in TL.VOICE:
            x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(P.series(TL.SLUG) / 'voice' / TL.VEP / f'{v[2]}.mp3'), '-ac', '1', '-ar', '12000', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
            e = np.array([np.sqrt((x[i:i + 500] ** 2).mean()) for i in range(0, max(len(x) - 500, 1), 500)]); s.env[v[0]] = e / (np.percentile(e, 95) + 1e-6)

    def loud(s, who, t):
        for v in s.TL.VOICE:
            if v[6] == who and v[3] <= t < v[3] + v[5]: e = s.env[v[0]]; return float(e[min(int((t - v[3]) * 24), len(e) - 1)])
        return 0.0

    def talk(s, who, t, rest): e = s.loud(who, t); return rest if e < .12 else 2 if e < .42 else 3 if e < .8 else 4


# ------------------------------------------------------------ the film loop
class Film:
    """subclass: build() makes the cast, sets and props; pose(name, u, n, t, i) moves them and returns dict(cam=(p, target, fov, roll)[, …])"""
    WHIP = {}                                            # shot name -> +1 / -1: a whip pan into it

    def __init__(s, TL): s.TL = TL; s.build()

    def actors(s, t):
        """resting poses of Valera and the cat: breathing, blinking, mouths on the voice; off stage (x = 9) until a shot places them"""
        eV, eC = s.vo.loud('valera', t), s.vo.loud('cat', t); v = dict(x=9, lid=max(.3, blink(t)), mouth=s.vo.talk('valera', t, 1), bob=.005 * sin(t * 6) - .01 * eV)
        return v, dict(x=9, lid=max(.40, blink(t, .4)), mouth=s.vo.talk('cat', t, 1), tail=1.1 * sin(t * 2.6), tw=.8 * sin(t * 1.9), bob=.004 * sin(t * 4), head=(0, 2 + 3 * eC, 2 * sin(t * 2.3))), eV, eC

    def at(s, i):
        from toy.core import camera, pi
        TL, F = s.TL, s.TL.FPS; t = i / F; k = next(k for k, q in enumerate(TL.SHOTS) if q['f0'] <= i < q['f1']); sh = TL.SHOTS[k]; u = (i - sh['f0']) / F; n = (sh['f1'] - sh['f0']) / F; o = s.pose(sh['name'], u, n, t, i)
        p, a, fov, roll = o['cam']; p = np.array(p, 'f8') + (.005 * sin(t * 2.7), .004 * sin(t * 1.9), .005 * sin(t * 3.3 + 1)); a = np.array(a, 'f8'); wh = s.WHIP.get(sh['name'], 0) * .95 * math.exp(-u * 17) if u < .3 else 0
        nx = TL.SHOTS[k + 1] if k + 1 < len(TL.SHOTS) else None; e = sh['f1'] - i
        if nx and s.WHIP.get(nx['name']) and e <= 3: wh -= s.WHIP[nx['name']] * (.05, .26, .7)[3 - e]
        if wh: d = a - p; cs, sn = cos(wh), sin(wh); a = p + (d[0] * cs - d[1] * sn, d[0] * sn + d[1] * cs, d[2])
        camera(p, a, fov, roll=roll * pi / 180); return dict(whip=wh, fov=fov, shot=sh['name'], **o.get('meta', {}))


def cli(Fm, TL, a, spp=4):
    """sheet [+first letters | shots…] | still <shot> <0..1> out.png | frames [worker n]"""
    from toy.core import setup, render
    out = pathlib.Path(P.build(TL.EP, 'x')).parent; os.makedirs(out / 'f', exist_ok=True); os.makedirs(out / 'cam', exist_ok=True)
    SZ = getattr(TL, 'SIZE', (720, 1280))
    if a[0] == 'sheet':
        from PIL import Image, ImageDraw
        W, H = SZ[0] * 3 // 8, SZ[1] * 3 // 8; setup(W, H, 3); F = Fm(TL); L = []; one = len(a) > 1 and a[1][0] != '+'; pre = a[1][1:] if len(a) > 1 and not one else ''
        for q in TL.SHOTS:
            if one and q['name'] not in a[1:] or pre and q['name'][0] not in pre: continue
            n = q['f1'] - q['f0']; L += [(q['name'], q['f0'] + int(n * k)) for k in ((.1, .5, .88) if one else (.5,) if n < 26 else (.25, .8))]
        cols = min(9 if SZ[1] > SZ[0] else 6, len(L)); sh = Image.new('RGB', (cols * W, -(-len(L) // cols) * (H + 16))); d = ImageDraw.Draw(sh); nm0 = 'sheet_' + a[1] if one else 'sheet' + pre
        for k, (nm, i) in enumerate(L): F.at(i); f = out / f'tmp_{os.getpid()}.png'; render(f); x, y = k % cols * W, k // cols * (H + 16); sh.paste(Image.open(f), (x, y + 16)); d.text((x + 4, y + 2), f'{nm} {i} {i / TL.FPS:.2f}', fill='white'); sh.save(out / f'{nm0}.png')
        return print(out / f'{nm0}.png')
    if a[0] == 'still': setup(*SZ, 24); F = Fm(TL); q = next(q for q in TL.SHOTS if q['name'] == a[1]); F.at(q['f0'] + int((q['f1'] - q['f0'] - 1) * float(a[2]))); return render(a[3])
    i0, n = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1); setup(*SZ, spp, 4 // n if n > 1 else 0); F = Fm(TL); t0 = time.time(); k = 0
    for i in range(i0, TL.N, n):
        f = out / 'f' / f'{i:04d}.png'
        if f.exists(): continue
        m = F.at(i); render(out / 'f' / f'_{i0}.png'); json.dump(m, open(out / 'cam' / f'{i:04d}.json', 'w')); os.replace(out / 'f' / f'_{i0}.png', f); k += 1
        if k % 10 == 0: print(i, f'{(time.time() - t0) / k:.1f} s/frame', flush=True)


# ------------------------------------------------------------ one live take -> a file per line
def cut_voice(slug, ep, take, head={}, keep={}, level={}, tempo=1.06, swap={}, gap0=.1, drop=(), fx={}, even=.75, tail=8, foot={}):
    """voice/<ep>/<take>.mp3 + .json -> voice/<ep>_t/<key>.mp3: dead air out (keep = the longest pause a line may keep, s; default gap0), one loudness, inside a line too (even = 0..1: a mumbled word comes up to the shouted one).  swap = {key: another take}, fx = {key: ffmpeg filter}, head / foot = {key: start / end in the take, s} when the API cut a line wrong (check the last word of every line!)"""
    D = ROOT / 'series' / slug / 'voice' / ep; O = D.parent / f'{ep}_t'; O.mkdir(exist_ok=True); SR = 44100; tot = 0
    def env(x, h=441): return np.array([np.sqrt((x[i:i + 2 * h] ** 2).mean() + 1e-12) for i in range(0, len(x) - h, h)])
    for tk in {take, *swap.values()}:
        X = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(D / f'{tk}.mp3'), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').copy()
        for s in json.load(open(D / f'{tk}.json')):
            k = s['key']
            if swap.get(k, take) != tk or k in drop: continue
            x = X[int(head.get(k, s['t0']) * SR):int(foot.get(k, s['t1']) * SR)]; e = env(x); th = max(.006, e.max() * .045); on = np.where(e > th)[0]; a, b = max(0, on[0] - 4), min(len(e), on[-1] + tail); mx = int(keep.get(k, gap0) * 100); kp = []; gap = 0
            for i in range(a, b):
                gap = 0 if e[i] > th else gap + 1
                if gap <= mx: kp.append(i)
            y = np.zeros(0, 'f4'); n = 220
            for r in np.split(np.array(kp), np.where(np.diff(kp) > 1)[0] + 1):
                g = x[r[0] * 441:(r[-1] + 1) * 441].copy()
                if len(g) < 2 * n: continue
                w = np.linspace(0, 1, n); g[:n] *= w; g[-n:] *= w[::-1]; y = np.concatenate([y[:-n], y[-n:] + g[:n], g[n:]]) if len(y) else g
            v = env(y); w = np.hanning(41); ln = np.sqrt(np.convolve(np.pad(v ** 2, 20, 'edge'), w / w.sum(), 'valid')); on = v > v.max() * .08; ref = np.median(ln[on]); q = np.clip((ref / np.maximum(ln, ref * .12)) ** even, .5, 3.2); q = np.where(on, q, np.minimum(q, 1)); q = np.convolve(np.pad(q, 6, 'edge'), np.ones(13) / 13, 'valid'); y = y * np.interp(np.arange(len(y)) / 441, np.arange(len(q)) + 1, q)
            v = env(y); y = np.tanh(y * level.get(k, .125) / np.sqrt((v[v > v.max() * .15] ** 2).mean()))
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', ','.join([f'atempo={tempo}'] + ([fx[k]] if k in fx else [])), '-b:a', '160k', str(O / f'{k}.mp3')], input=y.astype('f4').tobytes(), check=True)
            tot += len(y) / SR / tempo; print(k, round(len(x) / SR, 2), '->', round(len(y) / SR / tempo, 2))
    print('speech', round(tot, 1), 's')


# ------------------------------------------------------------ sound: engine/mix.py + our own mux
def mix(TL, video, out):
    import functools, importlib.util
    s = importlib.util.spec_from_file_location('engine_mix', ROOT / 'engine/mix.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); m.loudnorm = functools.partial(m.loudnorm, tp=-2.0)      # AAC adds ~0.6 dB to the peak
    wav = m.run(TL.SLUG, TL.EP, TL); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'apad', '-t', f'{TL.DUR:.4f}', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', out], check=True)     # no -shortest: it cuts the last frames
