"""S03E04 «Кто уронил ёлку?!» — timing for video (s3e04.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 's3e04'
FPS = 30
LUFS = -14.0
VEP = 's3e04_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='ёлку?!', c1='я.', v2='чья?!', c2='Подарок.', v3='камеру!', v4='попадёшься.', c3='точно.', v5='посмотрим!',
            v6='потанцуем…', c4='я.', v7='учения!', c5='учениях.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'c1', 'cat_top'), ('L', 'v2', 'v_tinsel'), ('L', 'c2', 'cat_gift'), ('L', 'v3', 'v_post'),
    ('P', 1.0, 'setup'), ('L', 'v4', 'night'), ('L', 'c3', 'night_cat'), ('L', 'v5', 'morning'), ('P', 1.6, 'rec'),
    ('L', 'v6', 'rec2'), ('P', 0.7, 'fall'), ('L', 'c4', 'cat_said'), ('L', 'v7', 'v_drill'), ('L', 'c5', 'cat_end'), ('P', 0.3, 'end'),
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
TWIST = T0['rec']

SFX = [
    (S + 'tree_crash.mp3', 0.0, 0.35), (C + 'cloth_rustle.mp3', T0['cat_top'] + 0.1, 0.3),
    (C + 'keys_on_table.mp3', T0['setup'] + 0.05, 0.5), (S + 'cans_rattle.mp3', T0['setup'] + 0.45, 0.5),
    (S + 'snore_sleepy.mp3', T0['night'] + 0.3, 0.25), (S + 'tree_crash.mp3', T0['morning'] - 0.3, 0.7),
    (C + 'phone_key_click.mp3', TWIST - 0.1, 0.6), (C + 'vinyl_scratch.mp3', TWIST, 0.45), (S + 'eat_salad.mp3', TWIST + 0.4, 0.8),
    (S + 'tree_crash.mp3', T0['fall'] + 0.25, 1.0), (S + 'cans_rattle.mp3', T0['fall'] + 0.3, 0.6),
    (C + 'rimshot_joke.mp3', T0['cat_end'] + 1.9, 0.35),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, T0['night'], 0.8, True, VOICE_DIP),
    (MUS + 'operation_sneaky_15s.mp3', 15.0, T0['night'], TWIST, 0.75, True, VOICE_DIP),
    (CM + 'komiku_mandolin.mp3', 60.0, TWIST + 0.2, DUR, 0.8, True, VOICE_DIP),
]
VGAIN = {'valera': 2.0, 'cat': 2.1}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
