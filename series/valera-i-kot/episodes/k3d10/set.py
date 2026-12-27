"""Set for «ДЕД МОРОЗ ПРИШЁЛ!»: the assembly hall of the ДК «ОКТЯБРЬ» on the morning of the pensioners' matinee. Metres, y up.
The stage platform (0.6 high) spans x −2.6…2.6, z −5.0…−2.2, with a red velvet curtain at z −4.6 and a proscenium banner above.
The tree stands on the floor stage-left (x −1.9, z −1.5), the piano «КРАСНЫЙ ОКТЯБРЬ» stage-right (x 2.0, z −1.6).
Rows of chairs face the stage (−z) from z −0.4; the three «детишки» sit in the front row at z −0.4."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

HT = 4.0
ST_Y, ST_Z = 0.6, -2.2                                     # stage height and front edge
ROW_Z = -0.4                                               # the front row (seat fronts face −z)
SEAT_Y = 0.45
KIDS = {'zina': (-0.55, ROW_Z), 'lyuba': (0.0, ROW_Z), 'raisa': (0.55, ROW_Z)}
TREE = (-1.9, -1.5)
STOOL = (0.15, -1.4)                                        # where Raisa puts the stool (between the stage and the row)
GOLD, RED, INK, WHITE = (240, 196, 70), (170, 24, 40), (30, 24, 28), (246, 246, 240)


def cone(sc, cx, cz, r0, y0, y1, col, n=8, r1=0.0):
    """a frustum: radius r0 at y0 → r1 at y1"""
    m = R.Mesh(); sid = sc.sid()
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        m.quad((cx + r0 * c1, y0, cz + r0 * s1), (cx + r0 * c0, y0, cz + r0 * s0), (cx + r1 * c0, y1, cz + r1 * s0), (cx + r1 * c1, y1, cz + r1 * s1),
               col, sid)
        m.tri((cx, y0, cz), (cx + r0 * c0, y0, cz + r0 * s0), (cx + r0 * c1, y0, cz + r0 * s1), col, sid)
    return sc.add(m)


def _parq():
    return L.parquet((160, 104, 60), (136, 86, 48))


def _wall():
    im = Image.new('RGB', (32, 32), (236, 220, 170)); d = ImageDraw.Draw(im)
    d.rectangle([0, 20, 31, 31], fill=(150, 110, 80))                                     # brown wooden dado
    d.line([(0, 20), (31, 20)], fill=(110, 76, 50))
    for x in (0, 16): d.line([(x, 21), (x, 31)], fill=(130, 94, 66))
    return np.array(im)


def _curtain():
    im = Image.new('RGB', (32, 32), (176, 26, 44)); d = ImageDraw.Draw(im)
    for x in range(0, 32, 8):
        d.rectangle([x, 0, x + 2, 31], fill=(126, 14, 30)); d.rectangle([x + 4, 0, x + 5, 31], fill=(214, 52, 70))
    return np.array(im)


def _flake(sc, c, s, normal):
    """a paper snowflake on a wall/window"""
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a in range(6):
        x1 = 16 + 14 * math.cos(a * math.pi / 3); y1 = 16 + 14 * math.sin(a * math.pi / 3)
        d.line([(16, 16), (x1, y1)], fill=(255, 255, 255, 255), width=2)
        xm = 16 + 8 * math.cos(a * math.pi / 3); ym = 16 + 8 * math.sin(a * math.pi / 3)
        for b in (-1, 1):
            d.line([(xm, ym), (xm + 4 * math.cos(a * math.pi / 3 + b * 0.9), ym + 4 * math.sin(a * math.pi / 3 + b * 0.9))],
                   fill=(255, 255, 255, 255), width=1)
    R.decal(sc, c, normal, s, s, np.array(im))


def chair(sc, x, z, col=(150, 40, 50)):
    """a folding hall chair, seat faces −z"""
    R.box(sc, x - 0.21, SEAT_Y - 0.05, z - 0.2, x + 0.21, SEAT_Y, z + 0.2, col, cols={'T': tuple(min(255, int(v * 1.2)) for v in col)})
    R.box(sc, x - 0.21, SEAT_Y, z + 0.16, x + 0.21, SEAT_Y + 0.42, z + 0.2, col)
    for dx in (-0.18, 0.15):
        for dz in (-0.18, 0.15):
            R.box(sc, x + dx, 0, z + dz, x + dx + 0.03, SEAT_Y - 0.05, z + dz + 0.03, (60, 60, 66))


def tree(sc, x, z, h=2.4):
    for i in range(5):
        y0 = 0.25 + i * h * 0.17; r = 0.75 * (1 - i * 0.17)
        cone(sc, x, z, r, y0, y0 + h * 0.24, (40, 120 + 8 * i, 60), n=7, r1=0.08)
    R.cylinder(sc, x, z, 0.08, 0.0, 0.3, (100, 66, 40), n=6)
    R.box(sc, x - 0.3, 0, z - 0.3, x + 0.3, 0.22, z + 0.3, (200, 40, 50), cols={'T': (240, 240, 240)})   # a crate wrapped in a sheet
    rng = np.random.default_rng(5)
    cols = [(240, 60, 70), (250, 210, 60), (70, 160, 240), (240, 140, 220), (250, 250, 250)]
    for k in range(26):
        lvl = rng.random(); y = 0.35 + lvl * h * 0.8; r = 0.72 * (1 - lvl * 0.85) + 0.02
        a = rng.random() * 2 * math.pi
        bx, bz = x + r * math.sin(a), z + r * math.cos(a)
        c = cols[k % len(cols)]
        if k % 3 == 0:                                                                       # glass cones
            R.box(sc, bx - 0.03, y - 0.08, bz - 0.03, bx + 0.03, y + 0.04, bz + 0.03, (200, 200, 210), cols={'T': (255, 255, 255)})
        else:
            R.box(sc, bx - 0.05, y - 0.05, bz - 0.05, bx + 0.05, y + 0.05, bz + 0.05, c, cols={'T': tuple(min(255, v + 50) for v in c)})
    R.box(sc, x - 0.1, 0.25 + h * 1.08, z - 0.03, x + 0.1, 0.25 + h * 1.08 + 0.22, z + 0.03, (230, 30, 40))   # the red star


def build():
    sc = R.Scene()
    R.box(sc, -4.0, -0.05, -6.0, 4.0, 0.0, 4.0, (150, 96, 56), tex={'T': _parq()}, tile=(0.8, 0.8))
    R.box(sc, -4.0, HT, -6.0, 4.0, HT + 0.05, 4.0, (230, 226, 210))
    R.box(sc, -4.0, 0, -6.05, 4.0, HT, -6.0, (236, 220, 170))                                         # back wall
    R.box(sc, -4.05, 0, -6.0, -4.0, HT, 4.0, (236, 220, 170), tex={'R': _wall()}, tile=(1.6, 1.6))
    R.box(sc, 4.0, 0, -6.0, 4.05, HT, 4.0, (236, 220, 170), tex={'L': _wall()}, tile=(1.6, 1.6))
    R.box(sc, -4.0, 0, 3.95, 4.0, HT, 4.0, (236, 220, 170), tex={'B': _wall()}, tile=(1.6, 1.6))
    # the stage: platform, steps, curtain, proscenium
    R.box(sc, -2.6, 0, -5.0, 2.6, ST_Y, ST_Z, (120, 74, 44), tex={'T': _parq()}, tile=(0.8, 0.8), cols={'F': (96, 56, 34)})
    R.box(sc, -0.5, 0, ST_Z, 0.5, 0.3, ST_Z + 0.3, (110, 70, 42), cols={'T': (140, 90, 54)})            # a step
    R.box(sc, -2.6, ST_Y, -4.65, 2.6, 3.4, -4.6, (176, 26, 44), tex={'F': _curtain()}, tile=(0.9, 0.9))
    for sx in (-1, 1):                                                                                 # side drapes
        R.box(sc, sx * 2.6 - (0.6 if sx > 0 else 0), ST_Y, -4.4, sx * 2.6 + (0.6 if sx < 0 else 0), 3.4, -4.3, (176, 26, 44),
              tex={'F': _curtain()}, tile=(0.9, 0.9))
        R.box(sc, sx * 2.6 - 0.05, 0, ST_Z - 0.1, sx * 2.6 + 0.05, 3.4, ST_Z, (110, 70, 42))
    R.box(sc, -2.65, 3.4, ST_Z - 0.1, 2.65, 3.8, ST_Z, (110, 70, 42))
    R.decal(sc, (0.0, 3.6, ST_Z + 0.005), (0, 0, 1), 4.4, 0.36, L.plate(176, 14, ['ДОМ КУЛЬТУРЫ «ОКТЯБРЬ»'], bg=(110, 70, 42),
                                                                          colors=[GOLD], pad=1))
    R.decal(sc, (0.0, 2.8, -4.59), (0, 0, 1), 3.2, 0.62, L.plate(160, 31, ['С НОВЫМ 2027 ГОДОМ!'], bg=(30, 60, 140),
                                                                    colors=[(250, 230, 120)], border=GOLD, pad=1))
    R.decal(sc, (0.0, ST_Y - 0.2, ST_Z + 0.005), (0, 0, 1), 2.2, 0.3, L.plate(110, 15, ['УТРЕННИК «КОМУ ЗА 70» • 10:00'],
                                                                              bg=(250, 248, 240), colors=[RED], border=RED, pad=1))
    for k in range(15):                                                                                # tinsel along the stage edge
        c = ((230, 60, 80), (240, 200, 60), (80, 200, 230), (90, 210, 110))[k % 4]
        x = -2.5 + k * 0.34
        R.box(sc, x, ST_Y - 0.06 - 0.05 * (k % 2), ST_Z, x + 0.3, ST_Y - 0.01, ST_Z + 0.04, c)
    for k in range(9):                                                                                 # a garland of flags overhead
        c = ((230, 60, 80), (240, 200, 60), (80, 200, 230))[k % 3]
        x = -2.2 + k * 0.55
        R.box(sc, x, 3.3 - 0.12 * math.sin((k + 0.5) * 0.35) ** 2, ST_Z - 0.3, x + 0.3, 3.36, ST_Z - 0.28, c)
    # the tree, the piano
    tree(sc, *TREE)
    px, pz = 2.0, -1.6
    R.box(sc, px - 0.75, 0, pz - 0.3, px + 0.75, 1.25, pz + 0.05, (50, 30, 24), cols={'T': (70, 44, 34), 'F': (64, 40, 30)})
    R.box(sc, px - 0.75, 0.72, pz + 0.05, px + 0.75, 0.78, pz + 0.3, (50, 30, 24))
    R.box(sc, px - 0.7, 0.78, pz + 0.06, px + 0.7, 0.8, pz + 0.24, (246, 246, 240))
    for k in range(20):
        R.box(sc, px - 0.68 + k * 0.07 + 0.02, 0.8, pz + 0.06, px - 0.68 + k * 0.07 + 0.04, 0.82, pz + 0.16, INK)
    R.decal(sc, (px, 1.05, pz + 0.055), (0, 0, 1), 0.9, 0.16, L.plate(90, 16, ['КРАСНЫЙ ОКТЯБРЬ'], bg=(50, 30, 24), colors=[GOLD], pad=1))
    R.box(sc, px - 0.25, 0, pz + 0.5, px + 0.25, 0.45, pz + 0.8, (60, 40, 30), cols={'T': (110, 30, 40)})   # the piano stool
    R.decal(sc, (px, 1.36, pz - 0.12), (0, 0, 1), 0.5, 0.16, L.plate(50, 16, ['НЕ СТАВИТЬ', 'КОМПОТ!'], bg=(250, 248, 240),
                                                                        colors=[RED, INK], border=INK, pad=1))
    R.box(sc, px - 0.28, 1.25, pz - 0.2, px + 0.28, 1.27, pz - 0.05, (250, 248, 240))
    # chairs: the front row + three more rows
    for r, z in enumerate((ROW_Z, ROW_Z + 0.75, ROW_Z + 1.5, ROW_Z + 2.25)):
        for x in np.arange(-2.2, 2.3, 0.55):
            chair(sc, float(x), z)
    R.decal(sc, (-2.2, SEAT_Y + 0.3, ROW_Z - 0.005 + 0.16), (0, 0, -1), 0.3, 0.12, L.plate(30, 12, ['РЯД 1'], bg=WHITE, colors=[INK], pad=1))
    # side walls: wall newspaper, the circle notice, the cloakroom, «ЁЛКУ НЕ ТРЯСТИ», paper snowflakes
    R.decal(sc, (-3.99, 1.75, -1.0), (1, 0, 0), 1.5, 0.9, L.plate(120, 72, ['НАШ ЗДОРОВЫЙ', 'ДОСУГ', '', 'ДОМИНО • ЛОТО', 'ДАВЛЕНИЕ'],
                                                                     bg=(250, 248, 240), colors=[RED, RED, INK, (40, 90, 180), (40, 90, 180)],
                                                                     border=(40, 90, 180), pad=2))
    R.decal(sc, (-3.99, 1.6, 0.9), (1, 0, 0), 1.0, 0.6, L.plate(100, 60, ['КРУЖОК', '«КОМУ ЗА 70»', 'ВХОД СО СВОИМ', 'ТАЗИКОМ'],
                                                                   bg=(250, 240, 180), colors=[INK, RED, INK, INK], border=INK, pad=2))
    R.decal(sc, (3.99, 1.75, -0.6), (-1, 0, 0), 1.2, 0.55, L.plate(110, 50, ['ГАРДЕРОБ', 'НЕ РАБОТАЕТ.', 'РАЗДЕВАЙТЕСЬ ДОМА'],
                                                                      bg=(250, 248, 240), colors=[INK, RED, INK], border=INK, pad=2))
    R.decal(sc, (TREE[0], 0.11, TREE[1] + 0.305), (0, 0, 1), 0.56, 0.16, L.plate(56, 16, ['ЁЛКУ НЕ ТРЯСТИ!'], bg=(250, 248, 240),
                                                                                    colors=[RED], pad=1))
    R.decal(sc, (3.99, 1.6, 1.4), (-1, 0, 0), 0.9, 0.5, L.plate(90, 50, ['ДЕД МОРОЗ', 'ПРИНИМАЕТ', 'ДО 12:00'], bg=(214, 236, 250),
                                                                    colors=[(40, 90, 180), INK, RED], border=(40, 90, 180), pad=2))
    for c, n in (((-3.99, 2.9, -2.6), (1, 0, 0)), ((-3.99, 2.6, 0.0), (1, 0, 0)), ((3.99, 2.9, -2.4), (-1, 0, 0)), ((3.99, 2.7, 0.4), (-1, 0, 0)),
                 ((-3.2, 2.6, -5.99), (0, 0, 1)), ((3.2, 2.4, -5.99), (0, 0, 1))):
        _flake(sc, c, 0.45, n)
    # lights: warm stage floods + hall chandeliers
    for x in (-1.5, 0.0, 1.5): sc.lights.append(((x, 3.6, ST_Z + 1.5), (1.0, 0.9, 0.75), 3.2, 1.0))
    for z in (0.0, 2.0): sc.lights.append(((0.0, 3.7, z), (1.0, 0.95, 0.85), 3.5, 0.6))
    sc.amb, sc.diff = 0.55, 0.38
    sc.sun = np.array([0.2, 0.9, 0.4]); sc.sun /= np.linalg.norm(sc.sun)
    return sc


_DY = {}


def stool(x, z, y0=0.0):
    k = ('stool', round(x, 2), round(z, 2), round(y0, 2))
    if k in _DY: return (_DY[k], (0, 0, 0))
    sc = R.Scene()
    R.box(sc, x - 0.2, y0 + 0.4, z - 0.2, x + 0.2, y0 + 0.45, z + 0.2, (220, 190, 120), cols={'T': (240, 212, 140)})
    for dx in (-0.17, 0.14):
        for dz in (-0.17, 0.14):
            R.box(sc, x + dx, y0, z + dz, x + dx + 0.04, y0 + 0.4, z + dz + 0.04, (190, 160, 100))
    _DY[k] = L.merge(None, sc)
    return (_DY[k], (0, 0, 0))


def sack(x, y, z, s=1.0):
    """Ded Moroz's red sack, tied at the top"""
    k = ('sack', round(x, 2), round(y, 2), round(z, 2), s)
    if k in _DY: return (_DY[k], (0, 0, 0))
    sc = R.Scene()
    R.cylinder(sc, x, z, 0.26 * s, y, y + 0.12 * s, (190, 24, 36), n=8)
    cone(sc, x, z, 0.3 * s, y + 0.12 * s, y + 0.42 * s, (206, 30, 44), n=8, r1=0.2 * s)
    R.cylinder(sc, x, z, 0.06 * s, y + 0.42 * s, y + 0.5 * s, (240, 196, 70), n=6)
    cone(sc, x, z, 0.12 * s, y + 0.5 * s, y + 0.6 * s, (206, 30, 44), n=6, r1=0.03 * s)
    if len(_DY) > 300: _DY.clear()
    _DY[k] = L.merge(None, sc)
    return (_DY[k], (0, 0, 0))
