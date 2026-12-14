"""Set for «Здесь рыбы нет»: a winter night on the ice. In the dark (lit=False) only a lantern, the ice hole and snowdrifts are seen —
it looks like a lake. With the floodlights on (lit=True) it is the city rink «СНЕЖИНКА»: boards with ads, light poles, loudspeakers,
garland, the director's booth (Nina at the window). Metres, y up; the hole is at the origin, the rink is x −13…13, z −8…8."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
import r3d as R
from props import set3d_lib as L

HOLE = (0.55, 0.0, 0.35)
BOOTH = (-8.0, -8.6)                              # booth centre x, z (its front face z = BOOTH[1] + 1.0)
POLES = [(-11.5, -7.4), (11.5, -7.4), (-11.5, 7.4), (11.5, 7.4), (0.0, -8.6)]
ADS = [('ПРОКАТ', 'КОНЬКОВ 300'), ('ЛЁД', 'НЕ ГРЫЗТЬ'), ('КАТОК', '«СНЕЖИНКА»'), ('ГОРЯЧИЙ', 'ЧАЙ 50'), ('РЫБАЛКА', 'ЗАПРЕЩЕНА'),
       ('ПО ЧАСОВОЙ', 'СТРЕЛКЕ!'), ('КЛЮШКИ', 'НЕ ДАЁМ'), ('ДИСКОТЕКА', 'В 19:00')]
AD_COL = [(255, 236, 120), (120, 200, 255), (255, 140, 190), (255, 190, 110), (160, 240, 160)]


def build(lit=True):
    sc = R.Scene(sky=(40, 56, 110) if lit else (10, 14, 34))
    sc.fog = (np.array((60, 76, 130) if lit else (8, 12, 30), np.float32), 14.0 if lit else 3.5, 60.0 if lit else 11.0)
    ice = L.tex('snow_ice', 128, 48)
    R.box(sc, -40, -0.2, -40, 40, 0.0, 40, (200, 225, 245), faces='T', tex={'T': ice}, tile={'T': (2.5, 2.5)})
    R.box(sc, HOLE[0] - 0.22, 0.0, HOLE[2] - 0.22, HOLE[0] + 0.22, 0.012, HOLE[2] + 0.22, (14, 30, 46))       # the hole
    for dx, dz in ((-0.3, 0), (0.3, 0), (0, -0.3), (0, 0.3)):                                                    # chips around it
        R.box(sc, HOLE[0] + dx - 0.1, 0, HOLE[2] + dz - 0.1, HOLE[0] + dx + 0.1, 0.05, HOLE[2] + dz + 0.1, (236, 246, 255))
    R.box(sc, -0.35, 0, -0.2, 0.15, 0.42, 0.25, (60, 110, 170), cols={'T': (230, 230, 230)})                      # fishing box-stool
    R.box(sc, 0.9, 0, -0.45, 1.05, 0.35, -0.3, (200, 40, 40), cols={'T': (60, 60, 60)})                           # thermos
    rng = np.random.default_rng(4)
    for i in range(9):                                                                                         # snowdrifts
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(3.0, 6.5)
        x, z = r * math.cos(a), r * math.sin(a) * 0.8
        w = rng.uniform(0.6, 1.3)
        R.box(sc, x - w, 0, z - w * 0.6, x + w, rng.uniform(0.25, 0.6), z + w * 0.6, (232, 240, 252))
    # ---- the rink (visible once lit; fog hides it in the dark)
    wood = (210, 60, 60)
    for x0, x1, z0, z1 in ((-13, 13, -8.1, -8.0), (-13, 13, 8.0, 8.1), (-13.1, -13, -8, 8), (13, 13.1, -8, 8)):
        R.box(sc, x0, 0, z0, x1, 1.0, z1, wood, cols={'T': (240, 240, 240)})
    for i, (a, b) in enumerate(ADS):
        x = -11 + i * 3.1
        R.decal(sc, (x, 0.55, -7.98), (0, 0, 1), 2.6, 0.75, L.plate(104, 30, [a, b], bg=AD_COL[i % 5], colors=[L.RED, L.INK],
                                                                           border=L.INK, pad=2))
    for i, (a, b) in enumerate(ADS[::-1][:4]):
        R.decal(sc, (-13 + 0.02, 0.55, -5 + i * 3.3), (1, 0, 0), 2.6, 0.75, L.plate(104, 30, [a, b], bg=AD_COL[(i + 2) % 5],
                                                                                   colors=[L.BLUE, L.INK], border=L.INK, pad=2))
    for x, z in POLES:                                                                                         # light poles + horns
        R.cylinder(sc, x, z, 0.09, 0, 7.5, (90, 96, 110))
        R.box(sc, x - 0.6, 7.3, z - 0.25, x + 0.6, 7.8, z + 0.25, (60, 60, 70), cols={'F': (255, 250, 220) if lit else (40, 40, 50),
                                                                                       'B': (255, 250, 220) if lit else (40, 40, 50)})
        R.box(sc, x - 0.25, 6.2, z - 0.2, x + 0.25, 6.6, z + 0.2, (200, 200, 190), cols={'F': (30, 30, 30)})        # loudspeaker
        if lit: sc.lights.append(((x, 7.0, z), (1.0, 0.97, 0.9), 22.0, 1.3))
    bx, bz = BOOTH                                                                                             # director's booth
    R.box(sc, bx - 1.4, 0, bz - 1.0, bx + 1.4, 2.6, bz + 1.0, (90, 140, 190), cols={'T': (240, 244, 250)})
    R.box(sc, bx - 1.5, 2.6, bz - 1.1, bx + 1.5, 2.75, bz + 1.1, (240, 244, 250))
    R.decal(sc, (bx, 1.55, bz + 1.0), (0, 0, 1), 1.9, 0.95, L.rgba(np.full((8, 8, 3), (255, 226, 150) if lit else (60, 60, 80), np.uint8)))
    R.box(sc, bx - 1.35, 2.75, bz + 0.9, bx + 1.35, 3.3, bz + 0.98, (250, 246, 236))
    R.decal(sc, (bx, 3.02, bz + 0.99), (0, 0, 1), 2.4, 0.42, L.plate(96, 17, ['ДИРЕКТОР КАТКА'], bg=(250, 246, 236), colors=[L.RED],
                                                                     border=L.INK, pad=1))
    R.decal(sc, (bx + 1.2, 0.7, bz + 1.0), (0, 0, 1), 0.5, 0.5, L.plate(30, 30, ['ШТРАФ', '2000'], bg=(255, 236, 120),
                                                                        colors=[L.RED, L.INK], border=L.INK, pad=1))
    R.box(sc, -12, 0, 9.5, 12, 4, 10, (60, 70, 100))                                                            # dark houses behind
    for i in range(14):
        R.decal(sc, (-11 + i * 1.7, 2.4 + 0.9 * (i % 2), 9.49), (0, 0, -1), 0.5, 0.6,
                L.rgba(np.full((4, 4, 3), (255, 220, 140) if i % 3 else (120, 140, 200), np.uint8)))
    if lit:
        sc.amb, sc.diff = 0.62, 0.5
    else:
        sc.amb, sc.diff = 0.16, 0.2
        sc.lights.append(((HOLE[0] + 0.5, 0.5, HOLE[2] - 0.2), (1.0, 0.78, 0.45), 3.2, 1.4))        # the camping lantern
    return sc


def lantern(on=True):
    sc = R.Scene()
    R.box(sc, 1.0, 0, 0.05, 1.18, 0.32, 0.23, (255, 210, 120) if on else (90, 80, 60))
    R.box(sc, 0.98, 0.32, 0.03, 1.2, 0.36, 0.25, (40, 40, 40))
    return (L.merge(None, sc), (0, 0, 0))


def drill(spin=0.0, depth=0.0):
    """ice auger in the hole: shaft + crank; spin in turns"""
    sc = R.Scene()
    x, z = HOLE[0], HOLE[2]
    R.box(sc, x - 0.025, -depth, z - 0.025, x + 0.025, 1.05 - depth, z + 0.025, (150, 156, 170))
    a = spin * 2 * math.pi
    cx, cz = 0.22 * math.cos(a), 0.22 * math.sin(a)
    R.box(sc, x + min(0, cx) - 0.02, 0.98 - depth, z + min(0, cz) - 0.02, x + max(0, cx) + 0.02, 1.02 - depth, z + max(0, cz) + 0.02, (200, 40, 40))
    R.box(sc, x + cx - 0.03, 0.98 - depth, z + cz - 0.03, x + cx + 0.03, 1.12 - depth, z + cz + 0.03, (40, 40, 40))
    return (L.merge(None, sc), (0, 0, 0))


def rod(t=0.0, catch=0.0):
    """the cat's tiny rod: a stick from the cat's paws over the hole; the line pulls out a paper ticket (catch 0..1)"""
    sc = R.Scene()
    x, z = HOLE[0], HOLE[2]
    R.box(sc, x + 0.32, 0.25, z + 0.18, x + 0.36, 0.29, z + 0.22, (120, 80, 40))
    R.box(sc, x + 0.0, 0.28 + 0.12 * catch, z + 0.0, x + 0.34, 0.3 + 0.12 * catch, z + 0.03, (120, 80, 40))
    R.box(sc, x - 0.004, 0.0 + 0.3 * catch, z - 0.004, x + 0.004, 0.3 + 0.12 * catch, z + 0.004, (240, 240, 240))
    m = L.merge(None, sc)
    out = [(m, (0, 0, 0))]
    return out
