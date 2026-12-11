"""Set for «НЕ ЕШЬ! ЭТО НА НОВЫЙ ГОД!»: Gena's khrushchyovka kitchen (x −1.5…1.5, z −2.6…2.4, open to the camera at +z).
Back wall z = −2.6: the «ЗИЛЬ-МОСКВА» fridge (x −1.2…−0.6, door front z −1.89, hinges on the RIGHT edge x −0.6, handle left),
a heating pipe left of it, the window (x 0.0…1.1) with the radiator under it. The table (x 0.05…1.05, z −1.75…−1.05) stands
in front of the window, Raisa's stool behind it (0.55, z −2.05). Stove on the right wall, the doorway in the left wall (z 0.4…1.2).
Food lives in the fridge ('full') or on the table ('table'); the fridge door is a dynamic mesh (door())."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

H = 2.5
FR = (-1.2, -0.6, -2.55, -1.95, 1.5)              # fridge body x0, x1, z0, z1(front), height
DOOR_T = 0.06
HINGE = (-0.6, -1.95)                              # right edge of the door (hinges)
HANDLE = (-1.13, 0.98, -1.86)                      # door handle / padlock point (front of the door, left)
HINGE_PTS = [(-0.6, 0.28, -1.9), (-0.6, 1.25, -1.9)]
TABLE = (0.05, 1.05, -1.75, -1.05, 0.74)
RSEAT = (0.55, 0.45, -2.05)                        # Raisa's stool seat point
SWITCH = (-1.5, 1.35, -1.72)
WHITE = (236, 232, 220)
STEEL = (70, 72, 78)
BRASS = (214, 170, 70)


# ------------------------------------------------------------------ textures
def _tiles():
    im = Image.new('RGB', (64, 64), (232, 236, 236)); d = ImageDraw.Draw(im)
    for i in range(0, 64, 16):
        d.line([(i, 0), (i, 63)], fill=(176, 186, 190)); d.line([(0, i), (63, i)], fill=(176, 186, 190))
    d.rectangle([0, 56, 63, 59], fill=(70, 120, 170))
    return np.array(im)


def _linoleum():
    im = Image.new('RGB', (64, 64), (176, 132, 92)); d = ImageDraw.Draw(im)
    for i in range(0, 64, 32):
        for j in range(0, 64, 32):
            if ((i + j) // 32) % 2: d.rectangle([i, j, i + 31, j + 31], fill=(156, 112, 76))
            d.rectangle([i + 6, j + 6, i + 25, j + 25], outline=(196, 156, 110))
    return np.array(im)


def _oilcloth():
    im = Image.new('RGB', (32, 32), (244, 240, 232)); d = ImageDraw.Draw(im)
    for i in range(0, 32, 8):
        d.rectangle([i, 0, i + 3, 31], fill=(222, 120, 116)); d.rectangle([0, i, 31, i + 3], fill=(222, 120, 116))
    for i in range(0, 32, 8):
        for j in range(0, 32, 8): d.rectangle([i, j, i + 3, j + 3], fill=(196, 52, 52))
    return np.array(im)


def _wallpaper():
    im = Image.new('RGB', (48, 48), (196, 212, 176)); d = ImageDraw.Draw(im)
    for y in range(4, 48, 12):
        for x in range(4 + (y // 12 % 2) * 6, 48, 12):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(150, 176, 128)); d.point((x, y), fill=(220, 120, 90))
    return np.array(im)


def _frost(night):
    rng = np.random.default_rng(5)
    base = np.array((40, 60, 120) if night else (176, 206, 236), np.float32)
    a = np.zeros((96, 64, 3), np.float32) + base
    im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    fc = (150, 176, 220) if night else (246, 250, 255)
    for _ in range(40):                                                 # frost ferns from the edges
        x, y = (rng.integers(0, 64), 95) if rng.random() < 0.6 else (rng.choice([0, 63]), rng.integers(30, 96))
        ang = -math.pi / 2 + rng.normal(0, 0.5) if y == 95 else (0 if x == 0 else math.pi) + rng.normal(0, 0.5)
        for k in range(int(rng.integers(6, 16))):
            x2, y2 = x + math.cos(ang) * 3, y + math.sin(ang) * 3
            d.line([(x, y), (x2, y2)], fill=fc); d.line([(x2, y2), (x2 + math.cos(ang + 0.9) * 2, y2 + math.sin(ang + 0.9) * 2)], fill=fc)
            x, y, ang = x2, y2, ang + rng.normal(0, 0.25)
    if night: d.ellipse([40, 10, 50, 20], fill=(230, 236, 250))           # the moon behind the frost
    return np.array(im)


def _curtain():
    im = Image.new('RGB', (24, 48), (240, 214, 140)); d = ImageDraw.Draw(im)
    for x in range(0, 24, 6): d.rectangle([x, 0, x + 2, 47], fill=(222, 186, 110))
    for x in range(0, 24, 4): d.ellipse([x, 42, x + 4, 47], fill=(250, 236, 200))
    for y in range(6, 40, 12): d.point((3, y), fill=(220, 90, 80)); d.point((15, y + 6), fill=(220, 90, 80))
    return np.array(im)


def _salad(top, bits, n=60, seed=1, size=32):
    rng = np.random.default_rng(seed)
    a = np.zeros((size, size, 3), np.uint8) + np.array(top, np.uint8)
    for _ in range(n):
        x, y = rng.integers(0, size, 2); a[y, x] = bits[int(rng.integers(0, len(bits)))]
    return a


OLIVIER = _salad((236, 220, 160), [(90, 160, 60), (230, 120, 50), (250, 246, 230), (200, 160, 120)], 140)
SHUBA = _salad((150, 40, 90), [(250, 236, 230), (190, 60, 110)], 60, 2)
KHOLODETS = _salad((196, 176, 130), [(160, 110, 80), (230, 120, 50), (90, 150, 60)], 30, 3)


# ------------------------------------------------------------------ helpers
def obox(m, sid, o, ax, ay, az, col, cols=None):
    """an oriented box from corner o along axes ax, ay, az (3-vectors) into mesh m"""
    o, ax, ay, az = [np.array(v, np.float32) for v in (o, ax, ay, az)]
    P = lambda i, j, k: tuple(o + ax * i + ay * j + az * k)
    fl = {'F': (P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)), 'B': (P(1, 0, 0), P(0, 0, 0), P(0, 1, 0), P(1, 1, 0)),
          'L': (P(0, 0, 0), P(0, 0, 1), P(0, 1, 1), P(0, 1, 0)), 'R': (P(1, 0, 1), P(1, 0, 0), P(1, 1, 0), P(1, 1, 1)),
          'T': (P(0, 1, 1), P(1, 1, 1), P(1, 1, 0), P(0, 1, 0)), 'D': (P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1))}
    for k, q in fl.items():
        m.quad(*q, (cols or {}).get(k, col), sid)


def chain(m, sid, pts, step=0.05, r=0.02):
    """a chain of links along a polyline (each link a small box, alternating flat/edge)"""
    k = 0
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        n = max(1, int(np.linalg.norm(b - a) / step))
        for i in range(n):
            p = a + (b - a) * (i + 0.5) / n
            w = r if k % 2 else r * 0.6
            obox(m, sid, p - (r, w, w), (2 * r, 0, 0), (0, 2 * w, 0), (0, 0, 2 * w), (172, 174, 182) if k % 2 else (84, 86, 94))
            k += 1


def padlock(m, sid, p, open_=0.0):
    x, y, z = p
    obox(m, sid, (x - 0.04, y - 0.1, z), (0.08, 0, 0), (0, 0.07, 0), (0, 0, 0.03), BRASS, cols={'F': (236, 196, 96)})
    sy = y - 0.03 + 0.03 * open_
    for dx in (-0.028, 0.02):
        obox(m, sid, (x + dx, sy, z + 0.008), (0.008, 0, 0), (0, 0.055, 0), (0, 0, 0.012), (190, 190, 196))
    obox(m, sid, (x - 0.028, sy + 0.05, z + 0.008), (0.056, 0, 0), (0, 0.008, 0), (0, 0, 0.012), (190, 190, 196))


def cyl(sc, cx, cz, r, y0, y1, col, n=10, top=None, tex_top=None):
    """vertical cylinder; the cap may carry a texture (salad tops)"""
    m = R.Mesh(); sid = sc.sid()
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p = lambda a, y: (cx + r * math.cos(a), y, cz + r * math.sin(a))
        m.quad(p(a1, y0), p(a0, y0), p(a0, y1), p(a1, y1), col, sid)
    if tex_top is not None:
        m.quad((cx - r * 0.72, y1 + 0.002, cz + r * 0.72), (cx + r * 0.72, y1 + 0.002, cz + r * 0.72), (cx + r * 0.72, y1 + 0.002, cz - r * 0.72),
               (cx - r * 0.72, y1 + 0.002, cz - r * 0.72), top or col, sc.sid(), tex_top)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p = lambda a: (cx + r * math.cos(a), y1, cz + r * math.sin(a))
        m.tri((cx, y1, cz), p(a1), p(a0), top or col, sid + 1 if tex_top is None else sid)
    sc.sid()
    return sc.add(m)


def label(sc, c, n, w, h, lines, bg, colors, **kw):
    for k in (100, 200, 300, 400, 600):                       # small labels get a finer texture (same size in metres)
        try:
            tx = L.plate(int(w * k), int(h * k), lines, bg=bg, colors=colors, **kw); break
        except ValueError:
            continue
    R.decal(sc, c, n, w, h, tx, off=0.004)


# ------------------------------------------------------------------ food
def food(sc, where):
    """'fridge' — on the fridge shelves; 'table' — on the table in front of Raisa; 'empty' — only a mustard jar in the fridge"""
    if where == 'night':                                    # the fridge is empty, everything is on the dark table (Raisa's feast)
        food(sc, 'empty'); food(sc, 'table'); return
    if where == 'empty':
        cyl(sc, -0.75, -2.3, 0.035, 0.9, 0.99, (230, 210, 80), top=(200, 60, 40))
        label(sc, (-0.75, 0.945, -2.264), (0, 0, 1), 0.07, 0.05, ['ГОРЧ.'], (250, 236, 120), [L.INK], border=None, pad=0.5)
        return
    if where == 'fridge':
        m_, l_ = 0.7, 0.36
        cyl(sc, -0.9, -2.15, 0.19, m_, m_ + 0.11, (240, 240, 236), top=(60, 90, 160), tex_top=OLIVIER)                 # оливье in a basin
        R.box(sc, -1.14, m_, -2.48, -0.94, m_ + 0.06, -2.3, (200, 200, 206))                                             # холодец dish
        R.box(sc, -1.12, m_ + 0.06, -2.46, -0.96, m_ + 0.07, -2.32, (196, 176, 130), tex={'T': KHOLODETS})
        cyl(sc, -0.74, -2.4, 0.09, m_, m_ + 0.06, (236, 236, 236), top=(150, 40, 90), tex_top=SHUBA)                     # шуба
        cyl(sc, -0.7, -2.12, 0.04, m_, m_ + 0.05, (230, 230, 230), top=(220, 70, 40))                                     # икра
        R.box(sc, -1.12, l_, -2.3, -0.84, l_ + 0.06, -2.22, (220, 140, 140))                                              # колбаса
        label(sc, (-0.98, l_ + 0.03, -2.219), (0, 0, 1), 0.16, 0.05, ['ДОХТУРСКАЯ'], (250, 240, 230), [L.RED], border=None, pad=0.3)
        cyl(sc, -0.72, -2.32, 0.045, l_, l_ + 0.28, (40, 90, 50), top=(220, 180, 60))                                     # шампанское
        label(sc, (-0.72, l_ + 0.12, -2.274), (0, 0, 1), 0.08, 0.08, ['СОВ.', 'ШИП.'], (250, 236, 200), [L.RED, L.INK], border=None, pad=0.3)
        for i in range(4):                                                                                                # мандарины
            cyl(sc, -1.08 + i * 0.07, -2.42, 0.034, l_, l_ + 0.06, (240, 140, 40), n=7)
        return
    # 'table': everything in front of Raisa
    x0, x1, z0, z1, h = TABLE
    cyl(sc, 0.55, -1.5, 0.21, h, h + 0.12, (240, 240, 236), top=(60, 90, 160), tex_top=OLIVIER)                         # the basin
    R.box(sc, 0.12, h, -1.62, 0.36, h + 0.06, -1.4, (200, 200, 206))
    R.box(sc, 0.14, h + 0.06, -1.6, 0.34, h + 0.07, -1.42, (196, 176, 130), tex={'T': KHOLODETS})
    cyl(sc, 0.88, -1.58, 0.11, h, h + 0.06, (236, 236, 236), top=(150, 40, 90), tex_top=SHUBA)
    R.box(sc, 0.18, h, -1.32, 0.42, h + 0.055, -1.25, (220, 140, 140))
    label(sc, (0.3, h + 0.028, -1.249), (0, 0, 1), 0.2, 0.05, ['ДОХТУРСКАЯ'], (250, 240, 230), [L.RED], border=None, pad=0.3)
    cyl(sc, 0.97, -1.3, 0.045, h, h + 0.3, (40, 90, 50), top=(220, 180, 60))
    cyl(sc, 0.97, -1.3, 0.018, h + 0.3, h + 0.38, (40, 90, 50), top=(230, 190, 70))
    label(sc, (0.97, h + 0.12, -1.254), (0, 0, 1), 0.08, 0.09, ['СОВ.', 'ШИП.'], (250, 236, 200), [L.RED, L.INK], border=None, pad=0.3)
    for i in range(6):
        cyl(sc, 0.7 + (i % 3) * 0.07, -1.24 - (i // 3) * 0.07, 0.034, h, h + 0.06, (240, 140, 40), n=7)
    cyl(sc, 0.78, -1.42, 0.045, h, h + 0.05, (230, 230, 230), top=(220, 70, 40))
    R.box(sc, 0.1, h, -1.2, 0.24, h + 0.025, -1.1, (210, 180, 80))                                                       # шпроты
    label(sc, (0.17, h + 0.013, -1.099), (0, 0, 1), 0.12, 0.025, ['ШПРОТЫ'], (230, 200, 90), [L.INK], border=None, pad=0.2)


# ------------------------------------------------------------------ the room
def build(mode='day', where='fridge', chained=False):
    """mode: day | night | lit (night with the lamp switched on). where: fridge | table | empty"""
    night = mode == 'night'
    sky = (20, 26, 50) if mode != 'day' else (180, 200, 230)
    sc = R.Scene(sky=sky)
    sc.fog = (np.array((24, 26, 40) if night else (60, 56, 52), np.float32), 9.0, 22.0)
    TI, LI, WP, OC = _tiles(), _linoleum(), _wallpaper(), _oilcloth()
    Z0, Z1 = -2.6, 2.4
    # walls: tiles below 1.2 m, wallpaper above
    R.box(sc, -1.5, 0, Z0, 1.5, H, Z1, (200, 210, 190), inside=True, faces='BLRTD', tex={'D': LI}, cols={'T': (232, 230, 220)},
          tile={'D': (0.64, 0.64)})
    def wall(face, tex, y0, y1, tile):
        if face == 'B': R.box(sc, -1.49, y0, Z0, 1.49, y1, Z0 + 0.01, (220, 220, 210), faces='F', tex={'F': tex}, tile={'F': tile})
        if face == 'L': R.box(sc, -1.5, y0, Z0, -1.49, y1, Z1, (220, 220, 210), faces='R', tex={'R': tex}, tile={'R': tile})
        if face == 'R': R.box(sc, 1.49, y0, Z0, 1.5, y1, Z1, (220, 220, 210), faces='L', tex={'L': tex}, tile={'L': tile})
    for f in 'BLR':
        wall(f, TI, 0.0, 1.2, (0.64, 0.64)); wall(f, WP, 1.2, H, (0.48, 0.48))
    # doorway in the left wall (z 0.4…1.2) to a dark corridor
    R.box(sc, -1.52, 0.0, 0.4, -1.47, 2.05, 1.2, (20, 18, 22), faces='R')
    for zz in (0.36, 1.2):
        R.box(sc, -1.5, 0.0, zz, -1.44, 2.09, zz + 0.04, (240, 236, 226))
    R.box(sc, -1.5, 2.05, 0.36, -1.44, 2.09, 1.24, (240, 236, 226))
    # ---- fridge body (open front, inside visible when the door opens)
    x0, x1, z0, z1, fh = FR
    R.box(sc, x0, 0.05, z0, x1, fh, z1, WHITE, faces='BLRT', cols={'T': (220, 216, 206)})
    R.box(sc, x0 + 0.035, 0.09, z0 + 0.03, x1 - 0.035, fh - 0.05, z1, (206, 220, 230), inside=True, faces='BLRTD')
    for (a, b, c, d) in ((x0, x0 + 0.035, 0.05, fh), (x1 - 0.035, x1, 0.05, fh), (x0, x1, fh - 0.05, fh), (x0, x1, 0.05, 0.09)):
        R.box(sc, a, c, z1 - 0.01, b, d, z1, WHITE, faces='F')
    R.box(sc, x0 + 0.02, 0.0, z0 + 0.05, x1 - 0.02, 0.05, z1 - 0.05, (40, 40, 44))                       # the plinth
    for y in (0.36, 0.7):                                                                                # wire shelves
        R.box(sc, x0 + 0.04, y - 0.012, z0 + 0.04, x1 - 0.04, y, z1 - 0.02, (200, 206, 214))
    R.box(sc, x0 + 0.06, fh - 0.17, z0 + 0.04, x1 - 0.06, fh - 0.06, z0 + 0.16, (190, 200, 210))         # freezer box
    R.box(sc, -0.92, fh - 0.06, -2.3, -0.88, fh - 0.04, -2.26, (255, 250, 220))                         # the bulb
    food(sc, where)
    label(sc, (x0 - 0.001, 1.05, -2.25), (-1, 0, 0), 0.4, 0.3, ['ОТ ХОЛОДИЛЬНИКА', '1 МЕТР!', 'ПРИКАЗ Р.П.'], (255, 250, 236),
          [L.INK, L.RED, L.BLUE], weights=[0.5, 1, 0.45], border=L.INK, pad=1.5, tilt=-3)
    # heating pipe left of the fridge (the chain is tied to it)
    R.box(sc, -1.42, 0.0, -2.52, -1.37, H, -2.47, (190, 186, 176))
    # ---- window, radiator, windowsill with jars
    R.decal(sc, (0.55, 1.55, Z0 + 0.012), (0, 0, 1), 1.1, 1.2, _frost(mode != 'day'), off=0.002)
    for (a, b, c, d) in ((-0.03, 0.03, 0.95, 2.15), (1.07, 1.13, 0.95, 2.15), (0.52, 0.58, 0.95, 2.15), (-0.03, 1.13, 2.12, 2.18),
                         (-0.03, 1.13, 1.48, 1.52)):
        R.box(sc, a, c, Z0, b, d, Z0 + 0.04, (240, 238, 232))
    R.box(sc, -0.08, 0.88, Z0, 1.18, 0.93, Z0 + 0.22, (240, 238, 232))                                  # sill
    for i, (c, lid) in enumerate((((80, 140, 60), (200, 170, 60)), ((200, 60, 40), (200, 170, 60)), ((120, 40, 90), (200, 170, 60)))):
        cyl(sc, 0.08 + i * 0.14, Z0 + 0.12, 0.05, 0.93, 1.1, c, n=8, top=lid)
    label(sc, (0.22, 1.0, Z0 + 0.171), (0, 0, 1), 0.08, 0.05, ['ЛЕЧО'], (250, 240, 220), [L.RED], border=None, pad=0.3)
    cyl(sc, 0.95, Z0 + 0.12, 0.07, 0.93, 1.05, (190, 100, 60), n=8, top=(90, 70, 50))                    # aloe pot
    for k in range(5):
        a = -0.9 + k * 0.45
        R.box(sc, 0.95 + math.cos(a) * 0.02 - 0.01, 1.05, Z0 + 0.11, 0.95 + math.cos(a) * 0.09 + 0.01, 1.22 + 0.05 * (k % 2), Z0 + 0.13,
              (80, 150, 70))
    for i in range(7):                                                                                   # radiator
        R.box(sc, 0.1 + i * 0.13, 0.15, Z0 + 0.02, 0.2 + i * 0.13, 0.78, Z0 + 0.1, (226, 226, 220))
    # curtains (short café curtains)
    CU = _curtain()
    for xx in (0.0, 0.85):
        R.box(sc, xx - 0.04, 1.62, Z0 + 0.04, xx + 0.29, 2.17, Z0 + 0.06, (236, 200, 120), tex={'F': CU}, faces='F')
    R.box(sc, -0.1, 2.19, Z0 + 0.03, 1.2, 2.21, Z0 + 0.08, (160, 120, 70))
    # ---- table with the oilcloth and Raisa's stool
    tx0, tx1, tz0, tz1, th = TABLE
    R.box(sc, tx0, th - 0.03, tz0, tx1, th, tz1, (230, 120, 116), tex={'T': OC, 'F': OC}, tile={'T': (0.32, 0.32), 'F': (0.32, 0.03)})
    R.box(sc, tx0 - 0.005, th - 0.12, tz1 - 0.01, tx1 + 0.005, th - 0.03, tz1 + 0.005, (230, 120, 116), faces='F', tex={'F': OC},
          tile={'F': (0.32, 0.32)})
    for xx in (tx0 + 0.04, tx1 - 0.08):
        for zz in (tz0 + 0.04, tz1 - 0.08): R.box(sc, xx, 0, zz, xx + 0.04, th - 0.03, zz + 0.04, (130, 96, 66))
    sx, sy, sz = RSEAT
    for xx, zz in ((sx, sz), (-0.25, -1.1), (0.55, -0.6)):                                                # stools (Raisa, Gena, Valera)
        cyl(sc, xx, zz, 0.17, sy - 0.04, sy, (150, 100, 60), n=10, top=(170, 116, 72))
        for dx, dz in ((-0.1, -0.1), (0.1, -0.1), (-0.1, 0.1), (0.1, 0.1)):
            R.box(sc, xx + dx - 0.015, 0, zz + dz - 0.015, xx + dx + 0.015, sy - 0.04, zz + dz + 0.015, (120, 80, 50))
    cyl(sc, 0.2, -1.2 if where != 'table' else -1.0, 0.05, th, th + 0.09, (240, 240, 236), top=(200, 60, 60))        # sugar bowl
    # ---- stove (right wall) with the kettle, sign above
    R.box(sc, 0.95, 0, -0.6, 1.49, 0.85, -0.05, (240, 238, 232), cols={'T': (210, 210, 210)})
    for (bx, bz) in ((1.08, -0.45), (1.33, -0.45), (1.08, -0.2), (1.33, -0.2)):
        cyl(sc, bx, bz, 0.06, 0.85, 0.87, (40, 40, 44), n=8)
    R.box(sc, 0.94, 0.15, -0.55, 0.95, 0.6, -0.1, (60, 60, 66))                                         # oven door glass
    for i in range(4): R.box(sc, 0.93, 0.72, -0.52 + i * 0.12, 0.95, 0.76, -0.48 + i * 0.12, (30, 30, 30))
    cyl(sc, 1.08, -0.45, 0.09, 0.87, 1.05, (200, 40, 40), n=10, top=(230, 230, 230))                    # kettle
    label(sc, (1.489, 1.55, -0.33), (-1, 0, 0), 0.5, 0.26, ['ГАЗ!', 'УХОДЯ — ВЫКЛЮЧИ'], (255, 236, 120), [L.RED, L.INK],
          weights=[1, 0.45], border=L.INK, pad=1.5)
    label(sc, (1.489, 1.2, 0.7), (-1, 0, 0), 0.55, 0.32, ['ЕШЬ —', 'НЕ ЖАДНИЧАЙ'], (250, 246, 236), [L.RED, L.RED],
          border=(200, 60, 60), pad=2, tilt=2)                                                            # embroidered towel
    # sink cabinet and bread box on the right wall, front
    R.box(sc, 0.95, 0, 0.0, 1.49, 0.85, 0.6, (226, 220, 200), cols={'T': (190, 194, 196)})
    R.box(sc, 1.05, 0.85, 0.15, 1.3, 1.0, 0.45, (200, 150, 70))
    label(sc, (1.049, 0.925, 0.3), (-1, 0, 0), 0.25, 0.1, ['ХЛЕБ'], (200, 150, 70), [L.INK], border=None, pad=0.3)
    # ---- left wall: shelf with canisters, calendar, switch, clock on the back wall
    R.box(sc, -1.5, 1.7, -1.4, -1.25, 1.73, -0.4, (150, 100, 60))
    for i, (w_, c) in enumerate((('СОЛЬ', (220, 60, 50)), ('САХАР', (60, 110, 180)), ('ГРЕЧА', (230, 180, 60)))):
        z = -1.3 + i * 0.3
        R.box(sc, -1.46, 1.73, z, -1.3, 1.93, z + 0.16, (236, 232, 220), cols={'T': c})
        label(sc, (-1.299, 1.83, z + 0.08), (1, 0, 0), 0.15, 0.07, [w_], (236, 232, 220), [c], border=None, pad=0.3)
    label(sc, (-1.499, 1.3, -0.9), (1, 0, 0), 0.42, 0.5, ['ДЕКАБРЬ', '14 → 31', 'ДО НГ: 17'], (250, 246, 236),
          [L.RED, L.INK, L.BLUE], weights=[0.55, 1, 0.5], border=(150, 130, 110), pad=1.5)
    R.box(sc, SWITCH[0], SWITCH[1] - 0.05, SWITCH[2] - 0.04, SWITCH[0] + 0.02, SWITCH[1] + 0.05, SWITCH[2] + 0.04, (240, 238, 230))
    cyl(sc, -0.3, Z0 + 0.03, 0.15, 1.95, 1.95, (250, 250, 240))
    R.decal(sc, (-0.3, 1.95, Z0 + 0.03), (0, 0, 1), 0.3, 0.3, _clock(), off=0.005)
    label(sc, (-0.3, 1.45, Z0 + 0.011), (0, 0, 1), 0.36, 0.42, ['КОТЁНОК', '1987'], (250, 236, 200), [L.BLUE, L.RED],
          weights=[0.6, 1], border=(140, 120, 100), pad=1.5)                                             # old calendar poster
    # ceiling lamp
    R.box(sc, -0.01, 2.2, -1.21, 0.01, H, -1.19, (30, 30, 30))
    cyl(sc, 0.0, -1.2, 0.2, 2.1, 2.22, (236, 210, 150) if mode != 'night' else (90, 80, 70), n=10)
    # ---- lights
    if mode == 'day':
        sc.lights.append(((0.0, 2.0, -1.2), (1.0, 0.92, 0.78), 6.0, 1.0)); sc.amb = 0.62
        sc.lights.append(((0.55, 1.6, -2.4), (0.8, 0.9, 1.1), 4.0, 0.6))
    elif mode == 'lit':
        sc.lights.append(((0.0, 2.0, -1.2), (1.0, 0.84, 0.6), 6.0, 1.15)); sc.amb = 0.5
    else:
        sc.lights.append(((0.55, 1.6, -2.4), (0.55, 0.7, 1.2), 3.5, 0.75)); sc.amb = 0.16; sc.diff = 0.3
    return sc


def _clock():
    im = Image.new('RGBA', (60, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([1, 1, 58, 58], fill=(250, 248, 236, 255), outline=(60, 40, 30, 255), width=3)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        d.line([(30 + 22 * math.sin(a), 30 - 22 * math.cos(a)), (30 + 26 * math.sin(a), 30 - 26 * math.cos(a))], fill=(40, 40, 40, 255), width=2)
    d.line([(30, 30), (30, 12)], fill=(30, 30, 30, 255), width=3); d.line([(30, 30), (30, 44)], fill=(30, 30, 30, 255), width=2)
    return np.array(im)


# ------------------------------------------------------------------ dynamic: the door with its chain & padlock
def door(ang=0.0, pivot='hinge', chained=True, locked=True, lock_open=0.0, chain_k=1.0, hinges=True, screws=2):
    """the fridge door. pivot='hinge': rotates about the right edge (normal opening, ang° outwards);
    pivot='handle': hinges are gone, the door turns about its LEFT edge held by the chain (ang° outwards).
    chain_k 0..1 — how much of the chain is wound on (Raisa wraps it)."""
    m = R.Mesh(); sid = 960
    x0, x1, z0, z1, fh = FR
    w = x1 - x0
    a = math.radians(ang)
    if pivot == 'hinge':
        o = np.array((x1, 0.05, z1), np.float32)
        ax = np.array((-math.cos(a), 0, math.sin(a)), np.float32) * w                    # hinge → the free (left) edge
        az = np.array((math.sin(a), 0, math.cos(a)), np.float32) * DOOR_T
        origin = o + ax                                                                     # left-back-bottom corner
        AX = -ax                                                                            # left → right
    else:
        o = np.array((x0, 0.05, z1), np.float32)
        AX = np.array((math.cos(a), 0, math.sin(a)), np.float32) * w
        az = np.array((-math.sin(a), 0, math.cos(a)), np.float32) * DOOR_T
        origin = o
    AY = np.array((0, fh - 0.05, 0), np.float32)
    obox(m, sid, origin, AX, AY, az, WHITE, cols={'F': (242, 240, 232)})
    U = AX / np.linalg.norm(AX); N = az / np.linalg.norm(az)
    P = lambda u, y, n: tuple(origin + U * u + np.array((0, y, 0), np.float32) + N * n)
    # inner door shelves (visible when open)
    for y in (0.35, 0.7, 1.05):
        obox(m, sid + 1, origin + U * 0.05 + np.array((0, y, 0)) - N * 0.08, U * (w - 0.1), np.array((0, 0.06, 0)), N * 0.08, (210, 220, 226))
    # handle (left, vertical chrome bar)
    obox(m, sid + 2, origin + U * 0.05 + np.array((0, 0.85, 0)) + N * DOOR_T, U * 0.04, np.array((0, 0.26, 0)), N * 0.035, (214, 218, 224))
    # chrome brand plate, the note, magnets (as thin boxes so they move with the door)
    TX = door_texts()
    m.quad(P(0.14, 1.28, DOOR_T + 0.003), P(0.46, 1.28, DOOR_T + 0.003), P(0.46, 1.34, DOOR_T + 0.003), P(0.14, 1.34, DOOR_T + 0.003),
           (200, 204, 212), sid + 3, TX['brand'])
    m.quad(P(0.2, 0.92, DOOR_T + 0.003), P(0.5, 0.92, DOOR_T + 0.003), P(0.5, 1.16, DOOR_T + 0.003), P(0.2, 1.16, DOOR_T + 0.003),
           (255, 252, 236), sid + 4, TX['note'])
    for i, c in enumerate(((220, 60, 50), (60, 140, 220), (250, 200, 50))):
        obox(m, sid + 5 + i, origin + U * (0.12 + i * 0.16) + np.array((0, 0.6 + 0.07 * (i % 2), 0)) + N * DOOR_T, U * 0.06,
             np.array((0, 0.06, 0)), N * 0.012, c)
    if hinges and pivot == 'hinge':                                       # chrome hinge plates on the right edge + their screws
        zf = z1 + DOOR_T
        for j, (hx_, hy_, hz_) in enumerate(HINGE_PTS):
            obox(m, sid + 11, (x1 - 0.045, hy_ - 0.055, zf), (0.058, 0, 0), (0, 0.11, 0), (0, 0, 0.006), (206, 210, 218))
            for q in range(screws if j == 1 else 2):
                obox(m, sid + 12, (x1 - 0.03, hy_ + (0.022 if q == 0 else -0.034), zf + 0.006), (0.014, 0, 0), (0, 0.012, 0), (0, 0, 0.004), (70, 72, 80))
    if chained and chain_k > 0:
        hp = np.array(P(0.07, 0.98, DOOR_T + 0.04))
        tail = np.array(((-1.4, 0.98, -2.44)), np.float32)                                    # the heating pipe
        pts = [hp, hp + (-0.08, 0, -0.02), np.array((x0 - 0.03, 0.98, z1 - 0.1)), np.array((x0 - 0.03, 0.98, -2.42)), tail]
        seg = [pts[0]]
        L_tot = sum(np.linalg.norm(b - a_) for a_, b in zip(pts[:-1], pts[1:])); acc = 0.0
        for a_, b in zip(pts[:-1], pts[1:]):
            ln = np.linalg.norm(b - a_)
            if acc + ln <= chain_k * L_tot: seg.append(b)
            else:
                seg.append(a_ + (b - a_) * max(0.0, (chain_k * L_tot - acc) / ln)); break
            acc += ln
        chain(m, sid + 9, [tuple(p) for p in seg])
        # two loops round the door front (the iconic wrapped fridge), wound on in the second half of chain_k
        for j, y in enumerate((0.78, 0.6)):
            kk = max(0.0, min(1.0, (chain_k - 0.45 - 0.25 * j) / 0.25))
            if kk > 0:
                chain(m, sid + 9, [P(0.02, y, DOOR_T + 0.03), P(0.02 + (w - 0.04) * 0.5 * min(1.0, kk * 2), y - 0.02 * min(1.0, kk * 2), DOOR_T + 0.035)]
                      + ([P(0.02 + (w - 0.04) * kk, y, DOOR_T + 0.03)] if kk > 0.5 else []))
        if locked:
            padlock(m, sid + 10, tuple(hp + (0.0, -0.02, 0.01)), lock_open)
    return m


_DT = {}


def door_texts():
    if _DT: return _DT
    _DT.update(brand=L.plate(56, 10, ['ЗИЛЬ-МОСКВА'], bg=(200, 204, 212), colors=[(60, 60, 70)], border=None, pad=0.5),
                note=L.plate(52, 40, ['НЕ ТРОГАТЬ!', 'НА НГ!'], bg=(255, 252, 236), colors=[L.RED, L.INK], border=None, pad=1.5, hand=True))
    return _DT
