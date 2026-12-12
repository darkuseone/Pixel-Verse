"""3D-скетч 10 «Дед Мороз пришёл!» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d10'
FPS = 30
LUFS = -14.0
VEP = 'k3d10_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='стишок?', z1='подарки?', v2='уставу!', l1='девятом', v3='конкурс!', r1='стишок.', v4='колется…', r2='Двойка.', c1='совместительству.')
def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'z1', 'kids'), ('L', 'v2', 'valera'), ('L', 'l1', 'lyuba'), ('P', 0.6, 'stare'),
    ('L', 'v3', 'contest'), ('P', 0.45, 'contest'), ('L', 'r1', 'twist'), ('L', 'v4', 'stool'), ('P', 0.55, 'card'),
    ('L', 'r2', 'verdict'), ('L', 'c1', 'button'), ('P', 0.35, 'button'),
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
TWIST = T0['twist']                            # Raisa puts down a stool: «Дедушка, теперь ты — стишок» — the roles swap

SFX = [
    (S + 'sleigh_bells.mp3', 0.0, 0.5), (C + 'cloth_rustle.mp3', 0.4, 0.4), (C + 'chair_creak.mp3', T0['kids'] + 0.2, 0.5),
    (C + 'whoosh_1.mp3', T0['valera'] + 0.05, 0.25), (C + 'slipper_steps.mp3', T0['valera'] + 0.3, 0.35),
    (C + 'chair_creak.mp3', T0['lyuba'] + 0.4, 0.4), (C + 'boing_cartoon.mp3', T0['stare'] + 0.1, 0.25),
    (S + 'sleigh_bells.mp3', T0['contest'] + 0.2, 0.35), (C + 'chair_creak.mp3', TWIST - 0.15, 0.55),
    (S + 'piano_stab.mp3', TWIST + 0.02, 0.7), (C + 'canvas_bag_drop.mp3', TWIST + 0.35, 0.6),
    (C + 'floor_squeak.mp3', T0['stool'] + 0.1, 0.5), (C + 'cloth_rustle.mp3', T0['card'] + 0.05, 0.5),
    (C + 'vinyl_scratch.mp3', T0['card'] + 0.1, 0.3), (C + 'whoosh_3.mp3', T0['verdict'] + 0.05, 0.3),
    (C + 'canvas_bag_drop.mp3', T0['button'] + 0.3, 0.45), (S + 'sleigh_bells.mp3', T0['button'] + 0.6, 0.3),
    (C + 'rimshot_joke.mp3', T0['button'] + 2.6, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'hall_amb.mp3', 8.0, 0.0, DUR, 0.45, True, None),
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_mandolin.mp3', 60.0, TWIST + 0.5, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'lyuba': 2.0, 'raisa': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
