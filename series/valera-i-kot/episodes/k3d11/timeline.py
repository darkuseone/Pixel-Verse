"""3D-скетч 11 «Гирлянда не горит!» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d11'
FPS = 30
LUFS = -14.0
VEP = 'k3d11_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='горит!', c1='цепь.', v2='обезврежу!', v3='двенадцатая…', g1='ёлку', v4='Включаю!', g2='куда?', v5='есть.', c2='Колбасой.')
def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'c1', 'cat'), ('L', 'v2', 'valera'), ('L', 'v3', 'count'), ('L', 'g1', 'gena'),
    ('L', 'v4', 'plug'), ('P', 1.8, 'twist'), ('L', 'g2', 'gena2'), ('P', 0.5, 'gena2'), ('L', 'v5', 'valera2'),
    ('L', 'c2', 'button'), ('P', 0.45, 'button'),
]
PAD = 0.07
SHOTS, VOICE = [], []
t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        name = b[2]
    else:
        d = b[1]; name = b[2]
    if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] += d
    else: SHOTS.append(dict(name=name, t0=t, t1=t + d, key=b[1] if b[0] == 'L' else None))
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]
T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['twist']                            # the garland lights up — all of it on the cat: the problem solved, but not there

SFX = [
    (S + 'chain_clink.mp3', 0.0, 0.3), (C + 'cloth_rustle.mp3', 0.2, 0.5), (S + 'ornament_clink.mp3', 1.2, 0.4),
    (C + 'whoosh_1.mp3', T0['cat'] + 0.05, 0.2), (C + 'cloth_rustle.mp3', T0['valera'] + 0.2, 0.45),
    (S + 'screwdriver_turn.mp3', T0['count'] + 0.2, 0.35), (S + 'ornament_clink.mp3', T0['count'] + 1.4, 0.35),
    (S + 'screw_drop.mp3', T0['count'] + 2.6, 0.4), (C + 'door_apartment_open.mp3', T0['gena'] - 0.2, 0.5),
    (C + 'slipper_steps.mp3', T0['gena'] + 0.4, 0.4), (S + 'screwdriver_turn.mp3', T0['plug'] + 0.1, 0.35),
    (S + 'switch_click.mp3', TWIST - 0.05, 1.0), (S + 'floodlights_on.mp3', TWIST + 0.05, 0.6),
    (C + 'boing_cartoon.mp3', TWIST + 0.6, 0.2), (C + 'cloth_rustle.mp3', T0['gena2'] + 0.3, 0.35),
    (C + 'whoosh_3.mp3', T0['valera2'] + 0.05, 0.3), (S + 'ornament_clink.mp3', T0['button'] + 0.4, 0.35),
    (C + 'rimshot_joke.mp3', T0['button'] + 2.3, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_shoe_shop.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_weekly_fair.mp3', 60.0, TWIST + 0.4, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
