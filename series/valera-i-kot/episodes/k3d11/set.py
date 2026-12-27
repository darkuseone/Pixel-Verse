"""Set for «ГИРЛЯНДА НЕ ГОРИТ!»: Valera's khrushchyovka living room on the evening of 30 December. Metres, y up, open to the camera at +z.
Back wall z = −2.6: the «стенка» wall unit (x −2.1…−0.3) with crystal behind glass and the TV «РУБИН» in its niche, the sofa (x 0.2…2.0)
with the wall rug above it. Right wall x = 2.2: the window (z −1.7…−0.5) over a radiator, the empty tree stand «МЕСТО ДЛЯ ЁЛКИ» in front of it.
Left wall x = −2.2: the doorway (z 0.5…1.4) Gena comes in through. Valera stands mid-room (−0.1, z −1.1), the cat sits on the sofa."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

HT = 2.6
SOFA_Y = 0.45
CATP = (0.95, SOFA_Y, -2.1)               # the cat on the sofa
STAND = (1.55, -0.9)                      # the empty tree stand
DOORZ = (0.5, 1.4)
SOCKET = (-0.15, 0.32, -2.595)
INK, RED = (30, 24, 28), (200, 30, 40)


def _rug():
    im = Image.new('RGB', (96, 64), (150, 34, 40)); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 92, 60], outline=(236, 200, 90), width=3)
    d.rectangle([9, 9, 86, 54], outline=(40, 80, 70), width=2)
    for cx, cy in ((48, 32), (24, 32), (72, 32)):
        d.polygon([(cx, cy - 12), (cx + 10, cy), (cx, cy + 12), (cx - 10, cy)], fill=(236, 200, 90), outline=(40, 80, 70))
        d.polygon([(cx, cy - 6), (cx + 5, cy), (cx, cy + 6), (cx - 5, cy)], fill=(40, 80, 70))
    for x in range(14, 84, 8): d.point([(x, 14), (x, 50)], fill=(236, 220, 190))
    return np.array(im)


def _lace():
    im = Image.new('RGBA', (96, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([4, 0, 91, 18], fill=(250, 250, 246, 255))
    for k in range(12):
        d.polygon([(4 + k * 7.3, 18), (7.6 + k * 7.3, 34), (11.3 + k * 7.3, 18)], fill=(250, 250, 246, 255))
    for x in range(10, 90, 12): d.ellipse([x - 3, 6, x + 3, 12], outline=(214, 210, 200, 255))
    return np.array(im)


def _screen():
    im = Image.new('RGB', (40, 30), (70, 90, 100)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([1, 1, 38, 28], 6, fill=(86, 110, 120), outline=(40, 46, 50))
    d.ellipse([6, 4, 18, 12], fill=(130, 156, 166))
    return np.array(im)


def _flake():
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for a in range(6):
        c, s = math.cos(a * math.pi / 3), math.sin(a * math.pi / 3)
        d.line([(16, 16), (16 + 14 * c, 16 + 14 * s)], fill=(255, 255, 255, 255), width=2)
    return np.array(im)


def build():
    sc = R.Scene()
    WP = L.wallpaper((214, 190, 140), (196, 168, 116), (150, 80, 70))
    R.box(sc, -2.2, -0.05, -2.6, 2.2, 0.0, 2.4, (150, 96, 56), tex={'T': L.parquet()}, tile=(0.8, 0.8))
    R.box(sc, -2.2, HT, -2.6, 2.2, HT + 0.05, 2.4, (236, 232, 220))
    R.box(sc, -2.2, 0, -2.65, 2.2, HT, -2.6, (214, 190, 140), tex={'F': WP}, tile=(0.9, 0.9))
    R.box(sc, -2.25, 0, -2.6, -2.2, HT, DOORZ[0], (214, 190, 140), tex={'R': WP}, tile=(0.9, 0.9))
    R.box(sc, -2.25, 0, DOORZ[1], -2.2, HT, 2.4, (214, 190, 140), tex={'R': WP}, tile=(0.9, 0.9))
    R.box(sc, -2.25, 2.05, DOORZ[0], -2.2, HT, DOORZ[1], (214, 190, 140))
    R.box(sc, -2.6, 0, DOORZ[0], -2.25, HT, DOORZ[1], (120, 100, 80))                                   # the dark hallway beyond
    for z in DOORZ: R.box(sc, -2.24, 0, z - 0.04, -2.18, 2.05, z + 0.04, (240, 236, 226))               # door jambs
    R.box(sc, -2.24, 2.02, DOORZ[0], -2.18, 2.08, DOORZ[1], (240, 236, 226))
    # right wall with the window
    wz0, wz1, wy0, wy1 = -1.7, -0.5, 0.9, 2.2
    R.box(sc, 2.2, 0, -2.6, 2.25, wy0, 2.4, (214, 190, 140), tex={'L': WP}, tile=(0.9, 0.9))
    R.box(sc, 2.2, wy1, -2.6, 2.25, HT, 2.4, (214, 190, 140))
    R.box(sc, 2.2, wy0, -2.6, 2.25, wy1, wz0, (214, 190, 140), tex={'L': WP}, tile=(0.9, 0.9))
    R.box(sc, 2.2, wy0, wz1, 2.25, wy1, 2.4, (214, 190, 140), tex={'L': WP}, tile=(0.9, 0.9))
    R.box(sc, 2.3, wy0, wz0, 2.32, wy1, wz1, (30, 40, 80))                                               # the night outside
    for z in (wz0, (wz0 + wz1) / 2, wz1): R.box(sc, 2.18, wy0, z - 0.03, 2.24, wy1, z + 0.03, (240, 236, 226))
    for y in (wy0, (wy0 + wy1) / 2 + 0.2, wy1): R.box(sc, 2.18, y - 0.03, wz0, 2.24, y + 0.03, wz1, (240, 236, 226))
    R.box(sc, 1.98, wy0 - 0.05, wz0 - 0.05, 2.22, wy0, wz1 + 0.05, (240, 236, 226))                     # sill + cotton snow
    for k in range(7): R.box(sc, 2.0, wy0, wz0 + k * 0.17, 2.18, wy0 + 0.05, wz0 + k * 0.17 + 0.12, (250, 250, 252))
    for k in range(6): R.box(sc, 2.05, 0.15, wz0 + 0.05 + k * 0.19, 2.15, 0.75, wz0 + 0.17 + k * 0.19, (236, 236, 230))   # radiator
    for c in ((2.19, 1.95, -1.4), (2.19, 1.35, -0.8), (2.19, 1.85, -0.75)):
        R.decal(sc, c, (-1, 0, 0), 0.22, 0.22, _flake())
    # the «стенка»: lower cupboards, glass cabinet with crystal, the TV niche, top cupboards
    sx0, sx1, sz = -2.1, -0.3, -2.15
    W1, W2 = (92, 56, 36), (120, 76, 48)
    R.box(sc, sx0, 0, -2.6, sx1, 0.8, sz, W1, cols={'F': W2, 'T': W2})
    R.box(sc, sx0, 1.95, -2.6, sx1, 2.4, sz, W1, cols={'F': W2})
    R.box(sc, sx0, 0.8, -2.6, sx0 + 0.04, 1.95, sz, W1); R.box(sc, sx1 - 0.04, 0.8, -2.6, sx1, 1.95, sz, W1)
    R.box(sc, -1.2, 0.8, -2.6, -1.16, 1.95, sz, W1)
    for x in np.arange(sx0 + 0.1, sx1 - 0.1, 0.45):                                                     # door knobs
        R.box(sc, x + 0.18, 0.45, sz, x + 0.22, 0.5, sz + 0.03, (220, 190, 90))
    # glass cabinet (left part): crystal vases, glasses, the service
    for y in (0.8, 1.35):
        R.box(sc, sx0, y, -2.6, -1.2, y + 0.02, sz, (200, 220, 230))
        for k in range(6):
            x = sx0 + 0.12 + k * 0.14
            if k % 2: R.cylinder(sc, x, -2.38, 0.04, y + 0.02, y + 0.2, (214, 236, 250), n=6)
            else: R.box(sc, x - 0.04, y + 0.02, -2.42, x + 0.04, y + 0.28, -2.34, (190, 220, 246), cols={'T': (250, 250, 255)})
    # the TV «РУБИН» in the right niche
    R.box(sc, -1.12, 0.8, -2.5, -0.36, 1.45, -2.18, (70, 44, 30), cols={'F': (86, 56, 36)})
    R.decal(sc, (-0.82, 1.14, -2.175), (0, 0, 1), 0.42, 0.32, _screen())
    R.decal(sc, (-0.47, 1.14, -2.175), (0, 0, 1), 0.14, 0.06, L.plate(28, 12, ['РУБИН'], bg=(70, 44, 30), colors=[(220, 190, 90)], pad=1))
    R.decal(sc, (-0.74, 1.452, -2.33), (0, 1, 0), 0.6, 0.28, _lace(), up=(0, 0, -1), off=0.003)
    R.box(sc, -0.6, 1.45, -2.4, -0.55, 1.72, -2.36, (40, 40, 44))                                         # the antenna «рога»
    R.box(sc, -0.75, 1.45, -2.4, -0.7, 1.72, -2.36, (40, 40, 44))
    # tinsel rain hanging from the top cupboards
    for k, x in enumerate(np.arange(sx0 + 0.05, sx1, 0.07)):
        c = ((210, 214, 226), (236, 200, 90), (220, 220, 230))[k % 3]
        R.box(sc, x, 1.62 + 0.12 * (k % 3), sz + 0.01, x + 0.012, 1.95, sz + 0.02, c)
    R.decal(sc, (-1.65, 2.17, sz + 0.005), (0, 0, 1), 0.8, 0.24, L.plate(80, 24, ['ХРУСТАЛЬ НЕ ТРОГАТЬ!', '(ТОЛЬКО НА НГ)'], bg=(250, 248, 240),
                                                                            colors=[RED, INK], border=INK, pad=1))
    # the sofa + the wall rug + the diploma
    R.box(sc, 0.2, 0, -2.6, 2.0, SOFA_Y - 0.12, -1.75, (90, 110, 70))
    R.box(sc, 0.25, SOFA_Y - 0.12, -2.4, 1.95, SOFA_Y, -1.78, (110, 136, 84), cols={'T': (126, 152, 96)})
    R.box(sc, 0.2, SOFA_Y, -2.6, 2.0, 1.0, -2.38, (100, 124, 78))
    for x in (0.2, 1.82): R.box(sc, x, SOFA_Y - 0.12, -2.6, x + 0.18, 0.68, -1.75, (90, 110, 70))
    R.decal(sc, (1.1, 1.62, -2.595), (0, 0, 1), 1.75, 1.15, _rug())
    R.decal(sc, (0.0, 1.75, -2.595), (0, 0, 1), 0.36, 0.26, L.plate(48, 34, ['ГРАМОТА', 'ЗА ПОРЯДОК', 'НА СКЛАДЕ'], bg=(250, 240, 200),
                                                                       colors=[RED, INK, INK], border=(200, 160, 60), pad=1))
    R.decal(sc, (1.75, 2.3, -2.595), (0, 0, 1), 0.36, 0.3, L.plate(36, 30, ['ДЕКАБРЬ', '31'], bg=(250, 248, 240), colors=[INK, RED],
                                                                       border=INK, pad=1))
    # the socket (sometimes)
    R.box(sc, SOCKET[0] - 0.05, SOCKET[1] - 0.05, -2.6, SOCKET[0] + 0.05, SOCKET[1] + 0.05, -2.585, (236, 232, 220))
    R.decal(sc, (SOCKET[0], SOCKET[1] + 0.12, -2.594), (0, 0, 1), 0.3, 0.09, L.plate(40, 12, ['РОЗЕТКА (ИНОГДА)'], bg=(250, 248, 240),
                                                                                    colors=[INK], pad=1))
    # the empty tree stand
    sx, sz2 = STAND
    R.box(sc, sx - 0.3, 0, sz2 - 0.03, sx + 0.3, 0.06, sz2 + 0.03, (120, 80, 50))
    R.box(sc, sx - 0.03, 0, sz2 - 0.3, sx + 0.03, 0.06, sz2 + 0.3, (120, 80, 50))
    R.cylinder(sc, sx, sz2, 0.06, 0.06, 0.25, (120, 80, 50), n=6)
    R.decal(sc, (sx, 0.42, sz2 + 0.02), (0, 0, 1), 0.42, 0.16, L.plate(52, 20, ['МЕСТО', 'ДЛЯ ЁЛКИ'], bg=(250, 248, 240), colors=[INK, RED],
                                                                         border=INK, pad=1))
    R.box(sc, sx - 0.01, 0.25, sz2 + 0.0, sx + 0.01, 0.34, sz2 + 0.01, (120, 80, 50))
    # the garland box on the floor
    bx, bz = -0.75, -0.55
    R.box(sc, bx - 0.25, 0, bz - 0.16, bx + 0.25, 0.14, bz + 0.16, (210, 180, 120), cols={'T': (226, 200, 140)})
    R.decal(sc, (bx, 0.142, bz), (0, 1, 0), 0.46, 0.28, L.plate(60, 36, ['ГИРЛЯНДА', '«ЁЛОЧКА-1985»', 'ПРОВЕРЕНО ОТК'], bg=(226, 200, 140),
                                                                    colors=[RED, INK, (40, 90, 180)], pad=1), up=(0, 0, -1), off=0.003)
    # the chandelier
    R.cylinder(sc, 0.0, -0.9, 0.02, 2.3, HT, (200, 170, 90), n=4)
    R.cylinder(sc, 0.0, -0.9, 0.28, 2.15, 2.3, (240, 230, 200), n=8)
    # garland swags of paper flags under the ceiling
    for k in range(10):
        c = ((230, 60, 80), (240, 200, 60), (80, 200, 230))[k % 3]
        x = -1.9 + k * 0.4
        R.box(sc, x, 2.4 - 0.1 * math.sin((k + 0.5) * 0.31) ** 2, -2.55, x + 0.25, 2.46, -2.53, c)
    sc.lights.append(((0.0, 2.1, -0.9), (1.0, 0.88, 0.66), 3.6, 1.0))
    sc.lights.append(((-0.8, 1.2, -2.1), (0.6, 0.8, 1.0), 1.2, 0.4))                                       # the TV glow
    sc.amb, sc.diff = 0.5, 0.38
    sc.sun = np.array([0.2, 0.9, 0.4]); sc.sun /= np.linalg.norm(sc.sun)
    return sc


_DY = {}


def cone(sc, cx, cz, r0, y0, y1, col, n=8, r1=0.0):
    m = R.Mesh(); sid = sc.sid()
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        c0, s0, c1, s1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
        m.quad((cx + r0 * c1, y0, cz + r0 * s1), (cx + r0 * c0, y0, cz + r0 * s0), (cx + r1 * c0, y1, cz + r1 * s0), (cx + r1 * c1, y1, cz + r1 * s1),
               col, sid)
        m.tri((cx, y0, cz), (cx + r0 * c0, y0, cz + r0 * s0), (cx + r0 * c1, y0, cz + r0 * s1), col, sid)
    return sc.add(m)


def fir(x, z, h=1.4):
    """Gena's real fir tree, held upright by the trunk"""
    k = ('fir', round(x, 2), round(z, 2), h)
    if k in _DY: return (_DY[k], (0, 0, 0))
    sc = R.Scene()
    R.cylinder(sc, x, z, 0.035, 0.0, 0.3, (110, 70, 40), n=5)
    for i in range(4):
        y0 = 0.22 + i * h * 0.2; r = 0.42 * (1 - i * 0.2)
        cone(sc, x, z, r, y0, y0 + h * 0.3, (30, 104 + 10 * i, 56), n=7, r1=0.03)
    for i in range(10):
        a = i * 2.4; y = 0.35 + (i % 4) * h * 0.2; r = 0.36 * (1 - (i % 4) * 0.2)
        R.box(sc, x + r * math.sin(a) - 0.03, y, z + r * math.cos(a) - 0.03, x + r * math.sin(a) + 0.03, y + 0.06, z + r * math.cos(a) + 0.03,
              (250, 250, 252))                                                                               # snow on the branches
    _DY[k] = L.merge(None, sc)
    return (_DY[k], (0, 0, 0))
