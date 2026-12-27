"""Set for «ПЕРЕДАЙТЕ ЗА ПРОЕЗД!»: inside the minibus «ГАЗЕЛЬ-ЛЮКС» №13 on a blizzard evening. Metres, y up, the windscreen at z = 0,
the back door at z = −4.7; the cabin x −0.95…0.95, floor y 0, ceiling 1.85. Kolyan drives at the front left. Passenger rows face
forward (+z): a double seat on the left (x −0.85…−0.1), a single on the right (x 0.3…0.85), the aisle between. Row z (seat front):
Zina row 1 (left, z −1.5), Lyuba row 2 (left, −2.3), Gena row 3 (left, −3.1), Valera on the back bench (−3.9, middle-left), the cat on
the single seat of row 3 (right). Outside the windows a scrolling blizzard street (windows(phase)) or the depot of identical minibuses."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L

W0, W1, HT, BACK = -0.95, 0.95, 1.85, -4.7
ROWS = dict(zina=-1.5, lyuba=-2.3, gena=-3.1, valera=-3.9)
SEAT_Y = 0.46
SEATS = dict(zina=(-0.5, SEAT_Y, -1.75), lyuba=(-0.5, SEAT_Y, -2.55), gena=(-0.5, SEAT_Y, -3.35), valera=(0.05, SEAT_Y, -4.2),
             cat=(0.58, SEAT_Y, -3.3), kolyan=(-0.48, SEAT_Y, -0.75))
WIN_Y = (0.95, 1.55)
FABRIC = (150, 40, 50)
CHROME = (206, 210, 220)


def _fabric():
    im = Image.new('RGB', (32, 32), (130, 36, 46)); d = ImageDraw.Draw(im)
    for i in range(0, 32, 8):
        d.line([(i, 0), (i + 8, 32)], fill=(160, 56, 66)); d.line([(i + 4, 0), (i - 4, 32)], fill=(96, 26, 36))
    for i in range(4, 32, 8): d.point((i, i), fill=(220, 180, 80))
    return np.array(im)


def _street(depot=False):
    """the view outside: a blizzard street with lamps and lit windows, or the depot full of identical yellow minibuses"""
    im = Image.new('RGB', (128, 32), (40, 50, 84) if not depot else (120, 130, 150)); d = ImageDraw.Draw(im)
    rng = np.random.default_rng(2 if not depot else 5)
    if not depot:
        for x in range(0, 128, 24):                                                       # panel blocks with lit windows
            h = int(rng.integers(8, 20)); d.rectangle([x, 32 - h - 6, x + 20, 26], fill=(70, 76, 104))
            for wy in range(32 - h - 4, 24, 4):
                for wx in range(x + 2, x + 19, 4):
                    if rng.random() < 0.5: d.rectangle([wx, wy, wx + 1, wy + 1], fill=(255, 214, 130))
        for x in range(10, 128, 32):                                                      # street lamps
            d.line([(x, 8), (x, 26)], fill=(30, 30, 40)); d.ellipse([x - 3, 5, x + 3, 10], fill=(255, 236, 170))
        d.rectangle([0, 26, 127, 31], fill=(214, 222, 236))                               # snowbank
        for _ in range(120): d.point((int(rng.integers(0, 128)), int(rng.integers(0, 32))), fill=(236, 242, 255))
    else:
        d.rectangle([0, 0, 127, 12], fill=(150, 160, 180))
        for x in range(0, 128, 16):                                                       # a row of yellow minibuses
            d.rectangle([x + 1, 12, x + 14, 26], fill=(240, 196, 40)); d.rectangle([x + 3, 14, x + 12, 19], fill=(90, 120, 160))
            d.rectangle([x + 2, 26, x + 5, 28], fill=(30, 30, 30)); d.rectangle([x + 10, 26, x + 13, 28], fill=(30, 30, 30))
            d.text((x + 5, 20), '13', fill=(30, 30, 30))
        d.rectangle([0, 28, 127, 31], fill=(214, 222, 236))
    return L.rgba(im)


def _road():
    im = Image.new('RGB', (32, 64), (196, 204, 222)); d = ImageDraw.Draw(im)
    for y in range(0, 64, 16): d.rectangle([15, y, 16, y + 7], fill=(240, 220, 120))
    rng = np.random.default_rng(3)
    for _ in range(60): d.point((int(rng.integers(0, 32)), int(rng.integers(0, 64))), fill=(240, 244, 255))
    return L.rgba(im)


def _curtain():
    im = Image.new('RGBA', (24, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 23, 33], fill=(180, 40, 60, 255))
    for x in range(0, 24, 4): d.line([(x, 0), (x, 33)], fill=(150, 26, 44, 255))
    for x in range(1, 24, 3): d.line([(x, 34), (x, 39)], fill=(240, 200, 80, 255))       # the fringe
    return np.array(im)


def build(mode='ride'):
    sc = R.Scene(sky=(30, 36, 60))
    sc.fog = (np.array((40, 46, 70), np.float32), 9.0, 30.0)
    fab = _fabric()
    lino = L.noise_tex((70, 70, 76), 8, 64, 4)
    wall = L.noise_tex((214, 210, 196), 5, 64, 5)
    # the shell: floor, ceiling, back wall; side walls below and above the window band
    R.box(sc, W0, 0, BACK, W1, HT, 0.2, (214, 210, 196), inside=True, faces='BDT', tex={'D': lino}, tile={'D': (1.0, 1.0)},
          cols={'T': (226, 222, 210), 'B': (200, 196, 182)})
    for x0, x1, face in ((W0 - 0.05, W0, 'R'), (W1, W1 + 0.05, 'L')):
        R.box(sc, x0, 0, BACK, x1, WIN_Y[0], 0.2, (200, 196, 182), faces=face, tex={face: wall}, tile=(1, 1))
        R.box(sc, x0, WIN_Y[1], BACK, x1, HT, 0.2, (200, 196, 182), faces=face, tex={face: wall}, tile=(1, 1))
        for z in np.arange(-0.3, BACK, -1.1):                                             # window pillars
            R.box(sc, x0, WIN_Y[0], z - 0.08, x1, WIN_Y[1], z, (200, 196, 182), faces=face)
    # the dashboard + windscreen frame + mirror with the dangling stuff
    R.box(sc, W0, 0, -0.25, W1, 0.95, 0.2, (40, 40, 46), cols={'T': (56, 56, 62)})
    R.box(sc, W0, HT - 0.3, -0.05, W1, HT, 0.2, (60, 60, 66))
    R.box(sc, -0.75, 0.95, -0.35, -0.25, 1.4, -0.3, (30, 30, 34))                          # steering wheel (a disc seen edge-on)
    R.box(sc, -0.06, 1.45, -0.18, 0.06, 1.55, -0.12, (40, 40, 44))                        # the mirror
    R.box(sc, -0.003, 1.2, -0.16, 0.003, 1.45, -0.14, (30, 30, 30))
    R.box(sc, -0.06, 1.08, -0.16, 0.06, 1.22, -0.15, (40, 160, 70))                        # the pine air freshener
    for k in range(8):                                                                     # tinsel along the windscreen top
        c = ((230, 200, 60), (220, 60, 80), (90, 200, 230))[k % 3]
        R.box(sc, W0 + k * 0.24, HT - 0.36 - 0.04 * (k % 2), -0.06, W0 + k * 0.24 + 0.2, HT - 0.3, -0.02, c)
    R.box(sc, 0.3, 0.95, -0.2, 0.42, 1.03, -0.08, (230, 190, 80)); R.box(sc, 0.32, 1.03, -0.16, 0.4, 1.12, -0.1, (230, 190, 80))   # nodding dog
    R.box(sc, -0.2, 0.95, -0.3, 0.1, 1.0, -0.15, (150, 150, 156))                          # the coin tray
    # driver's partition and seat
    R.box(sc, W0, 0, -1.05, 0.0, 1.25, -1.0, (190, 186, 174), cols={'F': (170, 166, 156)})
    R.box(sc, -0.78, 0, -0.95, -0.18, SEAT_Y, -0.45, (40, 40, 44)); R.box(sc, -0.78, SEAT_Y, -0.98, -0.18, 1.2, -0.9, (40, 40, 44))
    # passenger rows: seat cushion + back, fabric
    for who, z in ROWS.items():
        if who == 'valera':
            R.box(sc, W0, 0, z - 0.6, W1, SEAT_Y, z, FABRIC, tex={'T': fab}, tile=(0.5, 0.5))
            R.box(sc, W0, 0, BACK, W1, 1.25, z - 0.55, FABRIC, tex={'F': fab}, tile=(0.5, 0.5))
            continue
        for x0, x1 in ((-0.88, -0.1), (0.28, 0.88)):
            R.box(sc, x0, 0, z - 0.55, x1, SEAT_Y, z, FABRIC, tex={'T': fab}, tile=(0.5, 0.5))
            R.box(sc, x0, SEAT_Y, z - 0.6, x1, 1.15, z - 0.5, FABRIC, tex={'F': fab, 'B': fab}, tile=(0.5, 0.5))
            R.box(sc, x0, 1.15, z - 0.6, x1, 1.22, z - 0.5, (60, 60, 66))
    for x in (-0.12, 0.3):                                                                 # ceiling handrails
        R.box(sc, x - 0.015, HT - 0.14, BACK, x + 0.015, HT - 0.11, -1.0, CHROME)
    for z in ():
        R.box(sc, 0.3, 0, z, 0.33, HT, z + 0.03, (240, 200, 40))                           # yellow poles
    # curtains with fringe at every window
    cur = _curtain()
    for z in np.arange(-0.6, BACK + 0.4, -1.1):
        R.decal(sc, (W0 + 0.02, 1.32, z), (1, 0, 0), 0.24, 0.42, cur)
        R.decal(sc, (W1 - 0.02, 1.32, z), (-1, 0, 0), 0.24, 0.42, cur)
    # the signs
    R.decal(sc, (-0.45, 1.33, -1.04), (0, 0, -1), 0.8, 0.42, L.plate(80, 42, ['ДЕНЬГИ ПЕРЕДАЁМ,', 'А НЕ КИДАЕМ!'], bg=(250, 236, 120),
                                                                      colors=[L.INK, L.RED], border=L.INK, pad=1.5))
    R.decal(sc, (-0.45, 1.65, -1.04), (0, 0, -1), 0.8, 0.22, L.plate(80, 22, ['ПРОЕЗД 45 РУБ.'], bg=(250, 248, 240), colors=[L.BLUE],
                                                                      border=L.INK, pad=1))
    R.decal(sc, (0.0, HT - 0.005, -2.0), (0, -1, 0), 0.9, 0.3, L.plate(90, 30, ['ХЛОПНЕШЬ ДВЕРЬЮ —', 'ПОЕДЕШЬ ПЕШКОМ'], bg=(250, 248, 240),
                                                                        colors=[L.RED, L.INK], border=L.RED, pad=1.2), up=(0, 0, -1))
    R.decal(sc, (W1 - 0.01, 1.72, -1.6), (-1, 0, 0), 0.7, 0.24, L.plate(70, 24, ['ОСТАНОВКА', 'ПО ТРЕБОВАНИЮ'], bg=(40, 70, 140),
                                                                        colors=[(250, 250, 250), (250, 230, 120)], border=L.INK, pad=1.2))
    R.decal(sc, (W0 + 0.01, 1.72, -2.6), (1, 0, 0), 0.8, 0.24, L.plate(80, 24, ['НЕ КУРИТЬ!', 'НЕ ЛУЗГАТЬ!'], bg=(255, 236, 120),
                                                                        colors=[L.RED, L.INK], border=L.INK, pad=1.2))
    R.decal(sc, (W0 + 0.01, 0.65, -1.4), (1, 0, 0), 0.5, 0.3, L.plate(50, 30, ['МЕСТО', 'ДЛЯ СУМОК'], bg=(250, 248, 240),
                                                                       colors=[L.INK, L.INK], border=(140, 130, 120), pad=1.2, tilt=-4))
    R.decal(sc, (0.0, 1.55, BACK + 0.01), (0, 0, 1), 0.9, 0.24, L.plate(90, 24, ['ГАЗЕЛЬ-ЛЮКС № 13'], bg=(240, 196, 40), colors=[L.INK],
                                                                      border=L.INK, pad=1.2))
    R.decal(sc, (0.6, 1.25, BACK + 0.01), (0, 0, 1), 0.5, 0.3, L.plate(50, 30, ['ВЫХОД', 'ЧЕРЕЗ', 'ПЕРЕДНЮЮ'], bg=(250, 248, 240),
                                                                       colors=[L.INK, L.INK, L.RED], border=L.INK, pad=1.2))
    # the lights: cold ceiling strips, the dashboard glow
    for z in (-1.4, -2.8, -4.0): sc.lights.append(((0.0, HT - 0.1, z), (0.9, 0.95, 1.0), 2.4, 0.9))
    sc.lights.append(((-0.3, 1.0, -0.3), (1.0, 0.7, 0.4), 1.4, 0.8))
    sc.amb, sc.diff = 0.5, 0.35
    sc.sun = np.array([0.2, 0.9, 0.3]); sc.sun /= np.linalg.norm(sc.sun)
    return sc


_ST = {}


def windows(phase=0.0, depot=False):
    """the outside: textured quads just beyond the side windows and the windscreen, uv scrolled by `phase` (metres travelled)"""
    key = (round(phase * 8) / 8 if not depot else 0, depot)
    if key in _ST: return (_ST[key], (0, 0, 0))
    if 'tex' not in _ST: _ST['tex'] = (_street(False), _street(True), _road())
    st, dp, rd = _ST['tex']
    tx = dp if depot else st
    m = R.Mesh(); s = 990
    q1 = m.quad

    def dq(a, b, c, d, col, sid, tex, uv):                                                   # double-sided
        q1(a, b, c, d, col, sid, tex, uv); q1(a, d, c, b, col, sid, tex, (uv[0], uv[3], uv[2], uv[1]))
    m.quad = dq
    u0 = (key[0] / 6.0) % 1.0
    L_ = BACK - 0.2
    rep = (0.2 - L_) / 6.0
    # left side (seen from inside: normal +x), right side (normal −x)
    m.quad((W0 - 0.3, 0.6, L_), (W0 - 0.3, 0.6, 0.2), (W0 - 0.3, 2.0, 0.2), (W0 - 0.3, 2.0, L_), (255, 255, 255), s, tx,
           uv=((u0 + rep, 1), (u0, 1), (u0, 0), (u0 + rep, 0)))
    m.quad((W1 + 0.3, 0.6, 0.2), (W1 + 0.3, 0.6, L_), (W1 + 0.3, 2.0, L_), (W1 + 0.3, 2.0, 0.2), (255, 255, 255), s + 1, tx,
           uv=((u0, 1), (u0 + rep, 1), (u0 + rep, 0), (u0, 0)))
    # the road ahead through the windscreen
    v0 = 0.0 if depot else (key[0] / 3.0) % 1.0
    m.quad((-3, 0.9, 0.6), (3, 0.9, 0.6), (3, 0.9, 12), (-3, 0.9, 12), (255, 255, 255), s + 2, dp if depot else rd,
           uv=((0, 1 + v0), (1, 1 + v0), (1, v0), (0, v0)))
    m.quad((-6, 0.9, 12), (6, 0.9, 12), (6, 5, 12), (-6, 5, 12), (255, 255, 255), s + 3, dp if depot else st, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    del m.quad
    _ST[key] = m
    return (m, (0, 0, 0))


_PL = {}


def card(key, lines, center, w, h, normal=(0, 0, 1), bg=(250, 248, 240), colors=None, border=(40, 34, 30), tilt=0.0, up=(0, 1, 0)):
    """a hand-held card / paper / banknote as a dynamic decal at `center`"""
    k = (key, tuple(round(c, 3) for c in center), tuple(round(c, 3) for c in normal), round(tilt, 1))
    if k in _PL: return (_PL[k], (0, 0, 0))
    if (key, 'img') not in _PL:
        _PL[(key, 'img')] = L.plate(int(w * 100 * max(1.0, 0.6 / w)), int(h * 100 * max(1.0, 0.6 / w)), lines, bg=bg, colors=colors, border=border, pad=1.2, tilt=tilt)
    sc = R.Scene()
    R.decal(sc, center, normal, w, h, _PL[(key, 'img')], up=up)
    m = L.merge(None, sc)
    if len(_PL) > 400: _PL.clear()
    _PL[k] = m
    return (m, (0, 0, 0))
