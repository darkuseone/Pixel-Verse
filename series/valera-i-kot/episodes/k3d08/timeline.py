"""3D-скетч 8 «Передайте за проезд!» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d08'
FPS = 30
LUFS = -14.0
VEP = 'k3d08_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='проезд!', z1='Пятьсот?!', v2='остановочке!', l1='заявлению.', z2='недействительно!', v3='Конечная?!', z3='обратно.', c1='заявлением.')
def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('P', 0.85, 'pass'), ('L', 'z1', 'zina'), ('L', 'v2', 'stop'), ('P', 0.95, 'sign'), ('L', 'l1', 'form'),
    ('P', 0.75, 'write'), ('L', 'z2', 'seal'), ('P', 0.55, 'stamp'), ('P', 1.5, 'twist'), ('L', 'v3', 'shout'), ('L', 'z3', 'back'),
    ('L', 'c1', 'button'), ('P', 0.45, 'button'),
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
TWIST = T0['twist']                            # the bus stops: «КОНЕЧНАЯ. ПАРК» — the application approved, the stop is the depot

SFX = [
    (C + 'cloth_rustle.mp3', 0.9, 0.4), (C + 'cloth_rustle.mp3', T0['pass'] + 0.3, 0.35), (C + 'whoosh_3.mp3', T0['pass'] + 0.05, 0.3),
    (C + 'boing_cartoon.mp3', T0['zina'] + 0.1, 0.2), (C + 'cloth_rustle.mp3', T0['sign'] + 0.1, 0.45),
    (C + 'cloth_rustle.mp3', T0['form'] + 0.4, 0.45), (S + 'pen_scribble.mp3', T0['write'] - 0.1, 0.8),
    (S + 'rubber_stamp.mp3', T0['stamp'] + 0.18, 1.0), (C + 'car_arrive_stop.mp3', T0['twist'] - 0.25, 0.7),
    (C + 'vinyl_scratch.mp3', T0['twist'] + 0.55, 0.4), (C + 'sliding_door_open.mp3', T0['twist'] + 0.7, 0.55),
    (C + 'cloth_rustle.mp3', T0['back'] + 0.2, 0.4), (C + 'rimshot_joke.mp3', T0['button'] + 1.6, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'gazelle_rumble.mp3', 8.0, 0.0, TWIST - 0.1, 0.55, True, None),
    (C + 'wind_inside_1.mp3', 12.0, 0.0, DUR, 0.25, True, None),
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, TWIST, 0.7, True, VOICE_DIP),
    (CM + 'komiku_shoe_shop.mp3', 60.0, TWIST + 0.8, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'lyuba': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
