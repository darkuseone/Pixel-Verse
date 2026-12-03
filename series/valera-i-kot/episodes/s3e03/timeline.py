"""S03E03 «Откуда они знают?!» — timing for video (s3e03.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 's3e03'
FPS = 30
LUFS = -14.0
VEP = 's3e03_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(z1='духи-то', v1='Откуда', v2='«Дед Мороз».', l1='Валера.', z2='девяносто.', l2='ошибкой.', v3='всё', n1='рассказали,',
            v4='коту!', c2='«Шмоскву»', n2='рассмотрю.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'z1', 'hook'), ('L', 'v1', 'v_hide'), ('P', 0.5, 'cat_peek'), ('L', 'v2', 'flash_dm'), ('L', 'l1', 'flash_lyuba'),
    ('L', 'z2', 'zina'), ('L', 'l2', 'lyuba'), ('L', 'v3', 'v_desp'), ('L', 'n1', 'reveal'), ('L', 'v4', 'v_blush'),
    ('L', 'c2', 'cat_bag'), ('L', 'n2', 'nina_take'), ('P', 0.25, 'end'),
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
TWIST = T0['reveal'] + 0.1

SFX = [
    (C + 'snow_steps.mp3', 0.0, 0.35), (C + 'cloth_rustle.mp3', T0['v_hide'] + 0.2, 0.6),
    (C + 'boing_cartoon.mp3', T0['cat_peek'] + 0.05, 0.3),
    (C + 'vhs_rewind.mp3' if False else L + 'vhs_rewind.mp3', T0['flash_dm'] - 0.05, 0.45), (C + 'snow_steps.mp3', T0['flash_dm'] + 0.4, 0.5),
    (C + 'vinyl_scratch.mp3', T0['flash_lyuba'] + 0.1, 0.35),
    (C + 'vinyl_scratch.mp3', TWIST, 0.5), (C + 'gong_strong.mp3', TWIST + 0.1, 0.25),
    (C + 'cloth_rustle.mp3', T0['nina_take'] + 0.2, 0.5),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'amb_winter_yard.mp3', 8.0, 0.0, DUR, 0.8, True, None),
    (CM + 'komiku_shoe_shop.mp3', 60.0, 0.0, TWIST, 0.8, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 42.0, TWIST + 0.3, DUR, 0.8, True, VOICE_DIP),
]
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.1, 'lyuba': 2.2, 'nina': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
