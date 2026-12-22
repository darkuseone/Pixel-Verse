"""S01E06 «$79 FOR SANTA?!» (season finale) — timing (ep06.py) and audio (mix.py). Voices: voice/ep06_t."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep06'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0

VOICE, _e = CM.seq([
    ('r1', 'ron', "Seventy-nine ninety-nine for a PHOTO with Santa?!"),
    ('f1', 'fenwick', "Digital only. Prints are EXTRA."),
    ('r2', 'ron', "Relax. I got a SYSTEM."),
    ('t1', 'tinsel', "He's been Santa for six seconds. He's already a COMPETITOR.", 0.6),
    ('f2', 'fenwick', "Hey! That's an unlicensed SANTA!"),
    ('r3', 'ron', "Ho ho! You can't license JOY, Fenwick!"),
    ('f3', 'fenwick', "Our Santa just QUIT. Please. Be our Santa!", 2.3),
    ('k1', 'kay', "Dad?", 0.25),
    ('r4', 'ron', "Ho ho! And what do you want for Christmas?"),
    ('k2', 'kay', "For you to stop. Also, the photo's seventy-nine ninety-nine."),
    ('t2', 'tinsel', "Send this to whoever paid eighty bucks for a photo."),
    ('r5', 'ron', "I'm SANTA. And I still paid for the photo.", 0.1),
    ('t3', 'tinsel', "Final report: naughty list. Noted."),
])
DUR = round(_e + 0.95, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['f1'] - 0.05, T['r2'] - 0.05, T['t1'] - 0.3, T['f2'] - 0.05, T['r3'] - 0.05, E['r3'] + 0.3, T['f3'] + 0.6,
        T['k1'] - 0.25, T['r4'] - 0.05, T['k2'] - 0.05, T['t2'] - 0.05, T['r5'] - 0.1, T['t3'] - 0.05, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'extra', 'system', 'competitor', 'unlicensed', 'joy', 'quit', 'twist', 'kay', 'hoho', 'stop', 'send', 'paid',
         'noted']
TWIST = CUTS[7]

X, L = CM.X, CM.L
SFX = [
    (L + 'gong_strong.mp3', 0.05, 0.22),
    (X + 'cash_register.mp3', T['f1'] + 1.2, 0.4),
    (L + 'zipper.mp3', T['r2'] + 0.3, 0.4),
    (L + 'cloth_rustle.mp3', T['r2'] + 0.9, 0.4),
    (L + 'chair_creak.mp3', E['r2'] + 0.2, 0.35),
    (L + 'rimshot_joke.mp3', E['t1'] + 0.05, 0.28),
    (L + 'whoosh_1.mp3', T['f2'] - 0.1, 0.35),
    (X + 'sleigh_sting.mp3', T['r3'] + 0.1, 0.3),
    (L + 'sms_message.mp3', E['r3'] + 0.4, 0.45),
    (L + 'cloth_rustle.mp3', E['r3'] + 1.0, 0.35),
    (L + 'slipper_steps.mp3', E['r3'] + 1.3, 0.3),
    (L + 'whoosh_3.mp3', TWIST - 0.05, 0.4),
    (X + 'sleigh_sting.mp3', T['f3'] + 0.7, 0.45),
    (X + 'ringlight_click.mp3', T['k1'] - 0.3, 0.45),
    (L + 'vinyl_scratch.mp3', T['k2'] + 1.3, 0.3),
    (X + 'cash_register.mp3', T['r5'] + 1.2, 0.45),
    (L + 'phone_key_click.mp3', T['r5'] + 0.4, 0.45),
    (X + 'marker_scribble.mp3', T['t3'] + 0.6, 0.4),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.5),
]
BEDS = CM.beds(DUR, X + 'mall_loop.mp3', t_cut=TWIST, amb_vol=0.25)
VGAIN, VFX = CM.VGAIN, CM.VFX
