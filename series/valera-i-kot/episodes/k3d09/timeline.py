"""3D-скетч 8 «Последний майонез!» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d09'
FPS = 30
LUFS = -14.0
VEP = 'k3d09_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='последний!', z1='восьми', v2='армии!', z2='кашу!', v3='акции!', c1='Святое.', v4='Трофей!', t1='оливье', v5='магазин!', t2='ваш.', z3='утра.')
def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'z1', 'zina'), ('L', 'v2', 'valera'), ('L', 'z2', 'zina2'), ('P', 0.8, 'tug'), ('L', 'v3', 'trick'),
    ('P', 0.5, 'snatch'), ('L', 'c1', 'cat'), ('L', 'v4', 'till'), ('L', 't1', 'twist'), ('L', 'v5', 'outrage'), ('L', 't2', 'tamara'),
    ('L', 'z3', 'button'), ('P', 0.35, 'button'),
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
TWIST = T0['twist']                            # Tamara the cashier whispers: «Продайте мне» — the hunter asks the prey for help

SFX = [
    (S + 'jars_clink_crate.mp3', 0.05, 0.5), (C + 'cloth_rustle.mp3', 0.3, 0.45), (C + 'cloth_rustle.mp3', T0['zina'] + 0.2, 0.4),
    (C + 'whoosh_1.mp3', T0['valera'] + 0.05, 0.25), (C + 'cloth_rustle.mp3', T0['zina2'] + 0.1, 0.4),
    (C + 'boing_cartoon.mp3', T0['tug'] + 0.15, 0.25), (S + 'mandarins_tumble.mp3', T0['tug'] + 0.3, 0.9),
    (C + 'whoosh_3.mp3', T0['snatch'] + 0.05, 0.4), (C + 'slipper_steps.mp3', T0['snatch'] + 0.2, 0.4),
    (S + 'jar_lid_pop.mp3', T0['till'] + 0.25, 0.6), (S + 'checkout_beep.mp3', T0['till'] + 1.4, 3.0),
    (C + 'vinyl_scratch.mp3', TWIST + 0.05, 0.35), (S + 'checkout_beep.mp3', T0['tamara'] + 0.3, 3.0),
    (S + 'cart_roll_squeak.mp3', T0['button'] - 0.3, 0.8), (S + 'jars_clink_crate.mp3', T0['button'] + 1.2, 0.5),
    (C + 'rimshot_joke.mp3', T0['button'] + 2.4, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'store_amb.mp3', 8.0, 0.0, DUR, 0.5, True, None),
    (CM + 'komiku_fetch_contest.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_mandolin.mp3', 60.0, TWIST + 0.4, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'tamara': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
