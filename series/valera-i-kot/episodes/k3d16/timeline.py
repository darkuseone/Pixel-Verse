"""3D-скетч 16 «Собрание жильцов» (неделя 3, серия 5) — timing for video (k3d12.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d12_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   Rick's-Clips pace (owner 19.12.2026): a new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d16'
FPS = 30
LUFS = -14.0
VEP = 'k3d16_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(n1='процентов.', v1='платим!', n2='председателя', v2='порядок!', c1='напросился.', n3='вы.', z1='поднял?!', g1='течёт!', c2='власть.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'n1', [('hook', 2.0), ('chart', None)]),
    ('L', 'v1', 'stand'), ('P', 0.55, 'stand'),
    ('L', 'n2', [('nina', 2.0), ('crowd', None)]),
    ('L', 'v2', 'hero'), ('P', 0.4, 'hero'),
    ('L', 'c1', 'cat'),
    ('P', 0.75, 'twist'),
    ('L', 'n3', [('folder', 2.6), ('stamp', None)]),
    ('L', 'z1', 'grannies'),
    ('L', 'g1', 'gena'),
    ('L', 'c2', 'button'), ('P', 0.5, 'button'),
]
PAD = 0.07
SHOTS, VOICE = [], []


def _add(name, t, d, key=None):
    if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] += d
    else: SHOTS.append(dict(name=name, t0=t, t1=t + d, key=key))


t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        parts = [(b[2], None)] if isinstance(b[2], str) else b[2]
        tt = t
        for name, sec in parts:
            dd = sec if sec is not None else t + d - tt
            _add(name, tt, dd, k); tt += dd
    else:
        d = b[1]; _add(b[2], t, d)
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]
T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['twist']                     # every hand goes up — the rebel is elected chairman and signs the tariffs himself

SFX = [
    (C + 'gong_strong.mp3', 0.0, 0.35), (S + 'amb_winter_yard.mp3', 0.0, 0.25), (S + 'clinic_queue_amb.mp3', 0.0, 0.18),
    (C + 'whoosh_1.mp3', T0['chart'] - 0.05, 0.22), (C + 'cloth_rustle.mp3', T0['chart'] + 0.2, 0.35),
    (C + 'chair_creak.mp3', T0['stand'] + 0.05, 0.6), (C + 'whoosh_3.mp3', T0['stand'] - 0.05, 0.22),
    (C + 'whoosh_1.mp3', T0['nina'] - 0.05, 0.2), (C + 'whoosh_3.mp3', T0['crowd'] - 0.05, 0.2),
    (C + 'whoosh_1.mp3', T0['hero'] - 0.05, 0.22), (C + 'anvil_clank.mp3', T0['hero'] + 0.4, 0.15),
    (C + 'whoosh_3.mp3', T0['cat'] - 0.05, 0.2),
    (C + 'vinyl_scratch.mp3', TWIST - 0.05, 0.3), (C + 'cloth_rustle.mp3', TWIST + 0.1, 0.6), (C + 'boing_cartoon.mp3', TWIST + 0.45, 0.22),
    (C + 'canvas_bag_drop.mp3', T0['folder'] + 1.2, 0.5), (S + 'pen_scribble.mp3', T0['stamp'] + 0.2, 0.4), (S + 'rubber_stamp.mp3', T0['stamp'] + 1.4, 0.7),
    (C + 'whoosh_1.mp3', T0['grannies'] - 0.05, 0.22), (S + 'clinic_queue_amb.mp3', T0['grannies'], 0.3),
    (C + 'whoosh_3.mp3', T0['gena'] - 0.05, 0.22), (S + 'water_drip_basin.mp3', T0['gena'] + 0.2, 3.5),
    (C + 'whoosh_1.mp3', T0['button'] - 0.05, 0.22), (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, TWIST, 0.65, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, TWIST + 0.4, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'nina': 2.0, 'zina': 2.0, 'gena': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
