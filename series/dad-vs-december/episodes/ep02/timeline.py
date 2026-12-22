"""S01E02 «NO BONUS?!» — timing (ep02.py) and audio (mix.py). Voices: voice/ep02_t."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep02'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0

VOICE, _e = CM.seq([
    ('r1', 'ron', "No bonus this year? Relax. I got a SYSTEM: win the white elephant."),
    ('t1', 'tinsel', "Twenty-five dollar limit. He regifted a FRUITCAKE. Noted."),
    ('f1', 'fenwick', "Grand prize is in the GOLD box! Three steals MAX!"),
    ('r2', 'ron', "STEAL! From the intern."),
    ('t2', 'tinsel', "He robbed a guy making eleven an HOUR."),
    ('f2', 'fenwick', "Third steal! The box is FROZEN!"),
    ('r3', 'ron', "That's a Christmas BONUS, baby!"),
    ('f3', 'fenwick', "One extra paid day off: December TWENTY-FIFTH!", 0.25),
    ('r4', 'ron', "We're CLOSED on December twenty-fifth.", 0.2),
    ('f4', 'fenwick', "I know! It costs me NOTHING!"),
    ('t3', 'tinsel', "Send this to whoever got a pizza party instead of a bonus.", 0.1),
    ('r5', 'ron', "I stole a Friday I already HAD.", 0.1),
])
DUR = round(_e + 0.8, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['t1'] - 0.05, T['f1'] - 0.05, T['r2'] - 0.05, T['t2'] - 0.05, T['f2'] - 0.05, T['r3'] - 0.05, T['f3'] - 0.3,
        T['r4'] - 0.05, T['f4'] - 0.05, T['t3'] - 0.05, T['r5'] - 0.05, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'limit', 'gold', 'steal', 'intern', 'frozen', 'bonus', 'twist', 'closed', 'nothing', 'send', 'friday']
TWIST = CUTS[7]

X, L = CM.X, CM.L
SFX = [
    (X + 'mic_feedback.mp3', 0.0, 0.5),
    (L + 'cloth_rustle.mp3', 0.4, 0.3),
    (L + 'canvas_bag_drop.mp3', T['t1'] + 1.6, 0.4),
    (X + 'mic_feedback.mp3', T['f1'] - 0.2, 0.45),
    (X + 'office_cheer.mp3', T['f1'] + 2.2, 0.35),
    (L + 'whoosh_1.mp3', T['r2'] - 0.1, 0.4),
    (L + 'steps_concrete.mp3', T['t2'], 0.3),
    (X + 'office_cheer.mp3', T['f2'] + 1.2, 0.5),
    (X + 'sleigh_sting.mp3', T['r3'] + 0.2, 0.5),
    (L + 'zipper.mp3', TWIST + 0.05, 0.35),
    (L + 'whoosh_3.mp3', TWIST - 0.1, 0.4),
    (X + 'sleigh_sting.mp3', TWIST + 0.3, 0.4),
    (L + 'vinyl_scratch.mp3', T['r4'] + 0.1, 0.35),
    (X + 'cash_register.mp3', T['f4'] + 1.2, 0.55),
    (L + 'rimshot_joke.mp3', E['f4'] + 0.02, 0.35),
    (L + 'chair_creak.mp3', T['r5'] - 0.2, 0.35),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.45),
]
BEDS = CM.beds(DUR, X + 'party_loop.mp3', t_cut=TWIST, amb_vol=0.30)
VGAIN, VFX = CM.VGAIN, CM.VFX
