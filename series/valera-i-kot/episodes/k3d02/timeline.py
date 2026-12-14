"""3D-скетч 2 «Здесь рыбы нет» — timing for video (k3d01.py) and audio (mix.py). Built from BEATS:
  ('L', key, shot)   a line (voice/s3e02_t/<key>.mp3) + PAD;   ('P', sec, shot)   a silent beat"""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d02'
FPS = 30
LUFS = -14.0
VEP = 'k3d02_t'
S = f'series/{SLUG}/sfx/'
L = 'library/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'
MUS = f'series/{SLUG}/music/'
VFX = {}

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='уйдёт!', g1='клюёт?', v2='добурю', n1='нет.', v3='сказал?', g2='сверху.', v4='канцелярия?!', n2='катка.',
            z1='Клюёт?', v5='разведка!', n3='тысячи.', c1='Штраф.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', 'hook'), ('L', 'g1', 'gena'), ('L', 'v2', 'drill'), ('L', 'n1', 'voice'), ('P', 0.35, 'voice'), ('L', 'v3', 'look_up'),
    ('L', 'g2', 'gena_up'), ('L', 'v4', 'heaven'), ('P', 0.25, 'heaven'), ('L', 'n2', 'twist'), ('P', 0.5, 'twist'), ('L', 'z1', 'zina'),
    ('L', 'v5', 'salute'), ('L', 'n3', 'booth'), ('L', 'c1', 'cat'), ('P', 0.25, 'end'),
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
TWIST = T0['twist']                            # «Нет. Это директор катка.» — floodlights on, the lake is the city rink

SFX = [
    (S + 'ice_auger.mp3', 0.0, 0.7), (C + 'teeth_chatter.mp3', T0['gena'] + 0.1, 0.6), (S + 'ice_auger.mp3', T0['drill'], 0.9),
    (S + 'speaker_crackle.mp3', T0['voice'] - 0.15, 0.8), (C + 'snow_steps.mp3', T0['look_up'] + 0.2, 0.4),
    (C + 'gong_strong.mp3', T0['heaven'] + 0.05, 0.25), (S + 'speaker_crackle.mp3', TWIST - 0.15, 0.8),
    (S + 'floodlights_on.mp3', TWIST + 1.1, 1.0), (C + 'whoosh_3.mp3', TWIST + 1.15, 0.6), (S + 'skates_glide.mp3', TWIST + 2.0, 0.6),
    (S + 'skates_glide.mp3', T0['zina'] - 0.3, 0.9), (C + 'vinyl_scratch.mp3', T0['salute'], 0.35),
    (S + 'speaker_crackle.mp3', T0['booth'] - 0.1, 0.7), (C + 'rimshot_joke.mp3', T0['cat'] + 1.3, 0.5),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (S + 'amb_winter_yard.mp3', 8.0, 0.0, TWIST + 1.2, 0.9, True, None),
    (C + 'wind_whistle.mp3', 8.0, 0.0, TWIST + 1.2, 0.35, True, None),
    (CM + 'town_cheerful.mp3', 60.0, TWIST + 1.15, DUR, 0.85, True, VOICE_DIP),
]
LOUD = 'highpass=f=260,lowpass=f=4200,acompressor=threshold=0.1:ratio=4,aecho=0.8:0.55:140|260:0.35|0.22'
VFX = {'nina': LOUD}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 1.9, 'nina': 2.3, 'zina': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key', '')}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
