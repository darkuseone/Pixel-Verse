"""3D-скетч 18 «Проспали?!» — timing for video (k3d18.py) and audio (mix.py). Built from BEATS:
  ('L', key, shots)  a line (voice/k3d18_t/<key>.mp3) + PAD; shots = name or [(name, sec|None), ...] cuts inside the line
  ('P', sec, shot)   a silent beat.   A new view every ~2 s, the camera never parks."""
import json, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
SLUG = 'valera-i-kot'
EP = 'k3d18'
FPS = 30
LUFS = -14.0
VEP = 'k3d18_t'
S = f'series/{SLUG}/sfx/'
C = 'library/cc0/sfx/'
CM = 'library/cc0/music/'

LINES = json.load(open(ROOT / 'series' / SLUG / 'voice' / EP / 'lines.json'))
SAY = dict(v2='Ничего не съедено! Подъём!', v3='С Новым годом!')          # the takes are trimmed (voice/k3d18_t), captions follow
EMPH = dict(v1='проспали!', c1='вечера.', v2='Подъём!', v3='годом!', z1='проспала!', g1='я!', v4='Ура-а!', c2='тридцатое.', z2='съели!',
            v5='репетиция!', c3='пережил.')


def _cap(k):
    c = SAY.get(k) or ' '.join(LINES[k][1].split(']')[-1].replace('́', '').replace('...', '…').split())
    if k == 'v4': c = 'Догоняем! Три! Два! Один! Ура-а!'
    if k == 'v5': c = 'Отставить панику! Это была репетиция!'
    e = EMPH.get(k)
    return c.replace(e, e.upper()) if e and e in c else c


def _dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout)


CLIP = {k: _dur(ROOT / 'series' / SLUG / 'voice' / VEP / f'{k}.mp3') for k in LINES}

BEATS = [
    ('L', 'v1', [('hook', 1.25), ('feast', None)]),
    ('L', 'c1', 'cat'),
    ('L', 'v2', [('full', 1.45), ('pot', None)]),
    ('L', 'v3', 'landing'),
    ('L', 'z1', 'zina'),
    ('L', 'g1', 'gena'),
    ('L', 'v4', [('count', 2.55), ('hooray', None)]),
    ('P', 0.9, 'eat'),
    ('L', 'c2', [('twist', 1.22), ('cal', None)]),
    ('P', 0.4, 'stun'),
    ('L', 'z2', [('how', 1.3), ('empty', None)]),
    ('L', 'v5', [('calm', 1.55), ('drill', None)]),
    ('L', 'c3', 'button'), ('P', 0.5, 'button'),
]
PAD = 0.06
SHOTS, VOICE = [], []


def _add(name, t, d, key=None):
    if SHOTS and SHOTS[-1]['name'] == name: SHOTS[-1]['t1'] += d
    else: SHOTS.append(dict(name=name, t0=t, t1=t + d, key=key))


t = 0.0
for b in BEATS:
    if b[0] == 'L':
        k = b[1]; d = CLIP[k] + PAD
        if k == 'c2':                                                  # the date is not spoilt by the caption: two halves of one take
            VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, 1.22, LINES[k][0], 'Сегодня…'))
            VOICE.append((k + 'b', VEP, k, round(t + 1.24, 3), 1.22, CLIP[k], LINES[k][0], 'ТРИДЦАТОЕ.'))
        else: VOICE.append((k, VEP, k, round(t + 0.02, 3), 0.0, CLIP[k], LINES[k][0], _cap(k)))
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
TWIST = T0['twist']                     # the calendar: it is the 30th — the feast is eaten a day early

SFX = [
    (S + 'alarm_bell_old.mp3', 0.0, 0.3), (C + 'cloth_rustle.mp3', 0.1, 0.5), (C + 'chair_creak.mp3', 0.15, 0.4),
    (C + 'whoosh_1.mp3', T0['feast'] - 0.05, 0.22), (S + 'ornament_clink.mp3', T0['feast'] + 0.4, 0.35),
    (C + 'whoosh_3.mp3', T0['cat'] - 0.05, 0.2), (S + 'clock_tick.mp3', T0['cat'] + 0.2, 0.3),
    (C + 'whoosh_1.mp3', T0['full'] - 0.05, 0.22),
    (C + 'pot_bang.mp3', T0['pot'] + 0.05, 0.45),
    (C + 'whoosh_3.mp3', T0['landing'] - 0.05, 0.22), (C + 'steps_concrete.mp3', T0['landing'] + 0.05, 0.4),
    (C + 'door_apartment_open.mp3', T0['zina'], 0.45), (S + 'steel_door_open.mp3', T0['gena'] - 0.05, 0.4),
    (C + 'whoosh_1.mp3', T0['count'] - 0.05, 0.22), (C + 'glasses_cheers.mp3', T0['count'] + 0.35, 0.6),
    (C + 'champagne_cork.mp3', T0['hooray'] - 0.02, 1.0), (C + 'crowd_cheer.mp3', T0['hooray'] + 0.05, 0.35),
    (C + 'party_horn.mp3', T0['hooray'] + 0.15, 0.3),
    (S + 'eat_salad.mp3', T0['eat'], 0.9), (S + 'spoon_plate.mp3', T0['eat'] + 0.15, 0.6), (S + 'spoon_bowl.mp3', T0['eat'] + 0.4, 0.5),
    (C + 'vinyl_scratch.mp3', T0['cal'] - 0.12, 0.4), (C + 'gong_strong.mp3', T0['cal'], 0.3),
    (S + 'spoon_plate.mp3', T0['stun'] + 0.05, 0.5),
    (C + 'whoosh_3.mp3', T0['empty'] - 0.05, 0.2), (S + 'spoon_bowl.mp3', T0['empty'] + 0.35, 0.45),
    (C + 'whoosh_1.mp3', T0['calm'] - 0.05, 0.22), (C + 'whoosh_3.mp3', T0['drill'] - 0.05, 0.2),
    (C + 'whoosh_1.mp3', T0['button'] - 0.05, 0.2), (C + 'rimshot_joke.mp3', DUR - 0.55, 0.3),
]

VOICE_DIP = 'equalizer=f=1500:t=q:w=0.7:g=-7,equalizer=f=3200:t=q:w=1:g=-4'
BEDS = [
    (CM + 'komiku_fetch_contest.mp3', 60.0, 0.0, T0['cal'] - 0.1, 0.75, True, VOICE_DIP),
    (CM + 'komiku_shoe_shop.mp3', 60.0, T0['how'], DUR, 0.65, True, VOICE_DIP),
]
VFX = {}
VGAIN = {'valera': 2.0, 'cat': 2.1, 'gena': 2.0, 'zina': 2.0}

if __name__ == '__main__':
    for i, s in enumerate(SHOTS): print(f"{i:2d} {s['t0']:6.2f} {s['t1'] - s['t0']:5.2f} {s['name']} {s.get('key') or ''}")
    print('DUR', DUR, 'twist', round(TWIST, 2), f'{TWIST / DUR:.0%}')
