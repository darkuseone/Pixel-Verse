"""S01E01 «FORGOT THE ELF?!» — timing (ep01.py) and audio (mix.py). Voices: voice/ep01_t (tempo 1.08–1.12)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
CM.EP = 'ep01'
FPS = 30
SLUG = 'dad-vs-december'
LUFS = -14.0

VOICE, _e = CM.seq([
    ('r1', 'ron', "Two forty-seven A.M. I forgot to move the ELF."),
    ('t1', 'tinsel', "Night fourteen. He forgot THIRTEEN times. Noted."),
    ('r2', 'ron', "Relax. I got a SYSTEM."),
    ('t2', 'tinsel', "His system? Moms on the internet with GLUE guns."),
    ('r3', 'ron', "Idea one: the elf takes a marshmallow BATH."),
    ('t3', 'tinsel', "It's two A.M. I'm in a SINK. Merry Christmas."),
    ('r4', 'ron', "Was that the STAIRS?", 0.2),
    ('k1', 'kay', "And that's night fourteen, chat. Dad's doing MARSHMALLOWS.", 0.45),
    ('k2', 'kay', "Dad. Two MILLION views. You're 'Elf Dad.'"),
    ('r5', 'ron', "You KNEW the elf was me?"),
    ('k3', 'kay', "Since second grade. The views are new."),
    ('k4', 'kay', "Tomorrow: elf in the TOILET. Comments go CRAZY."),
    ('t5', 'tinsel', "Send this to a dad who's moving dolls at three A.M."),
    ('r6', 'ron', "Relax. I got a SYSTEM.", 0.1),
])
DUR = round(_e + 0.7, 2)
T = {r[0]: r[3] for r in VOICE}
E = {r[0]: round(r[3] + r[5], 2) for r in VOICE}

CUTS = [0.0, T['t1'] - 0.05, T['r2'] - 0.05, T['t2'] - 0.05, T['r3'] - 0.05, T['t3'] - 0.6, T['r4'] - 0.25, T['k1'] - 0.1,
        T['k2'] - 0.05, T['r5'] - 0.05, T['k3'] - 0.05, T['k4'] - 0.05, T['t5'] - 0.05, T['r6'] - 0.3, DUR]
CUTS = [round(c, 2) for c in CUTS]
NAMES = ['hook', 'shelf', 'system', 'pins', 'idea', 'sink', 'stairs', 'twist', 'views', 'knew', 'grade', 'toilet', 'send',
         'plunger']
TWIST = CUTS[7]

X, L = CM.X, CM.L
SFX = [
    (X + 'sleigh_sting.mp3', 0.0, 0.55),
    (L + 'slipper_steps.mp3', 0.3, 0.35),
    (L + 'phone_key_click.mp3', 0.15, 0.5),
    (X + 'chat_pop.mp3', T['t1'] + 0.6, 0.4),
    (L + 'cloth_rustle.mp3', T['r2'] - 0.2, 0.35),
    (X + 'chat_pop.mp3', T['t2'] + 0.3, 0.4),
    (X + 'chat_pop.mp3', T['t2'] + 1.3, 0.4),
    (L + 'fridge_door.mp3', T['r3'] + 0.6, 0.3),
    (X + 'marsh_plop.mp3', CUTS[5] + 0.05, 0.75),
    (X + 'marsh_plop.mp3', CUTS[5] + 1.2, 0.5),
    (X + 'stair_creak.mp3', CUTS[6] - 0.05, 0.9),
    (L + 'vinyl_scratch.mp3', E['r4'] + 0.02, 0.35),
    (X + 'ringlight_click.mp3', TWIST, 0.8),
    (L + 'whoosh_1.mp3', TWIST - 0.1, 0.45),
    (L + 'sms_message.mp3', T['k2'] + 0.8, 0.35),
    (L + 'boing_cartoon.mp3', E['r5'] - 0.2, 0.25),
    (L + 'rimshot_joke.mp3', E['k3'] + 0.05, 0.35),
    (L + 'whoosh_3.mp3', CUTS[13] - 0.1, 0.4),
    (X + 'plunger.mp3', T['r6'] + 0.5, 0.75),
    (X + 'sleigh_sting.mp3', DUR - 1.0, 0.45),
]
BEDS = CM.beds(DUR, X + 'fire_loop.mp3', t_cut=TWIST, amb_vol=0.30)
VGAIN, VFX = CM.VGAIN, CM.VFX
