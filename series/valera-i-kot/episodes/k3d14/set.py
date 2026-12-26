"""Set for «КТО ПОЁТ В ТРИ НОЧИ?!» (k3d14, week 3, three.js world). Metres, y up, rooms open to the camera at +z.

A. Valera's bedroom at 03:00 (the k3d13 room — the basin is still under the leak), x −2.0…2.0: night window, the alarm clock «3:00».
B. Baba Lyuba's jubilee one floor up, x 10…14.2, z −3.0…1.4: the long table (x 10.9…13.3, z −1.6…−0.8) with холодец, оливье, «шуба»,
   compote and the «80» cake; the karaoke «ГОЛОСИЩЕ-2000» on the back wall (KARAOKE), the banner «С ЮБИЛЕЕМ! 80», balloons «8» «0»,
   garlands, the wall carpet and the «стенка»; the door in the left wall (x 10, z −0.25…0.65) Valera and Gena come in through."""
import sys, pathlib, math, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[3] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
from props import set3d_lib as L
import w3kit as W
from w3kit import INK, RED, BLUE, PAPER, emit, prism, frustum, wall, sign

_spec = importlib.util.spec_from_file_location('set13', HERE.parent / 'k3d13' / 'set.py')
S13 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S13)

HT = 2.6
VBED = (-0.75, 0.5, -1.9)                 # Valera sitting up in bed (on the mattress)
DOORL = (-0.25, 0.65)                     # Lyuba's door in her left wall (z range), x = 10
LYUBA = (10.75, 0.0, 0.05)               # the hostess at the door
VDOOR = (10.35, 0.0, 0.2)                # Valera in the doorway
ZT = (11.4, 0.0, -2.0)                   # Zina behind the table (standing)
RT = (12.85, 0.0, -2.0)                  # Raisa behind the table
CHAIR = (12.0, 0.47, -0.25)              # the chair Valera sings on (after the twist): his feet on the seat
GDOOR = (10.3, 0.0, 0.25)                # Gena in the doorway
CATD = (10.55, 0.0, 0.95)                # the cat just inside the door
KARAOKE = (13.4, 1.35, -2.93)            # the karaoke screen centre (on the back wall)
TABLE = (10.9, 13.3, -1.6, -0.8, 0.75)


def _lyrics(phase=0):
    """the karaoke screen: blue gradient + the lyric line with a moving highlight"""
    from props import rusigns as RS
    k = 4
    im = Image.new('RGB', (56 * k, 32 * k), (20, 30, 110)); d = ImageDraw.Draw(im)
    for y in range(32 * k): d.line([(0, y), (56 * k, y)], fill=(20 + y // 4, 30 + y // 6, 110 + y // 3))
    f, f2 = RS._font(14), RS._font(10)
    def ct(y, s, font, c):
        d.text(((56 * k - font.getlength(s)) / 2, y), s, font=font, fill=c)
    ct(10, 'ГОЛОСИЩЕ-2000', f2, (255, 220, 90))
    line1, line2 = 'ОЙ, МОРОЗ, МОРОЗ,', 'НЕ МОРОЗЬ МЕНЯ!'
    ct(48, line1, f, (255, 255, 255)); ct(78, line2, f, (255, 255, 255))
    w = f.getlength(line1); x0 = (56 * k - w) / 2
    hl = int(w * (phase % 1.0))
    cell = Image.new('RGB', (hl, 20), (20, 30, 110))
    if hl > 0:
        d2 = ImageDraw.Draw(cell); d2.text((0, 0), line1, font=f, fill=(255, 120, 200))
        im.paste(cell.crop((0, 0, hl, 18)), (int(x0), 48))
    ct(110, '♪ БАЛЛЫ: 100 ♪', f2, (120, 255, 160))
    return np.array(im)


def _cloth(w=96, h=40):
    im = Image.new('RGB', (w, h), (246, 246, 240)); d = ImageDraw.Draw(im)
    for x in range(0, w, 12): d.line([(x, 0), (x, h)], fill=(230, 230, 222))
    for x in range(0, w, 6): d.arc([x, h - 6, x + 6, h + 2], 180, 360, fill=(200, 200, 190))
    return np.array(im)


def _plate_food(sc, x, z, y, kind):
    frustum(sc, x, z, y, 0.1, y + 0.02, 0.14, (250, 250, 250), n=12)                       # plate
    if kind == 'holo':                                                                    # холодец: a trembling amber slab
        R.box(sc, x - 0.09, y + 0.02, z - 0.07, x + 0.09, y + 0.07, z + 0.07, (214, 176, 120), cols={'T': (230, 200, 150)})
        for k in range(3): R.box(sc, x - 0.06 + k * 0.05, y + 0.07, z - 0.02, x - 0.04 + k * 0.05, y + 0.075, z, (240, 120, 60))
    elif kind == 'olivie':
        frustum(sc, x, z, y + 0.02, 0.11, y + 0.09, 0.04, (236, 220, 160), n=10)
        for k in range(4): R.box(sc, x - 0.05 + k * 0.03, y + 0.06, z - 0.01, x - 0.035 + k * 0.03, y + 0.075, z + 0.01, (90, 170, 70))
    elif kind == 'shuba':
        frustum(sc, x, z, y + 0.02, 0.11, y + 0.08, 0.1, (150, 40, 90), n=10)
        frustum(sc, x, z, y + 0.08, 0.1, y + 0.085, 0.1, (250, 240, 200), n=10)


def _balloon(sc, x, z, y, col, r=0.17):
    frustum(sc, x, z, y - r, 0.02, y, r, col, n=10, y_c=y)
    frustum(sc, x, z, y, r, y + r * 1.1, 0.03, col, n=10, y_c=y)
    prism(sc, (x, y - r, z), (x, y - r - 0.5, z), 0.006, (240, 240, 240))


def _party(sc):
    WPL = L.wallpaper((236, 206, 176), (222, 188, 152), (180, 80, 120))
    x0, x1, z0, z1 = 10.0, 14.2, -3.0, 1.4
    R.box(sc, x0, -0.05, z0, x1, 0.0, z1, (176, 134, 92), tex={'T': L.parquet()}, tile=(0.8, 0.8))
    R.box(sc, x0, HT, z0, x1, HT + 0.05, z1, (240, 236, 226))
    wall(sc, 'z', z0, x0, x1, 1, (236, 206, 176), WPL, (0.9, 0.9), y1=HT)
    wall(sc, 'x', x0, z0, z1, 1, (236, 206, 176), WPL, (0.9, 0.9), holes=[(DOORL[0], DOORL[1], 0.0, 2.05)], y1=HT)
    wall(sc, 'x', x1, z0, z1, -1, (236, 206, 176), WPL, (0.9, 0.9), holes=[(-1.9, -0.7, 0.9, 2.2)], y1=HT)
    R.decal(sc, (x1 + 0.08, 1.55, -1.3), (-1, 0, 0), 1.2, 1.3, W.window_view(False, seed=9), off=0.0); emit(sc, 1.0)
    for (a, b, c, d) in ((-1.9, -1.84, 0.9, 2.2), (-0.76, -0.7, 0.9, 2.2), (-1.9, -0.7, 0.9, 0.96), (-1.9, -0.7, 2.14, 2.2), (-1.33, -1.27, 0.9, 2.2)):
        R.box(sc, x1 - 0.04, c, a, x1 + 0.04, d, b, (240, 236, 226))
    for (a, b, c, d) in ((DOORL[0] - 0.06, DOORL[0], 0, 2.11), (DOORL[1], DOORL[1] + 0.06, 0, 2.11), (DOORL[0] - 0.06, DOORL[1] + 0.06, 2.05, 2.11)):
        R.box(sc, x0 - 0.02, c, a, x0 + 0.04, d, b, (240, 236, 226))
    # the landing beyond the door: green paint, tiles, a bulb; the padded door leaf swung open inward along the wall
    R.box(sc, x0 - 1.6, -0.05, DOORL[0] - 1.0, x0, 0.0, DOORL[1] + 1.0, (150, 140, 130), tex={'T': W.tiles((200, 190, 170), (170, 150, 130))},
          tile=(0.6, 0.6))
    wall(sc, 'x', x0 - 1.4, DOORL[0] - 1.0, DOORL[1] + 1.0, 1, (70, 120, 96), L.tex('wall_podezd'), (1.0, 1.0), y1=HT)
    R.box(sc, x0 - 1.4, 0, DOORL[0] - 1.0, x0 - 0.01, HT, DOORL[0] - 0.98, (70, 120, 96))
    sign(sc, (x0 - 1.395, 1.5, 0.2), (1, 0, 0), 0.5, 0.36, ['ЛЮБА!', 'ПОТИШЕ!!!', '— 3 ЭТАЖ'], colors=[INK, RED, INK], border=INK, k=2.5)
    frustum(sc, x0 - 0.7, 0.2, HT - 0.2, 0.06, HT - 0.06, 0.04, (255, 236, 180), n=8); emit(sc, 1.6)
    R.box(sc, x0, 0, DOORL[0] - 0.08, x0 + 0.88, 2.04, DOORL[0] - 0.02, (110, 40, 40), tex={'F': L.tex('door_leather')}, tile=(0.9, 2.04))
    sign(sc, (x0 + 0.45, 1.65, DOORL[0] - 0.015), (0, 0, 1), 0.16, 0.12, ['52'], bg=(230, 200, 90), border=None, k=3)
    # the wall carpet + the «стенка» on the back wall, the karaoke on its right
    R.decal(sc, (11.0, 1.6, z0 + 0.005), (0, 0, 1), 1.8, 1.2, W.rug((140, 30, 50), (236, 200, 90), (30, 70, 90)), off=0.006)
    sx0, sx1 = 11.95, 12.95
    R.box(sc, sx0, 0, z0, sx1, 2.1, z0 + 0.42, (100, 62, 40), cols={'F': (124, 80, 52)})
    for y in (0.85, 1.35):
        R.box(sc, sx0 + 0.05, y, z0 + 0.42, sx1 - 0.05, y + 0.02, z0 + 0.43, (200, 220, 230))
        for k in range(5): frustum(sc, sx0 + 0.15 + k * 0.18, z0 + 0.25, y + 0.02, 0.04, y + 0.18, 0.05, (214, 236, 250), n=6)
    R.box(sc, 13.0, 0, z0, 13.85, 0.7, z0 + 0.45, (70, 50, 40), cols={'T': (90, 66, 50)})                        # TV stand
    R.box(sc, 12.95, 0.7, z0 + 0.05, 13.85, 1.95, z0 + 0.12, (24, 24, 28))                                        # the karaoke screen box
    for x in (14.0, 12.8):                                                                                        # speakers
        R.box(sc, x - 0.12, 0, z0 + 0.1, x + 0.12, 0.9, z0 + 0.4, (40, 36, 40))
        for y in (0.25, 0.65): R.decal(sc, (x, y, z0 + 0.405), (0, 0, 1), 0.18, 0.18, _woofer(), off=0.003)
    sign(sc, (13.4, 2.12, z0 + 0.13), (0, 0, 1), 0.9, 0.16, ['ГОЛОСИЩЕ-2000'], bg=(30, 30, 40), colors=[(255, 220, 90)], border=None, k=2.5)
    # the banner, balloons «8» «0», garlands
    sign(sc, (11.3, 2.4, z0 + 0.01), (0, 0, 1), 2.1, 0.3, ['С ЮБИЛЕЕМ, ЛЮБА!  80'], bg=(220, 40, 60), colors=[(255, 230, 90)], border=(255, 230, 90),
         k=2.0)
    for (x, z, c) in ((10.35, -2.75, (255, 200, 40)), (10.6, -2.6, (60, 160, 255)), (13.95, -0.2, (255, 80, 150)), (13.85, 0.15, (120, 220, 90))):
        _balloon(sc, x, z, 1.9, c)
    sign(sc, (10.45, 1.9, -2.2), (0, 0, 1), 0.36, 0.5, ['8'], bg=(255, 200, 40), colors=[RED], border=None, round_=6, k=2.5)
    sign(sc, (10.85, 1.9, -2.2), (0, 0, 1), 0.36, 0.5, ['0'], bg=(255, 200, 40), colors=[RED], border=None, round_=6, k=2.5)
    for k, y in enumerate((2.35, 2.2)):
        R.decal(sc, (12.1, y, z0 + 0.015), (0, 0, 1), 4.0, 0.12, _garland(k), off=0.012); emit(sc, 1.5)
        R.decal(sc, (x1 - 0.015, y, -0.8), (-1, 0, 0), 4.2, 0.12, _garland(k + 2), off=0.012); emit(sc, 1.5)
    # the table, chairs and the feast
    tx0, tx1, tz0, tz1, ty = TABLE
    R.box(sc, tx0, ty - 0.04, tz0, tx1, ty, tz1, (246, 246, 240))
    R.decal(sc, ((tx0 + tx1) / 2, ty - 0.14, tz1 + 0.002), (0, 0, 1), tx1 - tx0, 0.22, _cloth(), off=0.0)
    R.box(sc, tx0 + 0.02, ty - 0.25, tz0 + 0.02, tx1 - 0.02, ty - 0.04, tz1 - 0.02, (246, 246, 240))           # the hanging cloth
    for x in (tx0 + 0.1, tx1 - 0.14):
        for z in (tz0 + 0.1, tz1 - 0.14): R.box(sc, x, 0, z, x + 0.05, ty - 0.25, z + 0.05, (110, 70, 44))
    kinds = ['holo', 'olivie', 'shuba', 'holo', 'olivie', 'holo', 'shuba', 'holo']
    for i, kd in enumerate(kinds):
        _plate_food(sc, tx0 + 0.22 + i * 0.3, tz0 + 0.25 + 0.32 * (i % 2), ty, kd)
    for i in range(4):                                                                                               # compote jars + glasses
        frustum(sc, tx0 + 0.35 + i * 0.62, tz1 - 0.12, ty, 0.07, ty + 0.25, 0.07, (200, 80, 90), n=8)
        frustum(sc, tx0 + 0.55 + i * 0.62, tz1 - 0.15, ty, 0.03, ty + 0.1, 0.035, (220, 236, 250), n=6)
    frustum(sc, 12.1, -1.2, ty, 0.2, ty + 0.14, 0.2, (250, 230, 200), n=14)                                          # the «80» cake
    frustum(sc, 12.1, -1.2, ty + 0.14, 0.2, ty + 0.15, 0.2, (240, 120, 150), n=14)
    for k in range(8):
        a = 2 * math.pi * k / 8
        prism(sc, (12.1 + 0.13 * math.cos(a), ty + 0.15, -1.2 + 0.13 * math.sin(a)), (12.1 + 0.13 * math.cos(a), ty + 0.25, -1.2 + 0.13 * math.sin(a)),
              0.012, (120, 200, 255))
    sign(sc, (12.1, ty + 0.07, -1.0), (0, 0, 1), 0.2, 0.08, ['80'], bg=(250, 230, 200), colors=[RED], border=None, k=3)
    for (x, z) in ((11.2, -2.0), (11.9, -2.0), (12.6, -2.0)):
        L.chair(sc, x, z, (150, 100, 60))
    L.chair(sc, CHAIR[0], CHAIR[2], (150, 100, 60))                                                                 # the one Valera climbs
    # ceiling chandelier lit, the disco lamp
    frustum(sc, 12.1, -1.2, HT - 0.4, 0.25, HT - 0.2, 0.08, (255, 236, 180), n=12); emit(sc, 1.6)
    prism(sc, (12.1, HT - 0.2, -1.2), (12.1, HT, -1.2), 0.015, (60, 60, 60))
    frustum(sc, 13.4, 0.3, HT - 0.2, 0.1, HT, 0.05, (255, 120, 220), n=8); emit(sc, 1.8)
    sign(sc, (x0 + 0.004, 1.5, -1.3), (1, 0, 0), 0.6, 0.46, ['ТИШИНА', 'С 23:00', '(НЕ У НАС)'], colors=[INK, INK, RED], border=INK, k=2.5)


def _woofer():
    im = Image.new('RGBA', (24, 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([1, 1, 22, 22], fill=(70, 66, 70, 255)); d.ellipse([6, 6, 17, 17], fill=(30, 28, 30, 255)); d.ellipse([10, 10, 13, 13], fill=(120, 120, 120, 255))
    return np.array(im)


def _garland(seed=0):
    cols = [(255, 70, 80), (255, 220, 70), (90, 240, 120), (80, 160, 255), (255, 120, 230)]
    im = Image.new('RGBA', (96, 12), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(0, 3), (96, 3)], fill=(30, 50, 34, 255), width=1)
    for k in range(12):
        x = 4 + k * 8
        d.ellipse([x - 3, 4, x + 3, 11], fill=cols[(k + seed) % 5] + (255,)); d.point([(x - 1, 6)], fill=(255, 255, 240, 255))
    return np.array(im)


def build():
    sc = R.Scene(sky=(14, 20, 44))
    sc.fog = (np.array((20, 24, 40), np.float32), 12.0, 40.0)
    o, op = W.window_view, L.plate
    W.window_view = lambda day=True, **kw: o(False, **kw)                          # the k3d13 bedroom, at night
    L.plate = lambda w, h, lines, **kw: op(w, h, ['3:00'] if lines == ['7:00'] else lines,
                                           **(dict(kw, colors=[RED]) if lines == ['7:00'] else kw))
    try: S13._bedroom(sc)
    finally: W.window_view, L.plate = o, op
    _party(sc)
    sc.amb, sc.diff = 0.4, 0.3
    pts = [dict(pos=[1.7, 1.7, -1.1], color=[0.5, 0.6, 1.0], intensity=1.0, distance=5.0),         # 0 bedroom moonlight
           dict(pos=[0.35, 0.8, -2.0], color=[1.0, 0.4, 0.3], intensity=0.0, distance=2.5),        # 1 the alarm clock glow
           dict(pos=[12.1, 2.1, -1.2], color=[1.0, 0.86, 0.62], intensity=3.0, distance=7.0),      # 2 Lyuba's chandelier
           dict(pos=[13.4, 1.35, -2.5], color=[0.5, 0.6, 1.0], intensity=1.6, distance=3.5),       # 3 karaoke screen
           dict(pos=[13.4, 2.3, 0.3], color=[1.0, 0.4, 0.9], intensity=1.6, distance=4.5),         # 4 disco pink
           dict(pos=[10.5, 2.0, -2.0], color=[0.4, 1.0, 0.6], intensity=1.0, distance=4.0)]        # 5 disco green
    g = sc.__dict__.setdefault('gl', {})
    g.update(auto_points=False, points=pts, key=dict(type='sun', color=[0.5, 0.6, 1.0], intensity=0.25),
             hemi=[[0.55, 0.6, 0.85], [0.3, 0.24, 0.2], 0.4])
    return sc


_DY = {}


def screen(t):
    """the karaoke lyrics, the highlight sweeping along the line (8 states)"""
    ph = int((t * 1.2 % 1.0) * 8)
    k = ('scr', ph)
    if k not in _DY:
        sc = R.Scene()
        R.decal(sc, (KARAOKE[0], KARAOKE[1], -2.875), (0, 0, 1), 0.82, 0.47, _lyrics(ph / 8), off=0.0)
        _DY[k] = L.merge(None, sc)
    return (_DY[k], (0.0, 0.0, 0.0))
