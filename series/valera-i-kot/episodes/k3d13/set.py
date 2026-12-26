"""Set for «ВАС ЗАТОПИЛИ!» (k3d13, week 3, three.js world). Metres, y up, every room open to the camera at +z.

A. Valera's bedroom, x −2.0…2.0, z −2.4…1.8: the iron bed along the back wall under a wall carpet, a brown leak on the ceiling over
   the enamel basin (DRIP), pots and puddles, the wardrobe on the left wall, the window on the right wall (winter morning).
B. The landing one floor up, x 10…14, z −2.4…1.6: green paint, tiles, mailboxes, the stairs down on the right, Zina's padded door
   «27» in the back wall (x 11.55…12.45), water seeping from under it, the notices (the УК one is the twist's clue).
C. Zina's hall behind the door, x 11…13, z −2.4…−5.4: shelves of 3-litre jars to the ceiling, 5-litre bottles «ВОДА 2026
   (ПО СТАРОЙ ЦЕНЕ)», basins on the floor; at its end the bathroom doorway (x 11.5…12.5).
D. The bathroom, z −5.4…−7.4: blue tiles, the bath brimming over (BATH), the tap still running — Nina rises out of it."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L
import w3kit as W
from w3kit import INK, RED, BLUE, PAPER, emit, prism, frustum, wall, sign

HT = 2.6
DRIP = (0.55, HT, -0.9)
BASIN = (0.55, -0.9)
VB = (0.25, 0.0, -0.55)               # Valera in the bedroom, under the leak
LX = 12.0                             # the landing / hall / bathroom axis
DOOR = (11.55, 12.45, -2.4, 2.05)     # Zina's door hole x0, x1, z, h
VL = (12.25, 0.0, -1.35)              # Valera on the landing
ZD = (11.85, 0.0, -2.95)              # Zina in her doorway
CATH = (12.55, 0.0, -4.05)            # the cat among the basins in the hall
BATH = (11.15, 12.85, -7.35, -6.6, 0.58)   # x0, x1, z0, z1, rim
WATER_Y = 0.565
NINA = (12.0, -7.0)                   # where Nina rises (x, z)
VBATH = (12.55, 0.0, -5.95)           # Valera in the bathroom doorway
ZBATH = (11.55, 0.0, -5.0)            # Zina behind him in the hall
WATER = (150, 200, 236)


def _jar(sc, x, z, y, h=0.3, r=0.085, water=WATER, lid=(90, 140, 200)):
    frustum(sc, x, z, y, r * 0.92, y + h * 0.85, r, (186, 222, 242), n=8)
    frustum(sc, x, z, y + h * 0.85, r, y + h * 0.95, r * 0.75, (176, 214, 236), n=8)
    frustum(sc, x, z, y + h * 0.95, r * 0.8, y + h, r * 0.8, lid, n=8)


def _bottle(sc, x, z, y=0.0, label=True, face=(0, 0, 1)):
    frustum(sc, x, z, y, 0.1, y + 0.3, 0.1, (150, 206, 240), n=8)
    frustum(sc, x, z, y + 0.3, 0.1, y + 0.38, 0.03, (150, 206, 240), n=8)
    frustum(sc, x, z, y + 0.38, 0.03, y + 0.42, 0.03, (40, 90, 200), n=6)
    if label:
        n = np.array(face, np.float64)
        c = (x + n[0] * 0.102, y + 0.16, z + n[2] * 0.102)
        sign(sc, c, face, 0.17, 0.11, ['ВОДА', '2026'], bg=(40, 110, 220), colors=[(255, 255, 255), (255, 230, 90)], off=0.004, k=2.5)


def _basin(sc, x, z, y=0.0, r=0.24, col=(240, 240, 236), rim=(60, 90, 170), water=True):
    frustum(sc, x, z, y, r * 0.72, y + 0.13, r, col, n=12)
    frustum(sc, x, z, y + 0.13, r, y + 0.15, r * 1.04, rim, n=12)
    if water: frustum(sc, x, z, y + 0.135, r * 0.97, y + 0.137, r * 0.97, WATER, n=12)


def _pot(sc, x, z, y=0.0, r=0.14, col=(200, 60, 50)):
    frustum(sc, x, z, y, r, y + 0.2, r, col, n=10)
    frustum(sc, x, z, y + 0.19, r * 0.95, y + 0.192, r * 0.95, WATER, n=10)
    for s in (-1, 1): R.box(sc, x + s * (r + 0.02) - 0.02, y + 0.15, z - 0.02, x + s * (r + 0.02) + 0.02, y + 0.18, z + 0.02, (40, 40, 44))


def _puddle(w=96, h=64, seed=2):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    m = np.zeros((h, w), np.float32)
    for _ in range(6):
        cx, cy, rx, ry = rng.uniform(20, w - 20), rng.uniform(14, h - 14), rng.uniform(10, 26), rng.uniform(8, 18)
        m = np.maximum(m, 1 - ((xx - cx) / rx) ** 2 - ((yy - cy) / ry) ** 2)
    a = np.zeros((h, w, 4), np.uint8)
    a[..., :3] = (170, 214, 240)
    a[..., 3] = (np.clip(m * 4, 0, 1) * 150).astype(np.uint8)
    hi = (m > 0.0) & (m < 0.12)
    a[hi, :3] = (235, 248, 255); a[hi, 3] = 190
    return a


def _ripple(w=96, h=48):
    im = Image.new('RGB', (w, h), (120, 186, 230)); d = ImageDraw.Draw(im)
    for k in range(9):
        x, y = (k * 37) % w, (k * 19) % h
        d.ellipse([x - 12, y - 4, x + 12, y + 4], outline=(200, 236, 255))
    return np.array(im)


def _sheet(w=64, h=48):
    """water spilling over the bath's front: translucent streaks"""
    a = np.zeros((h, w, 4), np.uint8)
    for x in range(0, w, 3):
        a[:, x, :3] = (200, 236, 255); a[:, x, 3] = 110 + 60 * ((x // 3) % 2)
    a[:3, :, :3] = (235, 250, 255); a[:3, :, 3] = 210
    return a


def _bedroom(sc):
    WP = L.wallpaper((196, 210, 214), (176, 194, 202), (90, 110, 160))
    R.box(sc, -2.0, -0.05, -2.4, 2.0, 0.0, 1.8, (150, 96, 56), tex={'T': L.parquet()}, tile=(0.8, 0.8))
    R.box(sc, -2.0, HT, -2.4, 2.0, HT + 0.05, 1.8, (236, 232, 222))
    wall(sc, 'z', -2.4, -2.0, 2.0, 1, (196, 210, 214), WP, (0.9, 0.9), y1=HT)
    wall(sc, 'x', -2.0, -2.4, 1.8, 1, (196, 210, 214), WP, (0.9, 0.9), y1=HT)
    wz0, wz1, wy0, wy1 = -1.7, -0.5, 0.9, 2.2
    wall(sc, 'x', 2.0, -2.4, 1.8, -1, (196, 210, 214), WP, (0.9, 0.9), holes=[(wz0, wz1, wy0, wy1)], y1=HT)
    for (a, b, c, d) in ((wz0, wz0 + 0.06, wy0, wy1), (wz1 - 0.06, wz1, wy0, wy1), (wz0, wz1, wy0, wy0 + 0.06), (wz0, wz1, wy1 - 0.06, wy1),
                         ((wz0 + wz1) / 2 - 0.03, (wz0 + wz1) / 2 + 0.03, wy0, wy1)):
        R.box(sc, 2.02, c, a, 2.1, d, b, (240, 236, 226))
    R.decal(sc, (2.12, (wy0 + wy1) / 2, (wz0 + wz1) / 2), (-1, 0, 0), wz1 - wz0, wy1 - wy0, W.window_view(True), off=0.0)
    emit(sc, 1.25)
    R.box(sc, 1.75, wy0 - 0.05, wz0 - 0.05, 2.02, wy0, wz1 + 0.05, (240, 236, 226))                          # sill
    for k in range(3):                                                                                       # a cactus, a jar, a radio
        frustum(sc, 1.88, wz0 + 0.2 + k * 0.4, wy0, 0.06, wy0 + 0.1, 0.07, ((190, 100, 60), (186, 222, 242), (90, 90, 96))[k], n=8)
    prism(sc, (1.88, wy0 + 0.1, wz0 + 0.2), (1.88, wy0 + 0.3, wz0 + 0.2), 0.07, (60, 140, 70))
    R.box(sc, 1.82, 0.2, wz0 + 0.05, 1.95, 0.75, wz1 - 0.05, (236, 232, 222), tex={'L': _fins()}, faces='all')   # radiator
    for (a, b) in ((wz0 - 0.32, wz0 + 0.04), (wz1 - 0.04, wz1 + 0.3)):                                       # curtains
        R.box(sc, 1.9, 0.75, a, 1.96, wy1 + 0.25, b, (200, 120, 90), cols={'L': (214, 140, 104)})
    prism(sc, (1.97, wy1 + 0.28, wz0 - 0.4), (1.97, wy1 + 0.28, wz1 + 0.38), 0.03, (196, 160, 80))
    # the iron bed along the back wall, the wall carpet above it
    bx0, bx1, bz0, bz1 = -1.9, 0.05, -2.35, -1.45
    R.box(sc, bx0 + 0.05, 0.3, bz0, bx1 - 0.05, 0.5, bz1, (236, 232, 222), cols={'T': (240, 240, 236)})        # mattress
    R.decal(sc, ((bx0 + bx1) / 2 + 0.15, 0.505, (bz0 + bz1) / 2), (0, 1, 0), 1.5, 0.92, _blanket(), up=(0, 0, -1), off=0.002)
    R.box(sc, bx0 + 0.1, 0.5, bz0 + 0.08, bx0 + 0.55, 0.64, bz1 - 0.08, (250, 250, 246))                       # pillow
    for x in (bx0, bx1 - 0.04):
        for z in (bz0, bz1 - 0.04): R.box(sc, x, 0, z, x + 0.04, 0.9 if x == bx0 else 0.7, z + 0.04, (60, 70, 80))
        prism(sc, (x + 0.02, 0.88 if x == bx0 else 0.68, bz0 + 0.02), (x + 0.02, 0.88 if x == bx0 else 0.68, bz1 - 0.02), 0.035, (60, 70, 80))
        for k in range(4): prism(sc, (x + 0.02, 0.5, bz0 + 0.18 + k * 0.17), (x + 0.02, 0.88 if x == bx0 else 0.68, bz0 + 0.18 + k * 0.17), 0.02, (80, 90, 100))
        for z in (bz0, bz1 - 0.04): frustum(sc, x + 0.02, z + 0.02, 0.9 if x == bx0 else 0.7, 0.03, (0.96 if x == bx0 else 0.76), 0.03, (210, 180, 90), n=6)
    R.decal(sc, (-0.9, 1.55, -2.39), (0, 0, 1), 1.9, 1.15, W.rug((120, 40, 60), (236, 200, 90), (30, 60, 90)), off=0.006)
    # the leak on the ceiling + the hand sign taped beside it, the basin under it, pots, puddles
    R.decal(sc, (DRIP[0], HT - 0.003, DRIP[2]), (0, -1, 0), 1.6, 1.1, W.stain(), up=(0, 0, -1), off=0.0)
    sign(sc, (DRIP[0] - 1.05, HT - 0.006, DRIP[2] + 0.35), (0, -1, 0), 0.5, 0.22, ['ЗИНА!!!', 'ЭТО ТЫ?'], up=(0, 0, -1),
         colors=[RED, INK], border=INK, hand=True, off=0.0)
    _basin(sc, *BASIN, r=0.26)
    R.decal(sc, (BASIN[0] - 0.33, 0.02, BASIN[1] + 0.05), (1, 0, 0), 0.3, 0.07,
            L.plate(40, 9, ['ТАЗ №1'], bg=(240, 240, 236), colors=[BLUE], pad=0.5), off=0.0)
    _pot(sc, 1.25, -1.9); _pot(sc, -0.55, -0.15, col=(230, 230, 236)); _pot(sc, 1.1, 0.3, r=0.11, col=(80, 140, 90))
    for (x, z, w, h, s) in ((0.95, -0.4, 1.2, 0.8, 1), (-0.3, -1.0, 0.9, 0.6, 2), (1.4, -1.3, 0.7, 0.5, 3)):
        R.decal(sc, (x, 0.003, z), (0, 1, 0), w, h, _puddle(seed=s), up=(0, 0, -1), off=0.0)
    # the wardrobe on the left wall, the nightstand + alarm clock, the calendar, the ceiling lamp
    R.box(sc, -2.0, 0, -0.75, -1.42, 2.15, 0.55, (120, 80, 50), cols={'R': (140, 96, 60), 'T': (110, 72, 44)})
    R.box(sc, -1.42, 0.2, -0.1, -1.4, 2.0, -0.08, (90, 60, 36))
    for z in (-0.18, 0.0): R.box(sc, -1.41, 1.05, z, -1.37, 1.15, z + 0.02, (210, 180, 90))
    R.decal(sc, (-1.415, 1.55, 0.25), (1, 0, 0), 0.4, 0.7, np.full((20, 12, 3), (200, 220, 235), np.uint8), off=0.004)    # mirror
    sign(sc, (-1.412, 1.55, -0.45), (1, 0, 0), 0.38, 0.32, ['КИТЕЛЬ', 'НЕ', 'ТРОГАТЬ'], colors=[INK, RED, RED], border=INK, k=2.5)
    R.box(sc, 0.15, 0, -2.38, 0.55, 0.5, -1.98, (120, 80, 50), cols={'T': (140, 96, 60)})
    R.box(sc, 0.25, 0.5, -2.25, 0.45, 0.66, -2.17, (200, 40, 40))
    R.decal(sc, (0.35, 0.58, -2.165), (0, 0, 1), 0.14, 0.12, L.plate(16, 14, ['7:00'], bg=(240, 236, 220), colors=[INK], pad=0.5), off=0.002)
    sign(sc, (1.3, 1.6, -2.395), (0, 0, 1), 0.42, 0.48, ['ДЕКАБРЬ', '31', 'ВТ'], colors=[RED, INK, BLUE], weights=[0.5, 1, 0.4], border=(150, 130, 110))
    frustum(sc, -0.6, -0.6, HT - 0.4, 0.22, HT - 0.18, 0.06, (240, 220, 160), n=12)
    prism(sc, (-0.6, HT - 0.18, -0.6), (-0.6, HT, -0.6), 0.015, (60, 60, 60))


def _fins():
    im = Image.new('RGB', (48, 32), (230, 226, 216)); d = ImageDraw.Draw(im)
    for x in range(2, 48, 6): d.rectangle([x, 2, x + 3, 29], fill=(206, 200, 190))
    return np.array(im)


def _blanket():
    im = Image.new('RGB', (64, 40), (60, 100, 160)); d = ImageDraw.Draw(im)
    for x in range(0, 64, 8): d.rectangle([x, 0, x + 3, 40], fill=(90, 130, 190))
    for y in range(0, 40, 8): d.rectangle([0, y, 64, y + 3], fill=(200, 60, 60))
    return np.array(im)


def _landing(sc):
    green = L.tex('wall_podezd', 128, 64); tl = L.tex('floor_tiles', 96, 40)
    x0, x1, z0, z1 = 10.0, 14.0, -2.4, 1.6
    R.box(sc, x0, -0.05, z0, x1, 0.0, 0.0, (180, 170, 160), tex={'T': tl}, tile=(0.9, 0.9))
    R.box(sc, x0, HT, z0, x1, HT + 0.05, z1, (220, 220, 210))
    wall(sc, 'z', z0, x0, x1, 1, (200, 200, 190), green, (1.6, HT), holes=[(DOOR[0], DOOR[1], 0.0, DOOR[3])], y1=HT)
    wall(sc, 'x', x0, z0, z1, 1, (200, 200, 190), green, (1.6, HT), holes=[(-1.4, -0.2, 1.1, 2.1)], y1=HT)
    wall(sc, 'x', x1, z0, z1, -1, (200, 200, 190), green, (1.6, HT), y1=HT)
    R.decal(sc, (x0 - 0.02, 1.6, -0.8), (1, 0, 0), 1.2, 1.0, W.window_view(True, seed=5), off=0.0); emit(sc, 1.2)
    for (a, b, c, d) in ((-1.4, -1.34, 1.1, 2.1), (-0.26, -0.2, 1.1, 2.1), (-1.4, -0.2, 1.1, 1.16), (-1.4, -0.2, 2.04, 2.1),
                         (-0.83, -0.77, 1.1, 2.1)):
        R.box(sc, x0 - 0.04, c, a, x0 + 0.04, d, b, (240, 236, 226))
    R.box(sc, x0, 1.04, -1.45, x0 + 0.2, 1.1, -0.15, (240, 236, 226))
    # the stairs down (right, towards the camera) + the railing
    for k in range(6):
        y = -0.16 * (k + 1); z = 0.0 + k * 0.28
        R.box(sc, 12.9, y - 0.05, z, 13.98, y, z + 0.28, (170, 150, 130), cols={'T': (186, 166, 146)})
        R.box(sc, 12.9, y, z, 13.98, y + 0.16, z + 0.02, (150, 130, 110))
    R.box(sc, 12.9, -1.2, 0.0, 12.95, 0.0, 1.6, (150, 140, 130))
    # the door frame, Zina's number, bell, the sign on the door (the leaf itself is dynamic: door())
    a, b = DOOR[0], DOOR[1]
    for (p, q, c, d) in ((a - 0.07, a, 0, DOOR[3] + 0.07), (b, b + 0.07, 0, DOOR[3] + 0.07), (a - 0.07, b + 0.07, DOOR[3], DOOR[3] + 0.07)):
        R.box(sc, p, c, z0 - 0.04, q, d, z0 + 0.03, (150, 110, 80))
    sign(sc, (b + 0.25, 1.85, z0 + 0.004), (0, 0, 1), 0.2, 0.14, ['27'], bg=(220, 200, 120), border=INK, k=3)
    R.box(sc, b + 0.18, 1.45, z0, b + 0.3, 1.57, z0 + 0.03, (240, 236, 220)); R.box(sc, b + 0.22, 1.49, z0 + 0.03, b + 0.26, 1.53, z0 + 0.045, (200, 40, 40))
    sign(sc, (x0 + 0.85, 1.5, z0 + 0.004), (0, 0, 1), 0.7, 0.62, ['УК «НАШ ДОМ»', 'С 1 ЯНВАРЯ', 'ВОДА +15%', 'ПРОВЕРКА ПРОТЕЧЕК', '31.12  — Н.П.'],
         colors=[BLUE, INK, RED, INK, INK], weights=[0.7, 0.8, 1.0, 0.6, 0.6], border=BLUE, k=2.5)
    sign(sc, (x1 - 0.004, 1.45, -0.7), (-1, 0, 0), 0.55, 0.4, ['ВОДУ', 'НЕ ЗАНИМАЮ', '— ЗИНА'], colors=[INK, RED, INK], border=None,
         hand=True, k=2.5)
    for k in range(3):                                                                                          # mailboxes
        R.box(sc, x1 - 0.12, 0.95 + k * 0.25, -2.0, x1, 1.18 + k * 0.25, -1.1, (70, 110, 150), cols={'L': (80, 124, 166)})
        for j in range(3): R.box(sc, x1 - 0.125, 1.05 + k * 0.25, -1.95 + j * 0.3, x1 - 0.12, 1.08 + k * 0.25, -1.75 + j * 0.3, (40, 40, 44))
    R.decal(sc, (12.0, 0.003, -1.5), (0, 1, 0), 1.6, 1.4, _puddle(seed=7), up=(0, 0, -1), off=0.0)                 # water from under the door
    frustum(sc, 12.0, -1.0, HT - 0.12, 0.06, HT, 0.03, (255, 246, 210), n=8); emit(sc, 2.0)                       # bare bulb
    R.box(sc, x0 + 0.05, 0.15, 0.3, x0 + 0.15, 0.75, 1.3, (236, 232, 222), tex={'R': _fins()}, faces='all')         # radiator


def _hall(sc):
    WPZ = L.wallpaper((226, 200, 170), (210, 180, 146), (170, 60, 90))
    x0, x1, z0, z1 = 11.0, 13.0, -5.4, -2.4
    R.box(sc, x0, -0.05, z0, x1, 0.0, z1, (176, 134, 92), tex={'T': L.parquet((176, 134, 92), (150, 110, 74))}, tile=(0.7, 0.7))
    R.box(sc, x0, HT, z0, x1, HT + 0.05, z1, (236, 232, 222))
    wall(sc, 'z', z1 - 0.12, x0, x1, -1, (226, 200, 170), WPZ, (0.8, 0.8), holes=[(DOOR[0], DOOR[1], 0.0, DOOR[3])], y1=HT)
    wall(sc, 'x', x0, z0, z1, 1, (226, 200, 170), WPZ, (0.8, 0.8), y1=HT)
    wall(sc, 'x', x1, z0, z1, -1, (226, 200, 170), WPZ, (0.8, 0.8), y1=HT)
    wall(sc, 'z', z0, x0, x1, 1, (226, 200, 170), WPZ, (0.8, 0.8), holes=[(11.5, 12.5, 0.0, 2.0)], y1=HT)
    for (a, b) in ((DOOR[0] - 0.005, DOOR[0]), (DOOR[1], DOOR[1] + 0.005)):
        R.box(sc, a, 0, z1 - 0.12, b, DOOR[3], z1 - 0.04, (150, 110, 80))
    R.box(sc, DOOR[0], DOOR[3], z1 - 0.12, DOOR[1], DOOR[3] + 0.005, z1 - 0.04, (150, 110, 80))
    for (a, b, c, d) in ((11.44, 11.5, 0, 2.06), (12.5, 12.56, 0, 2.06), (11.44, 12.56, 2.0, 2.06)):              # bathroom door frame
        R.box(sc, a, c, z0 - 0.02, b, d, z0 + 0.04, (240, 236, 226))
    # shelves of jars on both walls, floor to ceiling
    for side, xw, xs in ((1, x0, x0 + 0.2), (-1, x1, x1 - 0.2)):
        R.box(sc, min(xw, xw + side * 0.36), 0, -5.3, max(xw, xw + side * 0.36), 0.02, -2.75, (120, 84, 54))
        for j, y in enumerate((0.42, 0.86, 1.3, 1.74, 2.18)):
            R.box(sc, min(xw, xw + side * 0.36), y - 0.03, -5.3, max(xw, xw + side * 0.36), y, -2.75, (130, 92, 60))
            for i in range(8):
                z = -5.15 + i * 0.32
                if (i + j) % 5 == 4: _bottle(sc, xs, z, y, label=(i % 2 == 0), face=(-side * 0, 0, 1) if False else (side, 0, 0))
                else: _jar(sc, xs, z, y, h=0.3 + 0.04 * ((i * 3 + j) % 3))
        for z in (-5.3, -2.79): R.box(sc, min(xw, xw + side * 0.36), 0, z, max(xw, xw + side * 0.36), 2.2, z + 0.04, (110, 76, 48))
    sign(sc, (x0 + 0.37, 2.42, -3.4), (1, 0, 0), 0.9, 0.22, ['ВОДА 2026 (ПО СТАРОЙ ЦЕНЕ)'], bg=(255, 236, 90), colors=[RED], border=INK, k=2.5)
    sign(sc, (x1 - 0.37, 2.42, -4.4), (-1, 0, 0), 0.8, 0.22, ['ВКЛАД «ВОДЯНОЙ»'], bg=(40, 110, 220), colors=[(255, 255, 255)], border=INK, k=2.5)
    # floor: basins, buckets, bottles, a narrow path down the middle
    for (x, z, r) in ((11.45, -3.3, 0.2), (12.6, -3.2, 0.22), (11.5, -4.4, 0.22), (12.55, -4.7, 0.2), (12.05, -5.05, 0.16)):
        _basin(sc, x, z, r=r)
    _basin(sc, 11.45, -3.3, y=0.15, r=0.18, col=(230, 200, 60), rim=(180, 60, 40))
    for (x, z) in ((11.3, -3.85), (12.75, -3.75), (12.75, -4.2)): _bottle(sc, x, z, face=(0, 0, 1))
    _pot(sc, 12.3, -2.9, r=0.12, col=(230, 230, 236))
    frustum(sc, 12.0, -3.8, HT - 0.35, 0.2, HT - 0.15, 0.07, (250, 230, 170), n=12); emit(sc, 1.6)              # hall lamp
    prism(sc, (12.0, HT - 0.15, -3.8), (12.0, HT, -3.8), 0.015, (60, 60, 60))
    R.decal(sc, (12.0, 0.004, -4.3), (0, 1, 0), 1.6, 1.6, _puddle(seed=11), up=(0, 0, -1), off=0.0)


def _bathroom(sc):
    TB = W.tiles((236, 244, 250), (150, 200, 236))
    x0, x1, z0, z1 = 11.0, 13.0, -7.4, -5.4
    R.box(sc, x0, -0.05, z0, x1, 0.0, z1, (200, 214, 226), tex={'T': W.tiles((220, 226, 232), (186, 196, 210), 3)}, tile=(0.6, 0.6))
    R.box(sc, x0, HT, z0, x1, HT + 0.05, z1, (236, 240, 244))
    wall(sc, 'z', z0, x0, x1, 1, (236, 244, 250), TB, (0.6, 0.6), y1=HT)
    wall(sc, 'x', x0, z0, z1, 1, (236, 244, 250), TB, (0.6, 0.6), y1=HT)
    wall(sc, 'x', x1, z0, z1, -1, (236, 244, 250), TB, (0.6, 0.6), y1=HT)
    wall(sc, 'z', z1 - 0.04, x0, x1, -1, (236, 244, 250), TB, (0.6, 0.6), holes=[(11.5, 12.5, 0.0, 2.0)], y1=HT)
    bx0, bx1, bz0, bz1, rim = BATH
    # the bath: an open-top shell (front, back, ends, a rim) round the water block; little lion feet
    R.box(sc, bx0, 0.1, bz1 - 0.06, bx1, rim, bz1, (246, 246, 244), cols={'T': (255, 255, 255)})
    R.box(sc, bx0, 0.1, bz0, bx1, rim, bz0 + 0.06, (246, 246, 244), cols={'T': (255, 255, 255)})
    R.box(sc, bx0, 0.1, bz0 + 0.06, bx0 + 0.06, rim, bz1 - 0.06, (246, 246, 244), cols={'T': (255, 255, 255)})
    R.box(sc, bx1 - 0.06, 0.1, bz0 + 0.06, bx1, rim, bz1 - 0.06, (246, 246, 244), cols={'T': (255, 255, 255)})
    R.box(sc, bx0 + 0.06, 0.1, bz0 + 0.06, bx1 - 0.06, 0.16, bz1 - 0.06, (236, 240, 244))
    R.box(sc, bx0 + 0.06, 0.16, bz0 + 0.06, bx1 - 0.06, WATER_Y, bz1 - 0.06, (120, 186, 230), tex={'T': _ripple()}, tile=(0.5, 0.4),
          faces='T')
    emit(sc, 0.25)
    for x in (bx0 + 0.1, bx1 - 0.16):
        for z in (bz0 + 0.06, bz1 - 0.12): R.box(sc, x, 0, z, x + 0.06, 0.1, z + 0.06, (200, 170, 80))
    R.decal(sc, ((bx0 + bx1) / 2, rim * 0.55, bz1 + 0.002), (0, 0, 1), bx1 - bx0 - 0.1, rim * 0.8, _sheet(), off=0.004)   # spilling over
    for k in range(5):                                                                                                   # the overflow lip
        R.box(sc, bx0 + 0.15 + k * 0.33, rim, bz1 - 0.012, bx0 + 0.3 + k * 0.33, rim + 0.012, bz1 + 0.01, (200, 236, 255))
    R.decal(sc, (12.0, 0.003, -6.1), (0, 1, 0), 2.0, 1.2, _puddle(seed=13), up=(0, 0, -1), off=0.0)
    # the tap on the back wall, the stream still running, a duck, a shelf of jars, the boiler sign
    R.box(sc, 11.95, 0.9, z0, 12.05, 0.96, z0 + 0.22, (200, 204, 210))
    for x in (11.88, 12.12): frustum(sc, x, z0 + 0.06, 0.96, 0.03, 1.02, 0.03, (210, 214, 220), n=6)
    prism(sc, (12.0, 0.9, z0 + 0.2), (12.0, WATER_Y, z0 + 0.2), 0.022, (190, 230, 255)); emit(sc, 0.5)
    frustum(sc, 12.5, -6.95, WATER_Y, 0.05, WATER_Y + 0.06, 0.05, (255, 220, 40), n=8)
    frustum(sc, 12.53, -6.95, WATER_Y + 0.06, 0.03, WATER_Y + 0.12, 0.03, (255, 220, 40), n=8)
    R.box(sc, 12.56, WATER_Y + 0.08, -6.965, 12.62, WATER_Y + 0.1, -6.935, (255, 130, 30))
    R.box(sc, x0, 1.55, -7.2, x0 + 0.3, 1.58, -5.8, (240, 240, 240))
    for k in range(4): _jar(sc, x0 + 0.15, -7.05 + k * 0.35, 1.58, h=0.28)
    sign(sc, (12.0, 1.75, z0 + 0.004), (0, 0, 1), 0.9, 0.34, ['ВАННА —', 'ЗАПАС №1'], bg=(255, 236, 90), colors=[INK, RED], border=INK, k=2.5)
    frustum(sc, 12.0, -6.4, HT - 0.1, 0.12, HT, 0.12, (240, 250, 255), n=10); emit(sc, 1.8)


def build():
    sc = R.Scene(sky=(176, 206, 236))
    sc.fog = (np.array((200, 210, 224), np.float32), 12.0, 40.0)
    _bedroom(sc); _landing(sc); _hall(sc); _bathroom(sc)
    sc.amb, sc.diff = 0.5, 0.4
    sc.sun = np.array([0.8, 0.45, 0.3]); sc.sun /= np.linalg.norm(sc.sun)
    pts = [dict(pos=[1.6, 1.8, -1.1], color=[0.85, 0.92, 1.0], intensity=2.2, distance=5.5),        # 0 window daylight (bedroom)
           dict(pos=[-0.3, 2.2, 0.6], color=[1.0, 0.95, 0.88], intensity=1.0, distance=5.0),       # 1 bedroom fill
           dict(pos=[12.0, 2.35, -1.0], color=[1.0, 0.88, 0.66], intensity=2.4, distance=5.5),     # 2 landing bulb
           dict(pos=[12.0, 2.2, -3.8], color=[1.0, 0.86, 0.62], intensity=2.6, distance=4.5),      # 3 Zina's hall lamp
           dict(pos=[12.0, 2.3, -6.4], color=[0.85, 0.94, 1.0], intensity=2.6, distance=4.0),      # 4 bathroom
           dict(pos=[10.4, 1.6, -0.8], color=[0.85, 0.92, 1.0], intensity=1.2, distance=4.0)]      # 5 landing window
    g = sc.__dict__.setdefault('gl', {})
    g.update(auto_points=False, points=pts, key=dict(type='sun', color=[0.9, 0.95, 1.0], intensity=0.5),
             hemi=[[0.9, 0.95, 1.0], [0.45, 0.4, 0.36], 0.55])
    return sc


_DY = {}


def door(ang):
    """Zina's padded door leaf: ang 0 closed, negative opens into her hall"""
    k = ('door', round(ang, 1))
    if k not in _DY:
        lt = L.tex('door_leather', 64, 32)
        _DY[k] = L.swing_door(DOOR[0], DOOR[1], DOOR[2] - 0.02, DOOR[3], ang, lt, (120, 70, 50), 'left', sid=960)
    return (_DY[k], (0.0, 0.0, 0.0))


def _drop_mesh():
    if 'drop' not in _DY:
        sc = R.Scene()
        frustum(sc, DRIP[0], DRIP[2], -0.05, 0.0, -0.015, 0.016, (200, 236, 255), n=6)
        frustum(sc, DRIP[0], DRIP[2], -0.015, 0.016, 0.0, 0.0, (200, 236, 255), n=6)
        _DY['drop'] = L.merge(None, sc)
    return _DY['drop']


def drops(t, rate=1.4):
    """water drops: one swelling at the leak, one falling into the basin (every 1/rate s). dyn entries: (mesh, offset)"""
    period = 1.0 / rate
    ph = (t % period) / period
    m = _drop_mesh()
    out = [(m, (0.0, HT - 0.01 - 0.02 * ph, 0.0))]
    y = HT - 0.06 - (HT - 0.2) * min(1.0, ph * 1.6) ** 2
    if ph * 1.6 < 1.0: out.append((m, (0.0, y, 0.0)))
    return out


def _act_tex():
    from props import rusigns as RS
    from PIL import Image, ImageDraw
    k = 4
    im = Image.new('RGB', (42 * k, 56 * k), (250, 248, 240)); d = ImageDraw.Draw(im)
    f12, f8, f6 = RS._font(14), RS._font(10), RS._font(8)
    def ct(y, s, f, c=INK):
        d.text(((42 * k - f.getlength(s)) / 2, y), s, font=f, fill=c)
    ct(10, 'УК «НАШ ДОМ»', f8, BLUE)
    ct(32, 'АКТ', f12, INK)
    ct(54, 'О ПРОТЕЧКЕ', f8)
    d.line([(10, 74), (42 * k - 10, 74)], fill=(150, 150, 150), width=2)
    ct(86, 'ВИНОВАТ:', f6); ct(100, 'КВ. 23 (НИЖНЯЯ)', f6, RED)
    ct(122, 'ШТРАФ:', f6); ct(136, '500 РУБ.', f12, RED)
    ct(166, 'ПОДПИСЬ: Н.П.', f6)
    d.ellipse([92, 176, 156, 220], outline=(60, 80, 200), width=3)
    ct(192, 'УК', f8, (60, 80, 200))
    return np.array(im)


def act():
    """the act Nina holds up: a sheet in front of her chest, facing +z (the camera side)"""
    if 'act' not in _DY:
        sc = R.Scene()
        R.decal(sc, (12.36, WATER_Y + 0.14, -6.78), (0, 0, 1), 0.3, 0.4, _act_tex(), off=0.0)
        R.box(sc, 12.36 - 0.16, WATER_Y + 0.14 - 0.21, -6.8, 12.36 + 0.16, WATER_Y + 0.14 + 0.21, -6.785, (190, 40, 40))
        _DY['act'] = L.merge(None, sc)
    return (_DY['act'], (0.0, 0.0, 0.0))
