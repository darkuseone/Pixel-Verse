"""3D-скетч 13 «Вас затопили!» (неделя 3, серия 2) — timing for video (k3d12.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d12_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   Rick's-Clips pace (owner 19.12.2026): a new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d13'
FPS = 30
LUFS = -14.0
VEP = 'k3d13_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='Капает!', v2='потоп!', z1='дорожает!', z2='вклад.', c1='водохранилищем.', n1='пятьсот.', v4='плачу?!', n2='ваша.',
            z3='цене.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', [('hook', 1.5), ('ceiling', None)]),
    ('L', 'v2', [('stairs', 1.55), ('knock', None)]),
    ('L', 'z1', [('opens', 2.2), ('jars', None)]),
    ('L', 'z2', [('zina', 1.7), ('valera', None)]),
    ('L', 'c1', 'cat'),
    ('P', 0.9, 'twist'),
    ('L', 'n1', [('nina', 1.9), ('act', None)]),
    ('L', 'v4', 'valera2'),
    ('L', 'n2', 'nina2'),
    ('L', 'z3', 'button'), ('P', 0.5, 'button'),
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
TWIST = T0['twist']                     # Nina Petrovna rises out of Zina's brimming bath with the УК folder

SFX = [
    (S + 'water_drip_basin.mp3', 0.0, 5.0), (S + 'water_drip_basin.mp3', T0['ceiling'], 4.5),
    (C + 'whoosh_1.mp3', T0['ceiling'] - 0.05, 0.25),
    (C + 'whoosh_3.mp3', T0['stairs'] - 0.05, 0.25), (C + 'steps_concrete.mp3', T0['stairs'], 0.5),
    (C + 'door_knock.mp3', T0['knock'] + 0.05, 0.7), (C + 'door_knock.mp3', T0['knock'] + 0.9, 0.6),
    (C + 'door_apartment_open.mp3', T0['opens'] + 0.05, 0.5), (S + 'bath_overflow.mp3', T0['opens'] + 0.3, 0.12),
    (C + 'whoosh_1.mp3', T0['jars'] - 0.05, 0.25), (S + 'jars_clink_crate.mp3', T0['jars'] + 0.3, 0.4),
    (S + 'jar_lid_pop.mp3', T0['zina'] + 0.6, 0.35), (C + 'whoosh_3.mp3', T0['cat'] - 0.05, 0.2),
    (S + 'bath_overflow.mp3', T0['cat'], 0.18),
    (C + 'vinyl_scratch.mp3', TWIST - 0.05, 0.3), (S + 'bath_rise_splash.mp3', TWIST + 0.1, 0.9), (C + 'boing_cartoon.mp3', TWIST + 0.45, 0.25),
    (S + 'bath_overflow.mp3', T0['nina'], 0.22), (S + 'rubber_stamp.mp3', T0['act'] + 0.5, 0.6), (S + 'pen_scribble.mp3', T0['act'] + 0.1, 0.35),
    (C + 'whoosh_1.mp3', T0['valera2'] - 0.05, 0.25), (S + 'water_drip_basin.mp3', T0['nina2'], 4.0),
    (C + 'whoosh_3.mp3', T0['button'] - 0.05, 0.25), (S + 'jars_clink_crate.mp3', T0['button'] + 0.8, 0.3),
    (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_mandolin.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, TWIST + 0.5, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'nina': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
