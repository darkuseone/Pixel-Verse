"""3D-скетч 6 «Не ешь! Это на Новый год!» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d06'
FPS = 30
LUFS = -14.0
VEP = 'k3d06_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(r1='Новый', g1='четырнадцатое!', r2='замок!', c1='Строгий.', v1='преграда.', g2='гений.', r3='испортилось', v2='как?',
            r4='доедать.', g3='испортилось.', c2='Традиция.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'r1', 'hook'), ('L', 'g1', 'gena'), ('L', 'r2', 'lock'), ('L', 'c1', 'cat'), ('L', 'v1', 'night'), ('L', 'g2', 'door'),
    ('P', 0.6, 'twist'), ('L', 'r3', 'reveal'), ('L', 'v2', 'howis'), ('L', 'r4', 'spoiled'), ('P', 0.75, 'burp'), ('L', 'g3', 'sit'),
    ('L', 'c2', 'button'), ('P', 0.4, 'button'),
]
PAD = 0.06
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
TWIST = T0['twist']                            # the fridge is empty — click — Raisa at the table with all the food

SFX = [
    (C + 'fridge_door.mp3', 0.0, 0.55), (S + 'spoon_bowl.mp3', 0.9, 0.3), (C + 'freezer_close.mp3', T0['gena'] - 0.44, 0.85),
    (C + 'slipper_steps.mp3', T0['gena'] + 0.1, 0.35, 0.0, 1.2),
    (S + 'chain_heavy.mp3', T0['lock'] + 0.05, 0.6), (S + 'chain_rattle.mp3', T0['lock'] + 1.0, 0.55), (S + 'chain_clink.mp3', T0['lock'] + 1.9, 0.5),
    (S + 'padlock_click.mp3', T0['lock'] + 2.45, 0.85), (S + 'chain_clink.mp3', T0['cat'] + 0.2, 0.3),
    (C + 'whoosh_1.mp3', T0['night'] - 0.1, 0.4), (C + 'floor_squeak.mp3', T0['night'] + 0.6, 0.45), (C + 'slipper_steps.mp3', T0['night'] + 0.2, 0.4, 0.0, 1.8),
    (S + 'screwdriver_turn.mp3', T0['door'] - 0.05, 0.55), (S + 'screw_drop.mp3', T0['door'] + 0.95, 0.6), (S + 'chain_rattle.mp3', T0['door'] + 1.15, 0.45),
    (C + 'chair_creak.mp3', T0['door'] + 1.2, 0.35),
    (S + 'switch_click.mp3', T0['twist'] + 0.28, 1.0), (C + 'vinyl_scratch.mp3', T0['twist'] + 0.32, 0.45),
    (S + 'spoon_bowl.mp3', T0['reveal'] + 0.3, 0.55), (S + 'eat_salad.mp3', T0['reveal'] + 1.2, 0.35, 0.0, 1.4),
    (S + 'spoon_plate.mp3', T0['spoiled'] + 1.0, 0.5), (S + 'burp_small.mp3', T0['burp'] + 0.05, 0.6),
    (C + 'slipper_steps.mp3', T0['sit'] + 0.0, 0.35, 0.0, 0.7), (S + 'spoon_bowl.mp3', T0['sit'] + 1.4, 0.5), (S + 'crunch_bite.mp3', T0['button'] + 0.05, 0.45),
    (C + 'rimshot_joke.mp3', T0['button'] + 0.75, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'fridge_hum.mp3', 8.0, 0.0, DUR, 0.55, True, None),
    (S + 'clock_tick.mp3', 4.0, T0['night'], T0['reveal'], 0.6, True, None),
    (CM + 'komiku_mandolin.mp3', 60.0, 0.0, T0['night'], 0.75, True, VOICE_DIP),
    (MUS + 'operation_sneaky_15s.mp3', 15.0, T0['night'], TWIST + 0.3, 0.6, True, VOICE_DIP),
    (CM + 'komiku_shoe_shop.mp3', 60.0, T0['reveal'], DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 1.9, 'raisa': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
