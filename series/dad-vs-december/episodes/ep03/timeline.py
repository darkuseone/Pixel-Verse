"""S01E03 «$847 FOR LIGHTS?!» — timing (ep03.py) and audio (mix.py). Voices: voice/ep03_t."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep03'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0

VOICE, _e = CM.seq([
    ('r1', 'ron', "Eight hundred forty-seven dollars? For ELECTRICITY?!"),
    ('l1', 'linda', "Ron. You put up forty THOUSAND lights."),
    ('r2', 'ron', "Because CHAD put up thirty-nine thousand!"),
    ('t1', 'tinsel', "It's a war. The power company is WINNING."),
    ('r3', 'ron', "Relax. I got a SYSTEM. Timers. Everything off at MIDNIGHT."),
    ('t2', 'tinsel', "It's one A.M. Look at Chad's house.", 0.2),
    ('r4', 'ron', "How is Chad's still ON?"),
    ('r5', 'ron', "That's MY outlet!", 0.5),
    ('c1', 'chad', "Neighbors share, bro! Merry Christmas!"),
    ('l2', 'linda', "Ron. We paid for BOTH houses."),
    ('r6', 'ron', "Merry Christmas, CHAD.", 0.1),
    ('t3', 'tinsel', "Send this to the neighbor with the extension cord.", 0.6),
    ('c2', 'chad', "All good, bro! I'm on the Hendersons' now!", 0.15),
])
DUR = round(_e + 0.8, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['l1'] - 0.05, T['r2'] - 0.05, T['t1'] - 0.05, T['r3'] - 0.05, T['t2'] - 0.15, T['r4'] - 0.05, T['r5'] - 0.55,
        T['c1'] - 0.05, T['l2'] - 0.05, T['r6'] - 0.05, T['t3'] - 0.05, T['c2'] - 0.1, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'linda', 'chad39', 'war', 'timers', 'oneam', 'still', 'twist', 'share', 'both', 'unplug', 'send', 'hendersons']
TWIST = CUTS[7]

X, L = CM.X, CM.L
SFX = [
    (L + 'gong_strong.mp3', 0.05, 0.25),
    (L + 'cloth_rustle.mp3', 0.3, 0.3),
    (L + 'bottle_clink.mp3', T['l1'] + 0.3, 0.3),
    (L + 'snow_steps.mp3', T['r2'] - 0.2, 0.4),
    (L + 'wind_whistle.mp3', T['t1'], 0.18),
    (L + 'phone_key_click.mp3', T['r3'] + 1.8, 0.45),
    (X + 'power_down.mp3', E['r3'] - 0.2, 0.55),
    (L + 'snow_steps.mp3', T['r4'] + 0.6, 0.4),
    (L + 'whoosh_1.mp3', TWIST - 0.1, 0.45),
    (X + 'sleigh_sting.mp3', TWIST + 0.2, 0.4),
    (L + 'vinyl_scratch.mp3', T['r5'] + 0.1, 0.35),
    (X + 'power_down.mp3', T['r6'] + 0.4, 0.6),
    (X + 'inflatable_deflate.mp3', T['r6'] + 0.7, 0.7),
    (L + 'rimshot_joke.mp3', E['r6'] + 0.2, 0.3),
    (L + 'snow_steps.mp3', T['c2'] - 0.2, 0.3),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.45),
]
BEDS = CM.beds(DUR, X + 'winter_night_loop.mp3', t_cut=TWIST, amb_vol=0.30)
VGAIN, VFX = CM.VGAIN, CM.VFX
