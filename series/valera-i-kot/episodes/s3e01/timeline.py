"""S03E01 «Где машина?!» — timing for video (s3e01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e01_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 's3e01'
FPS = 30
LUFS = -14.0
VEP = 's3e01_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='машина?!', c1='внезапно.', v2='минут!', z1='синяя', v3='белые!', v4='минут!', c2='точно.', v5='Ласточка',
            g1='откопал?!', v6='где?!', c3='сторожу.', l1='откопаешь.', v7='армии…', z2='сугробе.', c4='чужую')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'c1', 'cat_drift'), ('L', 'v2', 'v_spade'), ('L', 'z1', 'zina'), ('L', 'v3', 'v_white'),
    ('L', 'v4', 'dig'), ('L', 'c2', 'cat_yes'), ('L', 'v5', 'hug'), ('L', 'g1', 'gena'), ('P', 0.9, 'drive'),
    ('L', 'v6', 'v_where'), ('L', 'c3', 'cat_under'), ('P', 1.7, 'grader'), ('L', 'l1', 'lyuba'), ('L', 'v7', 'v_hat'),
    ('L', 'z2', 'zina2'), ('L', 'c4', 'cat_btn'), ('P', 0.45, 'loop'),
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
TWIST = T0['gena'] + 0.9                        # «Мою откопал?!» — the flash lands on «мою»

SFX = [
    (S + 'key_fob_chirp.mp3', 0.0, 0.55), (C + 'wind_whistle.mp3', 0.2, 0.18),
    (C + 'snow_steps.mp3', T0['v_spade'] + 0.1, 0.5), (L + 'boing_cartoon.mp3' if False else C + 'boing_cartoon.mp3', T0['v_spade'] + 2.0, 0.35),
    (S + 'snow_shovel_dig.mp3', T0['dig'], 0.75), (S + 'snow_shovel_dig.mp3', T0['dig'] + 2.4, 0.6),
    (C + 'whoosh_1.mp3', T0['hug'] - 0.05, 0.4),
    (C + 'door_apartment_open.mp3', T0['gena'] - 0.05, 0.55), (C + 'vinyl_scratch.mp3', TWIST, 0.5),
    (S + 'old_car_start_go.mp3', T0['gena'] + 2.4, 0.7), (S + 'snow_whump.mp3', T0['drive'] + 0.45, 0.8),
    (S + 'grader_pass.mp3', T0['cat_under'] + 0.8, 0.85), (S + 'snow_whump.mp3', T0['grader'] + 1.1, 1.0),
    (C + 'rimshot_joke.mp3', T0['zina2'] + 1.0, 0.4),
    (S + 'key_fob_chirp.mp3', T0['loop'], 0.45),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (C + 'wind_whistle.mp3', 8.0, 0.0, DUR, 0.22, True, None),
    (MUS + 'theme_panelka_15s.mp3', 15.0, 0.0, T0['gena'], 0.75, True, VOICE_DIP),
    (CM + 'komiku_mandolin.mp3', 60.0, T0['gena'] + 1.0, DUR, 0.8, True, VOICE_DIP),
]
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.1, 'lyuba': 2.2, 'gena': 1.9}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
