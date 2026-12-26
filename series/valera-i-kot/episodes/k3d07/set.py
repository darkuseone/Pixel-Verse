"""Set for «ГДЕ МОЯ МАШИНА?!»: the yard of a 5-storey panel block the morning after a snowfall. Metres, y up.
The facade runs along x at z = FZ (−9), the yard opens to the camera (+z). Five parking spots in front of the facade, cars nose to +z
(front bumper at z = CAR_F): x = −5.6 (a stranger's mound), −2.8 VALERA's «копейка» А 017 ВК (his pile grows on it), 0.0 SEMENYCH's
red «копейка» С 001 МН (Valera digs it out), 2.8 another mound, 5.6 the empty spot with the stool «МЕСТО ЗАНЯТО» under Zina's
ground-floor window. Snow over a car is a heightfield (mound()) so the red paint pokes through as the cover drops.
The entrance «ПОДЪЕЗД 3» is at x = −9.5, the kiosk «ШАУРМА 24 ЧАСА» at the right, the tractor «КОММУНАЛЬЩИК» is a dynamic mesh."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

FZ = -9.0                                          # facade plane
CAR_F = -4.55                                      # front bumper z of the parked cars
CAR_L = 4.05
XS = dict(stranger=-5.6, valera=-2.8, semen=0.0, other=2.8, empty=5.6)
ZW = (5.0, 6.2, 1.15, 2.45)                        # Zina's window hole x0, x1, y0, y1
ZINA = (5.6, 0.45, -9.42)                          # Zina stands inside (floor of the flat is at the plinth height)
SNOW, SNOW_SH = (226, 232, 244), (196, 206, 226)
RED, RED2, CHROME, TYRE = (196, 38, 42), (176, 30, 36), (214, 218, 224), (34, 32, 34)
ORANGE = (236, 124, 34)


# ------------------------------------------------------------------ textures
def _panel():
    """a grey-beige panel 3 × 2.8 m with seams and a tile chip pattern"""
    im = Image.new('RGB', (64, 60), (196, 190, 176)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(3)
    for _ in range(90):
        x, y = rng.integers(2, 62), rng.integers(2, 58)
        c = int(rng.integers(176, 206)); d.point((x, y), fill=(c, c - 4, c - 16))
    d.rectangle([0, 0, 63, 1], fill=(120, 116, 110)); d.rectangle([0, 0, 1, 59], fill=(120, 116, 110))
    d.line([(0, 3), (63, 3)], fill=(220, 216, 204))
    for x in (20, 21): d.line([(x, 40), (x + 6, 59)], fill=(170, 160, 146))          # a rust streak
    return np.array(im)


def _window(lit, kind=0, garland=False):
    """a window: white PVC or old wooden frame, glass (sky reflection or a warm lit room), curtains"""
    im = Image.new('RGB', (30, 36), (240, 240, 236) if kind % 2 == 0 else (150, 110, 70)); d = ImageDraw.Draw(im)
    glass = (250, 214, 140) if lit else (120, 150, 190)
    d.rectangle([2, 2, 27, 33], fill=glass)
    if not lit:
        for k in range(3): d.line([(4 + k * 6, 30), (14 + k * 6, 4)], fill=(170, 196, 226))
    else:
        d.rectangle([2, 2, 8, 33], fill=(200, 80, 80) if kind % 3 == 0 else (90, 140, 90))
        d.rectangle([21, 2, 27, 33], fill=(200, 80, 80) if kind % 3 == 0 else (90, 140, 90))
        d.rectangle([10, 24, 19, 33], fill=(110, 160, 80))                           # a plant on the sill
    fr = (240, 240, 236) if kind % 2 == 0 else (150, 110, 70)
    d.rectangle([14, 2, 15, 33], fill=fr); d.rectangle([2, 12, 14, 13], fill=fr)
    if garland:
        for i in range(7): d.point((3 + i * 4, 4 + (i % 2)), fill=((255, 80, 80), (255, 230, 90), (90, 200, 255))[i % 3])
    d.rectangle([0, 34, 29, 35], fill=(230, 230, 226))                               # the sill
    return L.rgba(im)


def _door():
    im = Image.new('RGB', (24, 44), (110, 64, 40)); d = ImageDraw.Draw(im)
    d.rectangle([1, 1, 22, 42], outline=(70, 40, 26))
    d.rectangle([4, 20, 19, 40], outline=(80, 46, 30))
    d.rectangle([17, 14, 20, 18], fill=(60, 60, 64))                                   # the intercom
    for i in range(6): d.point((18, 15 + i % 3), fill=(200, 200, 200))
    return L.rgba(im)


def _carpet():
    im = Image.new('RGB', (40, 28), (150, 30, 40)); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 37, 25], outline=(230, 190, 100))
    d.rectangle([6, 6, 33, 21], outline=(40, 60, 120))
    for i in range(4): d.polygon([(20, 7 + i), (30 - i * 2, 14), (20, 21 - i), (10 + i * 2, 14)], outline=((230, 190, 100), (40, 60, 120))[i % 2])
    return L.rgba(im)


# ------------------------------------------------------------------ snow heightfields
def heightfield(sc, x0, x1, z0, z1, hfun, step=0.2, col=SNOW, sid=None, skirt=None):
    """a snow surface y = hfun(x, z) over a rectangle (cells with all-zero corners are skipped). skirt=(z, y0): a vertical snow wall
    at the front edge z down to y0 (the pile in front of Valera's bumper)"""
    m = R.Mesh(); s = sid or sc.sid()
    nx, nz = max(1, int(round((x1 - x0) / step))), max(1, int(round((z1 - z0) / step)))
    xs, zs = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1)
    Hh = np.array([[hfun(x, z) for x in xs] for z in zs])
    for j in range(nz):
        for i in range(nx):
            h = Hh[j:j + 2, i:i + 2]
            if h.max() <= 0.01: continue
            a = (xs[i], Hh[j + 1, i], zs[j + 1]); b = (xs[i + 1], Hh[j + 1, i + 1], zs[j + 1])
            c = (xs[i + 1], Hh[j, i + 1], zs[j]); d = (xs[i], Hh[j, i], zs[j])
            m.quad(a, b, c, d, col, s)
    if skirt is not None:
        zf, y0 = skirt
        j = int(np.argmin(np.abs(zs - zf)))
        for i in range(nx):
            ha, hb = Hh[j, i], Hh[j, i + 1]
            if max(ha, hb) <= y0: continue
            m.quad((xs[i], y0, zf), (xs[i + 1], y0, zf), (xs[i + 1], max(hb, y0), zf), (xs[i], max(ha, y0), zf), SNOW_SH, s)
    return m


def _bump(x, z, cx, cz, rx, rz):
    return max(0.0, 1 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2)


def _noise(x, z, seed):
    return 0.06 * math.sin(x * 5.1 + seed) * math.cos(z * 3.7 + seed * 1.7) + 0.04 * math.sin(x * 11 + z * 7 + seed)


def car_cover(x, z, cx, seed=0.0):
    """the snow over a parked car: a car-shaped hump (body 0.95 m, cabin 1.6 m) + noise; 0 outside the footprint"""
    lx, lz = x - cx, z - CAR_F
    if abs(lx) > 1.25 or lz > 0.35 or lz < -CAR_L - 0.35: return 0.0
    ex = max(0.0, abs(lx) - 0.75) / 0.5                                  # falloff to the sides and the ends
    ez = max(0.0, lz) / 0.35 + max(0.0, -CAR_L - lz) / 0.35
    e = max(0.0, 1 - math.hypot(ex, ez))
    body = 1.0
    dz = max(0.0, abs(lz + 2.22) - 0.66); dx = max(0.0, abs(lx) - 0.55)
    cab = max(0.0, 1.62 - 1.8 * dz - 1.6 * dx)
    return max(body, cab) * e ** 0.5 + _noise(x, z, seed) * e


def mound(sc, cx, seed=0.0, dig=0.0):
    """a snow-buried car at x = cx; dig 0..1 lowers the cover (the car's own mesh pokes through)"""
    k = 1.0 - dig
    def h(x, z):
        c = car_cover(x, z, cx, seed)
        return max(0.0, c * k - 0.25 * dig * (c > 0))
    return heightfield(sc, cx - 1.3, cx + 1.3, CAR_F - CAR_L - 0.4, CAR_F + 0.4, h, sid=sc.sid())


def pile(sc, k=0.0, seed=3.0):
    """Valera's car under its own snow + what he throws on it (k 0..1 → a 2.9 m heap, wider than the car).
    The front edge stops just behind the bumper: the bumper and the plate А 017 ВК stick out of a snow wall."""
    cx = XS['valera']; zf = CAR_F - 0.03
    def h(x, z):
        if z > zf: return 0.0
        c = car_cover(x, z, cx, seed)
        b = _bump(x, z, cx + 0.15, CAR_F - 1.9, 1.9, 2.6) ** 0.7 * 1.6 * k
        b += _bump(x, z, cx - 0.4, CAR_F - 2.8, 1.3, 1.4) * 0.5 * k
        return max(c, 0.0) + b + (_noise(x, z, seed + 4) * 1.5 * k if c + b > 0 else 0)
    return heightfield(sc, cx - 2.0, cx + 2.2, CAR_F - CAR_L - 1.0, zf, h, sid=sc.sid(), skirt=(zf, 0.44))


# ------------------------------------------------------------------ the static yard
def _facade(sc):
    panel = _panel()
    H = 14.5
    holes = [ZW]
    # the facade face with Zina's window cut out: left of it, right of it, below, above
    x0, x1, y0, y1 = ZW
    for (a, b, c, d) in ((-16, x0, 0, H), (x1, 16, 0, H), (x0, x1, 0, y0), (x0, x1, y1, H)):
        R.box(sc, a, c, FZ - 0.25, b, d, FZ, (196, 190, 176), faces='FT' if d == H else 'F', tex={'F': panel}, tile={'F': (3.0, 2.8)},
              cols={'T': SNOW})
    R.box(sc, -16, 0, FZ - 0.02, 16, 0.75, FZ + 0.06, (150, 140, 130), faces='FT', cols={'T': SNOW})     # the plinth
    # Zina's flat behind the hole: wallpaper, a lamp, a carpet on the wall
    wp = L.wallpaper((214, 190, 150), (196, 166, 124), (160, 70, 70))
    R.box(sc, x0 - 0.9, 0.3, FZ - 3.0, x1 + 0.9, 3.0, FZ - 0.25, (214, 190, 150), inside=True, faces='BLRTD', tex={'B': wp, 'L': wp, 'R': wp},
          tile=(0.9, 0.9), cols={'D': (140, 96, 60), 'T': (236, 232, 220)})
    R.decal(sc, (ZW[0] + 0.6, 1.95, FZ - 2.99), (0, 0, 1), 1.6, 1.0, _carpet())
    R.box(sc, x0 + 0.35, 2.55, FZ - 1.6, x1 - 0.35, 2.7, FZ - 1.3, (250, 230, 160))
    sc.lights.append(((ZINA[0], 2.4, FZ - 1.2), (1.0, 0.82, 0.55), 3.2, 1.0))
    # window frame + mullion + the open fortochka (upper left pane swung in)
    fr = (240, 240, 236)
    for (a, b, c, d) in ((x0, x0 + 0.07, y0, y1), (x1 - 0.07, x1, y0, y1), (x0, x1, y0, y0 + 0.07), (x0, x1, y1 - 0.07, y1),
                         ((x0 + x1) / 2 - 0.03, (x0 + x1) / 2 + 0.03, y0, y1), (x0, (x0 + x1) / 2, y0 + 0.8, y0 + 0.86)):
        R.box(sc, a, c, FZ - 0.2, b, d, FZ - 0.12, fr)
    R.box(sc, x0 - 0.05, y0 - 0.06, FZ - 0.25, x1 + 0.05, y0, FZ + 0.18, (230, 230, 226), cols={'T': SNOW})   # the outer sill + snow
    gl = np.zeros((8, 8, 4), np.uint8); gl[...] = (150, 186, 220, 120)
    R.decal(sc, ((x0 + x1) / 2 + 0.3, (y0 + y1) / 2, FZ - 0.16), (0, 0, 1), 0.55, y1 - y0 - 0.1, gl)                 # right pane closed
    R.decal(sc, (x0 + 0.3, y0 + 0.4, FZ - 0.16), (0, 0, 1), 0.52, 0.7, gl)                                           # lower-left pane
    # all the other windows: 5 floors × 10 bays, some lit, some with a garland; balconies on floors 2-5
    rng = np.random.default_rng(7)
    for fl in range(5):
        y = 1.2 + fl * 2.8
        for i, x in enumerate(np.arange(-14.5, 15.0, 3.0)):
            if fl == 0 and abs(x - (x0 + x1) / 2) < 1.6: continue
            if fl == 0 and abs(x + 9.5) < 1.6: continue                                                         # the entrance
            lit = rng.random() < 0.35
            R.decal(sc, (x, y + 0.65, FZ + 0.005), (0, 0, 1), 1.15, 1.35, _window(lit, int(rng.integers(0, 6)), rng.random() < 0.3))
            if fl >= 1 and i % 3 == 1:
                R.box(sc, x - 1.3, y - 0.35, FZ, x + 1.3, y - 0.22, FZ + 1.0, (170, 166, 158), cols={'T': SNOW})        # slab
                R.box(sc, x - 1.3, y - 0.22, FZ + 0.92, x + 1.3, y + 0.75, FZ + 1.0, (150, 160, 170) if fl % 2 else (196, 160, 120),
                      faces='FLRT', cols={'T': SNOW})
                if fl == 1: R.box(sc, x + 0.6, y + 0.75, FZ + 0.5, x + 0.68, y + 1.9, FZ + 0.58, (60, 120, 200))       # skis
                if fl == 2: R.box(sc, x - 1.0, y + 0.75, FZ + 0.7, x - 0.6, y + 1.05, FZ + 0.9, (230, 230, 230))       # a satellite dish
    R.box(sc, -16, H, FZ - 12, 16, H + 0.4, FZ, (120, 116, 110), cols={'T': SNOW})                                   # the roof
    for x in (-12, -3, 8):                                                                                           # icicles at the roof
        for k in range(6): R.box(sc, x + k * 0.3, H - 0.25 - 0.1 * (k % 3), FZ + 0.0, x + k * 0.3 + 0.05, H, FZ + 0.05, (200, 226, 250))


def _entrance(sc):
    ex = -9.5
    R.box(sc, ex - 1.2, 0, FZ - 0.2, ex + 1.2, 2.5, FZ + 0.02, (176, 170, 160), faces='F')
    R.decal(sc, (ex, 1.05, FZ + 0.03), (0, 0, 1), 1.0, 2.0, _door())
    R.box(sc, ex - 1.4, 2.5, FZ, ex + 1.4, 2.62, FZ + 1.4, (130, 126, 120), cols={'T': SNOW})                      # the canopy
    R.box(sc, ex - 1.4, 2.62, FZ, ex + 1.4, 2.9, FZ + 1.4, SNOW)                                                    # snow on it
    for k in range(9):
        R.box(sc, ex - 1.3 + k * 0.32, 2.5 - 0.12 - 0.18 * ((k * 7) % 3), FZ + 1.33, ex - 1.27 + k * 0.32, 2.5, FZ + 1.37, (200, 226, 250))
    R.decal(sc, (ex, 3.15, FZ + 0.03), (0, 0, 1), 1.5, 0.4, L.plate(75, 20, ['ПОДЪЕЗД 3', 'КВ. 37–54'], bg=(40, 70, 140),
                                                                   colors=[(250, 250, 250), (250, 230, 120)], weights=[1, 0.6], border=L.INK, pad=1.2))
    R.decal(sc, (ex - 0.25, 1.35, FZ + 0.04), (0, 0, 1), 0.42, 0.55, L.plate(42, 55, ['УБОРКА', 'СНЕГА', 'ПО ГРАФИКУ', '(график', 'утерян)'],
                                                                         bg=(250, 248, 240), colors=[L.INK, L.INK, L.INK, L.RED, L.RED],
                                                                         border=(150, 140, 120), pad=1.5, tilt=-3))
    R.decal(sc, (ex + 0.95, 1.6, FZ + 0.03), (0, 0, 1), 0.5, 0.36, L.plate(50, 36, ['ОСТОРОЖНО!', 'СОСУЛЬКИ'], bg=(255, 236, 120),
                                                                         colors=[L.RED, L.INK], border=L.INK, pad=1.5))
    # the bench by the entrance with a snow cushion, and the tyre flowerbed with a swan
    R.box(sc, ex + 1.7, 0.42, FZ + 0.6, ex + 3.3, 0.48, FZ + 1.0, (90, 140, 80), cols={'T': SNOW})
    R.box(sc, ex + 1.7, 0.48, FZ + 0.6, ex + 3.3, 0.62, FZ + 1.0, SNOW)
    for x in (ex + 1.8, ex + 3.1): R.box(sc, x, 0, FZ + 0.65, x + 0.08, 0.42, FZ + 0.95, (60, 60, 64))
    tx, tz = ex + 2.4, FZ + 3.2
    for k, c in enumerate(((240, 90, 90), (250, 220, 80), (90, 170, 240))):
        a = k * 2.1
        R.box(sc, tx + 0.9 * math.cos(a) - 0.3, 0, tz + 0.9 * math.sin(a) - 0.3, tx + 0.9 * math.cos(a) + 0.3, 0.3, tz + 0.9 * math.sin(a) + 0.3,
              c, cols={'T': SNOW})
    R.box(sc, tx - 0.35, 0.2, tz - 0.2, tx + 0.35, 0.55, tz + 0.2, (250, 250, 250))                                   # the swan
    R.box(sc, tx + 0.2, 0.55, tz - 0.06, tx + 0.3, 1.0, tz + 0.06, (250, 250, 250))
    R.box(sc, tx + 0.2, 0.95, tz - 0.06, tx + 0.45, 1.05, tz + 0.06, (250, 250, 250))
    R.box(sc, tx + 0.45, 0.97, tz - 0.03, tx + 0.55, 1.02, tz + 0.03, (240, 140, 40))


def _yard(sc):
    snow = L.tex('snow_ice', 128, 48, tint=(1.0, 1.02, 1.06))
    R.box(sc, -40, -0.2, -30, 40, 0.0, 40, SNOW, faces='T', tex={'T': snow}, tile={'T': (2.5, 2.5)})
    # the trampled path along the cars and the dug trench where Valera stands
    R.box(sc, -12, 0.0, CAR_F + 0.5, 12, 0.012, CAR_F + 2.2, (200, 206, 220))
    # the stool «МЕСТО ЗАНЯТО» on the empty spot + the hand-painted «НЕ ПАРКОВАТЬСЯ — ПРОКОЛЮ» under Zina's window
    sx, sz = XS['empty'], CAR_F - 1.2
    R.box(sc, sx - 0.22, 0.45, sz - 0.22, sx + 0.22, 0.5, sz + 0.22, (150, 100, 60), cols={'T': SNOW})
    for dx in (-0.2, 0.16):
        for dz in (-0.2, 0.16): R.box(sc, sx + dx, 0, sz + dz, sx + dx + 0.04, 0.45, sz + dz + 0.04, (110, 70, 40))
    R.decal(sc, (sx, 0.3, sz + 0.23), (0, 0, 1), 0.42, 0.24, L.plate(42, 24, ['МЕСТО', 'ЗАНЯТО'], bg=(250, 248, 240), colors=[L.RED, L.RED],
                                                                     border=L.INK, pad=1.2, hand=True))
    R.decal(sc, (sx, 0.42, FZ + 0.07), (0, 0, 1), 1.4, 0.5, L.plate(98, 35, ['НЕ ПАРКОВАТЬСЯ!', 'ПРОКОЛЮ'], bg=(250, 248, 240),
                                                                      colors=[L.INK, L.RED], border=None, pad=1.5, hand=True, tilt=-2))
    for k in range(3):                                                                                              # tyres for «the spot»
        R.box(sc, sx + 0.7, k * 0.2, sz - 0.3, sx + 1.3, k * 0.2 + 0.18, sz + 0.3, TYRE, cols={'T': (60, 58, 60) if k < 2 else SNOW})
    # the kiosk «ШАУРМА 24 ЧАСА» — closed
    kx, kz = 9.6, -3.6
    R.box(sc, kx - 1.3, 0, kz - 1.0, kx + 1.3, 2.4, kz + 1.0, (60, 130, 90), cols={'T': SNOW})
    R.box(sc, kx - 1.4, 2.4, kz - 1.1, kx + 1.4, 2.65, kz + 1.1, SNOW)
    R.decal(sc, (kx, 2.12, kz + 1.01), (0, 0, 1), 2.4, 0.5, L.plate(120, 25, ['ШАУРМА 24 ЧАСА'], bg=(250, 220, 60), colors=[L.RED],
                                                                     border=L.INK, pad=1.2))
    R.box(sc, kx - 1.0, 0.9, kz + 0.98, kx + 1.0, 1.85, kz + 1.0, (150, 140, 120))                                  # the shutter
    for k in range(6): R.box(sc, kx - 1.0, 0.95 + k * 0.15, kz + 1.0, kx + 1.0, 0.97 + k * 0.15, kz + 1.02, (120, 110, 96))
    R.decal(sc, (kx, 1.38, kz + 1.03), (0, 0, 1), 0.9, 0.36, L.plate(60, 24, ['ЗАКРЫТО'], bg=(250, 248, 240), colors=[L.RED], border=L.RED,
                                                                      pad=1.2, tilt=4))
    R.decal(sc, (kx - 0.75, 0.5, kz + 1.03), (0, 0, 1), 0.5, 0.32, L.plate(50, 32, ['ЛАВАШ', 'КОНЧИЛСЯ'], bg=(255, 236, 120),
                                                                            colors=[L.INK, L.INK], border=L.INK, pad=1.2, tilt=-3))
    # the playground behind the camera side: carpet rack with a carpet, a snowman with a bucket, a horizontal bar, birches, a lamp post
    R.box(sc, -6.2, 0, 4.0, -6.12, 1.9, 4.08, (70, 90, 110)); R.box(sc, -3.4, 0, 4.0, -3.32, 1.9, 4.08, (70, 90, 110))
    R.box(sc, -6.2, 1.82, 4.0, -3.32, 1.9, 4.08, (70, 90, 110))
    R.decal(sc, (-4.76, 1.2, 4.02), (0, 0, -1), 2.6, 1.3, _carpet())
    R.decal(sc, (-4.76, 1.2, 4.06), (0, 0, 1), 2.6, 1.3, _carpet())
    for (x, z) in ((7.5, 3.0),):
        R.box(sc, x - 0.45, 0, z - 0.45, x + 0.45, 0.8, z + 0.45, (240, 244, 252))
        R.box(sc, x - 0.32, 0.8, z - 0.32, x + 0.32, 1.35, z + 0.32, (240, 244, 252))
        R.box(sc, x - 0.22, 1.35, z - 0.22, x + 0.22, 1.75, z + 0.22, (240, 244, 252))
        R.box(sc, x - 0.2, 1.75, z - 0.2, x + 0.2, 1.98, z + 0.2, (120, 130, 140))                                   # the bucket
        R.box(sc, x - 0.03, 1.5, z + 0.22, x + 0.03, 1.56, z + 0.42, (240, 140, 40))                                  # carrot
        for dx in (-0.1, 0.1): R.box(sc, x + dx - 0.03, 1.62, z + 0.22, x + dx + 0.03, 1.68, z + 0.24, (30, 30, 30))
    for (x, z) in ((-12.5, -1.0), (12.8, 1.5), (-14, 6.0), (13.5, -6.5)):
        R.box(sc, x, 0, z, x + 0.22, 6.0, z + 0.22, (236, 234, 228))
        for k in range(5): R.box(sc, x + 0.05, 0.6 + k * 1.1, z + 0.21, x + 0.17, 0.7 + k * 1.1, z + 0.23, (40, 40, 40))
        R.box(sc, x - 1.3, 4.2, z - 1.0, x + 1.5, 6.8, z + 1.2, (120, 104, 96), cols={'T': SNOW})
    R.box(sc, 11.0, 0, -6.0, 11.12, 5.0, -5.88, (70, 74, 84))                                                         # lamp post
    R.box(sc, 10.4, 4.9, -6.05, 11.06, 5.0, -5.83, (70, 74, 84)); R.box(sc, 10.3, 4.75, -6.1, 10.6, 4.9, -5.8, (250, 240, 200))
    R.decal(sc, (11.07, 1.7, -5.94), (1, 0, 0), 0.4, 0.5, L.plate(40, 50, ['ПРОДАМ', 'ГАРАЖ', '8-917-...'], bg=(250, 248, 240),
                                                                        colors=[L.INK, L.RED, L.BLUE], border=(150, 140, 120), pad=1.2, tilt=3))
    # snowbanks along the far edge of the trampled path (the tractor's work), the opposite block far behind
    for i in range(12):
        x = -13 + i * 2.3
        if abs(x) < 2.0: continue                                                                                   # the exit of the dug spot
        R.box(sc, x - 0.8, 0, CAR_F + 2.8, x + 0.9, 0.35 + 0.12 * (i % 3), CAR_F + 3.6, SNOW)
    R.box(sc, -0.95, 0.0, CAR_F - CAR_L - 0.1, 0.95, 0.006, CAR_F + 0.1, (112, 112, 118))                         # the dry asphalt under Semenych's car
    R.box(sc, -30, 0, 22, 30, 15, 26, (170, 160, 150), faces='B', cols={'B': (170, 160, 150)})


def build(mode='day'):
    sky = (176, 196, 222)
    sc = R.Scene(sky=sky)
    sc.fog = (np.array((196, 206, 224), np.float32), 18.0, 55.0)
    _facade(sc); _entrance(sc); _yard(sc)
    sc.amb, sc.diff = 0.5, 0.42
    sc.sun = np.array([-0.4, 0.75, 0.55]); sc.sun /= np.linalg.norm(sc.sun)
    # the static mounds: the stranger's and the «other» car never move
    sc.add(mound(sc, XS['stranger'], seed=1.0)); sc.add(mound(sc, XS['other'], seed=2.0))
    return sc


# ------------------------------------------------------------------ dynamic: the cars, the mounds, the tractor
_CAR = {}


def _car_mesh(plate_txt, col=RED):
    sc = R.Scene()
    f, r = 0.0, -CAR_L
    ws = -1.35
    R.box(sc, -0.8, 0.24, ws, 0.8, 0.82, f, col)                                                      # engine section
    R.box(sc, -0.8, 0.24, r, 0.8, 0.82, ws, col)
    R.box(sc, -0.84, 0.3, f - 0.02, 0.84, 0.42, f + 0.1, CHROME)                                       # bumpers
    R.box(sc, -0.84, 0.3, r - 0.1, 0.84, 0.42, r + 0.02, CHROME)
    R.box(sc, -0.5, 0.5, f, 0.5, 0.74, f + 0.02, (60, 64, 70))                                         # grille
    for x in (-0.62, -0.42, 0.42, 0.62): R.box(sc, x - 0.08, 0.54, f, x + 0.08, 0.7, f + 0.04, (250, 246, 210))
    for x in (-0.65, 0.65): R.box(sc, x - 0.12, 0.55, r - 0.03, x + 0.12, 0.7, r, (220, 40, 40))
    R.decal(sc, (0.0, 0.36, f + 0.11), (0, 0, 1), 0.52, 0.11, L.plate(52, 11, [plate_txt], bg=(250, 250, 250), colors=[L.INK],
                                                                       border=L.INK, pad=0.8))
    for z in (-0.65, -3.15):
        for s in (-1, 1):
            x0 = 0.74 if s > 0 else -0.86
            R.box(sc, x0, 0.0, z - 0.3, x0 + 0.12, 0.58, z + 0.3, TYRE)
            xc = x0 + 0.12 if s > 0 else x0
            R.box(sc, xc - 0.01, 0.17, z - 0.11, xc + 0.01, 0.41, z + 0.11, CHROME)
    R.box(sc, -0.72, 1.36, -2.85, 0.72, 1.42, -1.6, col)                                             # roof + pillars
    for (za, zb_) in ((-1.6, -1.5), (-2.25, -2.19), (-2.95, -2.85)):
        for s in (-1, 1):
            x0 = 0.68 if s > 0 else -0.74
            R.box(sc, x0, 0.82, za, x0 + 0.06, 1.36, zb_, col)
    gl = np.zeros((8, 8, 4), np.uint8); gl[...] = (150, 190, 230, 150)
    R.decal(sc, (0.0, 1.1, -1.52), (0, 0.45, 0.9), 1.36, 0.6, gl)                                      # windscreen
    R.box(sc, -0.7, 0.82, -1.6, 0.7, 1.0, -1.45, (50, 46, 44))                                         # dashboard
    R.box(sc, -0.5, 0.95, -1.7, -0.3, 1.15, -1.66, (30, 30, 30))                                       # steering wheel (left-hand drive)
    for x0 in (-0.6, 0.12):
        R.box(sc, x0, 0.82, -2.35, x0 + 0.48, 1.15, -2.0, (150, 100, 70))
        R.box(sc, x0, 1.15, -2.38, x0 + 0.48, 1.3, -2.3, (150, 100, 70))
    R.box(sc, -0.6, 0.82, -2.9, 0.6, 1.1, -2.55, (150, 100, 70))
    R.box(sc, 0.5, 1.42, -2.9, 0.52, 1.9, -2.88, (40, 40, 40))                                         # the aerial
    return L.merge(None, sc)


def car(who, dz=0.0, dx=0.0):
    """who = 'valera' | 'semen' — the car at its spot, moved by (dx, dz)"""
    if who not in _CAR:
        _CAR[who] = _car_mesh('А 017 ВК' if who == 'valera' else 'С 001 МН')
    return (_CAR[who], (XS[who] + dx, 0.0, CAR_F + dz))


_MOUND = {}


def dyn_mound(who, k):
    """semen: dig k 0..1 (cached in 12 steps); valera: the pile growth k 0..1"""
    q = round(k * 12) / 12
    key = (who, q)
    if key not in _MOUND:
        sc = R.Scene()
        if who == 'semen': m = mound(sc, XS['semen'], seed=5.0, dig=q)
        else: m = pile(sc, q)
        _MOUND[key] = m
    return (_MOUND[key], (0, 0, 0))


def tractor(x, z, lift=0.0, load=0.0):
    """the yard tractor «КОММУНАЛЬЩИК» heading to −x: orange body, big rear wheels, a cab, a front bucket (lift 0..1; load = snow in it)"""
    key = ('tr', round(lift * 8), round(load * 4))
    if key not in _MOUND:
        sc = R.Scene()
        R.box(sc, -1.1, 0.55, -0.6, 0.9, 1.25, 0.6, ORANGE, cols={'T': (220, 110, 30)})                          # hood + body
        R.box(sc, 0.2, 1.25, -0.65, 1.25, 2.55, 0.65, ORANGE)                                                     # the cab
        gl = np.zeros((8, 8, 4), np.uint8); gl[...] = (160, 200, 236, 200)
        for zz, n in ((0.66, (0, 0, 1)), (-0.66, (0, 0, -1))): R.decal(sc, (0.72, 1.95, zz), n, 0.85, 0.85, gl)
        R.decal(sc, (0.19, 1.95, 0.0), (-1, 0, 0), 1.1, 0.75, gl)
        R.box(sc, 0.15, 2.55, -0.7, 1.3, 2.65, 0.7, (40, 40, 40), cols={'T': SNOW})
        R.box(sc, 0.65, 2.65, -0.1, 0.8, 2.8, 0.1, (250, 170, 40))                                                # the beacon
        for s in (-1, 1):
            R.box(sc, 0.4, 0.0, s * 0.62 - 0.22, 1.4, 1.2, s * 0.62 + 0.22, TYRE, cols={'F': (40, 40, 44)})          # rear wheels
            R.box(sc, 0.75, 0.45, s * 0.85 - 0.02, 1.05, 0.75, s * 0.85 + 0.02, (250, 190, 60))
            R.box(sc, -1.0, 0.0, s * 0.55 - 0.14, -0.4, 0.6, s * 0.55 + 0.14, TYRE)                                 # front wheels
        R.box(sc, 1.25, 1.1, -0.06, 1.3, 2.1, 0.06, (40, 40, 40))                                                 # exhaust... at the back
        R.box(sc, -1.0, 1.25, -0.25, -0.9, 1.75, -0.15, (60, 60, 60))                                             # the exhaust pipe
        for zz, n in ((0.61, (0, 0, 1)), (-0.61, (0, 0, -1))):
            R.decal(sc, (-0.1, 0.95, zz), n, 1.7, 0.36, L.plate(85, 18, ['КОММУНАЛЬЩИК'], bg=ORANGE, colors=[(250, 250, 250)],
                                                                    border=None, pad=1))
        by = 0.1 + lift * 1.9; bx = -1.65 - lift * 0.25                                                            # the bucket on arms
        R.box(sc, -1.2, 0.7, -0.55, bx + 0.2, by + 0.3, -0.45, (90, 90, 96)); R.box(sc, -1.2, 0.7, 0.45, bx + 0.2, by + 0.3, 0.55, (90, 90, 96))
        R.box(sc, bx - 0.45, by, -0.95, bx + 0.25, by + 0.12, 0.95, (130, 134, 140))
        R.box(sc, bx + 0.15, by, -0.95, bx + 0.27, by + 0.75, 0.95, (130, 134, 140))
        if load > 0: R.box(sc, bx - 0.35, by + 0.12, -0.85, bx + 0.15, by + 0.12 + 0.6 * load, 0.85, SNOW)
        _MOUND[key] = L.merge(None, sc)
    return (_MOUND[key], (x, 0.0, z))
