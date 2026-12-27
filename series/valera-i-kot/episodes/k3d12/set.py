"""Set for «СВЕТ ПОДОРОЖАЛ!» (k3d12, week 3 pilot, three.js world): Valera's khrushchyovka living room at night by candlelight and,
behind the wall rug, a hole into Gena's flat that is blazing with everything electric. Metres, y up, open to the camera at +z.

Valera's room (x −2.2…2.2, z −2.6…2.4): the «стенка» with an open cupboard holding the TV «РУБИН» (x −2.1…−0.3), the sofa (x 0.2…2.0)
under the wall rug, the orange extension cable from the socket along the floor, up the wall at x 0.1 and in under the rug's left edge,
candles everywhere, the electricity meter «ЭЛЕКТРОН-2» on the left wall by the doorway, the balcony door on the right wall with the
fridge «ЗИЛ» outside in the snow.
Back wall z −2.6…−2.75 has the hole HX × HY behind the rug. Gena's room behind it: x −0.9…3.4, z −2.75…−6.2 — garlands, a disco
ball, two oil heaters, a welding machine, a TV, the octopus extension block «ПИЛОТ» the cable feeds."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

HT = 2.6
SOFA_Y = 0.45
CATP = (0.95, SOFA_Y, -2.1)               # the cat on Valera's sofa
CATG = (2.55, 0.66, -4.25)                # the cat on Gena's oil heater (button)
GENA = (1.05, 0.0, -3.45)                 # Gena behind the hole
HX, HY = (0.5, 1.7), (1.1, 2.05)          # the hole in the back wall
ZW, ZG = -2.6, -2.75                      # Valera's / Gena's face of the back wall
RUG = (1.1, 1.6, -2.58, 1.75, 1.15)       # centre x, y, z, w, h
METER = (-2.2, 1.72, -0.25)               # on the left wall, facing +x
SOCKET = (-0.15, 0.32, -2.595)
CABX = 0.1                                # the cable goes up the wall here
CHAND = (0.05, -0.55)                     # the chandelier (x, z)
INK, RED = (30, 24, 28), (200, 30, 40)
FLAME = (255, 196, 90)

# point-light slots (gl3d.LIGHTS['points'] index): 0 Valera's hand candle, 1..5 room candles, 6.. Gena's flat
CANDLES = [(-1.6, 0.8, -2.24), (-0.55, 0.8, -2.28), (2.08, 0.9, -0.72), (-0.45, 0.45, -0.45), (1.75, 0.0, -1.55)]
GENA_PTS = [((1.2, 2.35, -4.4), (1.0, 0.95, 0.85), 4.5, 8.0),        # 6 the big ceiling lamp
            ((1.1, 1.6, -2.4), (1.0, 0.9, 0.74), 3.2, 4.0),         # 7 the spill through the hole into Valera's room
            ((2.6, 0.6, -4.3), (1.0, 0.45, 0.2), 1.8, 2.2),          # 8 the heaters' red glow
            ((0.0, 1.0, -5.4), (0.5, 0.7, 1.0), 2.5, 2.6),           # 9 the welding arc
            ((1.6, 2.1, -4.0), (1.0, 0.4, 0.9), 1.8, 3.0),           # 10 disco colour
            ((-0.4, 2.0, -3.2), (0.4, 1.0, 0.6), 1.3, 2.6)]          # 11 garlands green
EMIS = {}                                 # sid -> emissive strength


def _emit(sc, k=1.0):
    """mark the next mesh's surfaces self-lit: call right after adding it"""
    m = sc.meshes[-1]
    for s in set(m.sids): EMIS[int(s)] = k


def _oquad(m, q, centre, col, sid, tex=None, uv=((0, 1), (1, 1), (1, 0), (0, 0))):
    """a quad turned to face away from `centre` (convex props: beams, lamp shades)"""
    q = [np.asarray(p, np.float64) for p in q]
    n = np.cross(q[1] - q[0], q[2] - q[0])
    if np.dot(n, (q[0] + q[2]) / 2 - np.asarray(centre, np.float64)) < 0:
        q = [q[1], q[0], q[3], q[2]]; uv = (uv[1], uv[0], uv[3], uv[2])
    m.quad(*[tuple(float(v) for v in p) for p in q], col, sid, tex, uv)


def prism(sc, p0, p1, w, col):
    """a closed square-section beam between two points (lamp arms, strings)"""
    p0, p1 = np.asarray(p0, np.float64), np.asarray(p1, np.float64)
    d = (p1 - p0) / np.linalg.norm(p1 - p0)
    a = np.cross(d, (0.0, 1.0, 0.0)) if abs(d[1]) < 0.9 else np.cross(d, (1.0, 0.0, 0.0)); a /= np.linalg.norm(a)
    b = np.cross(d, a)
    cs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    r0 = [p0 + (a * u + b * v) * w / 2 for u, v in cs]; r1 = [p1 + (a * u + b * v) * w / 2 for u, v in cs]
    m = R.Mesh(); sid = sc.sid(); C = (p0 + p1) / 2
    for k in range(4):
        _oquad(m, (r0[k], r0[(k + 1) % 4], r1[(k + 1) % 4], r1[k]), C, col, sid)
    _oquad(m, r0, p1, col, sid); _oquad(m, r1, p0, col, sid)
    return sc.add(m)


def frustum(sc, cx, cz, y0, r0, y1, r1, col, n=10):
    """a closed truncated cone (lamp shade, ceiling cup, finial): radius r0 at y0, r1 at y1"""
    m = R.Mesh(); sid = sc.sid(); C = (cx, (y0 + y1) / 2, cz)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = [(cx + r0 * math.cos(a0), y0, cz + r0 * math.sin(a0)), (cx + r0 * math.cos(a1), y0, cz + r0 * math.sin(a1)),
             (cx + r1 * math.cos(a1), y1, cz + r1 * math.sin(a1)), (cx + r1 * math.cos(a0), y1, cz + r1 * math.sin(a0))]
        _oquad(m, q, C, col, sid)
        for (yy, rr, sg) in ((y0, r0, -1), (y1, r1, 1)):
            if rr < 1e-4: continue
            t = [(cx, yy, cz), (cx + rr * math.cos(a0), yy, cz + rr * math.sin(a0)), (cx + rr * math.cos(a1), yy, cz + rr * math.sin(a1))]
            nn = np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))
            if nn[1] * sg < 0: t = [t[0], t[2], t[1]]
            m.tri(*t, col, sid)
    return sc.add(m)


def wall_hole(sc, x0, x1, z, face, col, tex, tile):
    """one flat wall face (ONE surface id, world-aligned texture) with the hole HX×HY cut out: a 3×3 grid minus the centre whose
    cells share their corner vertices — no T-junctions (no flickering cracks), no ink seams, no pattern jumps between pieces"""
    m = R.Mesh(); sid = sc.sid(); tw, th = tile
    xs, ys = (x0, HX[0], HX[1], x1), (0.0, HY[0], HY[1], HT)
    for i in range(3):
        for j in range(3):
            if i == 1 and j == 1: continue
            a, b, c, d = xs[i], xs[i + 1], ys[j], ys[j + 1]
            P = [(a, c), (b, c), (b, d), (a, d)] if face > 0 else [(b, c), (a, c), (a, d), (b, d)]
            uv = tuple((((x - x0) if face > 0 else (x1 - x)) / tw, (HT - y) / th) for x, y in P)
            m.quad(*[(x, y, z) for x, y in P], col, sid, tex, uv)
    return sc.add(m)


def chandelier(sc, cx, cz):
    """a Soviet five-arm brass chandelier, switched off for good: one tulip shade gone (a bare dead bulb), a cardboard sign on a
    string «НЕ ВКЛЮЧАТЬ! ПРИКАЗ №1» readable from both sides"""
    BR, GL_, BULB = (196, 160, 80), (238, 228, 200), (150, 146, 136)
    frustum(sc, cx, cz, HT - 0.05, 0.075, HT, 0.075, BR, n=10)                       # ceiling cup
    frustum(sc, cx, cz, 2.33, 0.012, HT - 0.05, 0.012, BR, n=6)                      # rod
    frustum(sc, cx, cz, 2.23, 0.028, 2.33, 0.07, BR, n=10)                           # body
    frustum(sc, cx, cz, 2.17, 0.0, 2.23, 0.028, BR, n=8)                             # finial
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.35
        ca, sa = math.cos(a), math.sin(a)
        prism(sc, (cx + 0.05 * ca, 2.29, cz + 0.05 * sa), (cx + 0.27 * ca, 2.26, cz + 0.27 * sa), 0.018, BR)
        prism(sc, (cx + 0.27 * ca, 2.26, cz + 0.27 * sa), (cx + 0.3 * ca, 2.33, cz + 0.3 * sa), 0.018, BR)
        bx, bz = cx + 0.3 * ca, cz + 0.3 * sa
        frustum(sc, bx, bz, 2.33, 0.022, 2.36, 0.022, BR, n=8)                       # socket cup
        if k == 2:
            frustum(sc, bx, bz, 2.36, 0.022, 2.44, 0.03, BULB, n=8)                  # the bare bulb (shade «сэкономили»)
        else:
            frustum(sc, bx, bz, 2.35, 0.03, 2.47, 0.078, GL_, n=10)                  # tulip shade
    prism(sc, (cx, 2.17, cz), (cx, 2.11, cz), 0.006, (230, 226, 214))                   # string
    R.box(sc, cx - 0.23, 1.97, cz - 0.004, cx + 0.23, 2.11, cz + 0.004, (196, 164, 112))   # cardboard
    sign = L.plate(52, 16, ['НЕ ВКЛЮЧАТЬ!', 'ПРИКАЗ №1'], bg=(250, 248, 240), colors=[RED, INK], border=INK, pad=1, weights=[1.0, 0.8])
    R.decal(sc, (cx, 2.04, cz + 0.004), (0, 0, 1), 0.44, 0.13, sign, off=0.002)
    R.decal(sc, (cx, 2.04, cz - 0.004), (0, 0, -1), 0.44, 0.13, sign, off=0.002)


# ------------------------------------------------------------------ textures
def _rug():
    im = Image.new('RGB', (96, 64), (150, 34, 40)); d = ImageDraw.Draw(im)
    d.rectangle([3, 3, 92, 60], outline=(236, 200, 90), width=3)
    d.rectangle([9, 9, 86, 54], outline=(40, 80, 70), width=2)
    for cx, cy in ((48, 32), (24, 32), (72, 32)):
        d.polygon([(cx, cy - 12), (cx + 10, cy), (cx, cy + 12), (cx - 10, cy)], fill=(236, 200, 90), outline=(40, 80, 70))
        d.polygon([(cx, cy - 6), (cx + 5, cy), (cx, cy + 6), (cx - 5, cy)], fill=(40, 80, 70))
    for x in range(14, 84, 8): d.point([(x, 14), (x, 50)], fill=(236, 220, 190))
    return np.array(im)


def _brick(c=(150, 74, 56)):
    im = Image.new('RGB', (32, 32), (190, 180, 168)); d = ImageDraw.Draw(im)
    for r in range(4):
        o = 8 if r % 2 else 0
        for k in range(-1, 3):
            x = o + k * 16
            d.rectangle([x + 1, r * 8 + 1, x + 14, r * 8 + 6], fill=tuple(int(v * (0.85 + 0.15 * ((k + r) % 3) / 2)) for v in c))
    return np.array(im)


def _gwall():
    """Gena's bright «евроремонт» wallpaper: mint with silver stripes"""
    im = Image.new('RGB', (48, 48), (150, 214, 196)); d = ImageDraw.Draw(im)
    for x in range(0, 48, 16): d.rectangle([x, 0, x + 2, 48], fill=(214, 236, 232))
    for y in range(8, 48, 24):
        for x in (8, 32): d.polygon([(x, y - 3), (x + 3, y), (x, y + 3), (x - 3, y)], fill=(240, 220, 120))
    return np.array(im)


def _lino():
    im = Image.new('RGB', (64, 64), (196, 160, 110)); d = ImageDraw.Draw(im)
    for i in range(0, 64, 16):
        for j in range(0, 64, 16):
            if ((i + j) // 16) % 2: d.rectangle([i, j, i + 15, j + 15], fill=(176, 134, 92))
            d.rectangle([i + 6, j + 6, i + 9, j + 9], fill=(120, 150, 110))
    return np.array(im)


def _garland(seed=0):
    """a strip of lit bulbs on a dark wire, RGBA"""
    cols = [(255, 70, 80), (255, 220, 70), (90, 240, 120), (80, 160, 255), (255, 120, 230)]
    im = Image.new('RGBA', (96, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(0, 3), (96, 3)], fill=(30, 50, 34, 255), width=1)
    for k in range(12):
        x = 4 + k * 8
        d.ellipse([x - 3, 4, x + 3, 11], fill=cols[(k + seed) % 5] + (255,))
        d.point([(x - 1, 6)], fill=(255, 255, 240, 255))
    return np.array(im)


def _disco():
    im = Image.new('RGB', (32, 32), (180, 190, 200)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    for i in range(0, 32, 4):
        for j in range(0, 32, 4):
            v = int(rng.integers(120, 255)); tint = [(v, v, v), (v, int(v * 0.6), v), (int(v * 0.6), v, v), (v, v, int(v * 0.5))][(i + j) % 4]
            d.rectangle([i, j, i + 2, j + 2], fill=tint)
    return np.array(im)


def _heater_fins():
    im = Image.new('RGB', (48, 32), (230, 226, 216)); d = ImageDraw.Draw(im)
    for x in range(2, 48, 6): d.rectangle([x, 2, x + 3, 29], fill=(206, 200, 190))
    return np.array(im)


def _tvscreen(phase=0):
    im = Image.new('RGB', (40, 30), (40, 120, 220)); d = ImageDraw.Draw(im)
    d.rectangle([0, 18, 40, 30], fill=(60, 180, 80))
    d.ellipse([24, 3, 34, 13], fill=(255, 230, 90))
    d.rectangle([4, 10, 14, 26], fill=(240, 120, 60)); d.ellipse([3, 5, 15, 13], fill=(250, 210, 170))
    return np.array(im)


def meter_face(phase, value=4738.0):
    """the meter's front at 4× texture resolution (crisp in the macro shot): five counter drums (the last one red, rolling),
    the window with the aluminium disc's edge and its red mark sweeping with `phase` 0..1"""
    from props import rusigns as RS
    k = 4
    im = Image.new('RGB', (44 * k, 60 * k), (226, 222, 210)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 44 * k - 1, 60 * k - 1], outline=(56, 56, 60), width=6)
    f16, f24, f8 = RS._font(16), RS._font(24), RS._font(8)
    t = 'ЭЛЕКТРОН-2'; d.text(((44 * k - f16.getlength(t)) / 2, 14), t, font=f16, fill=(30, 30, 34))
    d.rectangle([8, 40, 44 * k - 9, 104], fill=(24, 26, 30))                          # the counter window
    v = int(value); frac = value - v
    digs = '%05d' % (v % 100000)
    nxt = '%05d' % ((v + 1) % 100000)
    for j in range(5):
        x0 = 14 + j * 30; x1 = x0 + 26
        red = j == 4
        d.rectangle([x0, 46, x1, 98], fill=(200, 34, 34) if red else (244, 242, 236))
        fc = (255, 255, 255) if red else (20, 20, 24)
        roll = frac if (j == 4 or all(c == '9' for c in digs[j + 1:])) else 0.0          # the drums roll like a real counter
        dy = int(round(roll * 52))
        cell = Image.new('RGB', (27, 53), (200, 34, 34) if red else (244, 242, 236)); cd = ImageDraw.Draw(cell)
        for ch, oy in ((digs[j], 14 - dy), (nxt[j], 14 - dy + 52)):
            cd.text(((27 - f24.getlength(ch)) / 2, oy), ch, font=f24, fill=fc)
        im.paste(cell, (x0, 46))
        d.line([(x0, 71), (x0 + 3, 71)], fill=(120, 120, 120)); d.line([(x1 - 3, 71), (x1, 71)], fill=(120, 120, 120))
    d.text((44 * k - 9 - f8.getlength('кВт·ч'), 108), 'кВт·ч', font=f8, fill=(30, 30, 34))
    d.rectangle([8, 124, 44 * k - 9, 160], fill=(24, 26, 30))                         # the disc window
    d.rectangle([12, 132, 44 * k - 13, 152], fill=(196, 200, 208))                    # the disc's edge
    for q in range(10):                                                              # its stripes rush past
        xq = 12 + ((phase * 3 + q / 10) % 1.0) * (44 * k - 25)
        d.line([(xq, 133), (xq, 151)], fill=(150, 154, 162), width=2)
    xm = 12 + phase * (44 * k - 41)
    d.rectangle([xm, 130, xm + 16, 154], fill=(230, 24, 24))
    t = '220В  10-40А'; d.text(((44 * k - f8.getlength(t)) / 2, 172), t, font=f8, fill=(40, 40, 44))
    t = '1 кВт·ч = 600 об'; d.text(((44 * k - f8.getlength(t)) / 2, 186), t, font=f8, fill=(40, 40, 44))
    d.ellipse([74, 206, 102, 234], fill=(120, 120, 126), outline=(60, 60, 64), width=2)   # the lead seal
    d.text((82, 216), 'П', font=f8, fill=(220, 220, 220))
    return np.array(im)


# ------------------------------------------------------------------ props
def candle(sc, x, y, z, h=0.16, r=0.025, col=(246, 240, 226), saucer=True):
    if saucer: R.cylinder(sc, x, z, r * 2.6, y, y + 0.012, (230, 226, 214), n=8)
    R.cylinder(sc, x, z, r, y + 0.01, y + h, col, n=6)
    for k in range(3):                                                          # wax drips
        a = k * 2.1
        R.box(sc, x + r * math.cos(a) - 0.004, y + h - 0.05 - 0.02 * k, z + r * math.sin(a) - 0.004,
              x + r * math.cos(a) + 0.004, y + h, z + r * math.sin(a) + 0.004, (250, 246, 236))
    R.box(sc, x - 0.002, y + h, z - 0.002, x + 0.002, y + h + 0.012, z + 0.002, (30, 24, 20))        # wick
    R.box(sc, x - 0.012, y + h + 0.01, z - 0.012, x + 0.012, y + h + 0.05, z + 0.012, FLAME); _emit(sc, 1.6)
    R.box(sc, x - 0.006, y + h + 0.012, z - 0.006, x + 0.006, y + h + 0.03, z + 0.006, (255, 250, 230)); _emit(sc, 2.0)
    return (x, y + h + 0.04, z)


def build():
    sc = R.Scene(sky=(14, 20, 44))
    WP = L.wallpaper((214, 190, 140), (196, 168, 116), (150, 80, 70))
    BR = _brick()
    tile = (0.9, 0.9)
    R.box(sc, -2.2, -0.05, -2.6, 2.2, 0.0, 2.4, (150, 96, 56), tex={'T': L.parquet()}, tile=(0.8, 0.8))
    R.box(sc, -2.2, HT, -2.6, 2.2, HT + 0.05, 2.4, (236, 232, 220))
    # ---- the back wall with the hole (Valera's face, then the brick reveal, then Gena's face)
    wall_hole(sc, -2.2, 2.2, ZW, 1, (214, 190, 140), WP, tile)
    R.box(sc, HX[0] - 0.02, HY[0], ZG, HX[0], HY[1], ZW, (170, 90, 70), tex={'R': BR}, tile=(0.25, 0.25), faces='R')        # reveal
    R.box(sc, HX[1], HY[0], ZG, HX[1] + 0.02, HY[1], ZW, (170, 90, 70), tex={'L': BR}, tile=(0.25, 0.25), faces='L')
    R.box(sc, HX[0], HY[0] - 0.02, ZG, HX[1], HY[0], ZW, (170, 90, 70), tex={'T': BR}, tile=(0.25, 0.25), faces='T')
    R.box(sc, HX[0], HY[1], ZG, HX[1], HY[1] + 0.02, ZW, (170, 90, 70), tex={'D': BR}, tile=(0.25, 0.25), faces='D')
    for k in range(7):                                                                                  # broken brick teeth
        y = HY[0] + 0.1 + k * 0.13
        R.box(sc, HX[0] - 0.01, y, -2.7, HX[0] + 0.05 + 0.04 * (k % 2), y + 0.07, -2.62, (166, 82, 60))
        R.box(sc, HX[1] - 0.05 - 0.04 * (k % 3 == 0), y + 0.05, -2.7, HX[1] + 0.01, y + 0.12, -2.62, (166, 82, 60))
    # ---- left wall + doorway + the dark hallway
    DOORZ = (0.5, 1.4)
    R.box(sc, -2.25, 0, -2.6, -2.2, HT, DOORZ[0], (214, 190, 140), tex={'R': WP}, tile=tile)
    R.box(sc, -2.25, 0, DOORZ[1], -2.2, HT, 2.4, (214, 190, 140), tex={'R': WP}, tile=tile)
    R.box(sc, -2.25, 2.05, DOORZ[0], -2.2, HT, DOORZ[1], (214, 190, 140))
    R.box(sc, -2.6, 0, DOORZ[0], -2.25, HT, DOORZ[1], (40, 34, 30))
    for z in DOORZ: R.box(sc, -2.24, 0, z - 0.04, -2.18, 2.05, z + 0.04, (240, 236, 226))
    R.box(sc, -2.24, 2.02, DOORZ[0], -2.18, 2.08, DOORZ[1], (240, 236, 226))
    # the meter «ЭЛЕКТРОН-2» (its face is a dyn decal, see meter_dyn) on a wooden board with the fuses
    mx, my, mz = METER
    R.box(sc, mx, my - 0.32, mz - 0.26, mx + 0.03, my + 0.3, mz + 0.26, (120, 84, 54))
    R.box(sc, mx + 0.03, my - 0.2, mz - 0.13, mx + 0.13, my + 0.2, mz + 0.13, (200, 196, 186), cols={'R': (210, 206, 196)})
    for k in range(2): R.box(sc, mx + 0.03, my - 0.28, mz - 0.2 + k * 0.32, mx + 0.08, my - 0.22, mz - 0.12 + k * 0.32, (236, 232, 220))
    R.decal(sc, (mx + 0.035, my + 0.25, mz), (1, 0, 0), 0.4, 0.07, L.plate(60, 10, ['ПЛОМБА! НЕ ТРОГАТЬ!'], bg=(250, 240, 200),
                                                                        colors=[RED], pad=1), off=0.003)
    R.decal(sc, (mx + 0.01, my - 0.55, mz - 0.02), (1, 0, 0), 0.44, 0.3,
            L.plate(56, 38, ['ТАРИФ С 1 ЯНВ:', 'СВЕТ  ×2', 'ГАЗ  ×2', 'ЖИЗНЬ  ×3'], bg=(250, 248, 240),
                    colors=[INK, RED, RED, RED], border=INK, pad=1, hand=True), off=0.01)
    # ---- right wall: the balcony door (z −1.75…−1.05, full height) + the window (z −1.05…−0.4)
    bz0, bz1, wz1, wy0, wy1 = -1.75, -1.05, -0.4, 0.9, 2.2
    R.box(sc, 2.2, 0, -2.6, 2.25, HT, bz0, (214, 190, 140), tex={'L': WP}, tile=tile)
    R.box(sc, 2.2, 0, wz1, 2.25, HT, 2.4, (214, 190, 140), tex={'L': WP}, tile=tile)
    R.box(sc, 2.2, wy1, bz0, 2.25, HT, wz1, (214, 190, 140))
    R.box(sc, 2.2, 0, bz1, 2.25, wy0, wz1, (214, 190, 140), tex={'L': WP}, tile=tile)
    W_ = (240, 236, 226)
    for z in (bz0, bz1, wz1): R.box(sc, 2.18, 0 if z != wz1 else wy0, z - 0.03, 2.26, wy1, z + 0.03, W_)
    R.box(sc, 2.18, wy1 - 0.03, bz0, 2.26, wy1 + 0.03, wz1, W_)
    R.box(sc, 2.18, 1.0, bz0, 2.26, 1.05, bz1, W_)                                                          # door rail
    R.box(sc, 2.18, (wy0 + wy1) / 2, bz1, 2.26, (wy0 + wy1) / 2 + 0.04, wz1, W_)
    R.box(sc, 1.98, wy0 - 0.05, bz1, 2.22, wy0, wz1 + 0.03, W_)                                              # sill
    # balcony outside: slab, railing, snow, the fridge «ЗИЛ» with a sign, the night
    R.box(sc, 2.25, -0.08, -2.4, 3.3, 0.0, 0.2, (150, 150, 156), cols={'T': (236, 240, 248)})
    R.box(sc, 3.25, 0.0, -2.4, 3.3, 1.0, 0.2, (90, 96, 110))
    for z in np.arange(-2.35, 0.2, 0.18): R.box(sc, 3.24, 0, z, 3.28, 1.0, z + 0.02, (70, 76, 90))
    R.box(sc, 3.22, 1.0, -2.4, 3.32, 1.06, 0.2, (236, 240, 248))                                            # snow on the rail
    fx, fz = 2.75, -1.45
    R.box(sc, fx - 0.3, 0.0, fz - 0.3, fx + 0.3, 1.45, fz + 0.3, (236, 236, 230), cols={'L': (246, 246, 240)})
    R.box(sc, fx - 0.31, 1.45, fz - 0.31, fx + 0.31, 1.55, fz + 0.31, (250, 252, 255))                    # snow cap
    R.box(sc, fx - 0.33, 0.9, fz - 0.22, fx - 0.3, 1.2, fz - 0.18, (180, 180, 186))                         # handle
    R.decal(sc, (fx - 0.305, 1.28, fz + 0.02), (-1, 0, 0), 0.34, 0.1, L.plate(40, 12, ['ЗИЛ'], bg=(200, 200, 206), colors=[(150, 20, 30)],
                                                                          pad=1), off=0.004)
    R.decal(sc, (fx - 0.305, 0.75, fz + 0.02), (-1, 0, 0), 0.46, 0.32, L.plate(46, 32, ['ВЫСЕЛЕН', 'НА МОРОЗ.', 'ЭКОНОМИЯ!'],
                                                                             bg=(250, 248, 240), colors=[RED, INK, RED], border=INK,
                                                                             pad=1, hand=True), off=0.006)
    R.box(sc, 2.25, 0, -2.45, 3.3, 2.5, -2.4, (110, 116, 130), faces='F')                                     # balcony side walls + roof
    R.box(sc, 2.25, 0, 0.2, 3.3, 2.5, 0.25, (110, 116, 130), faces='B')
    R.box(sc, 2.25, 2.5, -2.45, 3.3, 2.56, 0.25, (100, 106, 120), faces='D')
    for k in range(9):                                                                                     # snow drifts on the slab
        R.box(sc, 2.3 + 0.1 * (k % 3), 0.0, -2.35 + k * 0.28, 2.55 + 0.12 * (k % 2), 0.05 + 0.03 * (k % 3), -2.15 + k * 0.28, (240, 244, 252))
    R.box(sc, 3.4, -2.0, -3.0, 3.45, 4.0, 1.0, (14, 20, 44), faces='L')                                    # the night
    for k in range(14):
        rng = np.random.default_rng(k)
        yy, zz = 1.1 + rng.random() * 1.3, -2.3 + rng.random() * 2.4
        R.box(sc, 3.38, yy, zz, 3.4, yy + 0.06, zz + 0.05, (250, 220, 130)); _emit(sc, 1.2)                # far lit windows
    # ---- the «стенка» with the open cupboard: the TV «РУБИН» locked in it
    sx0, sx1, sz = -2.1, -0.3, -2.15
    W1, W2 = (92, 56, 36), (120, 76, 48)
    R.box(sc, sx0, 0, -2.6, -1.14, 0.8, sz, W1, cols={'F': W2, 'T': W2})                                       # lower cupboards…
    R.box(sc, -0.34, 0, -2.6, sx1, 0.8, sz, W1, cols={'F': W2, 'T': W2})
    R.box(sc, -1.14, 0.76, -2.6, -0.34, 0.8, sz, W1, cols={'T': W2, 'F': W2})                                    # …and the open one
    R.box(sc, -1.14, 0.0, -2.6, -0.34, 0.04, sz, W1, cols={'F': W2})
    R.box(sc, sx0, 1.95, -2.6, sx1, 2.4, sz, W1, cols={'F': W2})
    R.box(sc, sx0, 0.8, -2.6, sx0 + 0.04, 1.95, sz, W1); R.box(sc, sx1 - 0.04, 0.8, -2.6, sx1, 1.95, sz, W1)
    R.box(sc, -1.2, 0.8, -2.6, -1.16, 1.95, sz, W1)
    R.box(sc, -1.16, 0.8, -2.58, sx1 - 0.04, 1.95, -2.56, (60, 38, 26))                                       # dark back of the niche
    # the open cupboard (right of the niche, lower part): a black interior, the TV squeezed in, the door swung out
    R.box(sc, -1.14, 0.04, -2.6, -0.34, 0.76, -2.5, (36, 24, 18), faces='F')                                     # its dark back
    R.box(sc, -1.08, 0.06, -2.46, -0.4, 0.66, -2.2, (70, 44, 30), cols={'F': (86, 56, 36)})                   # the TV
    R.decal(sc, (-0.78, 0.38, -2.195), (0, 0, 1), 0.42, 0.32, np.full((30, 40, 3), (40, 50, 56), np.uint8))
    R.decal(sc, (-0.47, 0.38, -2.195), (0, 0, 1), 0.12, 0.05, L.plate(28, 12, ['РУБИН'], bg=(70, 44, 30), colors=[(220, 190, 90)], pad=1))
    R.decal(sc, (-0.78, 0.6, -2.19), (0, 0, 1), 0.36, 0.1, L.plate(40, 11, ['СПИТ ДО ВЕСНЫ'], bg=(250, 248, 240), colors=[RED],
                                                                     border=INK, pad=1, hand=True), off=0.012)
    R.box(sc, -0.36, 0.04, sz, -0.33, 0.76, sz + 0.42, W2, cols={'R': (110, 70, 44)})                         # the door, open 90°
    R.box(sc, -0.39, 0.4, sz + 0.34, -0.36, 0.44, sz + 0.37, (220, 190, 90))
    for x in (-1.9, -1.45): R.box(sc, x + 0.18, 0.45, sz, x + 0.22, 0.5, sz + 0.03, (220, 190, 90))
    # glass cabinet: crystal
    for y in (0.8, 1.35):
        R.box(sc, sx0, y, -2.6, -1.2, y + 0.02, sz, (200, 220, 230))
        for k in range(6):
            x = sx0 + 0.12 + k * 0.14
            if k % 2: R.cylinder(sc, x, -2.38, 0.04, y + 0.02, y + 0.2, (214, 236, 250), n=6)
            else: R.box(sc, x - 0.04, y + 0.02, -2.42, x + 0.04, y + 0.28, -2.34, (190, 220, 246), cols={'T': (250, 250, 255)})
    # the niche where the TV lived: a lace napkin, a portrait of the TV («ПОМНИМ»)
    R.decal(sc, (-0.74, 1.3, -2.555), (0, 0, 1), 0.5, 0.42, L.plate(40, 34, ['ТУТ', 'БЫЛ', 'ТЕЛЕВИЗОР'], bg=(240, 232, 210),
                                                                       colors=[INK, INK, RED], border=(40, 30, 24), pad=1, hand=True))
    R.decal(sc, (-1.65, 2.17, sz + 0.005), (0, 0, 1), 0.8, 0.24, L.plate(80, 24, ['ВЫКЛЮЧАЙ СВЕТ!', 'ДЕНЬГИ НЕ ПЕЧАТАЕМ'],
                                                                            bg=(250, 248, 240), colors=[RED, INK], border=INK, pad=1))
    # ---- the sofa (the rug is a dyn mesh: rug_dyn)
    R.box(sc, 0.2, 0, -2.6, 2.0, SOFA_Y - 0.12, -1.75, (90, 110, 70))
    R.box(sc, 0.25, SOFA_Y - 0.12, -2.4, 1.95, SOFA_Y, -1.78, (110, 136, 84), cols={'T': (126, 152, 96)})
    R.box(sc, 0.2, SOFA_Y, -2.6, 2.0, 1.0, -2.38, (100, 124, 78))
    for x in (0.2, 1.82): R.box(sc, x, SOFA_Y - 0.12, -2.6, x + 0.18, 0.68, -1.75, (90, 110, 70))
    R.decal(sc, (1.75, 2.3, -2.595), (0, 0, 1), 0.36, 0.3, L.plate(36, 30, ['ЯНВАРЬ', '1'], bg=(250, 248, 240), colors=[INK, RED],
                                                                       border=INK, pad=1))
    R.decal(sc, (-0.05, 1.95, -2.595), (0, 0, 1), 0.36, 0.26, L.plate(48, 34, ['ГРАМОТА', 'ЗА ЭКОНОМИЮ', 'НА СКЛАДЕ'], bg=(250, 240, 200),
                                                                        colors=[RED, INK, INK], border=(200, 160, 60), pad=1))
    # ---- the socket with a fat tee and the orange cable: floor → up the wall at CABX → under the rug's left edge
    OR = (240, 120, 30)
    R.box(sc, SOCKET[0] - 0.05, SOCKET[1] - 0.05, -2.6, SOCKET[0] + 0.05, SOCKET[1] + 0.05, -2.585, (236, 232, 220))
    R.box(sc, SOCKET[0] - 0.06, SOCKET[1] - 0.04, -2.585, SOCKET[0] + 0.06, SOCKET[1] + 0.06, -2.53, (250, 250, 246))   # the tee
    R.box(sc, SOCKET[0] - 0.02, SOCKET[1] - 0.02, -2.53, SOCKET[0] + 0.02, SOCKET[1] + 0.02, -2.5, OR)
    R.decal(sc, (SOCKET[0], SOCKET[1] + 0.16, -2.594), (0, 0, 1), 0.3, 0.09, L.plate(40, 12, ['РОЗЕТКА (ИНОГДА)'], bg=(250, 248, 240),
                                                                                    colors=[INK], pad=1))
    c = 0.018
    R.box(sc, SOCKET[0] - c, SOCKET[1] - 0.02, -2.52, SOCKET[0] + c, SOCKET[1] + 0.0, -2.5, OR)
    R.box(sc, SOCKET[0] - c, 0.0, -2.53, SOCKET[0] + c, SOCKET[1], -2.505, OR)                                  # down to the floor
    R.box(sc, SOCKET[0] - c, 0.0, -2.56, CABX + c, 0.025, -2.535, OR)                                          # along the skirting
    R.box(sc, CABX - c, 0.0, -2.595, CABX + c, 1.38, -2.57, OR)                                                 # up the wall
    R.box(sc, CABX - c, 1.36, -2.595, RUG[0] - RUG[3] / 2 + 0.05, 1.385, -2.575, OR)                           # in under the rug
    R.box(sc, RUG[0] - RUG[3] / 2 + 0.03, 1.36, -2.598, HX[0] + 0.02, 1.385, -2.585, OR)                      # (hidden) on to the hole
    R.box(sc, HX[0], HY[0], -2.598, HX[0] + 0.025, 1.385, -2.585, OR)
    R.box(sc, HX[0], HY[0], ZG, 1.0, HY[0] + 0.022, ZW, OR)                                                        # through the hole
    for y in (0.4, 0.75, 1.1):                                                                                 # tape bits
        R.box(sc, CABX - 0.02, y, -2.598, CABX + 0.02, y + 0.03, -2.565, (190, 190, 180))
    # ---- candles (point slots 1..5) + a stool with a jar candle
    R.box(sc, -0.62, 0, -0.62, -0.28, 0.45, -0.28, (150, 100, 60), cols={'T': (170, 118, 72)})                  # табуретка
    for k, (x, y, z) in enumerate(CANDLES):
        candle(sc, x, y, z, h=0.12 + 0.05 * (k % 3), col=((246, 240, 226), (220, 60, 60), (246, 240, 226), (240, 230, 160), (246, 240, 226))[k])
    R.decal(sc, (-0.45, 0.452, -0.33), (0, 1, 0), 0.3, 0.12, L.plate(40, 14, ['СВЕЧИ: 5 ШТ'], bg=(250, 248, 240), colors=[INK], pad=1),
            up=(0, 0, -1), off=0.003)
    # the chandelier: dead for good (a proper closed five-arm model, the sign on a string)
    chandelier(sc, *CHAND)
    _gena_flat(sc)
    for k, p in enumerate(CANDLES):
        sc.lights.append(((p[0], p[1] + 0.25, p[2] + 0.05), (1.0, 0.72, 0.4), 1.4, 0.0))
    sc.amb, sc.diff = 0.4, 0.3
    sc.sun = np.array([0.85, 0.5, 0.15]); sc.sun /= np.linalg.norm(sc.sun)
    pts = [dict(pos=[0.0, 1.4, -1.0], color=[1.0, 0.7, 0.38], intensity=1.6, distance=3.2)]                      # 0 Valera's candle
    pts += [dict(pos=[p[0], p[1] + 0.12, p[2] + 0.06], color=[1.0, 0.68, 0.36], intensity=0.9, distance=2.6) for p in CANDLES]
    pts += [dict(pos=list(p), color=list(c), intensity=0.0, distance=dist) for p, c, i, dist in GENA_PTS]
    sc.gl = dict(auto_points=False, points=pts, emissive=EMIS,
                 key=dict(type='sun', color=[0.55, 0.65, 1.0], intensity=0.55),
                 hemi=[[0.45, 0.5, 0.75], [0.25, 0.18, 0.14], 0.32])
    return sc


def gena_on(k):
    """point intensities for Gena's flat with brightness k (0 = off)"""
    return [None] * 6 + [i * k for p, c, i, dist in GENA_PTS]


# ------------------------------------------------------------------ Gena's flat
def _gena_flat(sc):
    GW, LN = _gwall(), _lino()
    gx0, gx1, gz1 = -0.9, 3.4, -6.2
    R.box(sc, gx0, -0.05, gz1, gx1, 0.0, ZG, (196, 160, 110), tex={'T': LN}, tile=(0.7, 0.7))
    R.box(sc, gx0, HT, gz1, gx1, HT + 0.05, ZG, (246, 246, 250), faces='D')
    R.box(sc, gx0, 0, gz1 - 0.05, gx1, HT, gz1, (150, 214, 196), tex={'F': GW}, tile=(0.8, 0.8), faces='F')
    R.box(sc, gx0 - 0.05, 0, gz1, gx0, HT, ZG, (150, 214, 196), tex={'R': GW}, tile=(0.8, 0.8), faces='R')
    R.box(sc, gx1, 0, gz1, gx1 + 0.05, HT, ZG, (150, 214, 196), tex={'L': GW}, tile=(0.8, 0.8), faces='L')
    wall_hole(sc, gx0, gx1, ZG - 0.02, -1, (150, 214, 196), GW, (0.8, 0.8))                                  # Gena's side of the wall
    # a gold frame round the hole on Gena's side + the sign over it
    for (x0, y0, x1, y1) in ((HX[0] - 0.08, HY[0] - 0.08, HX[1] + 0.08, HY[0]), (HX[0] - 0.08, HY[1], HX[1] + 0.08, HY[1] + 0.08),
                             (HX[0] - 0.08, HY[0], HX[0], HY[1]), (HX[1], HY[0], HX[1] + 0.08, HY[1])):
        R.box(sc, x0, y0, ZG - 0.05, x1, y1, ZG, (220, 180, 70))
    R.decal(sc, ((HX[0] + HX[1]) / 2, HY[1] + 0.25, ZG - 0.025), (0, 0, -1), 1.0, 0.24,
            L.plate(80, 18, ['ОКНО К НИКОЛАИЧУ'], bg=(40, 30, 60), colors=[(255, 220, 90)], border=(220, 180, 70), pad=1), off=0.006)
    _emit(sc, 1.1)
    # the big ceiling lamp — a lit dome
    R.cylinder(sc, 1.2, -4.4, 0.4, 2.5, 2.56, (255, 250, 230)); _emit(sc, 1.8)
    # garlands along all walls (self-lit strips) + one swag across the ceiling
    for k, y in enumerate((2.3, 2.12)):
        R.decal(sc, (1.25, y, gz1 + 0.01), (0, 0, 1), 4.0, 0.12, _garland(k), off=0.01); _emit(sc, 1.5)
        R.decal(sc, (gx0 + 0.01, y, -4.45), (1, 0, 0), 3.3, 0.12, _garland(k + 2), off=0.01); _emit(sc, 1.5)
        R.decal(sc, (gx1 - 0.01, y, -4.45), (-1, 0, 0), 3.3, 0.12, _garland(k + 4), off=0.01); _emit(sc, 1.5)
    # the disco ball
    R.cylinder(sc, 1.6, -4.0, 0.01, 2.2, HT, (200, 200, 200), n=4)
    for i, (r, y0, y1) in enumerate(((0.1, 1.94, 1.98), (0.16, 1.98, 2.04), (0.18, 2.04, 2.1), (0.16, 2.1, 2.16), (0.1, 2.16, 2.2))):
        R.cylinder(sc, 1.6, -4.0, r, y0, y1, ((230, 236, 255), (255, 200, 250), (220, 255, 250), (255, 250, 200), (230, 236, 255))[i], n=10)
        _emit(sc, 1.2)
    # two oil heaters «ТЕПЛО-ГЕНА», the cat's spot on the right one
    for hx, hz in ((2.55, -4.25), (2.55, -5.2)):
        R.box(sc, hx - 0.38, 0.06, hz - 0.12, hx + 0.38, 0.64, hz + 0.12, (236, 232, 222), tex={'F': _heater_fins()}, faces='all')
        for ox in (-0.3, 0.3): R.box(sc, hx + ox - 0.03, 0, hz - 0.15, hx + ox + 0.03, 0.06, hz + 0.15, (60, 60, 64))
        R.box(sc, hx + 0.2, 0.5, hz + 0.12, hx + 0.32, 0.6, hz + 0.14, (255, 60, 40)); _emit(sc, 1.8)                      # power lamp
        R.decal(sc, (hx - 0.12, 0.55, hz + 0.125), (0, 0, 1), 0.3, 0.07, L.plate(40, 9, ['ТЕПЛО-ГЕНА'], bg=(236, 232, 222),
                                                                              colors=[RED], pad=1), off=0.004)
    # the welding machine «СВАРКА-3000» with a mask and a bent pipe being welded for no reason
    wx, wz = -0.25, -5.5
    R.box(sc, wx - 0.25, 0, wz - 0.2, wx + 0.25, 0.42, wz + 0.2, (40, 90, 200), cols={'T': (60, 110, 220)})
    R.decal(sc, (wx, 0.3, wz + 0.205), (0, 0, 1), 0.42, 0.1, L.plate(50, 12, ['СВАРКА-3000'], bg=(40, 90, 200), colors=[(255, 230, 90)],
                                                                    pad=1), off=0.004)
    R.box(sc, wx + 0.12, 0.14, wz + 0.2, wx + 0.18, 0.2, wz + 0.22, (255, 120, 40)); _emit(sc, 1.5)
    R.box(sc, wx - 0.6, 0.0, wz - 0.1, wx - 0.3, 0.75, wz + 0.1, (90, 90, 96))                                          # a metal stand
    R.box(sc, wx - 0.75, 0.75, wz - 0.05, wx - 0.15, 0.8, wz + 0.05, (160, 160, 170))
    # the TV «ПЛАЗМА-ГЕНА» on the back wall, blazing
    R.box(sc, 1.6, 0.7, gz1, 2.8, 1.45, gz1 + 0.06, (24, 24, 28))
    R.decal(sc, (2.2, 1.075, gz1 + 0.061), (0, 0, 1), 1.1, 0.67, _tvscreen(), off=0.002); _emit(sc, 1.3)
    R.box(sc, 1.5, 0, gz1, 2.9, 0.55, gz1 + 0.45, (60, 40, 30), cols={'T': (80, 56, 40)})
    # the octopus extension «ПИЛОТ» on the floor by the hole + cords fanned out to everything
    px, pz = 1.0, -3.0
    R.box(sc, px - 0.25, 0, pz - 0.05, px + 0.25, 0.06, pz + 0.05, (240, 240, 236))
    for k in range(6):
        R.box(sc, px - 0.22 + k * 0.08, 0.06, pz - 0.03, px - 0.17 + k * 0.08, 0.1, pz + 0.03, (40, 40, 40))
    R.decal(sc, (px, 0.062, pz), (0, 1, 0), 0.4, 0.07, L.plate(46, 8, ['ПИЛОТ'], bg=(240, 240, 236), colors=[RED], pad=1), up=(0, 0, -1),
            off=0.002)
    OR = (240, 120, 30)
    R.box(sc, px - 0.012, 0.0, ZG - 0.085, px + 0.012, 0.024, pz - 0.05, OR)                                            # Valera's cable in
    R.box(sc, px - 0.012, 0.0, ZG - 0.085, px + 0.012, HY[0] + 0.012, ZG - 0.06, OR)                                      # down Gena's wall, clear of it
    R.box(sc, px - 0.012, HY[0], ZG - 0.085, px + 0.012, HY[0] + 0.024, ZG + 0.01, OR)                                     # over the frame lip
    for y in (0.35, 0.7):                                                                                                # nails holding it
        R.box(sc, px - 0.02, y, ZG - 0.07, px + 0.02, y + 0.012, ZG - 0.02, (90, 90, 96))
    cords = [(2.55, -4.25), (2.55, -5.2), (wx, wz), (2.2, gz1 + 0.3), (-0.4, -3.2), (1.6, -4.0)]
    for k, (cx, cz) in enumerate(cords):
        col = ((30, 30, 30), (236, 236, 236), (30, 30, 30), (236, 236, 236), (40, 120, 60), (30, 30, 30))[k]
        x0, z0 = px - 0.2 + k * 0.08, pz - 0.03
        R.box(sc, min(x0, cx) - 0.008, 0.0, z0 - 0.008, max(x0, cx) + 0.008, 0.016, z0 + 0.008, col)
        R.box(sc, cx - 0.008, 0.0, min(z0, cz) - 0.008, cx + 0.008, 0.016, max(z0, cz) + 0.008, col)
    # a floor lamp, a kettle on a stool, a shashlik grill
    R.cylinder(sc, -0.45, -3.25, 0.02, 0, 1.7, (40, 40, 40), n=5)
    R.cylinder(sc, -0.45, -3.25, 0.18, 1.6, 1.9, (255, 230, 170), n=8); _emit(sc, 1.4)
    R.box(sc, 0.15, 0, -4.9, 0.5, 0.45, -4.55, (200, 120, 70))
    R.cylinder(sc, 0.32, -4.72, 0.09, 0.45, 0.66, (220, 220, 226), n=8)
    R.box(sc, 0.3, 0.48, -4.64, 0.34, 0.52, -4.6, (60, 200, 255)); _emit(sc, 1.5)
    # signs in Gena's flat
    R.decal(sc, (0.0, 1.55, gz1 + 0.01), (0, 0, 1), 0.9, 0.42, L.plate(60, 28, ['У ГЕНЫ', 'ВСЁ ВКЛЮЧЕНО'], bg=(255, 236, 90),
                                                                         colors=[INK, RED], border=INK, pad=1), off=0.01)
    R.decal(sc, (gx1 - 0.01, 1.4, -3.4), (-1, 0, 0), 0.7, 0.36, L.plate(54, 28, ['СВЕТ ПО-СОСЕДСКИ', 'НЕДОРОГО'], bg=(250, 248, 240),
                                                                           colors=[RED, INK], border=INK, pad=1, hand=True), off=0.01)
    R.decal(sc, (gx0 + 0.01, 1.45, -4.6), (1, 0, 0), 0.6, 0.4, L.plate(44, 30, ['ЛЕТО', 'КРУГЛЫЙ', 'ГОД'], bg=(90, 200, 255),
                                                                         colors=[(255, 255, 255), (255, 230, 90), (255, 255, 255)], border=INK,
                                                                         pad=1), off=0.01)


_DY = {}


def rug_dyn(fall=0.0):
    """the wall rug as a moving mesh: fall 0 = on the wall over the hole; it drops (0…0.45, hidden by the flash) and from 0.45 on lies
    flat on the floor in front of the sofa"""
    x, y, z, w, h = RUG
    if 'rug' not in _DY:
        sc = R.Scene()
        R.decal(sc, (x, y, z), (0, 0, 1), w, h, _rug(), off=0.0)
        R.box(sc, x - w / 2, y - h / 2, z - 0.012, x + w / 2, y + h / 2, z - 0.002, (120, 30, 34))                 # its thickness
        _DY['rug'] = L.merge(None, sc)
        sc = R.Scene()
        R.decal(sc, (x + 0.05, 0.012, -1.05), (0, 1, 0), w, h, _rug(), up=(0.12, 0, -1), off=0.0)
        R.box(sc, x + 0.05 - w / 2 + 0.05, 0.0, -1.05 - h / 2 + 0.05, x + 0.05 + w / 2 - 0.05, 0.01, -1.05 + h / 2 - 0.05, (120, 30, 34))
        _DY['rugf'] = L.merge(None, sc)
    f = max(0.0, min(1.0, fall))
    if f >= 0.45: return (_DY['rugf'], (0.0, 0.0, 0.0))
    e = f / 0.45
    return (_DY['rug'], (0.0, -0.25 * e * e, 0.3 * min(1.0, e * 2.0)))


def meter_dyn(t):
    """the meter's face, its disc whizzing round ~3 times a second"""
    fr = int(round(t * 30))
    k = ('meter', fr)
    if k not in _DY:
        sc = R.Scene()
        mx, my, mz = METER
        tt = fr / 30
        R.decal(sc, (mx + 0.131, my, mz), (1, 0, 0), 0.22, 0.3, meter_face((tt * 3.1) % 1.0, 4738.0 + max(0.0, tt - 9.0) * 1.6), off=0.0)
        _DY[k] = L.merge(None, sc)
    return (_DY[k], (0.0, 0.0, 0.0))
