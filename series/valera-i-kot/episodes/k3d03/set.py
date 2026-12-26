"""Set for «Я только спросить»: a polyclinic corridor along x (x −6…6, z −1.1…2.4) with a row of chairs at the back wall (z = −0.8),
the door «ТЕРАПЕВТ каб. 7» in the back wall at x 1.6…2.5 and the doctor's room behind it (z −4.2…−1.1). Metres, y up."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
import r3d as R
from props import set3d_lib as L

DOOR = (1.6, 2.5)                                 # x0, x1 in the back wall z = −1.1, h 2.05
CHAIRS = [-4.4, -3.75, -3.1, -2.45, -1.8, -1.15, -0.5, 0.15, 0.8]
CZ = -0.8
DESK = (2.05, -3.2)                               # Nina's desk centre x, z (front edge z −2.85)


def build():
    sc = R.Scene(sky=(230, 236, 240))
    sc.fog = (np.array((220, 226, 230), np.float32), 18.0, 40.0)
    Hh = 2.8
    wall = L.tex('clinic_wall', 128, 48); tiles = L.tex('floor_tiles', 96, 40)
    R.box(sc, -6.5, 0, -1.1, 6.5, Hh, 2.4, (210, 220, 210), inside=True, faces='LRTD', tex={'L': wall, 'R': wall, 'D': tiles},
          cols={'T': (236, 238, 236)}, tile={'L': (1.8, Hh), 'R': (1.8, Hh), 'D': (0.8, 0.8)})
    for a, b, y0, y1 in ((-6.5, DOOR[0], 0, Hh), (DOOR[1], 6.5, 0, Hh), (DOOR[0], DOOR[1], 2.05, Hh)):
        R.box(sc, a, y0, -1.2, b, y1, -1.1, (200, 214, 200), faces='F', tex={'F': wall}, tile={'F': (1.8, Hh)} if y0 == 0 else None)
        R.box(sc, a, y0, -1.2, b, y1, -1.1, (226, 232, 236), faces='B')
    R.box(sc, -6.5, 0, 2.4, 6.5, Hh, 2.5, (200, 214, 200), faces='B', tex={'B': wall}, tile={'B': (1.8, Hh)})          # front wall
    for x0, x1, y0, y1 in ((DOOR[0] - 0.07, DOOR[0], 0, 2.12), (DOOR[1], DOOR[1] + 0.07, 0, 2.12), (DOOR[0] - 0.07, DOOR[1] + 0.07, 2.05, 2.12)):
        R.box(sc, x0, y0, -1.14, x1, y1, -1.06, (244, 244, 240))
    for x in CHAIRS: L.chair(sc, x, CZ, (60, 110, 160))
    for i, x in enumerate((-5.0, -2.0, 1.0, 4.0)):                                                                    # ceiling lamps
        R.box(sc, x - 0.6, Hh - 0.06, 0.4, x + 0.6, Hh - 0.01, 0.8, (255, 252, 236))
        sc.lights.append(((x, Hh - 0.2, 0.6), (0.95, 1.0, 1.0), 5.5, 0.8))
    sg = lambda c, w, h, lines, bg, cols, tilt=0, n=(0, 0, 1): R.decal(sc, c, n, w, h, L.plate(int(w * 100), int(h * 100), lines, bg=bg,
                                                                                               colors=cols, border=L.INK, pad=2, tilt=tilt))
    sg(((DOOR[0] + DOOR[1]) / 2, 2.4, -1.09), 0.9, 0.42, ['ТЕРАПЕВТ', 'каб. 7'], (250, 250, 250), [L.BLUE, L.INK])
    sg((DOOR[1] + 0.45, 1.5, -1.09), 0.5, 0.36, ['ПРИЁМ', 'ДО 12:00'], (255, 236, 120), [L.RED, L.INK], 3)
    sg((-0.2, 1.6, -1.09), 0.8, 0.5, ['МОЙТЕ', 'РУКИ!'], (180, 230, 255), [L.BLUE, L.RED], -2)
    sg((-2.8, 1.65, -1.09), 1.0, 0.6, ['ГРИПП', 'НЕ ДРЕМЛЕТ'], (255, 210, 200), [L.RED, L.INK])
    sg((-4.8, 1.6, -1.09), 0.9, 0.5, ['ТАЛОНОВ', 'НЕТ'], (250, 246, 236), [L.RED, L.INK], 4)
    sg((-1.6, 2.25, -1.09), 0.7, 0.28, ['ТИШИНА!'], (250, 250, 250), [L.RED])
    sg((3.9, 1.5, -1.09), 0.9, 0.5, ['БАХИЛЫ', '10 ₽'], (200, 240, 200), [L.BLUE, L.INK])
    R.box(sc, 3.6, 0, -1.05, 4.2, 1.1, -0.65, (90, 170, 120), cols={'T': (60, 60, 60)})                                # bahily machine
    sg((2.0, 1.55, 2.39), 1.2, 0.7, ['ВАШЕ ЗДОРОВЬЕ —', 'ВАШЕ ДЕЛО'], (250, 246, 236), [L.INK, L.RED], n=(0, 0, -1))
    sg((-2.0, 1.6, 2.39), 1.0, 0.55, ['ЗДЕСЬ БЫЛ', 'ГЕНА'], (240, 236, 220), [L.INK, L.BLUE], -6, n=(0, 0, -1))
    R.cylinder(sc, 5.4, -0.6, 0.22, 0, 0.45, (170, 90, 60))                                                            # ficus
    R.box(sc, 5.1, 0.45, -0.9, 5.7, 1.5, -0.3, (60, 140, 60))
    R.box(sc, -6.3, 1.8, -0.4, -6.25, 2.3, 0.1, (250, 250, 250)); R.decal(sc, (-6.24, 2.05, -0.15), (1, 0, 0), 0.4, 0.4,
                                                                            L.plate(40, 40, ['12:05'], bg=(250, 250, 250), colors=[L.RED], border=L.INK, pad=2))
    # ---- the doctor's room
    R.box(sc, 0.6, 0, -4.2, 3.6, Hh, -1.2, (236, 240, 244), inside=True, faces='BLRTD', tex={'D': tiles}, tile={'D': (0.8, 0.8)},
          cols={'B': (214, 232, 240), 'L': (214, 232, 240), 'R': (214, 232, 240), 'T': (246, 246, 246)})
    dx, dz = DESK
    R.box(sc, dx - 0.7, 0, dz - 0.35, dx + 0.7, 0.76, dz + 0.35, (150, 110, 70), cols={'T': (180, 140, 96)})
    R.box(sc, dx - 0.5, 0.76, dz - 0.1, dx - 0.1, 0.86, dz + 0.2, (250, 250, 250))                                      # papers
    R.box(sc, dx + 0.3, 0.76, dz - 0.25, dx + 0.36, 1.15, dz - 0.19, (60, 60, 60))                                      # lamp
    R.decal(sc, (dx, 1.9, -4.19), (0, 0, 1), 1.0, 0.6, L.plate(100, 60, ['НЕ ЗНАЕТЕ —', 'НЕ СПРАШИВАЙТЕ'], bg=(250, 250, 250),
                                                                    colors=[L.RED, L.INK], border=L.INK, pad=2))
    sc.lights.append(((dx, 2.5, dz + 0.5), (1.0, 0.98, 0.95), 4.0, 0.9))
    sc.amb, sc.diff = 0.6, 0.5
    return sc


def door(ang):
    return [(L.swing_door(DOOR[0], DOOR[1], -1.15, 2.05, -ang, None, (236, 236, 230), 'left'), (0, 0, 0))]
