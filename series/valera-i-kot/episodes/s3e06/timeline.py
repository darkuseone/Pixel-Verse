"""S03E06 «Оливье за 3 000?!» (финал сезона) — timing for video (s3e06.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 's3e06'
FPS = 30
LUFS = -14.0
VEP = 's3e06_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='оливье?!', t1='девяносто.', c1='дешевле.', v3='никому!', c2='посторожу.', v4='время?', n1='к вам?', g1='НАМ!',
            v5='всех!', c3='сдал.', n2='шубу', v6='один.', c4='Традиция.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 't1', 'tam'), ('L', 'c1', 'cat_basket'), ('L', 'v3', 'guard'), ('L', 'c2', 'cat_lick'),
    ('P', 0.6, 'clock'), ('L', 'v4', 'door'), ('L', 'n1', 'nina'), ('L', 'g1', 'crowd'), ('L', 'v5', 'v_all'), ('L', 'c3', 'fridge'),
    ('L', 'n2', 'shuba'), ('L', 'v6', 'table'), ('L', 'c4', 'cat_end'), ('P', 0.25, 'end'),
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
TWIST = T0['nina'] + 0.9                       # «…у нас свет отключили» — the one who always refused comes to ask

SFX = [
    (C + 'register_keys.mp3' if False else L + 'register_keys.mp3', 0.0, 0.6), (L + 'scanner_beep.mp3', 0.6, 0.4),
    (C + 'canvas_bag_drop.mp3', T0['cat_basket'] + 0.1, 0.4), (C + 'fridge_door.mp3', T0['guard'] + 0.1, 0.6),
    (L + 'sack_coins_thud.mp3' if False else C + 'chair_creak.mp3', T0['cat_lick'] + 0.3, 0.3),
    (C + 'doorbell_3.mp3', T0['clock'] + 0.05, 0.8), (C + 'door_apartment_open.mp3', T0['nina'] - 0.05, 0.6),
    (C + 'vinyl_scratch.mp3', TWIST, 0.4), (C + 'whoosh_1.mp3', T0['crowd'] - 0.05, 0.5),
    (C + 'fridge_door.mp3', T0['fridge'] - 0.1, 0.8), (C + 'boing_cartoon.mp3', T0['fridge'] + 0.3, 0.35),
    (S + 'ornament_clink.mp3', T0['table'] + 2.6, 0.8), (C + 'gong_strong.mp3', T0['cat_end'] - 0.05, 0.35),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_shoe_shop.mp3', 60.0, 0.0, T0['clock'], 0.8, True, VOICE_DIP),
    (MUS + 'new_year_15s.mp3', 15.0, T0['clock'], T0['crowd'], 0.75, True, VOICE_DIP),
    (CM + 'komiku_weekly_fair.mp3', 60.0, T0['crowd'], DUR, 0.85, True, VOICE_DIP),
]
VGAIN = {'valera': 2.0, 'cat': 2.1, 'tamara': 2.1, 'nina': 2.0, 'gena': 1.9}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
