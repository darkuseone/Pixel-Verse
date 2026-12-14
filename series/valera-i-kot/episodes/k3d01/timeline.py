"""3D-скетч 1 «Тёща на пороге» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d01'
FPS = 30
LUFS = -14.0
VEP = 'k3d01_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(g1='месяц!', v1='дома».', r1='дышишь!', v2='уставу.', c1='дышу.', r2='мясом.', g2='Проходите!', r3='холостой?', v3='точно…',
            r4='замужем!', g3='родня!', v4='дома»!', c2='кормят.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'g1', 'hook'), ('L', 'v1', 'lights'), ('L', 'r1', 'raisa_door'), ('L', 'v2', 'dark'), ('L', 'c1', 'cat_dark'),
    ('L', 'r2', 'pies'), ('L', 'g2', 'open'), ('L', 'r3', 'twist'), ('L', 'v3', 'v_yes'), ('L', 'r4', 'daughter'), ('L', 'g3', 'family'),
    ('L', 'v4', 'run'), ('L', 'c2', 'fed'), ('P', 0.2, 'end'),
]
PAD = 0.06
SHOTS, VOICE = [], []
t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        SHOTS.append(dict(name=b[2], t0=t, t1=t + d, key=k))
    else:
        d = b[1]; SHOTS.append(dict(name=b[2], t0=t, t1=t + d))
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]


def first(name):
    return next(s for s in SHOTS if s['name'] == name)


T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['twist']                            # she walks past Gena straight to Valera: «А вы, мужчина, холостой?»

SFX = [
    (C + 'door_apartment_open.mp3', 0.0, 0.8), (C + 'steps_concrete.mp3', 0.1, 0.5), (C + 'door_apartment_close.mp3', T0['lights'] - 0.1, 0.8),
    (C + 'phone_key_click.mp3', T0['lights'] + 3.4, 0.9),
    (S + 'doorbell_bird.mp3', T0['raisa_door'] - 0.4, 0.8), (C + 'door_knock.mp3', T0['raisa_door'] + 2.2, 0.8),
    (C + 'suitcase.mp3', T0['pies'] + 0.2, 0.5), (C + 'door_apartment_open.mp3', T0['open'] - 0.05, 0.9),
    (C + 'vinyl_scratch.mp3', TWIST + 0.1, 0.45), (C + 'boing_cartoon.mp3', T0['daughter'] + 1.8, 0.3),
    (C + 'whoosh_1.mp3', T0['run'] - 0.05, 0.6), (C + 'slipper_steps.mp3', T0['run'] + 0.1, 0.7),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (MUS + 'operation_sneaky_15s.mp3', 15.0, 0.0, T0['open'], 0.75, True, VOICE_DIP),
    (CM + 'komiku_weekly_fair.mp3', 60.0, T0['open'], DUR, 0.8, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 1.9, 'raisa': 2.1}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
