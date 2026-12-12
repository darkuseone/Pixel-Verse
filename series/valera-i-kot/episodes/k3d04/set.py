"""Set for «Плацкарт»: an open-plan sleeper car along x. The bay: window wall z = −1.5, table under the window, lower bunks
(h 0.45) and upper bunks (h 1.55) at x = ±0.9 running along z −1.5…0.3; the aisle z 0.3…1.15; side bunks + side table
z 1.15…1.8; ceiling 2.35. Night: blue window with running lights, warm reading lamps. Metres, y up."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
import r3d as R
from props import set3d_lib as L

HC = 2.35
LOW, UP = 0.45, 1.55
BUNK_X = (-0.9, 0.9)


def build(night=True):
    sc = R.Scene(sky=(20, 24, 44))
    sc.fog = (np.array((40, 40, 60), np.float32), 9.0, 22.0)
    panel = L.tex('train_panel', 128, 48)
    R.box(sc, -6, 0, -1.5, 6, HC, 1.8, (200, 196, 170), inside=True, faces='BTD', cols={'T': (214, 210, 196), 'D': (120, 100, 80)},
          tex={'B': panel}, tile={'B': (1.6, HC)})
    R.box(sc, -6, 0, 1.8, 6, HC, 1.9, (200, 196, 170), faces='B', tex={'B': panel}, tile={'B': (1.6, HC)})
    R.box(sc, -6, 0, 0.6, 6, 0.01, 0.95, (140, 40, 50))                                                    # aisle runner
    for bx in (-2.85, -1.25, 1.25, 2.85):                                                                  # bay partitions
        R.box(sc, bx - 0.03, 0, -1.5, bx + 0.03, HC, 0.3, (186, 176, 150))
    for k in (-1, 0, 1):
        ox = k * 3.2
        for sx in BUNK_X:
            x = ox + sx
            for h in (LOW, UP):
                R.box(sc, x - 0.32, h - 0.12, -1.5, x + 0.32, h, 0.3, (60, 90, 70), cols={'T': (90, 130, 100)})
            R.box(sc, x - 0.3, UP + 0.4, -1.5, x + 0.3, UP + 0.46, 0.3, (170, 160, 140))                     # luggage shelf
        R.box(sc, ox - 0.5, 0.72, -1.5, ox + 0.5, 0.76, -1.0, (200, 170, 120))                              # bay table
        R.box(sc, ox - 0.04, 0, -1.3, ox + 0.04, 0.72, -1.2, (120, 120, 120))
        R.decal(sc, (ox, 1.35, -1.49), (0, 0, 1), 1.1, 0.7, L.rgba(np.full((8, 8, 3), (24, 34, 70), np.uint8)))   # window
        R.box(sc, ox - 0.95, 0.45, 1.15, ox + 0.95, 0.57, 1.8, (60, 90, 70), cols={'T': (90, 130, 100)})        # side bunk
        R.box(sc, ox - 0.95, 1.55, 1.15, ox + 0.95, 1.67, 1.8, (60, 90, 70), cols={'T': (90, 130, 100)})
    # table still life
    R.box(sc, -0.3, 0.76, -1.45, -0.05, 0.86, -1.2, (230, 230, 236), cols={'T': (210, 160, 80)})            # chicken in foil
    for i, x in enumerate((0.05, 0.18)):
        R.cylinder(sc, x, -1.3, 0.035, 0.76, 0.9, (200, 170, 80))                                           # glasses in holders
        R.cylinder(sc, x, -1.3, 0.03, 0.9, 0.92, (110, 60, 30))
    for i in range(3): R.box(sc, 0.25 + i * 0.06, 0.76, -1.15, 0.3 + i * 0.06, 0.82, -1.1, (250, 246, 236))   # eggs
    R.box(sc, -0.45, 0.76, -1.15, -0.35, 0.8, -1.05, (90, 160, 70))                                         # cucumbers
    sg = lambda c, n, w, h, lines, bg, cols, tilt=0: R.decal(sc, c, n, w, h, L.plate(int(w * 100), int(h * 100), lines, bg=bg, colors=cols,
                                                                                    border=L.INK, pad=2, tilt=tilt))
    sg((0.0, 2.0, -1.49), (0, 0, 1), 0.7, 0.3, ['НЕ КУРИТЬ'], (250, 246, 236), [L.RED])
    sg((-1.22, 1.15, -0.6), (1, 0, 0), 0.5, 0.32, ['МЕСТА', '9 — 12'], (250, 246, 236), [L.INK, L.BLUE])
    sg((1.22, 1.2, -0.6), (-1, 0, 0), 0.5, 0.32, ['КИПЯТОК', 'ДО 23:00'], (255, 236, 120), [L.RED, L.INK])
    sg((-2.0, 1.95, 1.79), (0, 0, -1), 0.9, 0.35, ['БЕЛЬЁ — 90 ₽'], (250, 246, 236), [L.BLUE])
    sg((2.2, 1.95, 1.79), (0, 0, -1), 0.9, 0.35, ['СТОП-КРАН'], (220, 40, 40), [(255, 255, 255)])
    for x in (-1.6, 0.0, 1.6):
        R.box(sc, x - 0.25, HC - 0.04, 0.5, x + 0.25, HC - 0.01, 0.8, (255, 240, 200))
        sc.lights.append(((x, HC - 0.2, 0.6), (1.0, 0.86, 0.6), 3.5, 0.8 if night else 1.0))
    sc.amb, sc.diff = (0.42, 0.45) if night else (0.65, 0.5)
    return sc


def cart(x):
    return cart_at(x, 0.65)


def cart_at(x, z0):
    """the conductor's tea cart in the aisle (front face at z0, 0.35 deep)"""
    sc = R.Scene()
    R.box(sc, x - 0.35, 0.1, z0, x + 0.35, 0.95, z0 + 0.3, (170, 40, 50), cols={'T': (220, 220, 220)})
    for i in range(3): R.box(sc, x - 0.28 + i * 0.2, 0.95, z0 + 0.05, x - 0.14 + i * 0.2, 1.08, z0 + 0.15, (200, 170, 80))
    R.box(sc, x - 0.3, 0.95, z0 + 0.17, x + 0.25, 1.15, z0 + 0.28, (250, 250, 250))                          # linen stack
    return (L.merge(None, sc), (0, 0, 0))
