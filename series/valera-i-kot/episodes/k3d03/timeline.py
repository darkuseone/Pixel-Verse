"""3D-скетч 3 «Я только спросить» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d03'
FPS = 30
LUFS = -14.0
VEP = 'k3d03_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='спросить!', z1='утра.', l1='вторника.', v2='очереди!', z2='очереди.', v3='по-пластунски.', n1='Слушаю.',
            v4='последний?', n2='Следующий!', z3='сказали?!', v5='я.', l2='кто?', z4='спросить.', c1='тебя.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'z1', 'zina'), ('L', 'l1', 'lyuba'), ('L', 'v2', 'veteran'), ('L', 'z2', 'row'), ('L', 'v3', 'crawl'),
    ('P', 0.5, 'crawl'), ('L', 'n1', 'doctor'), ('L', 'v4', 'twist'), ('L', 'n2', 'twist'), ('L', 'z3', 'exit'), ('L', 'v5', 'last'),
    ('L', 'l2', 'callback'), ('L', 'z4', 'callback'), ('L', 'c1', 'cat'), ('P', 0.25, 'end'),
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
TWIST = T0['twist']                            # «Я только спросить: кто последний?»

SFX = [
    (C + 'steps_concrete.mp3', 0.0, 0.7), (C + 'chair_creak.mp3', T0['zina'] + 0.3, 0.5), (C + 'cloth_rustle.mp3', T0['veteran'], 0.5),
    (C + 'boing_cartoon.mp3', T0['row'] + 1.0, 0.25), (S + 'crawl_linoleum.mp3', T0['crawl'] + 0.8, 1.0), (S + 'crawl_linoleum.mp3', T0['crawl'] + 2.4, 0.9),
    (C + 'door_apartment_open.mp3', T0['doctor'] - 0.6, 0.7), (C + 'vinyl_scratch.mp3', TWIST + 1.6, 0.4),
    (C + 'door_apartment_close.mp3', T0['exit'] - 0.1, 0.7), (C + 'chair_creak.mp3', T0['last'] + 0.4, 0.6), (C + 'rimshot_joke.mp3', T0['cat'] + 1.2, 0.5),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'clinic_queue_amb.mp3', 8.0, 0.0, DUR, 0.8, True, None),
    (CM + 'komiku_shoe_shop.mp3', 60.0, 0.0, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'lyuba': 2.0, 'nina': 2.1}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
