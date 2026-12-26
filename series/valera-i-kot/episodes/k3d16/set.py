"""Set for «СОБРАНИЕ ЖИЛЬЦОВ» (k3d16, week 3, three.js world). Metres, y up. The k3d15 yard by DAY (same block, entrance «ПОДЪЕЗД 3»,
intercom, bench, kiosk) + the meeting: Nina Petrovna's table with the red cloth in front of the entrance (TABLE), the flip chart with the
tariff graph «+40%», the ballot box (a pot «УРНА»), the banner «ОБЩЕЕ СОБРАНИЕ СОБСТВЕННИКОВ», two rows of chairs facing the table."""
import sys, pathlib, math, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L
import w3kit as W
from w3kit import INK, RED, BLUE, PAPER, emit, prism, frustum, wall, sign

_spec = importlib.util.spec_from_file_location('set15', HERE.parent / 'k3d15' / 'set.py')
S15 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S15)
S07 = S15.S07

FZ, SNOW = S15.FZ, S15.SNOW
TABLE = (-6.6, -4.6, -7.55, -6.85, 0.75)            # x0, x1, z0, z1, top
NINA = (-5.6, 0.75, -7.3)                           # Nina's desk-line point (behind the table)
ROW1, ROW2 = -5.3, -4.3                             # chair rows (z of the seat centre); people face −z (the table)
SEATS = dict(zina=(-7.0, ROW1), valera=(-5.9, ROW1), lyuba=(-4.8, ROW1), raisa=(-6.45, ROW2), gena=(-5.2, ROW2), cat=(-4.3, ROW2))
CHART = (-3.95, -7.3)


def _chart():
    """the flip chart: «ТАРИФ» bars climbing, the red arrow, «+40%»"""
    k = 4
    im = Image.new('RGBA', (60 * k, 80 * k), (250, 250, 246, 255)); d = ImageDraw.Draw(im)
    from props import rusigns as RS
    f, f2, f3 = RS._font(22), RS._font(12), RS._font(30)
    d.text((30 * k - f.getlength('ТАРИФЫ') / 2, 14), 'ТАРИФЫ', font=f, fill=(30, 40, 90))
    d.line([(26, 80 * k - 50), (60 * k - 16, 80 * k - 50)], fill=(30, 30, 34), width=4)
    d.line([(26, 70), (26, 80 * k - 50)], fill=(30, 30, 34), width=4)
    for i, (h, lab) in enumerate(((40, '2024'), (70, '2025'), (190, '2026'))):
        x = 50 + i * 62
        d.rectangle([x, 80 * k - 52 - h, x + 40, 80 * k - 52], fill=((90, 150, 220), (90, 150, 220), (220, 60, 50))[i], outline=(30, 30, 34), width=3)
        d.text((x + 20 - f2.getlength(lab) / 2, 80 * k - 42), lab, font=f2, fill=(30, 30, 34))
    d.line([(60, 230), (190, 100)], fill=(220, 40, 40), width=8)
    d.polygon([(200, 88), (172, 98), (192, 120)], fill=(220, 40, 40))
    d.text((60 * k - 10 - f3.getlength('+40%'), 60), '+40%', font=f3, fill=(220, 40, 40))
    return np.array(im)


def _chair(sc, x, z, col=(70, 120, 180)):
    """a folding chair, back toward +z (the sitter faces −z, the table)"""
    R.box(sc, x - 0.22, 0.42, z - 0.22, x + 0.22, 0.47, z + 0.22, col, cols={'T': SNOW})
    for dx in (-0.19, 0.17):
        for dz in (-0.19, 0.17): R.box(sc, x + dx, 0, z + dz, x + dx + 0.03, 0.42, z + dz + 0.03, (60, 60, 64))
    for dx in (-0.21, 0.18): R.box(sc, x + dx, 0.47, z + 0.2, x + dx + 0.03, 0.9, z + 0.23, (60, 60, 64))
    R.box(sc, x - 0.22, 0.8, z + 0.2, x + 0.22, 0.9, z + 0.23, col)                                              # a thin back rail


def _yard(sc):
    """the k3d15 yard by day, minus the snowbanks and the lamp post that stood where the chairs are"""
    snow = L.tex('snow_ice', 128, 48, tint=(1.0, 1.02, 1.06))
    R.box(sc, -40, -0.2, -30, 27, 0.0, 40, SNOW, faces='T', tex={'T': snow}, tile={'T': (2.5, 2.5)})
    R.box(sc, -12, 0.0, FZ + 1.6, 4, 0.012, FZ + 2.8, (200, 206, 220))                                              # trampled path
    for i in range(4):                                                                                              # snowbanks, pushed aside
        x = -17 + i * 1.9
        R.box(sc, x - 0.8, 0, FZ + 3.2, x + 0.9, 0.3 + 0.1 * (i % 3), FZ + 4.0, SNOW)
    for (x, z) in ((-12.5, -1.0), (-14, 6.0), (1.5, -1.5), (-2.0, 3.5)):                                            # birches
        R.box(sc, x, 0, z, x + 0.22, 6.0, z + 0.22, (236, 234, 228))
        for k in range(5): R.box(sc, x + 0.05, 0.6 + k * 1.1, z + 0.21, x + 0.17, 0.7 + k * 1.1, z + 0.23, (40, 40, 40))
        R.box(sc, x - 1.3, 4.2, z - 1.0, x + 1.5, 6.8, z + 1.2, (120, 104, 96), cols={'T': SNOW})
    lx, lz = -2.4, -7.6                                                                                             # the lamp post, moved aside
    R.box(sc, lx, 0, lz, lx + 0.12, 5.0, lz + 0.12, (70, 74, 84))
    sign(sc, (lx + 0.13, 1.7, lz + 0.06), (1, 0, 0), 0.4, 0.5, ['ВСКРЫТИЕ', 'ЗАМКОВ', '24/7'], colors=[INK, RED, BLUE], border=(150, 140, 120),
         tilt=3)
    # the block across the yard (light by day): a long panel wall with window rows
    R.box(sc, -30, 0, 22, 30, 15, 26, (196, 192, 184), faces='B', cols={'B': (196, 192, 184)})
    for fl in range(5):
        for i in range(20):
            x = -28 + i * 2.9
            R.box(sc, x, 1.2 + fl * 2.8, 21.96, x + 1.3, 2.6 + fl * 2.8, 22.0, (110, 140, 176))


def _meeting(sc):
    x0, x1, z0, z1, ty = TABLE
    R.box(sc, x0, ty - 0.04, z0, x1, ty, z1, (200, 40, 40), cols={'T': (210, 50, 50)})                           # red cloth
    R.box(sc, x0 + 0.02, ty - 0.5, z1 - 0.02, x1 - 0.02, ty - 0.04, z1, (190, 36, 36))
    for x in (x0 + 0.1, x1 - 0.14):
        for z in (z0 + 0.1, z1 - 0.14): R.box(sc, x, 0, z, x + 0.05, ty - 0.04, z + 0.05, (110, 70, 44))
    # the urn: a pot with a slot «УРНА», papers, the stamp, a jug of water, the bell
    frustum(sc, x1 - 0.35, (z0 + z1) / 2, ty, 0.16, ty + 0.26, 0.17, (200, 206, 214), n=14)
    R.box(sc, x1 - 0.52, ty + 0.26, (z0 + z1) / 2 - 0.17, x1 - 0.18, ty + 0.28, (z0 + z1) / 2 + 0.17, (160, 166, 174))
    sign(sc, (x1 - 0.35, ty + 0.14, (z0 + z1) / 2 + 0.172), (0, 0, 1), 0.26, 0.1, ['УРНА'], bg=PAPER, colors=[RED], border=None, k=3)
    for k in range(4): R.box(sc, x0 + 0.2 + k * 0.06, ty + k * 0.01, z0 + 0.2, x0 + 0.5 + k * 0.06, ty + 0.01 + k * 0.01, z0 + 0.42, (250, 250, 246))
    frustum(sc, x0 + 0.85, z0 + 0.25, ty, 0.06, ty + 0.2, 0.05, (220, 236, 250), n=8)
    frustum(sc, x0 + 1.1, z0 + 0.45, ty, 0.05, ty + 0.06, 0.03, (230, 200, 90), n=8)
    prism(sc, (x0 + 1.1, ty + 0.06, z0 + 0.45), (x0 + 1.1, ty + 0.15, z0 + 0.45), 0.012, (60, 40, 30))
    # the flip chart on its easel, the banner on the canopy, a notice on the door
    cx, cz = CHART
    for dx in (-0.4, 0.4): prism(sc, (cx + dx, 0, cz + 0.15), (cx + dx * 0.6, 1.95, cz), 0.025, (120, 80, 50))
    prism(sc, (cx, 0, cz - 0.4), (cx, 1.8, cz), 0.025, (120, 80, 50))
    R.box(sc, cx - 0.52, 0.85, cz + 0.02, cx + 0.52, 2.05, cz + 0.06, (240, 240, 236))
    R.decal(sc, (cx, 1.45, cz + 0.065), (0, 0, 1), 0.9, 1.2, _chart(), off=0.002)
    sign(sc, (S15.EX, 2.8, FZ + 1.52), (0, 0, 1), 2.6, 0.32, ['ОБЩЕЕ СОБРАНИЕ СОБСТВЕННИКОВ'], bg=(250, 248, 240), colors=[RED],
         border=RED, k=2.0)
    sign(sc, (S15.EX + 0.0, 1.2, FZ + 0.13), (0, 0, 1), 0.42, 0.5, ['КВОРУМ', 'ЕСТЬ', '(НИНА П.)'], colors=[INK, INK, BLUE], border=INK, k=2.5)
    for nm, (x, z) in SEATS.items(): _chair(sc, x, z)
    _chair(sc, -7.6, ROW2); _chair(sc, -3.7, ROW1)                                                                 # two empty ones
    sign(sc, (-7.6, 0.72, ROW2 + 0.245), (0, 0, 1), 0.36, 0.14, ['ЗАНЯТО'], bg=PAPER, colors=[RED], border=None, k=3)


def build():
    sc = R.Scene(sky=(170, 192, 222))
    sc.fog = (np.array((196, 206, 224), np.float32), 18.0, 55.0)
    S07._facade(sc)
    S15._entrance(sc); _yard(sc)
    _meeting(sc)
    sc.amb, sc.diff = 0.5, 0.42
    pts = [dict(pos=[S15.EX, 2.2, FZ + 0.8], color=[1.0, 0.85, 0.6], intensity=0.8, distance=5.0),
           dict(pos=[-5.5, 3.0, -3.0], color=[1.0, 0.98, 0.95], intensity=1.2, distance=9.0)]
    g = sc.__dict__.setdefault('gl', {})
    g.update(auto_points=False, points=pts, key=dict(type='sun', color=[1.0, 0.96, 0.9], intensity=1.3, pos=[-1.5, 10, 4], target=[-5.5, 0, -6.0], size=9),
             hemi=[[0.75, 0.82, 0.95], [0.9, 0.92, 1.0], 0.75])
    return sc
