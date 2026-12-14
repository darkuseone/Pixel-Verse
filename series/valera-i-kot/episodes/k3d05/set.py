"""Set for «Гаражный консилиум»: Valera's garage box №17 in a garage co-op (interior x −1.9…1.9, z −5.2…0, the gate open to the
camera side at z = 0), a snowy driveway outside (z 0…14, gently downhill after z 1.5) and the opposite row of garages.
The Zhiguli «копейка» is a dynamic mesh (car(dz, hood)): nose to the gate (+z), front bumper at z = FRONT + dz."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
import r3d as R
from props import set3d_lib as L

H = 2.55
GATE = (-1.35, 1.35, 2.25)                       # gate opening x0, x1, height
FRONT = -0.6                                     # car front bumper z
WB = (-1.25, -3.75)                              # wheel centres z
RED, CHROME, TYRE = (196, 38, 42), (214, 218, 224), (34, 32, 34)
SLOPE = 0.06


def ground_y(z):
    return -SLOPE * max(0.0, z - 1.5)


def build(evening=False):
    sky = (150, 178, 214) if not evening else (60, 70, 120)
    sc = R.Scene(sky=sky)
    sc.fog = (np.array(sky, np.float32), 16.0, 40.0)
    brick = L.tex('garage_brick', 128, 48)
    conc = L.noise_tex((150, 148, 144), 10, 64, 3)
    snow = L.tex('snow_ice', 128, 48, tint=(1.05, 1.05, 1.08))
    # ---- interior
    R.box(sc, -1.9, 0, -5.2, 1.9, H, 0.0, (170, 110, 90), inside=True, faces='BLRTD', tex={'B': brick, 'L': brick, 'R': brick, 'D': conc},
          cols={'T': (70, 66, 64)}, tile={'B': (1.4, 1.0), 'L': (1.4, 1.0), 'R': (1.4, 1.0), 'D': (1.0, 1.0)})
    for (a, b, y0, y1) in ((-1.9, GATE[0], 0, H), (GATE[1], 1.9, 0, H), (GATE[0], GATE[1], GATE[2], H)):     # front wall, both faces
        R.box(sc, a, y0, -0.05, b, y1, 0.12, (170, 110, 90), faces='FB', tex={'F': brick, 'B': brick}, tile={'F': (1.4, 1.0), 'B': (1.4, 1.0)})
    R.box(sc, -2.2, H, -5.4, 2.2, H + 0.12, 0.35, (90, 86, 84))                                         # roof slab, a visor over the gate
    # shelves with jars (left wall)
    for y in (0.95, 1.45, 1.95):
        R.box(sc, -1.9, y, -4.6, -1.55, y + 0.04, -2.2, (140, 100, 60))
    jars = [(70, 140, 60), (200, 60, 50), (230, 200, 90), (90, 150, 70), (210, 80, 60)]
    for i in range(14):
        y = (0.99, 1.49, 1.99)[i % 3]; z = -4.45 + (i // 3) * 0.48 + (i % 2) * 0.12
        if z > -2.3: continue
        c = jars[i % len(jars)]
        R.box(sc, -1.86, y, z, -1.7, y + 0.2, z + 0.14, c, cols={'T': (200, 170, 60)})
    # the petrol canister — the clue (red, «БЕНЗИН» label, empty)
    R.box(sc, -1.86, 0.0, -2.0, -1.55, 0.45, -1.68, (190, 40, 40), cols={'T': (150, 30, 30)})
    R.box(sc, -1.76, 0.45, -1.92, -1.66, 0.52, -1.76, (60, 60, 60))
    R.decal(sc, (-1.545, 0.25, -1.84), (1, 0, 0), 0.26, 0.2, L.plate(26, 20, ['БЕНЗИН', '2025'], bg=(250, 236, 120), colors=[L.RED, L.INK],
                                                                       weights=[1, 0.6], border=L.INK, pad=1.5))
    # tyres (right back corner) and the workbench (back wall)
    for i in range(4):
        R.box(sc, 1.2, i * 0.22, -5.0, 1.85, i * 0.22 + 0.2, -4.35, TYRE, cols={'T': (60, 58, 60)})
    R.box(sc, -1.2, 0.85, -5.2, 0.9, 0.92, -4.75, (120, 86, 56))
    for x in (-1.15, 0.8): R.box(sc, x, 0, -5.15, x + 0.06, 0.85, -4.8, (90, 64, 40))
    R.box(sc, 0.5, 0.92, -5.1, 0.7, 1.05, -4.9, (70, 90, 110))                                           # vice
    for i, c in enumerate(((200, 60, 50), (60, 110, 170), (220, 190, 60))):                              # tools on the wall
        R.box(sc, -0.9 + i * 0.35, 1.3, -5.19, -0.84 + i * 0.35, 1.65, -5.16, c)
    # lamp on a wire
    R.box(sc, -0.01, 2.05, -2.6, 0.01, H, -2.58, (30, 30, 30))
    R.box(sc, -0.07, 1.95, -2.66, 0.07, 2.07, -2.52, (255, 240, 190))
    # signs inside
    R.decal(sc, (0.0, 1.85, -5.19), (0, 0, 1), 1.1, 0.42, L.plate(110, 42, ['ГСК «ПОРШЕНЬ»', 'БОКС № 17'], bg=(40, 70, 140),
                                                                     colors=[(250, 230, 120), (250, 250, 250)], border=L.INK, pad=2))
    R.decal(sc, (1.89, 1.6, -3.0), (-1, 0, 0), 0.55, 0.7, L.plate(55, 70, ['КАЛЕНДАРЬ', '1986', 'АВТОВАЗ'], bg=(250, 246, 236),
                                                                     colors=[L.INK, L.RED, L.BLUE], weights=[0.5, 1, 0.5], border=(150, 130, 110), pad=2))
    R.decal(sc, (1.89, 1.5, -1.3), (-1, 0, 0), 0.6, 0.38, L.plate(60, 38, ['НЕ КУРИТЬ!', 'ТУТ БЕНЗИН'], bg=(255, 236, 120),
                                                                      colors=[L.RED, L.INK], border=L.INK, pad=2, tilt=-3))
    R.decal(sc, (-1.89, 2.3, -3.4), (1, 0, 0), 0.7, 0.26, L.plate(70, 26, ['СЛАВА ГАРАЖУ'], bg=(190, 40, 40), colors=[(250, 230, 120)],
                                                                      border=L.INK, pad=1.5))
    # ---- outside: snowy driveway sloping down, opposite garages
    m = R.Mesh(); sid = sc.sid()
    m.quad((-12, 0.0, 0.0), (12, 0.0, 0.0), (12, 0.0, 1.5), (-12, 0.0, 1.5), (236, 240, 248), sid, snow)
    m.quad((-12, 0.0, 1.5), (12, 0.0, 1.5), (12, ground_y(30), 30), (-12, ground_y(30), 30), (236, 240, 248), sid, snow,
           uv=((0, 6), (6, 6), (6, 0), (0, 0)))
    sc.add(m)
    R.box(sc, -12, 0, -0.2, -1.9, H, 0.0, (170, 110, 90), faces='F', tex={'F': brick}, tile={'F': (1.4, 1.0)})   # neighbours' boxes
    R.box(sc, 1.9, 0, -0.2, 12, H, 0.0, (170, 110, 90), faces='F', tex={'F': brick}, tile={'F': (1.4, 1.0)})
    for k, x in enumerate((-6.6, -3.6, 3.6, 6.6)):                                                      # their closed gates
        c = ((60, 120, 80), (70, 90, 150), (150, 70, 60), (90, 100, 110))[k]
        R.box(sc, x - 1.2, 0, 0.0, x + 1.2, 2.2, 0.04, c)
        R.decal(sc, (x, 2.38, 0.0), (0, 0, 1), 0.3, 0.2, L.plate(30, 20, [str((15, 16, 18, 19)[k])], bg=(240, 236, 220), colors=[L.INK],
                                                                   border=L.INK, pad=1))
    R.decal(sc, (0.0, 2.4, 0.13), (0, 0, 1), 0.34, 0.24, L.plate(34, 24, ['17'], bg=(250, 236, 120), colors=[L.INK], border=L.INK, pad=1))
    R.decal(sc, (-3.6, 1.2, 0.05), (0, 0, 1), 1.0, 0.5, L.plate(100, 50, ['ВЗНОСЫ СДАТЬ', 'ДО 01.12!', 'ПРЕДСЕДАТЕЛЬ'], bg=(250, 248, 240),
                                                                   colors=[L.INK, L.RED, L.BLUE], weights=[0.8, 1, 0.5], border=(120, 110, 90),
                                                                   pad=2, tilt=2))
    R.decal(sc, (3.6, 1.25, 0.05), (0, 0, 1), 0.9, 0.5, L.plate(90, 50, ['ПРОДАМ', 'ГАРАЖ', 'НЕДОРОГО'], bg=(250, 248, 240),
                                                                  colors=[L.INK, L.RED, L.INK], weights=[0.7, 1, 0.5], border=(120, 110, 90), pad=2,
                                                                  tilt=-3))
    R.decal(sc, (6.6, 1.3, 0.05), (0, 0, 1), 1.1, 0.5, L.plate(110, 50, ['ШИНОМОНТАЖ 24 Ч', '(НЕ РАБОТАЕТ)'], bg=(40, 40, 40),
                                                                  colors=[(250, 220, 60), (250, 250, 250)], weights=[1, 0.6], border=(250, 220, 60),
                                                                  pad=2))
    # the opposite row (far side of the driveway)
    zo = 13.0; yo = ground_y(zo)
    R.box(sc, -14, yo, zo, 14, yo + 2.6, zo + 4, (160, 100, 84), faces='BT', tex={'B': brick}, tile={'B': (1.4, 1.0)}, cols={'T': (240, 244, 250)})
    for k, x in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        c = ((80, 130, 90), (160, 70, 60), (70, 90, 150), (120, 120, 60), (90, 100, 110), (140, 80, 140))[k]
        R.box(sc, x - 1.1, yo, zo - 0.04, x + 1.1, yo + 2.1, zo, c)
    for i in range(10):                                                                                 # snowbanks
        x = -11 + i * 2.4 + (i % 3) * 0.3
        if abs(x) < 2.0: continue
        R.box(sc, x - 0.7, 0, 0.1 + (i % 2) * 0.15, x + 0.7, 0.35 + (i % 3) * 0.1, 0.9, (240, 244, 250))
    for x in (-9.0, 9.5):                                                                               # birches
        R.box(sc, x, ground_y(8), 8.0, x + 0.18, 4.5, 8.18, (236, 234, 228))
        R.box(sc, x - 1.0, 3.4, 7.6, x + 1.2, 5.2, 8.6, (120, 110, 100))
    # lights
    sc.lights.append(((0, 1.9, -2.6), (1.0, 0.86, 0.6), 5.5, 1.1))
    sc.lights.append(((0, 2.2, 3.0), (0.9, 0.95, 1.05), 9.0, 0.6 if not evening else 0.2))
    sc.amb = 0.62 if not evening else 0.42
    return sc


_CAR = {}


def _car_mesh(hood):
    """the «копейка» at dz = 0, hood: angle in degrees (0 = closed)"""
    sc = R.Scene()
    f, r = FRONT, FRONT - 4.05
    ws = -1.95                                                                                          # windscreen base
    eng = (60, 62, 66)
    R.box(sc, -0.8, 0.24, ws, 0.8, 0.82, f, RED, cols={'T': eng if hood else RED})                    # engine section
    R.box(sc, -0.8, 0.24, r, 0.8, 0.82, ws, RED)                                                        # rest of the body
    R.box(sc, -0.84, 0.3, f - 0.02, 0.84, 0.42, f + 0.1, CHROME)                                         # bumpers
    R.box(sc, -0.84, 0.3, r - 0.1, 0.84, 0.42, r + 0.02, CHROME)
    R.box(sc, -0.5, 0.5, f, 0.5, 0.74, f + 0.02, (60, 64, 70))                                           # grille
    for x in (-0.62, -0.42, 0.42, 0.62):                                                                # four round-ish headlights
        R.box(sc, x - 0.08, 0.54, f, x + 0.08, 0.7, f + 0.04, (250, 246, 210))
    for x in (-0.65, 0.65): R.box(sc, x - 0.12, 0.55, r - 0.03, x + 0.12, 0.7, r, (220, 40, 40))           # tail lights
    R.decal(sc, (0.0, 0.36, f + 0.11), (0, 0, 1), 0.52, 0.11, L.plate(52, 11, ['А 017 ВК'], bg=(250, 250, 250), colors=[L.INK],
                                                                       border=L.INK, pad=0.8))
    for z in WB:                                                                                        # wheels with hubcaps
        for s in (-1, 1):
            x0 = 0.74 if s > 0 else -0.86
            R.box(sc, x0, 0.0, z - 0.3, x0 + 0.12, 0.58, z + 0.3, TYRE)
            xc = x0 + 0.12 if s > 0 else x0
            R.box(sc, xc - 0.01, 0.17, z - 0.11, xc + 0.01, 0.41, z + 0.11, CHROME)
    # cabin: roof + pillars, open windows, seats, dash, wheel
    R.box(sc, -0.72, 1.36, -3.45, 0.72, 1.42, -2.2, RED)
    for (za, zb_) in ((-2.2, -2.1), (-2.85, -2.79), (-3.55, -3.45)):
        for s in (-1, 1):
            x0 = 0.68 if s > 0 else -0.74
            R.box(sc, x0, 0.82, za, x0 + 0.06, 1.36, zb_, RED)
    R.box(sc, -0.72, 0.82, -2.12, 0.72, 0.86, -1.95, RED)                                               # cowl
    R.box(sc, -0.7, 0.82, -2.2, 0.7, 1.0, -2.05, (50, 46, 44))                                          # dashboard
    R.box(sc, 0.3, 0.95, -2.3, 0.5, 1.15, -2.26, (30, 30, 30))                                          # steering wheel
    for x0 in (-0.6, 0.12):
        R.box(sc, x0, 0.82, -2.95, x0 + 0.48, 1.15, -2.6, (150, 100, 70))                               # front seats
        R.box(sc, x0, 1.15, -2.98, x0 + 0.48, 1.3, -2.9, (150, 100, 70))
    R.box(sc, -0.6, 0.82, -3.5, 0.6, 1.1, -3.15, (150, 100, 70))                                        # rear seat
    if hood:
        a = math.radians(hood); ln = 1.0
        zt, yt = ws + ln * math.cos(a), 0.84 + ln * math.sin(a)
        m = R.Mesh(); sid = sc.sid()
        p = [(-0.78, 0.84, ws), (0.78, 0.84, ws), (0.78, yt, zt), (-0.78, yt, zt)]
        m.quad(p[1], p[0], p[3], p[2], RED, sid); m.quad(p[0], p[1], p[2], p[3], (150, 28, 32), sid + 1)
        sc.add(m)
        R.box(sc, -0.4, 0.82, -1.7, 0.3, 0.98, -0.95, (90, 92, 96))                                     # engine block
        R.box(sc, -0.25, 0.98, -1.5, 0.15, 1.04, -1.1, CHROME)                                          # air filter
        R.box(sc, 0.45, 0.82, -1.0, 0.72, 1.0, -0.75, (40, 40, 44))                                     # battery
    return L.merge(None, sc)


def car(dz=0.0, hood=60.0):
    k = round(hood)
    if k not in _CAR: _CAR[k] = _car_mesh(k)
    zf = FRONT + dz
    return [(_CAR[k], (0.0, ground_y(zf) * 0.7, dz))]
