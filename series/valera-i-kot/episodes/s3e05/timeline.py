"""S03E05 «Кто на моей даче?!» — timing for video (s3e05.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 's3e05'
FPS = 30
LUFS = -14.0
VEP = 's3e05_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='дым!', c1='Тёплые.', v2='штормом!', v3='Профессионалы.', c2='Опасные.', v4='прапорщик!', l1='выпускаешь.',
            z1='лучше.', v5='дача!', z2='вкусные.', v6='уставу.', c3='сдана.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'c1', 'cat_pack'), ('L', 'v2', 'crawl'), ('L', 'v3', 'tracks'), ('L', 'c2', 'cat_pack2'),
    ('L', 'v4', 'kick'), ('P', 0.5, 'burst'), ('L', 'l1', 'reveal'), ('L', 'z1', 'zina'), ('L', 'v5', 'v_mine'), ('L', 'z2', 'pickle'),
    ('L', 'v6', 'bliss'), ('L', 'c3', 'cat_stove'), ('P', 0.2, 'end'),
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
TWIST = T0['burst'] + 0.15

SFX = [
    (C + 'wind_whistle.mp3', 0.0, 0.3), (L + 'snow_crawl.mp3', T0['crawl'] + 0.1, 0.7), (C + 'snow_steps.mp3', T0['tracks'] + 0.2, 0.3),
    (L + 'chair_slam_snow.mp3', T0['burst'] - 0.05, 0.9),
    (C + 'vinyl_scratch.mp3', TWIST, 0.45), (L + 'steam_hiss_soft.mp3', TWIST, 0.5),
    (L + 'carrot_crunch.mp3', T0['pickle'] + 1.4, 0.8),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'amb_winter_yard.mp3', 8.0, 0.0, T0['burst'], 0.9, True, None),
    (MUS + 'operation_sneaky_15s.mp3', 15.0, 0.0, TWIST, 0.75, True, VOICE_DIP),
    (CM + 'komiku_weekly_fair.mp3', 60.0, TWIST + 0.3, DUR, 0.8, True, VOICE_DIP),
]
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.1, 'lyuba': 2.2}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
