"""Set for «ПОСЛЕДНИЙ МАЙОНЕЗ!»: the universam «КОПЕЕЧКА» two days before New Year. Metres, y up. The mayonnaise aisle runs along z:
the left shelving faces +x at x = −1.15, the right shelving faces −x at x = 1.15, from z −5.2 to −1.2; the mayonnaise section is on the
right shelving around z −3.0 (empty but for ONE jar). The mandarin pyramid stands at the aisle mouth (x 0.75, z −0.8). The checkout is
in front (z 0.4…2.2): the belt counter along z at x −0.2…0.4, Tamara's till at its far end, Tamara stands behind it at x −0.75, z 1.75.
The back wall at z −5.6 carries the shop banner; ceiling 3.0 with cold strips."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

HT = 3.0
SL, SR = -1.15, 1.15                                      # shelf front faces
Z0, Z1 = -5.2, -1.2
MAYO_Z = -2.1
JAR0 = (SR - 0.18, 1.12, MAYO_Z)                          # the last jar on the shelf
PYR = (0.75, -0.8)
TILL = (-0.2, 0.4, 0.4, 2.2)                              # belt counter x0, x1, z0, z1
TAMARA = (-0.75, 0.0, 1.75)
YELLOW, RED, GREEN, BLUE, WHITE = (250, 214, 60), (214, 44, 50), (60, 160, 80), (60, 110, 200), (246, 246, 240)
PRODUCT = [(214, 44, 50), (250, 214, 60), (60, 160, 80), (60, 110, 200), (240, 140, 40), (150, 80, 170), (246, 246, 240), (120, 70, 40)]


def _tiles():
    im = Image.new('RGB', (32, 32), (214, 210, 200)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 15, 15], fill=(196, 190, 178)); d.rectangle([16, 16, 31, 31], fill=(196, 190, 178))
    d.line([(0, 0), (31, 0)], fill=(170, 164, 150)); d.line([(0, 0), (0, 31)], fill=(170, 164, 150))
    d.line([(0, 16), (31, 16)], fill=(170, 164, 150)); d.line([(16, 0), (16, 31)], fill=(170, 164, 150))
    return np.array(im)


def _wall():
    im = Image.new('RGB', (32, 32), (226, 232, 214)); d = ImageDraw.Draw(im)
    d.rectangle([0, 22, 31, 31], fill=(120, 170, 150))                                   # the green dado
    d.line([(0, 22), (31, 22)], fill=(80, 120, 100))
    return np.array(im)


def jar(sc, x, y, z, s=1.0, label=True):
    """a mayonnaise jar «ПРОВАНСАЛЬ»: white body, blue lid"""
    R.cylinder(sc, x, z, 0.055 * s, y, y + 0.13 * s, (246, 244, 236), n=8)
    R.cylinder(sc, x, z, 0.058 * s, y + 0.13 * s, y + 0.16 * s, (40, 90, 200), n=8)
    if label:
        R.box(sc, x - 0.045 * s, y + 0.03 * s, z - 0.045 * s, x + 0.045 * s, y + 0.1 * s, z + 0.045 * s, (250, 214, 60), cols={'F': (250, 214, 60)})


def _products(sc, x_face, z0, z1, ys, face, seed=1, gap=None):
    """rows of boxes, cans and bottles on a shelving front at x_face (face +1 = shelf front looks to +x)"""
    rng = np.random.default_rng(seed)
    for y in ys:
        z = z0 + 0.04
        while z < z1 - 0.12:
            w = float(rng.choice([0.1, 0.14, 0.18, 0.22]))
            if gap and gap[0] < z < gap[1]:
                z += w + 0.03; continue
            h = float(rng.choice([0.16, 0.22, 0.28, 0.34]))
            d = 0.26
            c = PRODUCT[int(rng.integers(0, len(PRODUCT)))]
            x0, x1 = (x_face - d, x_face - 0.03) if face > 0 else (x_face + 0.03, x_face + d)
            if rng.random() < 0.3:
                R.cylinder(sc, (x0 + x1) / 2, z + w / 2, w / 2.2, y, y + h, c, n=6)
            else:
                hi = tuple(min(255, int(v * 1.25)) for v in c)
                R.box(sc, x0, y, z, x1, y + h, z + w, c, cols={'R' if face > 0 else 'L': hi})
            z += w + 0.03


def _shelving(sc, x_face, face, seed, gap=None):
    x0, x1 = (x_face - 0.55, x_face) if face > 0 else (x_face, x_face + 0.55)
    R.box(sc, x0, 0, Z0, x1, 0.12, Z1, (70, 74, 84))                                     # the kick
    R.box(sc, (x0 if face > 0 else x1 - 0.05), 0, Z0, (x0 + 0.05 if face > 0 else x1), 2.1, Z1, (190, 196, 206))   # back panel
    ys = [0.12, 0.62, 1.12, 1.62]
    for y in ys[1:] + [2.08]:
        R.box(sc, x0, y - 0.03, Z0, x1, y, Z1, (210, 214, 222), cols={'R' if face > 0 else 'L': (150, 156, 168)})
    for z in (Z0, Z1):
        R.box(sc, x0, 0, z - 0.03, x1, 2.1, z, (150, 156, 168))
    _products(sc, x_face, Z0, Z1, ys, face, seed, gap)
    # price strips + tinsel along every shelf edge
    for y in ys[1:]:
        R.box(sc, (x_face - 0.01 if face > 0 else x_face), y - 0.08, Z0, (x_face + 0.005 if face > 0 else x_face + 0.01), y - 0.03, Z1,
              (250, 230, 120))
    for k, z in enumerate(np.arange(Z0 + 0.1, Z1 - 0.1, 0.22)):
        c = ((230, 60, 80), (240, 200, 60), (80, 200, 230))[k % 3]
        xx = x_face + (0.02 if face > 0 else -0.02)
        R.box(sc, xx - 0.015, 2.02 - 0.05 * (k % 2), z, xx + 0.015, 2.08, z + 0.18, c)


def build():
    sc = R.Scene()
    R.box(sc, -3.0, -0.05, -5.6, 3.0, 0.0, 3.2, (204, 198, 186), tex={'T': _tiles()}, tile=(0.6, 0.6))
    R.box(sc, -3.0, HT, -5.6, 3.0, HT + 0.05, 3.2, (220, 224, 230))
    R.box(sc, -3.0, 0, -5.65, 3.0, HT, -5.6, (226, 232, 214), tex={'F': _wall()}, tile=(1.2, 1.2))   # back wall
    R.box(sc, -3.05, 0, -5.6, -3.0, HT, 3.2, (226, 232, 214), tex={'R': _wall()}, tile=(1.2, 1.2))
    R.box(sc, 3.0, 0, -5.6, 3.05, HT, 3.2, (226, 232, 214), tex={'L': _wall()}, tile=(1.2, 1.2))
    for z in (-4.6, -3.0, -1.4, 0.6, 2.2):                                               # ceiling light strips
        R.box(sc, -0.25, HT - 0.06, z - 0.6, 0.25, HT, z + 0.6, (250, 252, 255))
    _shelving(sc, SL, +1, 3)
    _shelving(sc, SR, -1, 7, gap=(MAYO_Z - 0.45, MAYO_Z + 0.45))
    # the empty mayonnaise section: one stray price tag and the header
    R.decal(sc, (SR - 0.01, 2.3, MAYO_Z), (-1, 0, 0), 1.1, 0.3, L.plate(110, 30, ['МАЙОНЕЗ'], bg=(40, 90, 200), colors=[(250, 250, 250)],
                                                                         border=L.INK, pad=1))
    R.decal(sc, (SR - 0.012, 1.06, MAYO_Z + 0.2), (-1, 0, 0), 0.34, 0.12, L.plate(68, 24, ['АКЦИЯ! БЫЛО 89', 'СТАЛО 129'],
                                                                                    bg=(250, 230, 60), colors=[L.INK, L.RED], border=L.RED, pad=1))
    R.decal(sc, (SR - 0.012, 1.56, MAYO_Z - 0.2), (-1, 0, 0), 0.34, 0.12, L.plate(68, 24, ['ПРОВАНСАЛЬ', 'НЕТ В НАЛИЧИИ'],
                                                                                    bg=(250, 248, 240), colors=[L.INK, L.RED], border=L.INK, pad=1))
    # the peas on the left shelving (the bait)
    R.decal(sc, (SL + 0.01, 2.3, -2.4), (1, 0, 0), 1.1, 0.3, L.plate(110, 30, ['КОНСЕРВАЦИЯ'], bg=(60, 160, 80), colors=[(250, 250, 250)],
                                                                         border=L.INK, pad=1))
    R.decal(sc, (SL + 0.012, 0.56, -2.0), (1, 0, 0), 0.5, 0.16, L.plate(80, 26, ['ГОРОШЕК — 1 БАНКА', 'В ОДНИ РУКИ'], bg=(250, 230, 60),
                                                                          colors=[L.INK, L.RED], border=L.RED, pad=1))
    # back wall: banner, garland, «ОХРАНА»
    R.decal(sc, (0.0, 2.45, -5.59), (0, 0, 1), 3.0, 0.55, L.plate(150, 28, ['УНИВЕРСАМ «КОПЕЕЧКА»'], bg=(214, 44, 50),
                                                                       colors=[(250, 230, 120)], border=(250, 230, 120), pad=1))
    R.decal(sc, (-1.9, 1.6, -5.59), (0, 0, 1), 1.0, 0.42, L.plate(100, 42, ['С НОВЫМ', '2027 ГОДОМ!'], bg=(30, 60, 140),
                                                                       colors=[(250, 250, 250), (250, 214, 60)], border=(250, 214, 60), pad=1))
    R.decal(sc, (1.9, 1.55, -5.59), (0, 0, 1), 1.0, 0.34, L.plate(100, 34, ['ВИДЕОНАБЛЮДЕНИЕ', '(ДЯДЯ ВАСЯ)'], bg=(250, 248, 240),
                                                                       colors=[L.INK, L.RED], border=L.INK, pad=1))
    for k in range(13):
        c = ((230, 60, 80), (240, 200, 60), (80, 200, 230), (90, 210, 110))[k % 4]
        x = -2.9 + k * 0.46
        R.box(sc, x, 2.82 - 0.1 * math.sin(k * 1.3) ** 2, -5.58, x + 0.4, 2.86, -5.5, c)
    # the mandarin pyramid at the aisle mouth (static base crate)
    R.box(sc, PYR[0] - 0.5, 0, PYR[1] - 0.35, PYR[0] + 0.5, 0.35, PYR[1] + 0.35, (176, 130, 76), cols={'T': (196, 150, 90)})
    R.decal(sc, (PYR[0], 0.2, PYR[1] + 0.355), (0, 0, 1), 0.8, 0.22, L.plate(80, 22, ['МАНДАРИНЫ АБХАЗИЯ (ПОЧТИ)'], bg=(250, 248, 240),
                                                                              colors=[L.INK], border=L.INK, pad=1))
    # the checkout: belt counter, till, divider stick, bags
    x0, x1, z0, z1 = TILL
    R.box(sc, x0, 0, z0, x1, 0.85, z1, (90, 96, 110), cols={'T': (60, 62, 70)})
    R.box(sc, x0 + 0.05, 0.85, z0, x1 - 0.05, 0.87, z1 - 0.5, (40, 40, 44))                          # the belt
    R.box(sc, x0 - 0.45, 0.85, z1 - 0.55, x0, 0.88, z1, (120, 126, 140))                            # till desk
    R.box(sc, -0.5, 0.88, 1.2, -0.22, 1.02, 1.42, (60, 62, 70), cols={'T': (80, 84, 92)})            # the register (behind Tamara)
    R.box(sc, -0.46, 1.02, 1.24, -0.26, 1.16, 1.26, (40, 160, 70))                                     # its display
    R.decal(sc, (x1 + 0.005, 0.55, (z0 + z1) / 2), (1, 0, 0), 1.1, 0.34, L.plate(110, 34, ['КАССА НЕ РАБОТАЕТ', '(РАБОТАЕТ)'],
                                                                                    bg=(250, 248, 240), colors=[L.RED, L.INK], border=L.INK, pad=1))
    R.decal(sc, (x1 + 0.005, 0.2, (z0 + z1) / 2), (1, 0, 0), 0.6, 0.14, L.plate(60, 14, ['ПАКЕТ — 5 РУБ.'], bg=(250, 230, 60),
                                                                                   colors=[L.INK], border=L.INK, pad=1))
    R.box(sc, x0 - 0.5, 0, z1 - 0.1, x0 - 0.45, 1.6, z1 - 0.05, (150, 156, 168))                     # the «КАССА 2» pole + number
    R.decal(sc, (x0 - 0.475, 1.7, z1 - 0.04), (0, 0, 1), 0.36, 0.24, L.plate(36, 24, ['КАССА', '2'], bg=(214, 44, 50),
                                                                             colors=[(250, 250, 250), (250, 250, 250)], border=L.INK, pad=1))
    R.box(sc, x0 - 0.47, 1.6, z1 - 0.14, x0 - 0.48, 1.82, z1 - 0.12, (150, 156, 168))
    # a wall of shopping baskets and the «ТЕЛЕЖКИ» sign by the till
    R.decal(sc, (2.99, 1.6, 1.2), (-1, 0, 0), 1.0, 0.3, L.plate(100, 30, ['ТЕЛЕЖКИ НЕ ВЫВОЗИТЬ!', 'ДАЖЕ НА РЕМОНТ'], bg=(250, 248, 240),
                                                                        colors=[L.RED, L.INK], border=L.INK, pad=1))
    for k in range(4):
        R.box(sc, 2.3, 0.0 + k * 0.12, 0.6, 2.8, 0.1 + k * 0.12, 1.0, (214, 44, 50))
    # lights
    for z in (-4.6, -3.0, -1.4, 0.6, 2.2): sc.lights.append(((0.0, HT - 0.2, z), (0.95, 1.0, 1.0), 3.0, 0.8))
    sc.amb, sc.diff = 0.56, 0.38
    sc.sun = np.array([0.3, 0.9, 0.35]); sc.sun /= np.linalg.norm(sc.sun)
    return sc


_DY = {}


def dyn_jar(pos, key='jar', s=1.5):
    k = (key, s, tuple(round(v, 3) for v in pos))
    if k in _DY: return (_DY[k], (0, 0, 0))
    sc = R.Scene(); jar(sc, pos[0], pos[1], pos[2], s)
    m = L.merge(None, sc)
    if len(_DY) > 300: _DY.clear()
    _DY[k] = m
    return (m, (0, 0, 0))


def pyramid(k=0.0, t=0.0):
    """the mandarin pyramid; k 0..1 = collapse (mandarins roll out over the floor)"""
    kk = round(k * 24) / 24
    if ('pyr', kk) in _DY: return (_DY[('pyr', kk)], (0, 0, 0))
    sc = R.Scene()
    rng = np.random.default_rng(4)
    r = 0.07
    for lvl in range(5):
        n = 6 - lvl
        for i in range(n):
            for j in range(max(1, 4 - lvl)):
                x = PYR[0] - (n - 1) * r + i * 2 * r
                z = PYR[1] - (max(1, 4 - lvl) - 1) * r + j * 2 * r
                y = 0.35 + lvl * r * 1.7
                if kk > 0:
                    a = rng.random() * 6.28; sp = 0.4 + 1.2 * rng.random()
                    x += math.cos(a) * sp * kk; z += abs(math.sin(a)) * sp * kk * 1.4
                    y = max(0.0, y * (1 - kk) ** 2)
                R.box(sc, x - r * 0.9, y, z - r * 0.9, x + r * 0.9, y + r * 1.6, z + r * 0.9, (246, 140, 30), cols={'T': (255, 176, 60)})
    m = L.merge(None, sc)
    _DY[('pyr', kk)] = m
    return (m, (0, 0, 0))


def cart(x, z, full=True):
    """a shopping cart heaped with «ПРОВАНСАЛЬ» jars"""
    k = ('cart', round(x, 2), round(z, 2), full)
    if k in _DY: return (_DY[k], (0, 0, 0))
    sc = R.Scene()
    C = (180, 186, 196)
    R.box(sc, x - 0.28, 0.45, z - 0.42, x + 0.28, 0.48, z + 0.42, C)
    for xx in (x - 0.28, x + 0.25):
        R.box(sc, xx, 0.48, z - 0.42, xx + 0.03, 0.95, z + 0.42, C)
    R.box(sc, x - 0.28, 0.48, z - 0.42, x + 0.28, 0.95, z - 0.39, C)
    R.box(sc, x - 0.28, 0.48, z + 0.39, x + 0.28, 0.95, z + 0.42, C)
    R.box(sc, x - 0.28, 1.0, z + 0.44, x + 0.28, 1.04, z + 0.5, (214, 44, 50))                      # the red handle
    for xx in (x - 0.22, x + 0.22):
        for zz in (z - 0.35, z + 0.35):
            R.box(sc, xx - 0.01, 0.06, zz - 0.01, xx + 0.01, 0.45, zz + 0.01, C)
            R.cylinder(sc, xx, zz, 0.05, 0.0, 0.07, (40, 40, 44), n=6)
    if full:
        rng = np.random.default_rng(9)
        for lvl in range(4):
            for i in range(4 - lvl // 2):
                for j in range(6 - lvl):
                    jx = x - 0.18 + i * 0.12 + 0.02 * rng.random()
                    jz = z - 0.32 + j * 0.12 + 0.03 * lvl
                    jar(sc, jx, 0.48 + lvl * 0.15, jz, 0.9, label=True)
    m = L.merge(None, sc)
    _DY[k] = m
    return (m, (0, 0, 0))
