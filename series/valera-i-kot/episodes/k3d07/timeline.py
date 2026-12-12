"""3D-скетч 7 «Где моя машина?!» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d07'
FPS = 30
LUFS = -14.0
VEP = 'k3d07_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='машина?!', c1='сугробом.', v2='армии!', z1='не', v3='Красная', v4='Есть!', s1='Выручили!', v5='где?', c2='Сам.', c3='Весной')
def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'c1', 'cat'), ('L', 'v2', 'dig'), ('L', 'z1', 'zina'), ('L', 'v3', 'order'), ('L', 'v4', 'done'),
    ('P', 0.3, 'done'), ('L', 's1', 'twist'), ('P', 1.6, 'drive'), ('L', 'v5', 'where'), ('P', 0.85, 'where'), ('L', 'c2', 'cat2'),
    ('P', 1.25, 'dump'), ('L', 'c3', 'button'), ('P', 0.4, 'button'),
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
TWIST = T0['twist']                            # Semenych with the keys: «Валерий, благодарю! Выручили!» — the red car was his

SFX = [
    (C + 'snow_steps.mp3', 0.0, 0.6, 0.0, 1.4), (S + 'snow_shovel_dig.mp3', 0.3, 0.5, 0.0, 1.6), (C + 'cloth_rustle.mp3', T0['cat'] + 0.2, 0.3),
    (S + 'snow_shovel_dig.mp3', T0['dig'] + 0.0, 0.75), (S + 'snow_whump.mp3', T0['dig'] + 0.75, 0.55), (S + 'snow_whump.mp3', T0['dig'] + 2.1, 0.6),
    (C + 'whoosh_1.mp3', T0['dig'] + 1.4, 0.35), (S + 'snow_whump.mp3', T0['dig'] + 3.45, 0.55),
    (S + 'hatch_creak.mp3', T0['zina'] - 0.1, 0.55), (S + 'snow_shovel_dig.mp3', T0['order'] + 0.4, 0.6, 0.0, 2.2),
    (S + 'snow_whump.mp3', T0['order'] + 1.6, 0.45), (C + 'cloth_rustle.mp3', T0['done'] + 0.1, 0.45), (C + 'boing_cartoon.mp3', T0['done'] + 0.15, 0.25),
    (C + 'snow_steps.mp3', T0['twist'] - 0.2, 0.55, 0.0, 1.3), (S + 'key_fob_chirp.mp3', T0['twist'] + 1.2, 0.7),
    (C + 'vinyl_scratch.mp3', T0['twist'] + 0.05, 0.4),
    (C + 'freezer_close.mp3', T0['drive'] - 0.05, 0.6), (S + 'old_car_start_go.mp3', T0['drive'] + 0.05, 0.85),
    (C + 'wind_whistle.mp3', T0['where'] + 0.2, 0.35, 0.0, 2.4), (C + 'rimshot_joke.mp3', T0['cat2'] + 1.55, 0.3),
    (S + 'grader_pass.mp3', T0['cat2'] + 0.5, 0.75), (S + 'snow_whump.mp3', T0['dump'] + 0.5, 0.9), (S + 'snow_whump.mp3', T0['dump'] + 0.8, 0.6),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'amb_winter_yard.mp3', 8.0, 0.0, DUR, 0.6, True, None),
    (CM + 'komiku_fetch_contest.mp3', 60.0, 0.0, TWIST, 0.75, True, VOICE_DIP),
    (CM + 'komiku_shoe_shop.mp3', 60.0, T0['drive'] + 1.2, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'semenych': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
