"""S01 BONUS (E07) «NO RECEIPT?!» — timing (ep07.py) and audio (mix.py). Voices: voice/ep07_t."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep07'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0
REPLAY = 1.56                              # how much of Ron's own voice message plays back from the line

VOICE, _e = CM.seq([
    ('r1', 'ron', "No receipt, no REFUND?! It's still got the BOW on!"),
    ('f1', 'fenwick', "Store credit only. Today it's worth FOUR dollars."),
    ('r2', 'ron', "It was SIXTY!"),
    ('t1', 'tinsel', "December twenty-sixth. He's returning his WIFE'S gift. She doesn't KNOW."),
    ('r3', 'ron', "She got me a bathroom SCALE. Relax. I got a SYSTEM."),
    ('r4', 'ron', "Hey, honey! LOVE the scale! Random question. Where's the RECEIPT?", 0.15),
], gap=0.07)
_t = _e + 1.15                             # sent swoosh ... ding in the line
VOICE.append(('p1', 'ep07_t', 'r4', round(_t, 2), 0.0, REPLAY, 'phone', "Hey, honey! LOVE the scale!"))
_v2, _e = CM.seq([
    ('l1', 'linda', "Ron."),
    ('r5', 'ron', "You said you were at YOGA!", 0.25),
    ('l2', 'linda', "You said you were at WORK."),
    ('l3', 'linda', "You got me a VACUUM. For CHRISTMAS.", 0.12),
    ('r7', 'ron', "You got me a SCALE!"),
    ('t2', 'tinsel', "Twelve years of marriage. ZERO receipts.", 0.1),
    ('t3', 'tinsel', "Send this to whoever bought you a vacuum."),
    ('f2', 'fenwick', "Together, that's ELEVEN dollars in store credit!"),
    ('l4', 'linda', "Okay. Best gift this YEAR.", 0.45),
    ('r8', 'ron', "Did you keep the receipt?", 0.15),
], start=_t + REPLAY + 0.55, gap=0.07)
VOICE += _v2
DUR = round(_e + 0.95, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['f1'] - 0.04, T['r2'] - 0.04, T['t1'] - 0.04, T['r3'] - 0.04, T['r4'] - 0.12, E['r4'] + 0.55, T['p1'] + 0.75, T['l1'] - 0.32,
        T['r5'] - 0.12, T['l2'] - 0.04, T['l3'] - 0.1, T['t2'] - 0.06, T['f2'] - 0.04, T['l4'] - 0.4, T['r8'] - 0.08, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'credit', 'sixty', 'wife', 'scale', 'voicemsg', 'ding', 'freeze', 'twist', 'yoga', 'work', 'vacuum', 'zero', 'eleven',
         'pretzel', 'receipt']
TWIST = CUTS[8]

X, L = CM.X, CM.L
SFX = [
    (X + 'service_bell.mp3', 0.0, 0.5),
    (X + 'box_thud.mp3', 0.12, 0.35),
    (X + 'scanner_beep.mp3', T['f1'] - 0.02, 0.35),
    (X + 'cash_register.mp3', T['f1'] + 1.9, 0.4),
    (L + 'cloth_rustle.mp3', T['r2'] + 0.1, 0.4),
    (L + 'slipper_steps.mp3', T['r2'] + 0.3, 0.3),
    (X + 'marker_scribble.mp3', T['t1'] + 1.4, 0.3),
    (L + 'whoosh_1.mp3', T['r3'] - 0.08, 0.3),
    (X + 'sleigh_sting.mp3', E['r3'] - 0.55, 0.3),
    (L + 'phone_key_click.mp3', T['r4'] - 0.1, 0.45),
    (X + 'msg_sent.mp3', E['r4'] + 0.12, 0.7),
    (L + 'sms_message.mp3', T['p1'] - 0.55, 0.6),
    (L + 'vinyl_scratch.mp3', T['p1'] + 0.78, 0.26),
    (X + 'box_slide.mp3', TWIST - 0.02, 0.7),
    (L + 'gong_strong.mp3', T['l1'] - 0.02, 0.22),
    (L + 'whoosh_3.mp3', T['r5'] - 0.15, 0.35),
    (L + 'cloth_rustle.mp3', T['l2'] + 0.1, 0.35),
    (X + 'box_thud.mp3', T['l3'] + 0.95, 0.35),
    (X + 'box_thud.mp3', T['r7'] + 0.8, 0.35),
    (L + 'rimshot_joke.mp3', E['t2'] - 0.02, 0.26),
    (X + 'scanner_beep.mp3', T['f2'] - 0.02, 0.3),
    (X + 'scanner_beep.mp3', T['f2'] + 0.22, 0.3),
    (X + 'cash_register.mp3', T['f2'] + 1.1, 0.45),
    (X + 'service_bell.mp3', E['f2'] - 0.2, 0.4),
    (X + 'pretzel_bite.mp3', T['l4'] - 0.36, 0.6),
    (L + 'cloth_rustle.mp3', T['l4'] + 1.0, 0.3),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.5),
]
BEDS = CM.beds(DUR, X + 'mall_loop.mp3', t_cut=round(T['p1'] - 0.6, 2), amb_vol=0.25)
# the bed stays out until Linda has said «Ron.»
BEDS = [BEDS[0], BEDS[1], (CM.MUSIC, 15.0, round(T['r5'] - 0.1, 2), DUR, 0.18, True, CM.MUSIC_DIP)]
VGAIN = dict(CM.VGAIN, phone=2.0)
VFX = dict(CM.VFX, phone='highpass=f=420,lowpass=f=3600')
# per-line levelling (measured on the first mix): shouts ≈ -14 dB, normal lines ≈ -17, whispers ≈ -18
LGAIN = dict(r1=1.05, t1=1.75, r3=2.1, l1=1.45, r5=0.72, l2=2.2, l3=2.2, r7=0.78, t2=1.65, t3=1.35, f2=0.85, l4=2.8, r8=2.1)
