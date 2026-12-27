"""S03E02 «5 000 за ёлку?!» — timing for video (s3e02.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 's3e02'
FPS = 30
LUFS = -14.0
VEP = 's3e02_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='лысую?!', t1='Была.', c1='отдельно.', v2='бесплатно', t2='лес.', v3='тысячи!', t3='три.', v4='Тысяча!', t4='Ладно.',
            v5='Пятьсот!', t5='девяносто.', v6='остальная', t6='остальные', c2='уроню.', v7='пятьсот!')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 't1', 'tam1'), ('L', 'c1', 'cat_bucket'), ('L', 'v2', 'v_forest'), ('L', 't2', 'tam2'),
    ('L', 'v3', 'slam'), ('L', 't3', 'saw1'), ('L', 'v4', 'v_1000'), ('L', 't4', 'saw2'), ('L', 'v5', 'v_500'), ('L', 't5', 'tam_deal'),
    ('P', 0.5, 'reveal'), ('L', 'v6', 'v_where'), ('L', 't6', 'tam_rest'), ('P', 0.6, 'home'), ('L', 'c2', 'cat_home'),
    ('L', 'v7', 'salute'), ('P', 0.8, 'snap'),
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
TWIST = T0['tam_deal'] + 0.25                 # «Договорились» — she sets the 20-cm top on the counter

SFX = [
    (S + 'snow_whump.mp3', 0.05, 0.35), (C + 'snow_steps.mp3', T0['v_forest'], 0.4),
    (C + 'anvil_clank.mp3', T0['slam'] + 0.55, 0.45),
    (S + 'saw_wood.mp3', T0['saw1'] + 0.2, 0.8), (S + 'saw_wood.mp3', T0['saw2'] + 0.05, 0.8),
    (C + 'vinyl_scratch.mp3', TWIST, 0.5), (C + 'boing_cartoon.mp3', TWIST + 0.35, 0.35),
    (C + 'door_apartment_close.mp3', T0['home'] + 0.1, 0.45), (S + 'ornament_clink.mp3', T0['home'] + 0.55, 0.6),
    (S + 'twig_snap_ornament.mp3', T0['snap'] + 0.05, 0.9),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'amb_winter_yard.mp3', 8.0, 0.0, T0['home'], 0.9, True, None),
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, TWIST, 0.8, True, VOICE_DIP),
    (CM + 'komiku_mandolin.mp3', 60.0, TWIST + 0.4, DUR, 0.8, True, VOICE_DIP),
]
VGAIN = {'valera': 2.0, 'cat': 2.1, 'tamara': 2.1}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
