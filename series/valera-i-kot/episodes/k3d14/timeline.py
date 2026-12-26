"""3D-скетч 14 «Кто поёт в три ночи?!» (неделя 3, серия 3) — timing for video (k3d12.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d12_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   Rick's-Clips pace (owner 19.12.2026): a new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d14'
FPS = 30
LUFS = -14.0
VEP = 'k3d14_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
EMPH = dict(v1='устрою!', l1='юбилей!', v2='ругаться!', z1='холодец.', c1='ругаться.', g1='ночи!', v4='холодец!', c2='ругаться.')


def _cap(k):
    c = ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', [('hook', 1.75), ('clock', None)]),
    ('L', 'l1', [('door', 2.3), ('party', None)]),
    ('L', 'v2', 'valera'),
    ('L', 'z1', 'holo'),
    ('L', 'c1', 'cat'),
    ('P', 0.9, 'twist'),
    ('L', 'v3', [('sing', 1.9), ('dance', None)]),
    ('L', 'g1', 'gena'),
    ('L', 'v4', 'wave'),
    ('L', 'c2', 'button'), ('P', 0.5, 'button'),
]
PAD = 0.07
SHOTS, VOICE = [], []


def _add(name, t, d, key=None):
    if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] += d
    else: SHOTS.append(dict(name=name, t0=t, t1=t + d, key=key))


t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
        parts = [(b[2], None)] if isinstance(b[2], str) else b[2]
        tt = t
        for name, sec in parts:
            dd = sec if sec is not None else t + d - tt
            _add(name, tt, dd, k); tt += dd
    else:
        d = b[1]; _add(b[2], t, d)
    t += d
DUR = round(t, 3)
CUTS = [s['t0'] for s in SHOTS]
NAMES = [s['name'] for s in SHOTS]
T0 = {s['name']: s['t0'] for s in SHOTS}
TWIST = T0['twist']                     # 03:40 — the angry neighbour is on a chair with the mic, singing «Ой, мороз»

SFX = [
    (S + 'snore_sleepy.mp3', 0.0, 0.5), (S + 'clock_tick.mp3', T0['clock'], 0.7), (S + 'speaker_crackle.mp3', 0.25, 0.3),
    (C + 'whoosh_1.mp3', T0['door'] - 0.05, 0.25), (C + 'steps_concrete.mp3', T0['door'] - 0.6, 0.45), (C + 'door_apartment_open.mp3', T0['door'] + 0.05, 0.6),
    (S + 'party_grannies_amb.mp3', T0['door'] + 0.3, 0.3), (S + 'party_grannies_amb.mp3', T0['door'] + 6.3, 0.25),
    (C + 'whoosh_3.mp3', T0['party'] - 0.05, 0.22), (C + 'bottle_clink.mp3', T0['party'] + 0.6, 0.4),
    (C + 'whoosh_1.mp3', T0['valera'] - 0.05, 0.22),
    (S + 'spoon_plate.mp3', T0['holo'] + 0.3, 0.5), (C + 'boing_cartoon.mp3', T0['holo'] + 1.5, 0.18),
    (C + 'whoosh_3.mp3', T0['cat'] - 0.05, 0.2),
    (C + 'vinyl_scratch.mp3', TWIST - 0.05, 0.3), (S + 'speaker_crackle.mp3', TWIST + 0.15, 0.5), (C + 'boing_cartoon.mp3', TWIST + 0.5, 0.22),
    (S + 'party_grannies_amb.mp3', TWIST + 0.4, 0.3), (S + 'party_grannies_amb.mp3', TWIST + 6.4, 0.25),
    (C + 'whoosh_1.mp3', T0['dance'] - 0.05, 0.22), (C + 'floor_squeak.mp3', T0['dance'] + 0.3, 0.4),
    (C + 'door_apartment_open.mp3', T0['gena'] - 0.1, 0.5), (C + 'slipper_steps.mp3', T0['gena'] + 0.2, 0.4),
    (C + 'whoosh_3.mp3', T0['wave'] - 0.05, 0.22), (C + 'chair_creak.mp3', T0['wave'] + 0.3, 0.4),
    (C + 'whoosh_1.mp3', T0['button'] - 0.05, 0.22), (S + 'spoon_bowl.mp3', T0['button'] + 0.5, 0.4),
    (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_weekly_fair.mp3', 60.0, 0.0, T0['door'], 0.55, True, 'lowpass=f=320,' + VOICE_DIP),     # through the ceiling
    (CM + 'komiku_weekly_fair.mp3', 60.0, T0['door'], TWIST, 0.65, True, VOICE_DIP),
    (CM + 'komiku_fetch_contest.mp3', 60.0, TWIST + 0.4, DUR, 0.75, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'zina': 2.0, 'lyuba': 2.0, 'gena': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
