"""Set for «Тёща на пороге»: Valera's hallway (z 0…2.4, open front = the camera side) and the stair landing behind the front door
(z −2.6…0). The front door is in the wall z = 0 at x −0.45…0.45, hinged left, opens into the hallway."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
import r3d as R
from props import set3d_lib as L

DOOR = (-0.45, 0.45, 0.0, 2.05)                  # x0, x1, z, h
GDOOR = (1.3, 2.2)                                # Gena's door on the landing back wall
WALLP = L.wallpaper()
PARQ = L.parquet()


def build(lit=True):
    sc = R.Scene(sky=(20, 18, 24))
    sc.fog = (np.array((34, 30, 38), np.float32), 9.0, 20.0)
    H = 2.6
    green = L.tex('wall_podezd', 128, 64); tiles = L.tex('floor_tiles', 96, 40); leather = L.tex('door_leather', 64, 32)
    # ---- hallway
    R.box(sc, -1.6, 0, 0.1, 1.6, H, 2.6, (220, 200, 160), inside=True, faces='LRTD', tex={'L': WALLP, 'R': WALLP, 'D': PARQ},
          cols={'T': (230, 226, 214)}, tile={'L': (0.5, 0.5), 'R': (0.5, 0.5), 'D': (0.6, 0.6)})
    for (a, b, y0, y1) in ((-1.6, DOOR[0], 0, H), (DOOR[1], 1.6, 0, H), (DOOR[0], DOOR[1], DOOR[3], H)):    # front-door wall, both sides
        R.box(sc, a, y0, -0.0, b, y1, 0.1, (200, 190, 170), faces='F', tex={'F': WALLP}, tile={'F': (0.5, 0.5)})
        R.box(sc, a, y0, -0.0, b, y1, 0.1, (200, 190, 170), faces='B', tex={'B': green}, tile={'B': (1.6, H)} if y0 == 0 else None)
    for (a, b, y0, y1) in ((DOOR[0] - 0.08, DOOR[0], 0, DOOR[3] + 0.08), (DOOR[1], DOOR[1] + 0.08, 0, DOOR[3] + 0.08),
                           (DOOR[0] - 0.08, DOOR[1] + 0.08, DOOR[3], DOOR[3] + 0.08)):
        R.box(sc, a, y0, -0.02, b, y1, 0.12, (240, 236, 226))
    R.box(sc, -0.45, 0.0, 0.1, 0.45, 0.01, 0.9, (150, 40, 40))                                     # runner rug
    R.box(sc, 0.9, 0, 0.15, 1.55, 0.35, 0.5, (130, 90, 60))                                         # shoe shelf
    for i in range(3): R.box(sc, 0.95 + i * 0.2, 0.35, 0.2, 1.1 + i * 0.2, 0.45, 0.45, ((60, 50, 40), (120, 40, 40), (40, 60, 110))[i])
    R.box(sc, -1.55, 1.75, 0.2, -1.5, 1.8, 1.1, (90, 60, 40))                                       # coat hooks
    for i, c in enumerate(((70, 80, 70), (110, 60, 50), (60, 60, 90))):
        R.box(sc, -1.55, 0.95, 0.3 + i * 0.28, -1.38, 1.75, 0.5 + i * 0.28, c)
    R.decal(sc, (1.6, 1.5, 1.3), (-1, 0, 0), 0.6, 0.9, L.rgba(np.full((40, 26, 3), (200, 220, 235), np.uint8)))   # mirror
    R.decal(sc, (1.6, 1.5, 1.3), (-1, 0, 0), 0.66, 0.96, L.rgba(np.full((4, 4, 3), (120, 90, 60), np.uint8)), off=0.005)
    R.decal(sc, (-1.6, 1.65, 1.6), (1, 0, 0), 0.45, 0.55, L.plate(45, 55, ['ДЕКАБРЬ', '7', 'ПН'], bg=(250, 246, 236),
                                                                      colors=[L.RED, L.INK, L.BLUE], weights=[0.5, 1, 0.4], border=(150, 130, 110), pad=2))
    R.decal(sc, (0.95, 1.55, 0.1), (0, 0, 1), 0.7, 0.32, L.plate(70, 32, ['ГОСТЕЙ', 'НЕ ЖДЁМ'], bg=(255, 236, 120), colors=[L.RED, L.INK],
                                                                       border=L.INK, pad=2, tilt=-3))
    R.box(sc, -0.2, H - 0.05, 1.0, 0.2, H - 0.01, 1.3, (255, 240, 200) if lit else (90, 86, 80))
    # ---- landing
    R.box(sc, -2.4, 0, -2.6, 2.4, H, 0.0, (200, 200, 190), inside=True, faces='BLRTD', tex={'B': green, 'L': green, 'R': green, 'D': tiles},
          cols={'T': (210, 210, 200)}, tile={'B': (1.6, H), 'L': (1.6, H), 'R': (1.6, H), 'D': (0.9, 0.9)})
    R.decal(sc, ((GDOOR[0] + GDOOR[1]) / 2, 1.02, -2.6), (0, 0, 1), GDOOR[1] - GDOOR[0], 2.04, leather if leather is not None else
            L.rgba(np.full((8, 8, 3), (120, 70, 50), np.uint8)))
    R.decal(sc, ((GDOOR[0] + GDOOR[1]) / 2, 2.25, -2.6), (0, 0, 1), 0.25, 0.18, L.plate(25, 18, ['24'], bg=(220, 200, 120), colors=[L.INK],
                                                                                         border=L.INK, pad=1))
    R.decal(sc, (-1.3, 1.6, -2.6), (0, 0, 1), 0.9, 0.7, L.rgba(np.full((10, 10, 3), (60, 80, 110), np.uint8)))     # window
    R.decal(sc, (-0.8, 1.2, -0.01), (0, 0, -1), 0.6, 0.35, L.plate(60, 35, ['ЛИФТ НЕ', 'РАБОТАЕТ'], bg=(244, 238, 220), colors=[L.RED, L.INK],
                                                                           border=(120, 110, 90), pad=2, tilt=4))
    R.decal(sc, (0.95, 1.4, -0.01), (0, 0, -1), 0.5, 0.25, L.plate(50, 25, ['№ 23', 'ВАЛЕРА'], bg=(220, 200, 120), colors=[L.INK, L.BLUE],
                                                                          border=L.INK, pad=1.5))
    R.decal(sc, (2.4, 1.3, -1.6), (-1, 0, 0), 0.5, 0.8, L.plate(50, 80, ['ЩИТОК', '⚡'], bg=(90, 110, 120), colors=[(250, 230, 100), (250, 230, 100)],
                                                                     border=L.INK, pad=2))
    R.box(sc, -2.3, 0, -2.0, -1.6, 0.2, -0.3, (150, 120, 100))                                     # stairs down (left)
    R.box(sc, -2.3, 0, -2.0, -1.6, 0.4, -0.65, (150, 120, 100))
    R.box(sc, -0.2, H - 0.05, -1.4, 0.2, H - 0.01, -1.1, (255, 240, 200))
    sc.lights.append(((0, 2.4, -1.3), (1.0, 0.86, 0.6), 5.0, 1.0))
    if lit:
        sc.lights.append(((0, 2.4, 1.2), (1.0, 0.85, 0.6), 5.0, 1.0)); sc.amb = 0.55
    else:
        sc.lights.append(((0, 0.15, 0.3), (1.0, 0.8, 0.5), 1.4, 0.8)); sc.amb = 0.2; sc.diff = 0.25
    return sc


def door(ang, leather=None):
    lt = L.tex('door_leather', 64, 32)
    return [(L.swing_door(DOOR[0], DOOR[1], 0.05, DOOR[3], ang, lt, (120, 70, 50), 'left'), (0, 0, 0))]
