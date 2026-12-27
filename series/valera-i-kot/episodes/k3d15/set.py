"""Set for «ОТКРОЙ! ЭТО Я!» (k3d15, week 3, three.js world). Metres, y up.

A. The yard at night (the k3d07 panel block, FZ = −9): entrance «ПОДЪЕЗД 3» at x −9.5 with a real steel door (DOOR), the intercom
   «КЛЮЧ-СИТИ» right of it (PANEL), the canopy with icicles and a warm lamp, a bench, a lamp post; the kiosk «ПРОДУКТЫ 24 ЧАСА»
   round the corner at KIOSK (open, lit, Raisa behind the window, «ДОКТОРСКАЯ» on the price board).
B. Valera's hallway (x 30…32.6, z −1.6…1.2): the front door in the back wall, the intercom handset on the left wall (HANDSET), the key
   hook right under it with Valera's keys «ВАЛЕРА» (the gag), his felt boots on the shoe rack (he went out in slippers), the coat rack
   with the kitel, a mirror, the cat on a stool at the handset (CATS)."""
import sys, pathlib, math, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L
import w3kit as W
from w3kit import INK, RED, BLUE, PAPER, emit, prism, frustum, wall, sign

_spec = importlib.util.spec_from_file_location('set07', HERE.parent / 'k3d07' / 'set.py')
S07 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S07)

FZ = S07.FZ
SNOW = S07.SNOW
EX = -9.5
DOOR = (EX - 0.5, EX + 0.5, 2.05)                   # the steel door x0, x1, height (plane z = FZ)
PANEL = (EX + 0.85, 1.35, FZ + 0.05)                # the intercom panel centre
VP = (EX + 0.75, 0.0, FZ + 0.75)                    # Valera at the intercom
KIOSK = (-3.0, -3.4)                                # the kiosk centre (front faces +z)
KW = (KIOSK[0], 1.35, KIOSK[1] + 0.92)              # the kiosk window centre
RAISA = (KIOSK[0] + 0.1, 0.0, KIOSK[1] + 0.45)      # Raisa inside, behind the counter
VK = (KIOSK[0] - 0.15, 0.0, KIOSK[1] + 1.65)        # Valera at the kiosk window
HX0, HX1, HZ0, HZ1, HT = 30.0, 32.6, -1.6, 1.2, 2.6
HANDSET = (HX0 + 0.06, 1.45, -0.55)                 # the handset cradle on the left wall
KEYS = (HX0 + 0.02, 1.12, -0.55)                    # the key hook under it
CATS = (HX0 + 0.35, 0.47, -0.45)                    # the cat on the stool
VH = (31.3, 0.0, -0.95)                             # Valera in from the door (button)


def _intercom():
    """«КЛЮЧ-СИТИ»: steel plate, a 4×3 keypad, the little LCD, the speaker grill, the key-fob circle"""
    k = 4
    im = Image.new('RGBA', (30 * k, 58 * k), (150, 154, 160, 255)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([1, 1, 30 * k - 2, 58 * k - 2], 10, outline=(80, 84, 90), width=4)
    from props import rusigns as RS
    f, f2 = RS._font(14), RS._font(10)
    d.text((15 * k - f2.getlength('КЛЮЧ-СИТИ') / 2, 10), 'КЛЮЧ-СИТИ', font=f2, fill=(30, 40, 90))
    d.rectangle([22, 34, 30 * k - 22, 60], fill=(40, 70, 50)); d.text((30, 38), '43', font=f, fill=(140, 255, 150))
    for r_ in range(7):
        d.line([(30, 70 + r_ * 5), (30 * k - 30, 70 + r_ * 5)], fill=(70, 72, 78), width=2)          # the speaker grill
    keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'C', '0', '🔔']
    for i, s in enumerate(keys):
        cx, cy = 26 + (i % 3) * 34, 118 + (i // 3) * 24
        d.rounded_rectangle([cx - 13, cy - 10, cx + 13, cy + 10], 4, fill=(210, 212, 216), outline=(90, 92, 98), width=2)
        s = 'B' if s == '🔔' else s
        d.text((cx - f2.getlength(s) / 2, cy - 7), s, font=f2, fill=(30, 30, 34))
    d.ellipse([45, 58 * k - 34, 75, 58 * k - 6], fill=(40, 40, 46), outline=(220, 120, 40), width=3)
    return np.array(im)


def _entrance(sc):
    x0, x1, h = DOOR
    R.box(sc, EX - 1.3, 0, FZ - 0.2, EX + 1.3, 2.55, FZ + 0.02, (176, 170, 160), faces='F')
    R.box(sc, x0 - 0.08, 0, FZ + 0.02, x1 + 0.08, h + 0.08, FZ + 0.06, (90, 96, 104))                           # frame
    R.box(sc, x0, 0.01, FZ + 0.06, x1, h, FZ + 0.12, (96, 104, 116), cols={'F': (110, 118, 130)})               # the steel door
    for y in (0.5, 1.1, 1.7): R.box(sc, x0 + 0.08, y, FZ + 0.12, x1 - 0.08, y + 0.03, FZ + 0.13, (80, 86, 96))
    R.box(sc, x1 - 0.18, 1.0, FZ + 0.12, x1 - 0.08, 1.12, FZ + 0.2, (40, 40, 44))                                 # the pull handle
    R.decal(sc, PANEL, (0, 0, 1), 0.26, 0.5, _intercom(), off=0.0)
    R.box(sc, PANEL[0] - 0.14, PANEL[1] - 0.27, FZ + 0.02, PANEL[0] + 0.14, PANEL[1] + 0.27, FZ + 0.045, (120, 124, 130))
    R.box(sc, EX - 1.5, 2.55, FZ, EX + 1.5, 2.67, FZ + 1.5, (130, 126, 120), cols={'T': SNOW})                    # canopy
    R.box(sc, EX - 1.5, 2.67, FZ, EX + 1.5, 2.95, FZ + 1.5, SNOW)
    for k in range(10):
        R.box(sc, EX - 1.4 + k * 0.3, 2.55 - 0.12 - 0.2 * ((k * 7) % 3), FZ + 1.43, EX - 1.37 + k * 0.3, 2.55, FZ + 1.47, (200, 226, 250))
    frustum(sc, EX, FZ + 0.25, 2.3, 0.12, 2.5, 0.08, (255, 220, 150), n=8); emit(sc, 2.0)                       # the lamp over the door
    sign(sc, (EX, 3.2, FZ + 0.03), (0, 0, 1), 1.5, 0.4, ['ПОДЪЕЗД 3', 'КВ. 37–54'], bg=(40, 70, 140), colors=[(250, 250, 250), (250, 230, 120)],
         weights=[1, 0.6], border=INK)
    sign(sc, (EX - 0.95, 1.5, FZ + 0.03), (0, 0, 1), 0.5, 0.62, ['ДОМОФОН', 'НЕ ОТКРЫВАЕТ?', 'ЗВОНИТЕ КОТУ'], colors=[INK, INK, RED],
         border=(150, 140, 120), tilt=-3)
    sign(sc, (EX + 0.85, 0.85, FZ + 0.03), (0, 0, 1), 0.4, 0.24, ['КЛЮЧИ', 'ДЕЛАЕМ'], bg=(255, 236, 120), colors=[INK, RED], border=INK)
    sign(sc, (EX + 1.05, 2.05, FZ + 0.03), (0, 0, 1), 0.44, 0.3, ['ТАРИФ', '«ДОМОФОН»', '+20%'], colors=[INK, BLUE, RED], border=(150, 140, 120),
         tilt=2)
    # the bench with a snow cushion; slipper tracks in the snow from the door to the panel
    R.box(sc, EX + 1.8, 0.42, FZ + 0.7, EX + 3.4, 0.48, FZ + 1.1, (90, 140, 80), cols={'T': SNOW})
    R.box(sc, EX + 1.8, 0.48, FZ + 0.7, EX + 3.4, 0.6, FZ + 1.1, SNOW)
    for x in (EX + 1.9, EX + 3.2): R.box(sc, x, 0, FZ + 0.75, x + 0.08, 0.42, FZ + 1.05, (60, 60, 64))
    for k in range(5):
        R.box(sc, EX - 0.1 + k * 0.2, 0.0, FZ + 0.3 + k * 0.1, EX + 0.02 + k * 0.2, 0.006, FZ + 0.48 + k * 0.1, (170, 180, 200))


def _kiosk(sc):
    kx, kz = KIOSK
    R.box(sc, kx - 1.2, 0, kz - 0.9, kx + 1.2, 2.4, kz + 0.9, (40, 110, 160), cols={'T': SNOW}, faces='LRTB')
    R.box(sc, kx - 1.3, 2.4, kz - 1.0, kx + 1.3, 2.6, kz + 1.0, SNOW)
    # the front wall with the lit window cut out
    wx0, wx1, wy0, wy1 = kx - 0.7, kx + 0.7, 1.0, 1.85
    for (a, b, c, d) in ((kx - 1.2, wx0, 0, 2.4), (wx1, kx + 1.2, 0, 2.4), (wx0, wx1, 0, wy0), (wx0, wx1, wy1, 2.4)):
        R.box(sc, a, c, kz + 0.84, b, d, kz + 0.9, (40, 110, 160))
    R.box(sc, wx0 - 0.05, wy0 - 0.05, kz + 0.84, wx1 + 0.05, wy0, kz + 1.15, (200, 200, 196), cols={'T': SNOW})     # the counter
    R.box(sc, kx - 1.15, 0.0, kz - 0.85, kx + 1.15, 2.35, kz + 0.84, (240, 226, 190), inside=True, faces='BLRTD',
          cols={'D': (120, 100, 80), 'T': (250, 246, 230)})
    for k in range(3):                                                                                               # shelves inside
        R.box(sc, kx - 1.1, 0.9 + k * 0.45, kz - 0.84, kx + 1.1, 0.93 + k * 0.45, kz - 0.55, (150, 110, 70))
        for j in range(8):
            c = ((220, 60, 60), (250, 210, 60), (90, 170, 230), (240, 140, 180), (110, 190, 90))[(j + k) % 5]
            R.box(sc, kx - 1.0 + j * 0.26, 0.93 + k * 0.45, kz - 0.8, kx - 0.84 + j * 0.26, 1.15 + k * 0.45, kz - 0.65, c)
    for j in range(3):                                                                                               # sausages hanging
        prism(sc, (kx - 0.5 + j * 0.25, 2.3, kz + 0.3), (kx - 0.5 + j * 0.25, 1.95, kz + 0.3), 0.05, (200, 120, 120))
    frustum(sc, kx, kz, 2.25, 0.15, 2.35, 0.06, (255, 250, 230), n=8); emit(sc, 2.2)
    sign(sc, (kx, 2.12, kz + 0.91), (0, 0, 1), 2.2, 0.42, ['ПРОДУКТЫ 24 ЧАСА'], bg=(250, 220, 60), colors=[RED], border=INK)
    sign(sc, (kx - 0.95, 1.45, kz + 0.91), (0, 0, 1), 0.42, 0.62, ['ДОКТОР-', 'СКАЯ', '2026 РУБ', '/КГ'], colors=[INK, INK, RED, INK],
         border=INK, weights=[0.8, 0.8, 1, 0.6])
    sign(sc, (kx + 0.95, 1.45, kz + 0.91), (0, 0, 1), 0.42, 0.62, ['С 1', 'ЯНВАРЯ', 'НЕ', 'СПРАШИВАЙ'], bg=(255, 236, 120),
         colors=[INK, INK, RED, RED], border=INK)
    sign(sc, (kx, 0.55, kz + 0.91), (0, 0, 1), 0.9, 0.3, ['В ТАПКАХ НЕ ОБСЛУЖИВАЕМ'], bg=PAPER, colors=[RED], border=None, tilt=-2)


def _yard(sc):
    snow = L.tex('snow_ice', 128, 48, tint=(1.0, 1.02, 1.06))
    R.box(sc, -40, -0.2, -30, 27, 0.0, 40, SNOW, faces='T', tex={'T': snow}, tile={'T': (2.5, 2.5)})
    R.box(sc, -12, 0.0, FZ + 1.6, 4, 0.012, FZ + 2.8, (200, 206, 220))                                              # trampled path
    for i in range(8):
        x = -13 + i * 2.3
        R.box(sc, x - 0.8, 0, FZ + 3.2, x + 0.9, 0.35 + 0.12 * (i % 3), FZ + 4.0, SNOW)
    for (x, z) in ((-12.5, -1.0), (-14, 6.0), (1.5, -1.5)):                                                         # birches
        R.box(sc, x, 0, z, x + 0.22, 6.0, z + 0.22, (236, 234, 228))
        for k in range(5): R.box(sc, x + 0.05, 0.6 + k * 1.1, z + 0.21, x + 0.17, 0.7 + k * 1.1, z + 0.23, (40, 40, 40))
        R.box(sc, x - 1.3, 4.2, z - 1.0, x + 1.5, 6.8, z + 1.2, (120, 104, 96), cols={'T': SNOW})
    R.box(sc, -6.0, 0, -6.6, -5.88, 5.0, -6.48, (70, 74, 84))                                                       # lamp post
    R.box(sc, -6.6, 4.9, -6.65, -5.94, 5.0, -6.43, (70, 74, 84))
    R.box(sc, -6.7, 4.75, -6.7, -6.4, 4.9, -6.4, (255, 240, 200)); emit(sc, 2.0)
    sign(sc, (-5.87, 1.7, -6.54), (1, 0, 0), 0.4, 0.5, ['ВСКРЫТИЕ', 'ЗАМКОВ', '24/7'], colors=[INK, RED, BLUE], border=(150, 140, 120),
         tilt=3)
    R.box(sc, -30, 0, 22, 30, 15, 26, (60, 64, 80), faces='B', cols={'B': (60, 64, 80)})


def _hall(sc):
    WPH = L.wallpaper((214, 196, 160), (196, 176, 136), (120, 90, 60))
    R.box(sc, HX0, -0.05, HZ0, HX1, 0.0, HZ1, (150, 96, 56), tex={'T': L.parquet()}, tile=(0.8, 0.8))
    R.box(sc, HX0, HT, HZ0, HX1, HT + 0.05, HZ1, (236, 232, 222))
    wall(sc, 'z', HZ0, HX0, HX1, 1, (214, 196, 160), WPH, (0.9, 0.9), holes=[(31.0, 31.9, 0.0, 2.05)], y1=HT)
    wall(sc, 'x', HX0, HZ0, HZ1, 1, (214, 196, 160), WPH, (0.9, 0.9), y1=HT)
    wall(sc, 'x', HX1, HZ0, HZ1, -1, (214, 196, 160), WPH, (0.9, 0.9), y1=HT)
    R.box(sc, 31.0, 0.0, HZ0 - 0.06, 31.9, 2.05, HZ0 - 0.02, (110, 40, 40), tex={'F': L.tex('door_leather')}, tile=(0.9, 2.05))   # the door
    for (a, b, c, d) in ((30.94, 31.0, 0, 2.11), (31.9, 31.96, 0, 2.11), (30.94, 31.96, 2.05, 2.11)):
        R.box(sc, a, c, HZ0, b, d, HZ0 + 0.04, (240, 236, 226))
    R.box(sc, 31.75, 1.0, HZ0, 31.82, 1.08, HZ0 + 0.08, (210, 180, 90))                                             # door knob
    # the handset on the left wall, its cord, the key hook with Valera's keys right under it
    hx, hy, hz = HANDSET
    R.box(sc, HX0, hy - 0.2, hz - 0.08, HX0 + 0.05, hy + 0.2, hz + 0.08, (236, 236, 226))                           # the base
    R.box(sc, HX0 + 0.05, hy - 0.18, hz - 0.05, HX0 + 0.12, hy + 0.18, hz + 0.05, (246, 246, 238))                   # the handset (hung)
    sign(sc, (HX0 + 0.006, hy + 0.32, hz), (1, 0, 0), 0.32, 0.12, ['КЛЮЧ-СИТИ'], bg=(236, 236, 226), colors=[BLUE], border=None, k=3)
    R.box(sc, HX0, KEYS[1] - 0.03, KEYS[2] - 0.15, HX0 + 0.04, KEYS[1] + 0.03, KEYS[2] + 0.15, (120, 80, 50))
    for k in range(3): R.box(sc, HX0 + 0.04, KEYS[1] - 0.02, KEYS[2] - 0.1 + k * 0.1, HX0 + 0.08, KEYS[1] + 0.01, KEYS[2] - 0.09 + k * 0.1, (200, 200, 200))
    for k, dz in enumerate((-0.03, 0.01, 0.05)):
        R.box(sc, HX0 + 0.06, KEYS[1] - 0.16 - 0.02 * k, KEYS[2] + dz, HX0 + 0.075, KEYS[1] - 0.02, KEYS[2] + dz + 0.025, (220, 200, 90))
    sign(sc, (HX0 + 0.08, KEYS[1] - 0.22, KEYS[2] + 0.02), (1, 0, 0), 0.13, 0.08, ['ВАЛЕРА'], bg=(250, 70, 60), colors=[(255, 255, 255)],
         border=None, k=4)
    # the stool the cat sits on, the shoe rack with the felt boots, the coat rack with the kitel, the mirror, a ceiling bulb
    R.box(sc, CATS[0] - 0.18, 0.42, CATS[2] - 0.18, CATS[0] + 0.18, 0.47, CATS[2] + 0.18, (150, 100, 60))
    for dx in (-0.15, 0.12):
        for dz in (-0.15, 0.12): R.box(sc, CATS[0] + dx, 0, CATS[2] + dz, CATS[0] + dx + 0.03, 0.42, CATS[2] + dz + 0.03, (110, 70, 40))
    R.box(sc, HX1 - 0.4, 0, -1.0, HX1, 0.35, 0.2, (120, 80, 50), cols={'T': (140, 96, 60)})
    for z in (-0.8, -0.45):                                                                                          # валенки
        R.box(sc, HX1 - 0.3, 0.35, z, HX1 - 0.1, 0.8, z + 0.16, (60, 56, 60))
        R.box(sc, HX1 - 0.36, 0.35, z, HX1 - 0.1, 0.46, z + 0.16, (60, 56, 60))
    sign(sc, (HX1 - 0.41, 0.2, -0.4), (-1, 0, 0), 0.4, 0.14, ['ВАЛЕНКИ ДОМА'], bg=PAPER, colors=[RED], border=None, k=3)
    R.box(sc, HX1 - 0.08, 1.7, 0.3, HX1, 1.76, 1.0, (120, 80, 50))
    R.box(sc, HX1 - 0.3, 0.9, 0.4, HX1 - 0.06, 1.7, 0.85, (70, 90, 60), cols={'L': (80, 104, 70)})                     # the kitel
    for k in range(3): R.box(sc, HX1 - 0.31, 1.2 + k * 0.15, 0.6, HX1 - 0.3, 1.23 + k * 0.15, 0.64, (230, 200, 90))
    R.box(sc, HX0, 1.1, 0.25, HX0 + 0.03, 1.9, 0.75, (200, 220, 236), cols={'R': (190, 214, 232)})                     # mirror
    sign(sc, (31.45, 2.3, HZ0 + 0.004), (0, 0, 1), 0.7, 0.2, ['ВЫХОДЯ — ВОЗЬМИ КЛЮЧИ!'], bg=PAPER, colors=[RED], border=INK, k=2.5)
    frustum(sc, 31.3, -0.2, HT - 0.15, 0.08, HT - 0.02, 0.05, (255, 236, 180), n=8); emit(sc, 1.6)
    R.box(sc, 31.0, -0.05, HZ0 - 1.5, 31.9, 0.0, HZ0, (150, 140, 130))                                              # the landing beyond
    wall(sc, 'z', HZ0 - 1.4, 30.5, 32.4, 1, (70, 120, 96), L.tex('wall_podezd'), (1.0, 1.0), y1=HT)


def build():
    sc = R.Scene(sky=(12, 16, 36))
    sc.fog = (np.array((26, 30, 52), np.float32), 14.0, 50.0)
    S07._facade(sc)
    _entrance(sc); _kiosk(sc); _yard(sc); _hall(sc)
    sc.amb, sc.diff = 0.4, 0.3
    pts = [dict(pos=[EX, 2.2, FZ + 0.8], color=[1.0, 0.82, 0.55], intensity=3.0, distance=6.0),             # 0 the lamp over the door
           dict(pos=[KIOSK[0], 1.9, KIOSK[1] + 0.3], color=[1.0, 0.95, 0.8], intensity=3.0, distance=5.0),   # 1 the kiosk inside
           dict(pos=[KIOSK[0], 1.6, KIOSK[1] + 1.8], color=[1.0, 0.9, 0.7], intensity=1.6, distance=4.0),    # 2 the kiosk spill on snow
           dict(pos=[-6.55, 4.6, -6.55], color=[1.0, 0.88, 0.6], intensity=3.0, distance=10.0),             # 3 the lamp post
           dict(pos=[31.3, 2.3, -0.2], color=[1.0, 0.86, 0.62], intensity=2.4, distance=5.0)]               # 4 the hall bulb
    g = sc.__dict__.setdefault('gl', {})
    g.update(auto_points=False, points=pts, key=dict(type='sun', color=[0.45, 0.55, 1.0], intensity=0.35),
             hemi=[[0.45, 0.55, 0.9], [0.5, 0.52, 0.6], 0.45])
    return sc
