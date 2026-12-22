"""S01E04 «DELIVERED?!» — timing (ep04.py) and audio (mix.py). Voices: voice/ep04_t."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep04'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0

VOICE, _e = CM.seq([
    ('r1', 'ron', "It says 'Delivered.' I'm ON the porch. There's no package!"),
    ('l1', 'linda', "Ron. That's the gift you PROMISED her."),
    ('r2', 'ron', "Relax. I got a SYSTEM. I'll chat with support."),
    ('h1', 'happi', "Hi! I'm Happi! Your package was DELIVERED!"),
    ('r3', 'ron', "It's NOT here! I want a HUMAN!"),
    ('h2', 'happi', "I heard: 'Hue-man.' Did you mean: buy it AGAIN?"),
    ('t1', 'tinsel', "He's yelled 'representative' SEVEN times. Noted."),
    ('h3', 'happi', "To report a missing package, upload a PHOTO of the package.", 0.2),
    ('r4', 'ron', "A photo of the package that is MISSING?!"),
    ('r5', 'ron', "Fine. I'll DRAW it.", 0.2),
    ('h4', 'happi', "Thanks! Package found: on your porch! Case CLOSED!", 0.55),
    ('r6', 'ron', "That's my DRAWING!"),
    ('t2', 'tinsel', "Send this to anyone who yelled 'representative' at a robot.", 0.2),
    ('r7', 'ron', "Found it.", 1.05),
    ('h5', 'happi', "Glad I could HELP!", 0.1),
])
DUR = round(_e + 0.9, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['l1'] - 0.05, T['r2'] - 0.05, T['h1'] - 0.05, T['r3'] - 0.05, T['h2'] - 0.05, T['t1'] - 0.05, T['h3'] - 0.05,
        T['r4'] - 0.05, T['r5'] - 0.05, T['h4'] - 0.1, T['r6'] - 0.05, T['t2'] - 0.05, T['r7'] - 1.05, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'linda', 'system', 'happi', 'human', 'hueman', 'noted', 'twist', 'missing', 'draw', 'found', 'drawing', 'send', 'box']
TWIST = CUTS[7]

X, L = CM.X, CM.L
SFX = [
    (L + 'gong_strong.mp3', 0.05, 0.22),
    (L + 'snow_steps.mp3', 0.2, 0.35),
    (L + 'sliding_door_open.mp3', T['l1'] - 0.4, 0.35),
    (L + 'phone_key_click.mp3', T['r2'] + 1.5, 0.45),
    (X + 'chat_pop.mp3', T['h1'] - 0.05, 0.5),
    (L + 'phone_key_click.mp3', T['r3'] + 0.2, 0.4),
    (X + 'chat_pop.mp3', T['h2'] - 0.05, 0.5),
    (X + 'cash_register.mp3', E['h2'] - 0.3, 0.4),
    (L + 'wind_whistle.mp3', T['t1'], 0.15),
    (L + 'whoosh_1.mp3', TWIST - 0.05, 0.45),
    (X + 'sleigh_sting.mp3', TWIST + 0.25, 0.4),
    (L + 'vinyl_scratch.mp3', T['r4'] + 0.2, 0.3),
    (X + 'marker_scribble.mp3', E['r5'] - 0.1, 0.55),
    (X + 'ringlight_click.mp3', T['h4'] - 0.45, 0.5),
    (X + 'chat_pop.mp3', T['h4'] - 0.05, 0.5),
    (L + 'rimshot_joke.mp3', E['r6'] + 0.1, 0.3),
    (L + 'whoosh_3.mp3', T['r7'] - 0.9, 0.4),
    (X + 'box_thud.mp3', T['r7'] - 0.5, 0.7),
    (L + 'boing_cartoon.mp3', T['r7'] - 0.42, 0.35),
    (X + 'chat_pop.mp3', T['h5'] - 0.05, 0.45),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.45),
]
BEDS = CM.beds(DUR, X + 'winter_night_loop.mp3', t_cut=TWIST, amb_vol=0.22)
VGAIN, VFX = CM.VGAIN, CM.VFX
