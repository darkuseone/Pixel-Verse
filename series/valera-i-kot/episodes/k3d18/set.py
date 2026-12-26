"""Set for «ПРОСПАЛИ?!» (k3d18, the first sketch on the 22.12 rules, three.js world). The k3d12/k3d17 living room on a December morning:
the feast laid the evening before (a cloth, оливье in a crystal bowl, холодец, шуба, mandarins, «СОВЕЦКОЕ»), a fir in the corner,
garlands, a banner «С НОВЫМ 2027!» — and the clue: a tear-off calendar «30 ДЕКАБРЯ» over the cat's chair. The food is a dynamic mesh:
feast(True) = laid, feast(False) = eaten to the last pea. Plus the landing (x 10…14.4) with two doors: 27 Zina, 28 Gena."""
import sys, pathlib, math, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L
from props import rusigns as RS
import w3kit as W
from w3kit import INK, RED, BLUE, PAPER, emit, frustum, prism, sign, wall


def _load(name, ep):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / ep / 'set.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


S12 = _load('set12', 'k3d12')
HT, SOFA_Y = S12.HT, S12.SOFA_Y
VS = (1.35, 0.07, -1.95)                              # Valera on the sofa
TABLE = (0.2, 1.98, -1.2, -0.62, 0.62)                # the low fold-out table in front of the sofa: x0 x1 z0 z1 top
CHAIR = (-0.1, -2.12)                                 # the cat's chair under the calendar
CATC = (-0.1, 0.47, -2.08)
CAL = (-0.1, 1.42, -2.57)                             # the tear-off calendar (centre)
ROW = 1.42                                            # the guests stand behind the table, z = -ROW
D27, D28 = (11.2, 12.1, -2.4, 2.05), (12.75, 13.65, -2.4, 2.05)
ZD, GD = (11.62, 0.0, -2.9), (13.2, 0.0, -2.9)
GREEN = (34, 110, 62)


def _garland(seed=0, n=24):
    cols = [(255, 70, 80), (255, 220, 70), (90, 240, 120), (80, 160, 255), (255, 120, 230)]
    im = Image.new('RGBA', (n * 8, 14), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(0, 3), (n * 8, 3)], fill=(30, 70, 40, 255), width=2)
    for k in range(n):
        x = 4 + k * 8
        d.ellipse([x - 3, 5, x + 3, 13], fill=cols[(k + seed) % 5] + (255,)); d.point([(x - 1, 7)], fill=(255, 255, 240, 255))
    return np.array(im)


def _cal_tex(k=6):
    """the tear-off page: red header, a huge 30, ДЕКАБРЯ, «СРЕДА»; crisp in the insert"""
    w, h = 44 * k, 54 * k
    im = Image.new('RGB', (w, h), (252, 250, 242)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w, 9 * k], fill=(196, 30, 40))
    def ct(y, s, n, c):
        f = RS._font(n); d.text(((w - f.getlength(s)) / 2, y), s, font=f, fill=c)
    ct(1.6 * k, '2026', 5 * k, (255, 240, 200))
    ct(12 * k, '30', 21 * k, (26, 24, 28))
    ct(37.5 * k, 'ДЕКАБРЯ', 5 * k, (196, 30, 40))
    ct(47 * k, 'СРЕДА', 4 * k, (60, 60, 66))
    d.rectangle([0, 0, w - 1, h - 1], outline=(120, 110, 96), width=k // 2)
    return np.array(im)


def _calendar(sc):
    x, y, z = CAL
    R.box(sc, x - 0.16, y - 0.2, -2.6, x + 0.16, y + 0.2, z - 0.012, (150, 100, 60), cols={'F': (170, 116, 70)})
    R.box(sc, x - 0.135, y - 0.185, z - 0.012, x + 0.135, y + 0.155, z, (246, 242, 230))                       # the wad of pages
    R.decal(sc, (x, y - 0.015, z), (0, 0, 1), 0.27, 0.33, _cal_tex(), off=0.004)
    frustum(sc, x, z - 0.0, y + 0.165, 0.014, y + 0.185, 0.014, (220, 190, 90), n=6)


def _fir(sc, x, z, h=1.75):
    frustum(sc, x, z, 0.0, 0.17, 0.2, 0.2, (190, 50, 46), n=10)                                               # the bucket
    frustum(sc, x, z, 0.2, 0.04, 0.4, 0.04, (110, 74, 44), n=6)
    tiers = ((0.32, 0.46, 0.5), (0.68, 0.37, 0.44), (1.0, 0.28, 0.4), (1.28, 0.19, 0.38))
    for i, (y, r, dy) in enumerate(tiers): frustum(sc, x, z, y, r, y + dy, 0.02, (GREEN, (40, 126, 72))[i % 2], n=9)
    cols = [(230, 40, 60), (255, 210, 70), (70, 140, 240), (240, 120, 200)]
    for i, (y, r, dy) in enumerate(tiers):                                                                    # balls on the tier rims
        for k in range(5):
            a = k * 2 * math.pi / 5 + i * 0.7
            bx, bz = x + (r + 0.005) * math.cos(a), z + (r + 0.005) * math.sin(a)
            frustum(sc, bx, bz, y - 0.045, 0.012, y - 0.01, 0.036, cols[(k + i) % 4], n=7, y_c=y - 0.01) if False else R.box(
                sc, bx - 0.03, y - 0.05, bz - 0.03, bx + 0.03, y + 0.01, bz + 0.03, cols[(k + i) % 4])
            if (k + i) % 2: emit(sc, 1.1)
    R.box(sc, x - 0.05, h - 0.09, z - 0.05, x + 0.05, h + 0.01, z + 0.05, (255, 214, 60)); emit(sc, 1.6)          # the star
    R.box(sc, x + 0.2, 0.0, z + 0.32, x + 0.5, 0.2, z + 0.58, (70, 120, 210), cols={'T': (90, 144, 232)})         # presents
    R.box(sc, x + 0.33, 0.0, z + 0.315, x + 0.37, 0.205, z + 0.585, (255, 220, 90))
    sign(sc, (x, 0.12, z + 0.205), (0, 0, 1), 0.24, 0.08, ['ИЗ ЛЕСА?'], bg=(250, 248, 240), colors=[INK], border=None, k=4)


def _table(sc):
    x0, x1, z0, z1, y = TABLE
    R.box(sc, x0, y - 0.03, z0, x1, y, z1, (250, 248, 240))
    R.box(sc, x0 + 0.01, y - 0.2, z0 + 0.01, x1 - 0.01, y - 0.03, z1 - 0.01, (240, 236, 226), cols={'F': (246, 244, 236)})
    for k in range(9):                                                                                        # red folk stitching
        R.box(sc, x0 + 0.08 + k * 0.2, y - 0.15, z1 - 0.012, x0 + 0.16 + k * 0.2, y - 0.09, z1 - 0.004, (200, 40, 50))
    for x in (x0 + 0.06, x1 - 0.11):
        for z in (z0 + 0.06, z1 - 0.11): R.box(sc, x, 0, z, x + 0.05, y - 0.2, z + 0.05, (110, 70, 44))


def _party_room(sc):
    _calendar(sc); _table(sc)
    L.chair(sc, CHAIR[0], CHAIR[1], (150, 100, 60))
    _fir(sc, -1.0, -1.35)
    for k, y in enumerate((2.5,)):
        R.decal(sc, (0.0, y, -2.57), (0, 0, 1), 4.3, 0.1, _garland(k, 48), off=0.0); emit(sc, 1.5)
        R.decal(sc, (-2.17, y, 0.0), (1, 0, 0), 4.6, 0.1, _garland(k + 2, 48), off=0.0); emit(sc, 1.5)
    sign(sc, (1.2, 2.3, -2.565), (0, 0, 1), 1.55, 0.32, ['С НОВЫМ 2027!'], bg=(206, 34, 50), colors=[(255, 232, 110)],
         border=(255, 232, 110), k=2.5, off=0.0)
    sign(sc, (2.165, 1.5, 0.35), (-1, 0, 0), 0.5, 0.42, ['ПЛАН:', '20:00 САЛАТ', '20:05 ПОСПАТЬ', '00:00 УРА'], bg=(250, 248, 240),
         colors=[RED, INK, INK, INK], border=BLUE, k=3, hand=True, off=0.0)
    for k in range(5):                                                                                          # paper snowflakes on threads
        x, z = -0.9 + k * 0.55, 0.35 + 0.35 * (k % 2)
        prism(sc, (x, HT, z), (x, HT - 0.22 - 0.05 * (k % 2), z), 0.005, (230, 236, 246))
        yy = HT - 0.28 - 0.05 * (k % 2)
        for a in (0, math.pi / 3, 2 * math.pi / 3):
            dx, dy = 0.07 * math.cos(a), 0.07 * math.sin(a)
            prism(sc, (x - dx, yy - dy, z), (x + dx, yy + dy, z), 0.012, (244, 250, 255))


# ------------------------------------------------------------------ the feast
BOWL = (0.92, -0.86)
PLATES = [(0.48, -1.03), (1.2, -1.05), (1.76, -1.03)]             # the guests' plates (Zina, Valera, Gena)


def _bottle(sc, x, z, y, col=(30, 84, 50), lying=False):
    if lying:
        def rod(xa, xb, r, c, n=10):                                                      # a round bar along x, one surface id: no inner ink lines
            m = R.Mesh(); sid = sc.sid(); cy = y + 0.047
            p = [(cy + r * math.sin(2 * math.pi * k / n), z + r * math.cos(2 * math.pi * k / n)) for k in range(n)]
            for k in range(n):
                (ya, za), (yb, zb) = p[k], p[(k + 1) % n]
                m.quad((xa, ya, za), (xb, ya, za), (xb, yb, zb), (xa, yb, zb), c, sid)
                for xx, flip in ((xa, 1), (xb, 0)):
                    q = [(xx, cy, z), (xx, ya, za), (xx, yb, zb), (xx, yb, zb)]
                    m.quad(*(q[::-1] if flip else q), tuple(int(v * 0.85) for v in c), sid)
            sc.add(m)
        rod(x - 0.13, x + 0.05, 0.046, col); rod(x + 0.05, x + 0.075, 0.034, col); rod(x + 0.075, x + 0.17, 0.02, col); rod(x + 0.17, x + 0.2, 0.022, (226, 190, 70))
        rod(x - 0.09, x + 0.0, 0.048, (250, 246, 226))
        return
    frustum(sc, x, z, y, 0.045, y + 0.17, 0.045, col, n=9); frustum(sc, x, z, y + 0.17, 0.045, y + 0.24, 0.018, col, n=9)
    frustum(sc, x, z, y + 0.24, 0.02, y + 0.33, 0.02, (226, 190, 70), n=9)
    sign(sc, (x, y + 0.09, z + 0.047), (0, 0, 1), 0.085, 0.07, ['СОВЕЦ-', 'КОЕ'], bg=(250, 246, 226), colors=[RED, INK], border=None, k=5, off=0.002)


def _crystal(sc, x, z, y, full):
    frustum(sc, x, z, y, 0.09, y + 0.025, 0.07, (200, 224, 240), n=12)
    frustum(sc, x, z, y + 0.025, 0.09, y + 0.15, 0.2, (206, 230, 246), n=12)
    if full:
        frustum(sc, x, z, y + 0.13, 0.185, y + 0.24, 0.07, (240, 226, 170), n=12)
        rng = np.random.default_rng(5)
        for k in range(26):
            a, r = rng.uniform(0, 6.28), rng.uniform(0.05, 0.16)
            yy = y + 0.245 - 0.75 * (r - 0.05) - 0.01
            c = [(96, 176, 70), (240, 130, 60), (238, 150, 160), (250, 246, 226)][k % 4]
            R.box(sc, x + r * math.cos(a) - 0.012, yy, z + r * math.sin(a) - 0.012, x + r * math.cos(a) + 0.012, yy + 0.022, z + r * math.sin(a) + 0.012, c)
    else:
        frustum(sc, x, z, y + 0.15, 0.2, y + 0.152, 0.2, (150, 176, 196), n=12)
        prism(sc, (x + 0.02, y + 0.08, z), (x + 0.24, y + 0.3, z - 0.03), 0.018, (210, 214, 224))                  # the abandoned spoon
        for dx, dz in ((-0.08, 0.04), (0.05, 0.08), (0.0, -0.07)): R.box(sc, x + dx, y + 0.152, z + dz, x + dx + 0.018, y + 0.17, z + dz + 0.018, (96, 176, 70))


def _food(sc, full):
    y = TABLE[4]
    _crystal(sc, BOWL[0], BOWL[1], y, full)
    for i, (x, z) in enumerate(PLATES):
        frustum(sc, x, z, y, 0.07, y + 0.015, 0.11, (250, 250, 252), n=12)
        frustum(sc, x, z, y + 0.015, 0.075, y + 0.017, 0.075, (150, 180, 220), n=12)
        if not full:
            for k in range(3): R.box(sc, x - 0.04 + k * 0.035, y + 0.018, z - 0.02 + 0.02 * (k % 2), x - 0.02 + k * 0.035, y + 0.026, z + 0.02 * (k % 2),
                                     [(150, 40, 90), (240, 226, 170), (240, 130, 60)][k])
    if full:
        x, z = 1.7, -0.78                                                                                    # шуба
        frustum(sc, x, z, y, 0.14, y + 0.02, 0.16, (250, 250, 250), n=12)
        for a, b, c, r in ((0.02, 0.05, (190, 196, 200), 0.13), (0.05, 0.08, (240, 200, 120), 0.125), (0.08, 0.13, (150, 34, 88), 0.12)):
            frustum(sc, x, z, y + a, r, y + b, r - 0.004, c, n=12)
        frustum(sc, x, z, y + 0.13, 0.1, y + 0.136, 0.1, (250, 240, 226), n=12)
        x, z = 0.42, -0.78                                                                                    # холодец
        R.box(sc, x - 0.15, y, z - 0.1, x + 0.15, y + 0.015, z + 0.1, (250, 250, 250))
        R.box(sc, x - 0.12, y + 0.015, z - 0.075, x + 0.12, y + 0.085, z + 0.075, (206, 160, 100), cols={'T': (232, 200, 144)})
        for k in range(4): R.box(sc, x - 0.09 + k * 0.055, y + 0.085, z - 0.015, x - 0.06 + k * 0.055, y + 0.093, z + 0.015, (240, 120, 50) if k % 2 else (90, 170, 70))
        for k, (dx, dz, dy) in enumerate(((0, 0, 0), (0.075, 0.01, 0), (0.035, 0.065, 0), (0.035, 0.025, 0.055))):           # mandarins
            frustum(sc, 1.2 + dx - 0.03, -0.76 + dz - 0.03, y + dy, 0.02, y + dy + 0.03, 0.038, (250, 140, 30), n=8)
            frustum(sc, 1.2 + dx - 0.03, -0.76 + dz - 0.03, y + dy + 0.03, 0.038, y + dy + 0.062, 0.015, (255, 156, 44), n=8)
        _bottle(sc, 0.68, -1.1, y); _bottle(sc, 1.9, -0.98, y, (120, 30, 40))
    else:
        for x, z in ((1.7, -0.78), (0.42, -0.78)): frustum(sc, x, z, y, 0.12, y + 0.015, 0.15, (236, 226, 226), n=12)
        frustum(sc, 1.7, -0.78, y + 0.015, 0.08, y + 0.018, 0.08, (170, 60, 110), n=9)
        for k in range(6): R.box(sc, 1.1 + 0.03 * k, y, -0.72 + 0.03 * (k % 3), 1.125 + 0.03 * k, y + 0.012, -0.695 + 0.03 * (k % 3), (255, 150, 40))
        _bottle(sc, 0.68, -1.08, y, lying=True); _bottle(sc, 1.5, -1.1, y, (120, 30, 40), lying=True)
    for i, x in enumerate((0.27, 1.05, 1.52)):                                                                   # glasses
        z = -0.7 if i != 2 else -0.97
        frustum(sc, x, z, y, 0.028, y + 0.005, 0.028, (214, 230, 244), n=8); frustum(sc, x, z, y + 0.005, 0.006, y + 0.07, 0.006, (214, 230, 244), n=6)
        frustum(sc, x, z, y + 0.07, 0.014, y + 0.16, 0.03, (250, 222, 120) if full else (214, 230, 244), n=8)


# ------------------------------------------------------------------ the landing: two doors
def _landing(sc):
    green = L.tex('wall_podezd', 128, 64); tl = L.tex('floor_tiles', 96, 40)
    x0, x1, z0, z1 = 10.0, 14.4, -2.4, 1.6
    R.box(sc, x0, -0.05, z0, x1, 0.0, z1, (180, 170, 160), tex={'T': tl}, tile=(0.9, 0.9))
    R.box(sc, x0, HT, z0, x1, HT + 0.05, z1, (220, 220, 210))
    wall(sc, 'z', z0, x0, x1, 1, (200, 200, 190), green, (1.6, HT), holes=[(D[0], D[1], 0.0, D[3]) for D in (D27, D28)], y1=HT)
    wall(sc, 'x', x0, z0, z1, 1, (200, 200, 190), green, (1.6, HT), holes=[(-1.4, -0.2, 1.1, 2.1)], y1=HT)
    wall(sc, 'x', x1, z0, z1, -1, (200, 200, 190), green, (1.6, HT), y1=HT)
    R.decal(sc, (x0 - 0.03, 1.6, -0.8), (1, 0, 0), 1.2, 1.0, W.window_view(True, seed=5), off=0.0); emit(sc, 1.2)
    for (a, b, c, d) in ((-1.4, -1.34, 1.1, 2.1), (-0.26, -0.2, 1.1, 2.1), (-1.4, -0.2, 1.1, 1.16), (-1.4, -0.2, 2.04, 2.1), (-0.83, -0.77, 1.1, 2.1)):
        R.box(sc, x0 - 0.04, c, a, x0 + 0.04, d, b, (240, 236, 226))
    R.box(sc, x0, 1.04, -1.45, x0 + 0.2, 1.1, -0.15, (240, 236, 226))
    for D, num in ((D27, '27'), (D28, '28')):
        a, b = D[0], D[1]
        for (p, q, c, d) in ((a - 0.07, a, 0, D[3] + 0.07), (b, b + 0.07, 0, D[3] + 0.07), (a, b, D[3], D[3] + 0.07)):
            R.box(sc, p, c, z0 - 0.04, q, d, z0 + 0.03, (150, 110, 80))
        sign(sc, (b + 0.22, 1.85, z0 + 0.02), (0, 0, 1), 0.2, 0.14, [num], bg=(220, 200, 120), border=INK, k=4, off=0.0)
        R.box(sc, b + 0.17, 1.45, z0, b + 0.27, 1.57, z0 + 0.03, (240, 236, 220)); R.box(sc, b + 0.2, 1.49, z0 + 0.03, b + 0.24, 1.53, z0 + 0.045, (200, 40, 40))
        R.box(sc, a + 0.1, 0.0, z0 + 0.1, b - 0.1, 0.02, z0 + 0.5, (110, 90, 60), cols={'T': (130, 108, 74)})          # the mat
    sign(sc, (10.55, 1.5, z0 + 0.02), (0, 0, 1), 0.72, 0.6, ['УК «НАШ ДОМ»', 'С НАСТУПАЮЩИМ!', 'СНЕГ НЕ УБИРАЕМ', 'ДО 9 ЯНВАРЯ'],
         colors=[BLUE, RED, INK, INK], weights=[0.8, 1.0, 0.8, 0.8], border=BLUE, k=2.5, off=0.0)
    sign(sc, (14.04, 1.35, z0 + 0.02), (0, 0, 1), 0.5, 0.3, ['НЕ ШУМЕТЬ', '31-ГО МОЖНО'], colors=[INK, RED], border=INK, hand=True, k=3, off=0.0)
    R.decal(sc, ((x0 + x1) / 2, 2.38, z0 + 0.025), (0, 0, 1), x1 - x0 - 0.1, 0.1, _garland(1, 48), off=0.0); emit(sc, 1.5)
    for k in range(3):                                                                                          # mailboxes
        R.box(sc, x1 - 0.12, 0.95 + k * 0.25, -1.6, x1, 1.18 + k * 0.25, -0.7, (70, 110, 150), cols={'L': (80, 124, 166)})
        for j in range(3): R.box(sc, x1 - 0.125, 1.05 + k * 0.25, -1.55 + j * 0.3, x1 - 0.12, 1.08 + k * 0.25, -1.35 + j * 0.3, (40, 40, 44))
    frustum(sc, 12.35, -0.9, HT - 0.12, 0.06, HT, 0.03, (255, 246, 210), n=8); emit(sc, 2.0)                     # bare bulb
    R.box(sc, x0 + 0.05, 0.15, 0.3, x0 + 0.15, 0.75, 1.3, (236, 232, 222))
    # the two little halls behind the doors
    for i, (hx0, hx1, c1, c2, dot) in enumerate(((10.75, 12.4, (226, 200, 170), (210, 180, 146), (170, 60, 90)),
                                                  (12.44, 14.1, (196, 206, 190), (176, 188, 170), (90, 110, 60)))):
        WP = L.wallpaper(c1, c2, dot); D = (D27, D28)[i]; za, zb = -4.0, z0 - 0.12
        R.box(sc, hx0, -0.05, za, hx1, 0.0, z0, (150, 100, 60), tex={'T': L.parquet()}, tile=(0.7, 0.7))
        R.box(sc, hx0, HT, za, hx1, HT + 0.05, zb, (236, 232, 222))
        wall(sc, 'z', za, hx0, hx1, 1, c1, WP, (0.8, 0.8), y1=HT)
        wall(sc, 'x', hx0, za, zb, 1, c1, WP, (0.8, 0.8), y1=HT); wall(sc, 'x', hx1, za, zb, -1, c1, WP, (0.8, 0.8), y1=HT)
        R.box(sc, D[0] - 0.005, 0, zb, D[0], D[3], z0 - 0.04, (150, 110, 80)); R.box(sc, D[1], 0, zb, D[1] + 0.005, D[3], z0 - 0.04, (150, 110, 80))
        R.box(sc, D[0], D[3], zb, D[1], D[3] + 0.005, z0 - 0.04, (150, 110, 80))
        frustum(sc, (hx0 + hx1) / 2, -3.2, HT - 0.3, 0.18, HT - 0.1, 0.06, (250, 230, 170), n=12); emit(sc, 1.5)
        if i == 0:
            for j, y in enumerate((0.9, 1.35, 1.8)):                                                             # Zina: jars with «31.12» lids
                R.box(sc, hx0 + 0.05, y - 0.03, za, hx1 - 0.05, y, za + 0.25, (130, 92, 60))
                for k in range(8):
                    c = [(200, 60, 60), (96, 150, 60), (240, 170, 60)][(k + j) % 3]
                    frustum(sc, hx0 + 0.17 + k * 0.185, za + 0.13, y, 0.065, y + 0.2, 0.065, c, n=8)
                    frustum(sc, hx0 + 0.17 + k * 0.185, za + 0.13, y + 0.2, 0.068, y + 0.225, 0.068, (240, 236, 226), n=8)
        else:
            sign(sc, (13.65, 1.75, za + 0.02), (0, 0, 1), 0.5, 0.62, ['ТРАКТОР', 'ГОДА', '2026'], bg=(250, 240, 190), colors=[RED, INK, BLUE], border=RED, k=2.5, off=0.0)
            for k in range(3): frustum(sc, 12.72, -3.65, 0.02 + k * 0.2, 0.24, 0.2 + k * 0.2, 0.24, (44, 44, 50), n=12)     # tyres
            R.box(sc, 12.55, 1.5, za, 13.2, 1.56, za + 0.06, (120, 84, 54)); R.box(sc, 12.7, 0.95, za + 0.02, 13.05, 1.5, za + 0.12, (60, 90, 150))


def build():
    op = L.plate
    L.plate = lambda w, h, lines, **kw: op(w, h, ['УРА'] if lines == ['ЯНВАРЬ', '1'] else lines, **(dict(kw, colors=[RED]) if lines == ['ЯНВАРЬ', '1'] else kw))
    try: sc = S12.build()
    finally: L.plate = op
    _party_room(sc); _landing(sc)
    sc.sky = np.array((176, 206, 236), np.uint8)
    pts = [dict(pos=[1.7, 1.9, -0.6], color=[0.97, 0.96, 1.0], intensity=2.8, distance=6.0),      # 0 window daylight
           dict(pos=[-0.5, 2.1, 0.9], color=[1.0, 0.95, 0.88], intensity=1.7, distance=6.0),     # 1 fill
           dict(pos=[-0.8, 1.3, -0.8], color=[1.0, 0.72, 0.42], intensity=0.7, distance=2.6),     # 2 the fir's bulbs
           dict(pos=[12.35, 2.3, -0.7], color=[1.0, 0.92, 0.76], intensity=2.8, distance=6.0),    # 3 landing bulb
           dict(pos=[11.6, 2.1, -3.1], color=[1.0, 0.86, 0.62], intensity=2.2, distance=3.2),     # 4 Zina's hall
           dict(pos=[13.25, 2.1, -3.1], color=[1.0, 0.9, 0.7], intensity=2.2, distance=3.2),      # 5 Gena's hall
           dict(pos=[10.5, 1.7, -0.6], color=[0.85, 0.92, 1.0], intensity=1.0, distance=4.0)]     # 6 landing window
    sc.gl.update(auto_points=False, points=pts, key=dict(type='sun', color=[1.0, 0.95, 0.88], intensity=1.0, pos=[6, 5, -1],
                                                          target=[0, 0, -1.5], size=6),
                 hemi=[[0.9, 0.93, 1.0], [0.5, 0.42, 0.36], 0.7])
    return sc


_DY = {}


def feast(full=True):
    if full not in _DY:
        sc = R.Scene(); _food(sc, full); _DY[full] = L.merge(None, sc)
    return (_DY[full], (0.0, 0.0, 0.0))


def door(D, ang):
    """a padded door leaf (hinge left): 0 closed, negative opens into the hall"""
    k = (D[0], round(ang, 1))
    if k not in _DY:
        lt = L.tex('door_leather', 64, 32, None if D is D27 else (0.75, 1.3, 1.9))
        _DY[k] = L.swing_door(D[0], D[1], D[2] - 0.02, D[3], ang, lt, (120, 70, 50), 'left', sid=960 if D is D27 else 970)
    return (_DY[k], (0.0, 0.0, 0.0))


rug_dyn = S12.rug_dyn
