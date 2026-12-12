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
WHITE = (226, 218, 192)                            # ZIL cream enamel (owner 12.12: not a white sheet of paper)
CREAM_SH = (204, 194, 166)
GASKET = (58, 56, 60)
STEEL = (88, 90, 100)
BRASS = (214, 170, 70)


# ------------------------------------------------------------------ textures
def _tiles():
    im = Image.new('RGB', (64, 64), (176, 214, 208)); d = ImageDraw.Draw(im)
    for i in range(0, 64, 16):
        d.line([(i, 0), (i, 63)], fill=(120, 160, 156)); d.line([(0, i), (63, i)], fill=(120, 160, 156))
    for i in range(0, 64, 16):
        for j in range(0, 64, 16):
            if (i + j) // 16 % 3 == 0: d.point((i + 4, j + 4), fill=(214, 236, 232))
    d.rectangle([0, 56, 63, 59], fill=(40, 96, 150))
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
    im = Image.new('RGB', (48, 48), (236, 214, 156)); d = ImageDraw.Draw(im)
    for x in range(0, 48, 12): d.rectangle([x, 0, x + 1, 47], fill=(222, 196, 136))
    for y in range(4, 48, 12):
        for x in range(4 + (y // 12 % 2) * 6, 48, 12):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(196, 120, 70)); d.point((x, y), fill=(240, 200, 120))
            d.point((x - 3, y + 2), fill=(110, 150, 80)); d.point((x + 3, y + 2), fill=(110, 150, 80))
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


def chain(m, sid, pts, step=0.045, r=0.02):
    """a chain of real ring links along a polyline: each link is a rectangular steel loop (4 bars), the links alternate
    flat / edge-on like a real chain"""
    k = 0
    up = np.array((0, 1, 0), np.float32)
    for a, b in zip(pts[:-1], pts[1:]):
        a, b = np.array(a, np.float32), np.array(b, np.float32)
        L_ = np.linalg.norm(b - a)
        if L_ < 1e-4: continue
        d = (b - a) / L_
        n1 = np.cross(d, up); n1 = n1 / (np.linalg.norm(n1) + 1e-9) if np.linalg.norm(n1) > 1e-3 else np.array((1, 0, 0), np.float32)
        n2 = np.cross(d, n1)
        n = max(1, int(L_ / step))
        for i in range(n):
            c = a + (b - a) * (i + 0.5) / n
            nn = n1 if k % 2 else n2
            nt = np.cross(d, nn)
            ln, wd, tb = step * 1.45, r * 1.15, 0.0075
            col = (104, 106, 116) if k % 2 else (78, 80, 90)
            o = c - d * ln / 2 - nn * wd / 2 - nt * tb / 2
            obox(m, sid, o, d * ln, nn * tb, nt * tb, col)                                  # the two long sides
            obox(m, sid, o + nn * (wd - tb), d * ln, nn * tb, nt * tb, col)
            obox(m, sid, o, d * tb, nn * wd, nt * tb, col)                                  # the two ends
            obox(m, sid, o + d * (ln - tb), d * tb, nn * wd, nt * tb, col)
            k += 1


def padlock(m, sid, p, open_=0.0):
    x, y, z = p
    obox(m, sid, (x - 0.045, y - 0.11, z), (0.09, 0, 0), (0, 0.08, 0), (0, 0, 0.032), BRASS,
         cols={'F': (236, 192, 86), 'T': (246, 210, 110), 'L': (178, 134, 46), 'R': (178, 134, 46)})
    obox(m, sid, (x - 0.046, y - 0.112, z - 0.001), (0.092, 0, 0), (0, 0.018, 0), (0, 0, 0.034), (150, 110, 36))   # base band
    obox(m, sid, (x - 0.007, y - 0.085, z + 0.033), (0.014, 0, 0), (0, 0.024, 0), (0, 0, 0.002), (40, 30, 20))     # keyhole
    obox(m, sid, (x - 0.012, y - 0.066, z + 0.033), (0.024, 0, 0), (0, 0.016, 0), (0, 0, 0.002), (40, 30, 20))
    sy = y - 0.035 + 0.035 * open_
    for dx in (-0.032, 0.022):
        obox(m, sid, (x + dx, sy, z + 0.01), (0.01, 0, 0), (0, 0.06, 0), (0, 0, 0.012), (200, 204, 214))
    obox(m, sid, (x - 0.032, sy + 0.055, z + 0.01), (0.064, 0, 0), (0, 0.01, 0), (0, 0, 0.012), (220, 224, 232))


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
    # the canister shelf lives on the back wall right of the window (12.12: on the left wall it cut through Gena's hard hat)
    R.box(sc, 1.16, 1.7, -2.6, 1.49, 1.73, -2.38, (150, 100, 60))
    for i, (w_, c) in enumerate((('СОЛЬ', (220, 60, 50)), ('САХАР', (60, 110, 180)), ('ГРЕЧА', (230, 180, 60)))):
        x = 1.18 + i * 0.105
        R.box(sc, x, 1.73, -2.56, x + 0.09, 1.88, -2.44, (236, 232, 220), cols={'T': c})
        label(sc, (x + 0.045, 1.8, -2.439), (0, 0, 1), 0.085, 0.045, [w_], (236, 232, 220), [c], border=None, pad=0.2)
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
    decor(sc, mode)
    # ---- lights (12.12: no more blown-out whites — enamel and tiles keep their shading)
    if mode == 'day':
        sc.lights.append(((0.0, 2.0, -1.2), (0.62, 0.55, 0.44), 6.0, 1.0)); sc.amb = 0.5; sc.diff = 0.42
        sc.lights.append(((0.55, 1.6, -2.4), (0.4, 0.46, 0.58), 4.0, 0.6))
    elif mode == 'lit':
        sc.lights.append(((0.0, 2.0, -1.2), (0.7, 0.56, 0.38), 6.0, 1.15)); sc.amb = 0.44; sc.diff = 0.4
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
    obox(m, sid, origin, AX, AY, az, WHITE, cols={'F': (232, 225, 200), 'L': CREAM_SH, 'R': CREAM_SH, 'T': (214, 206, 180)})
    U = AX / np.linalg.norm(AX); N = az / np.linalg.norm(az)
    P = lambda u, y, n: tuple(origin + U * u + np.array((0, y, 0), np.float32) + N * n)
    yv = lambda v: np.array((0, v, 0), np.float32)
    dh = fh - 0.05
    for (u0, u1, y0, y1, c) in ((0.0, 0.014, 0.0, dh, GASKET), (w - 0.014, w, 0.0, dh, GASKET), (0.0, w, dh - 0.014, dh, GASKET),
                                (0.0, w, 0.0, 0.014, GASKET), (0.014, 0.05, 0.014, dh - 0.014, CREAM_SH),
                                (w - 0.05, w - 0.014, 0.014, dh - 0.014, CREAM_SH), (0.05, w - 0.05, dh - 0.05, dh - 0.014, (214, 206, 180))):
        obox(m, sid + 13, origin + U * u0 + yv(y0) + N * DOOR_T, U * (u1 - u0), yv(y1 - y0), N * 0.003, c)   # gasket + rounded edges
    # inner door shelves (visible when open)
    for y in (0.35, 0.7, 1.05):
        obox(m, sid + 1, origin + U * 0.05 + np.array((0, y, 0)) - N * 0.08, U * (w - 0.1), np.array((0, 0.06, 0)), N * 0.08, (210, 220, 226))
    # handle (left, vertical chrome bar)
    obox(m, sid + 2, origin + U * 0.05 + np.array((0, 0.85, 0)) + N * DOOR_T, U * 0.04, np.array((0, 0.26, 0)), N * 0.035, (170, 176, 188),
         cols={'F': (226, 232, 242), 'R': (130, 136, 148)})
    # chrome brand plate, the note, magnets (as thin boxes so they move with the door)
    TX = door_texts()
    m.quad(P(0.14, 1.28, DOOR_T + 0.003), P(0.46, 1.28, DOOR_T + 0.003), P(0.46, 1.34, DOOR_T + 0.003), P(0.14, 1.34, DOOR_T + 0.003),
           (200, 204, 212), sid + 3, TX['brand'])
    m.quad(P(0.2, 0.92, DOOR_T + 0.003), P(0.5, 0.92, DOOR_T + 0.003), P(0.5, 1.16, DOOR_T + 0.003), P(0.2, 1.16, DOOR_T + 0.003),
           (255, 252, 236), sid + 4, TX['note'])
    for i, (key, u0, u1, y0, y1) in enumerate((('sochi', 0.07, 0.17, 0.655, 0.725), ('berry', 0.42, 0.48, 0.83, 0.9),
                                                ('list', 0.34, 0.51, 0.27, 0.5), ('kid', 0.05, 0.26, 0.26, 0.44),
                                                ('lemon', 0.28, 0.34, 0.66, 0.72), ('anapa', 0.06, 0.15, 1.18, 1.24))):
        nn = DOOR_T + 0.006
        m.quad(P(u0, y0, nn), P(u1, y0, nn), P(u1, y1, nn), P(u0, y1, nn), (240, 230, 210), sid + 5 + i, TX[key])   # magnets & notes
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
    _DT.update(brand=L.plate(112, 20, ['ЗИЛЬ-МОСКВА'], bg=(214, 218, 226), colors=[(150, 20, 24)], border=(120, 124, 134), pad=0.8),
                note=L.plate(104, 80, ['НЕ ТРОГАТЬ!', 'НА НГ!', '— Р.П.'], bg=(255, 252, 236), colors=[L.RED, L.INK, L.BLUE],
                             weights=[1, 0.8, 0.45], border=None, pad=1.5, hand=True),
                sochi=L.plate(60, 42, ['СОЧИ', '86'], bg=(60, 160, 200), colors=[(255, 250, 230), (250, 210, 60)], border=(30, 60, 90), pad=1),
                anapa=L.plate(54, 36, ['АНАПА'], bg=(250, 200, 60), colors=[(180, 40, 40)], border=(120, 80, 20), pad=1),
                list=L.plate(90, 120, ['КУПИТЬ:', 'МАЙОНЕЗ ×6', 'ГОРОШЕК ×4', 'ИКРА ×1 (!)'], bg=(250, 248, 236),
                             colors=[L.INK, L.BLUE, L.BLUE, L.RED], border=None, pad=1.5, hand=True),
                kid=_kid_drawing(), berry=_fruit((220, 40, 50), (60, 150, 60), True), lemon=_fruit((250, 220, 60), (80, 150, 60), False))
    return _DT


def _kid_drawing():
    im = Image.new('RGB', (126, 108), (250, 250, 244)); d = ImageDraw.Draw(im)
    d.ellipse([8, 8, 34, 34], fill=(250, 200, 40))
    for k in range(8):
        a = k / 8 * 2 * math.pi
        d.line([(21 + 16 * math.cos(a), 21 + 16 * math.sin(a)), (21 + 24 * math.cos(a), 21 + 24 * math.sin(a))], fill=(250, 170, 30), width=3)
    d.polygon([(56, 50), (86, 26), (116, 50)], fill=(210, 50, 50)); d.rectangle([62, 50, 110, 84], fill=(120, 80, 200))
    d.rectangle([80, 62, 94, 84], fill=(250, 220, 120))
    d.ellipse([20, 50, 36, 66], fill=(240, 190, 150)); d.line([(28, 66), (28, 88)], fill=(30, 30, 30), width=3)
    d.line([(28, 72), (16, 80)], fill=(30, 30, 30), width=3); d.line([(28, 72), (40, 66)], fill=(30, 30, 30), width=3)
    d.line([(28, 88), (20, 102)], fill=(30, 30, 30), width=3); d.line([(28, 88), (36, 102)], fill=(30, 30, 30), width=3)
    d.rectangle([0, 92, 125, 107], fill=(250, 250, 244))
    txt = L.plate(100, 16, ['БАБУЛЕ!'], bg=(250, 250, 244), colors=[(40, 90, 200)], border=None, pad=0.3, hand=True)
    im.paste(Image.fromarray(np.ascontiguousarray(txt[..., :3])), (14, 91))
    return np.array(im)


def _fruit(col, leaf, berry):
    im = Image.new('RGBA', (40, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if berry: d.polygon([(4, 14), (36, 14), (20, 46)], fill=col + (255,)); d.ellipse([4, 8, 36, 30], fill=col + (255,))
    else: d.ellipse([3, 10, 37, 44], fill=col + (255,))
    for k in range(6 if berry else 0): d.point((10 + 4 * (k % 4), 20 + 6 * (k // 4) + (k % 2) * 3), fill=(255, 240, 160, 255))
    d.polygon([(12, 12), (20, 2), (28, 12)], fill=leaf + (255,))
    return np.array(im)


def _unused():
    return _DT


# ------------------------------------------------------------------ New Year & post-Soviet antourage (owner 12.12.2026: «пустовато»)
def _snowflake(seed=1):
    rng = np.random.default_rng(seed)
    im = Image.new('RGBA', (64, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    br = [rng.uniform(0.35, 0.7), rng.uniform(0.55, 0.85)]
    for k in range(6):
        a = k / 6 * 2 * math.pi
        ex, ey = 32 + 28 * math.cos(a), 32 + 28 * math.sin(a)
        d.line([(32, 32), (ex, ey)], fill=(255, 255, 255, 255), width=3)
        for b_ in br:
            bx, by = 32 + 28 * b_ * math.cos(a), 32 + 28 * b_ * math.sin(a)
            for s_ in (-1, 1):
                d.line([(bx, by), (bx + 9 * math.cos(a + s_ * 0.8), by + 9 * math.sin(a + s_ * 0.8))], fill=(255, 255, 255, 255), width=2)
    d.ellipse([26, 26, 38, 38], fill=(255, 255, 255, 255))
    return np.array(im)


def _lace():
    im = Image.new('RGBA', (96, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([2, 2, 93, 77], fill=(250, 250, 246, 255))
    for k in range(18):
        a = k / 18 * 2 * math.pi
        d.ellipse([48 + 40 * math.cos(a) - 4, 40 + 33 * math.sin(a) - 4, 48 + 40 * math.cos(a) + 4, 40 + 33 * math.sin(a) + 4], fill=(0, 0, 0, 0))
    for r_ in (12, 22):
        d.ellipse([48 - r_, 40 - r_ * 0.8, 48 + r_, 40 + r_ * 0.8], outline=(214, 210, 200, 255), width=2)
    return np.array(im)


def _rug():
    im = Image.new('RGB', (48, 96), (150, 40, 44)); d = ImageDraw.Draw(im)
    for y in range(0, 96, 24):
        d.rectangle([0, y + 4, 47, y + 7], fill=(236, 200, 90)); d.rectangle([0, y + 14, 47, y + 17], fill=(40, 80, 60))
        d.rectangle([20, y + 9, 27, y + 12], fill=(236, 220, 190))
    d.rectangle([0, 0, 3, 95], fill=(236, 200, 90)); d.rectangle([44, 0, 47, 95], fill=(236, 200, 90))
    return np.array(im)


def _bagbag():
    im = Image.new('RGBA', (40, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(6, 10), (34, 10), (38, 62), (2, 62)], fill=(244, 244, 240, 255))
    for x in (10, 20, 30): d.line([(x, 14), (x + 1, 60)], fill=(200, 40, 40, 255), width=2)
    d.arc([10, 0, 30, 20], 180, 360, fill=(230, 230, 226, 255), width=3)
    for k in range(5): d.polygon([(4 + k * 7, 60), (8 + k * 7, 52), (12 + k * 7, 60)], fill=((60, 120, 200) if k % 2 else (240, 200, 60)) + (255,))
    return np.array(im)


def _towel():
    im = Image.new('RGB', (32, 48), (250, 246, 236)); d = ImageDraw.Draw(im)
    for i in range(0, 32, 8): d.rectangle([i, 0, i + 3, 47], fill=(230, 120, 116))
    for j in range(0, 48, 8): d.rectangle([0, j, 31, j + 3], fill=(230, 120, 116))
    d.rectangle([0, 40, 31, 43], fill=(190, 40, 40))
    return np.array(im)


def _swag(pts_x, y_top, sag, z, n=12):
    """points of a sagging garland between pairs of x"""
    out = []
    for xa, xb in zip(pts_x[:-1], pts_x[1:]):
        for i in range(n):
            u = i / n
            out.append((xa + (xb - xa) * u, y_top - sag * math.sin(math.pi * u), z))
    out.append((pts_x[-1], y_top, z))
    return out


def decor(sc, mode):
    """garlands, snowflakes, the «С НОВЫМ ГОДОМ!» banner, things on the fridge, a wall cabinet, the radio point, the rug, bottles…"""
    night = mode == 'night'
    Z0 = -2.6
    # tinsel swags over the window + a bulb garland (bulbs glow at night)
    m = R.Mesh(); sid = sc.sid()
    TC = [(206, 212, 226), (240, 196, 60), (220, 50, 60), (80, 170, 90)]
    for i, (x, y, z) in enumerate(_swag([-0.08, 0.55, 1.18], 2.14, 0.16, Z0 + 0.1, 14)):
        c = TC[(i // 2) % 4]
        obox(m, sid, (x - 0.025, y - 0.025, z - 0.02), (0.05, 0, 0), (0, 0.05, 0), (0, 0, 0.04), c)
    BC = [(255, 70, 60), (90, 220, 110), (255, 220, 70), (90, 150, 255)]
    for i, (x, y, z) in enumerate(_swag([-1.45, -0.95, -0.45], 2.36, 0.1, Z0 + 0.03, 6)):              # over the fridge
        c = BC[i % 4]
        obox(m, sid + 1, (x - 0.018, y - 0.05, z), (0.036, 0, 0), (0, 0.04, 0), (0, 0, 0.03), c if not night or i % 2 else tuple(int(v * 0.5) for v in c))
    sc.add(m); sc.sid()
    # «С НОВЫМ ГОДОМ!» letter cards on a string over the fridge
    txt = 'С НОВЫМ ГОДОМ!'
    cols = [(200, 40, 44), (230, 170, 40), (40, 130, 70)]
    for i, ch in enumerate(txt):
        if ch == ' ': continue
        x = -1.43 + i * 0.072; y = 2.2 - 0.06 * math.sin(math.pi * i / (len(txt) - 1))
        label(sc, (x, y, Z0 + 0.016), (0, 0, 1), 0.062, 0.085, [ch], cols[i % 3], [(255, 250, 236)], border=(255, 240, 200), pad=0.4,
              tilt=(-6 if i % 2 else 6))
    # paper snowflakes on the window glass
    for i, (x, y, sz) in enumerate(((0.2, 1.85, 0.2), (0.82, 1.95, 0.16), (0.36, 1.25, 0.14), (0.9, 1.32, 0.18))):
        R.decal(sc, (x, y, Z0 + 0.016), (0, 0, 1), sz, sz, _snowflake(i + 1), off=0.002)
    # a tiny fir tree on the sill (stacked cones of boxes) with baubles, and a 3-litre jar of tea mushroom
    for k in range(4):
        r_ = 0.12 - k * 0.026
        R.box(sc, 0.55 - r_, 0.95 + k * 0.07, Z0 + 0.12 - r_ * 0.6, 0.55 + r_, 1.01 + k * 0.07, Z0 + 0.12 + r_ * 0.6, (40, 120, 60),
              cols={'T': (60, 150, 80)})
    R.box(sc, 0.53, 0.93, Z0 + 0.1, 0.57, 0.95, Z0 + 0.14, (120, 80, 40))
    for (bx, by, c) in ((0.47, 1.0, (220, 40, 50)), (0.62, 1.06, (240, 200, 60)), (0.52, 1.13, (60, 120, 220)), (0.58, 1.2, (220, 40, 50))):
        R.box(sc, bx - 0.016, by - 0.016, Z0 + 0.19, bx + 0.016, by + 0.016, Z0 + 0.2, c)
    R.box(sc, 0.535, 1.23, Z0 + 0.11, 0.565, 1.27, Z0 + 0.13, (250, 210, 60))                          # the star
    cyl(sc, 0.78, Z0 + 0.13, 0.075, 0.93, 1.19, (196, 160, 110), n=10, top=(236, 232, 220))           # tea mushroom jar
    cyl(sc, 0.78, Z0 + 0.13, 0.068, 1.1, 1.13, (170, 120, 70), n=10)
    label(sc, (0.78, 1.0, Z0 + 0.207), (0, 0, 1), 0.08, 0.04, ['ГРИБ'], (250, 240, 220), [L.INK], border=None, pad=0.2)
    # on the fridge: a lace napkin, a radio «Альпинист», a vase with plastic flowers
    x0, x1, z0, z1, fh = FR
    m = R.Mesh(); sid = sc.sid()
    m.quad((x0 + 0.03, fh + 0.003, z1 - 0.02), (x1 - 0.03, fh + 0.003, z1 - 0.02), (x1 - 0.03, fh + 0.003, z0 + 0.04),
           (x0 + 0.03, fh + 0.003, z0 + 0.04), (250, 250, 246), sid, _lace())
    sc.add(m); sc.sid()
    R.box(sc, -0.78, fh, -2.52, -0.62, fh + 0.1, -2.42, (140, 30, 36), cols={'F': (170, 40, 46), 'T': (110, 24, 30)})
    R.box(sc, -0.765, fh + 0.02, -2.419, -0.7, fh + 0.08, -2.418, (60, 60, 66))
    label(sc, (-0.66, fh + 0.05, -2.418), (0, 0, 1), 0.07, 0.03, ['АЛЬП.'], (140, 30, 36), [(250, 230, 200)], border=None, pad=0.2)
    cyl(sc, -1.12, -2.45, 0.035, fh, fh + 0.14, (60, 110, 170), n=8, top=(40, 80, 130))
    for k, c in enumerate(((240, 60, 80), (250, 200, 60), (240, 120, 200))):
        R.box(sc, -1.15 + k * 0.025, fh + 0.16 + 0.03 * (k % 2), -2.47, -1.13 + k * 0.025, fh + 0.19 + 0.03 * (k % 2), -2.43, c)
    # right wall: a hanging cabinet with glass doors and cups, the gas pot, a towel on the oven
    R.box(sc, 1.2, 1.55, 0.02, 1.49, 2.1, 0.62, (196, 150, 96), cols={'L': (176, 132, 82), 'D': (150, 110, 70)})
    for zz in (0.06, 0.34):
        R.box(sc, 1.195, 1.6, zz, 1.2, 2.05, zz + 0.24, (150, 196, 210))
        for q in range(2):
            cyl(sc, 1.33, zz + 0.07 + q * 0.11, 0.035, 1.62 + 0.0, 1.69, ((220, 60, 50), (60, 120, 200))[q], n=7, top=(250, 250, 246))
            cyl(sc, 1.33, zz + 0.07 + q * 0.11, 0.04, 1.84, 1.88, (250, 250, 246), n=7)
    cyl(sc, 1.33, -0.2, 0.11, 0.87, 1.02, (200, 200, 206), n=10, top=(170, 170, 178))                 # pot on the stove
    R.box(sc, 0.93, 0.5, -0.4, 0.935, 0.74, -0.26, (250, 246, 236), tex={'L': _towel()}, faces='L')
    # left wall: the radio point «МАЯК», the bag of bags by the doorway
    R.box(sc, -1.5, 1.12, -0.3, -1.42, 1.38, -0.04, (214, 200, 170), cols={'R': (236, 222, 190)})
    label(sc, (-1.419, 1.3, -0.17), (1, 0, 0), 0.2, 0.05, ['МАЯК'], (236, 222, 190), [L.RED], border=None, pad=0.2)
    for k in range(5):
        R.box(sc, -1.419, 1.15 + k * 0.022, -0.27, -1.418, 1.162 + k * 0.022, -0.07, (90, 80, 70))
    R.decal(sc, (-1.49, 1.35, 0.25), (1, 0, 0), 0.2, 0.32, _bagbag(), off=0.01)
    # floor: a runner rug from the door, the cat's bowl, empty bottles under the table
    R.decal(sc, (-0.75, 0.002, 0.8), (0, 1, 0), 0.6, 1.4, _rug(), up=(0, 0, -1), off=0.003)
    cyl(sc, -1.32, 0.1, 0.07, 0.0, 0.05, (220, 60, 50), n=10, top=(230, 210, 160))
    label(sc, (-1.32, 0.028, 0.171), (0, 0, 1), 0.08, 0.03, ['КОТ'], (220, 60, 50), [(255, 250, 236)], border=None, pad=0.2)
    for k in range(4):
        cyl(sc, 0.82 + k * 0.06, -1.62 + 0.03 * (k % 2), 0.03, 0.0, 0.24, (40, 110, 60) if k % 2 else (120, 70, 30), n=7)
        cyl(sc, 0.82 + k * 0.06, -1.62 + 0.03 * (k % 2), 0.012, 0.24, 0.31, (40, 110, 60) if k % 2 else (120, 70, 30), n=6, top=(200, 170, 60))
