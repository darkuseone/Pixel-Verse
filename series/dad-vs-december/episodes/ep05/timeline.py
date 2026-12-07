"""S01E05 «$400 FOR A TOY?!» — timing (ep05.py) and audio (mix.py). Voices: voice/ep05_t."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep05'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0

VOICE, _e = CM.seq([
    ('r1', 'ron', "Store price: twenty bucks. I'm paying FOUR hundred."),
    ('t1', 'tinsel', "For a toy called Gloomie. Noted."),
    ('c1', 'chad', "Last Gloomie in Jersey, bro. Four hundred. FIRM."),
    ('r2', 'ron', "Relax. I got a SYSTEM. Four easy PAYMENTS."),
    ('t2', 'tinsel', "He's financing a plush toy. Like a HONDA."),
    ('r3', 'ron', "Kay! I GOT it! The last Gloomie!", 0.3),
    ('k1', 'kay', "Dad. Gloomies are OVER. Since Tuesday."),
    ('r4', 'ron', "It came out a WEEK ago!"),
    ('k2', 'kay', "Exactly. Now everyone wants a ROCK."),
    ('c2', 'chad', "Wanna sell it back? Twenty bucks, bro.", 0.3),
    ('t3', 'tinsel', "Send this to a parent who paid scalper prices.", 0.2),
    ('r5', 'ron', "Relax. We have a whole DRIVEWAY.", 0.3),
])
DUR = round(_e + 2.0, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['t1'] - 0.05, T['c1'] - 0.05, T['r2'] - 0.05, T['t2'] - 0.05, T['r3'] - 0.3, T['k1'] - 0.05, T['r4'] - 0.05,
        T['k2'] - 0.05, T['c2'] - 0.3, T['t3'] - 0.05, T['r5'] - 0.3, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'gloomie', 'trunk', 'payl8r', 'honda', 'kay', 'twist', 'week', 'rock', 'sellback', 'send', 'driveway']
TWIST = CUTS[6]

X, L = CM.X, CM.L
SFX = [
    (L + 'gong_strong.mp3', 0.05, 0.22),
    (L + 'wind_whistle.mp3', 0.2, 0.2),
    (L + 'snow_steps.mp3', T['t1'] - 0.3, 0.3),
    (X + 'trunk_open.mp3', T['c1'] - 0.2, 0.55),
    (L + 'canvas_bag_drop.mp3', T['c1'] + 1.6, 0.3),
    (L + 'phone_key_click.mp3', T['r2'] + 1.4, 0.45),
    (X + 'cash_register.mp3', E['r2'] - 0.2, 0.45),
    (L + 'rimshot_joke.mp3', E['t2'] + 0.05, 0.3),
    (L + 'door_apartment_open.mp3', T['r3'] - 0.35, 0.45),
    (X + 'stair_creak.mp3', T['r3'] + 0.4, 0.3),
    (L + 'whoosh_1.mp3', TWIST - 0.05, 0.4),
    (X + 'sleigh_sting.mp3', T['k1'] + 0.8, 0.4),
    (L + 'vinyl_scratch.mp3', T['r4'] + 0.1, 0.35),
    (L + 'sms_message.mp3', T['k2'] + 1.0, 0.45),
    (L + 'sms_message.mp3', T['c2'] - 0.25, 0.45),
    (L + 'boing_cartoon.mp3', E['c2'] + 0.05, 0.3),
    (L + 'snow_steps.mp3', T['r5'] - 0.3, 0.35),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.45),
]
BEDS = CM.beds(DUR, X + 'winter_night_loop.mp3', t_cut=TWIST, amb_vol=0.22)
VGAIN, VFX = CM.VGAIN, CM.VFX
