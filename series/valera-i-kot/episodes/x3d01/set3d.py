"""3D sets for the special «Лифт застрял?!» (engine/r3d.py): the ground-floor lobby of a panel block, the lift cabin (cutaway),
the lift shaft. Textures: series/valera-i-kot/tex/*.png (xAI swatches, pixelised); signs and panels drawn in code (rusigns.plate).
Metres; the lift doorway is in the lobby back wall at z = -2.4, the cabin sits behind it (z -3.85 … -2.45)."""
import sys, pathlib, math
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image, ImageDraw
import r3d as R
import overlays as O
from props import rusigns as RS

TEX = pathlib.Path(__file__).resolve().parents[2] / 'tex'
INK, RED, BLUE, PAPER = (34, 30, 30), (186, 30, 34), (40, 60, 150), (244, 238, 220)
FLOOR_H = 2.8
CX, CZ0, CZ1, CH = 0.8, -4.15, -2.45, 2.4      # cabin half-width, back/front, height (03.12: roomier, the heroes keep real size)
ROOF = CH + 0.07
CZM = (CZ0 + CZ1) / 2


def tex(name, size=96, colors=None):
    im = Image.open(TEX / f'{name}.png').convert('RGB').resize((size, size), Image.BOX)
    if colors: im = im.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    return np.array(im)


def plate(w, h, lines, **kw):
    return RS.plate(w, h, lines, **kw)


def rgba(im):
    a = np.array(im)
    if a.shape[-1] == 3: a = np.concatenate([a, np.full(a.shape[:2] + (1,), 255, np.uint8)], -1)
    return a


# ---------------------------------------------------------------- code-drawn textures
def t_panel(lit=None):
    """the cabin button panel: brushed steel, 9 round buttons + a yellow bell; lit: the lit button number or None"""
    W, H = 60, 150
    im = Image.new('RGB', (W, H), (160, 166, 176)); d = ImageDraw.Draw(im)
    for y in range(0, H, 3): d.line([(0, y), (W, y)], fill=(150, 156, 166))
    d.rectangle([0, 0, W - 1, H - 1], outline=(60, 64, 72), width=2)
    f = O.pfont(12)
    for i in range(9):
        n = i + 1; cx = 18 + (i % 2) * 24; cy = 16 + (i // 2) * 22
        on = lit == n
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=(255, 200, 80) if on else (70, 70, 78), outline=(30, 30, 34), width=2)
        d.text((cx - 4, cy - 7), str(n), font=f, fill=(40, 30, 20) if on else (220, 220, 220))
    d.ellipse([18, 122, 42, 146], fill=(240, 200, 40), outline=(30, 30, 34), width=2)          # the bell (alarm)
    d.polygon([(30, 127), (25, 140), (35, 140)], fill=(60, 40, 20))
    return rgba(im)


def t_speaker(level=0.0, t=0.0):
    """speaker grille; level>0 → glowing equaliser bars (the dispatcher speaks)"""
    W, H = 60, 40
    im = Image.new('RGB', (W, H), (60, 62, 70)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(30, 30, 34), width=2)
    for i in range(8):
        x = 6 + i * 6.5
        hh = 4 + (level * 26 * (0.5 + 0.5 * math.sin(t * 23 + i * 1.7))) if level > 0 else 3
        c = (120, 255, 150) if level > 0 else (90, 92, 100)
        d.rectangle([x, H / 2 - hh / 2, x + 3, H / 2 + hh / 2], fill=c)
    return rgba(im)


def t_indicator(floor):
    W, H = 50, 34
    im = Image.new('RGB', (W, H), (30, 20, 20)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W - 1, H - 1], outline=(120, 120, 130), width=3)
    f = O.pfont(22)
    d.text((14, 3), str(floor), font=f, fill=(255, 70, 50))
    d.polygon([(40, 8), (36, 16), (44, 16)], fill=(255, 70, 50))
    return rgba(im)


def t_door(seed=1):
    """a sliding lift door leaf: dull painted steel with scratches and a sticker"""
    W, H = 40, 150
    rng = np.random.default_rng(seed)
    im = Image.new('RGB', (W, H), (122, 126, 120)); d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = rng.integers(2, W - 2), rng.integers(2, H - 2)
        d.line([(x, y), (x + rng.integers(-6, 7), y + rng.integers(-3, 4))], fill=(160, 164, 158))
    d.rectangle([0, 0, W - 1, H - 1], outline=(70, 72, 70), width=2)
    return rgba(im)


def t_mailboxes():
    W, H = 160, 70
    im = Image.new('RGB', (W, H), (80, 110, 150)); d = ImageDraw.Draw(im)
    for r in range(3):
        for c in range(6):
            x, y = 4 + c * 26, 4 + r * 22
            d.rectangle([x, y, x + 22, y + 18], fill=(96, 130, 176), outline=(40, 50, 70), width=2)
            d.rectangle([x + 4, y + 4, x + 18, y + 7], fill=(30, 36, 50))
            d.text((x + 8, y + 9), str(1 + r * 6 + c), font=O.pfont(8), fill=(230, 230, 240))
    for (x, y) in ((30, 10), (82, 32), (134, 54)):
        d.polygon([(x, y), (x + 8, y - 6), (x + 14, y + 2)], fill=(250, 250, 240))                # flyers sticking out
    return rgba(im)


def t_lamp(on=1.0):
    im = Image.new('RGB', (40, 20), (40, 40, 40)); d = ImageDraw.Draw(im)
    c = tuple(int(v * (0.35 + 0.65 * on)) for v in (255, 246, 210))
    d.rectangle([2, 2, 37, 17], fill=c, outline=(80, 80, 80))
    return rgba(im)


def t_hatch():
    im = Image.new('RGB', (40, 40), (90, 70, 50)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 39, 39], outline=(30, 24, 18), width=3)
    d.line([(6, 20), (34, 20)], fill=(30, 24, 18), width=2)
    d.ellipse([16, 26, 24, 34], fill=(200, 190, 160))
    return rgba(im)


# ---------------------------------------------------------------- sets
LIFT_TEX = tex('lift_wall', 96, 48)
WALL_TEX = tex('wall_podezd', 128, 64)
FLOOR_TEX = tex('floor_tiles', 96, 40)
SHAFT_TEX = tex('shaft_wall', 96, 40)
RUBBER = np.array(Image.new('RGB', (8, 8), (54, 50, 50)))


def cabin_interior(sc, y=0.0, lamp_on=1.0, lit=None, speaker=0.0, t=0.0, hatch_open=False, add=True):
    """cabin seen from the open front (cutaway): back, side walls, floor, ceiling + panel, speaker, rules sign, graffiti"""
    x0, x1, z0, z1, h = -CX, CX, CZ0, CZ1, CH
    R.box(sc, x0, y, z0, x1, y + h, z1, (210, 200, 190), inside=True, faces='BLRTD',
          tex={'B': LIFT_TEX, 'L': LIFT_TEX, 'R': LIFT_TEX, 'D': RUBBER}, cols={'T': (120, 96, 70)},
          tile={'B': (0.8, h), 'L': (0.85, h), 'R': (0.85, h), 'D': (0.5, 0.5)})
    R.decal(sc, (0, y + h - 0.01, CZM - 0.5), (0, -1, 0), 0.5, 0.25, t_lamp(lamp_on), up=(0, 0, -1))
    R.decal(sc, (0, y + h - 0.01, CZM), (0, -1, 0), 0.6, 0.6, t_hatch(), up=(0, 0, -1))
    R.decal(sc, (x1, y + 1.25, z1 - 0.25), (-1, 0, 0), 0.18, 0.45, t_panel(lit))
    R.decal(sc, (x1, y + 1.62, z1 - 0.25), (-1, 0, 0), 0.18, 0.12, t_speaker(speaker, t))
    R.decal(sc, (x1, y + 1.82, z1 - 0.25), (-1, 0, 0), 0.24, 0.07, plate(40, 12, ['ДИСПЕТЧЕР'], bg=(250, 236, 120), colors=[INK], border=INK, pad=1))
    R.decal(sc, (0.25, y + 1.45, z0), (0, 0, 1), 0.62, 0.42,
            plate(62, 42, ['ПРАВИЛА ЛИФТА', '1. НАЖМИТЕ', 'КНОПКУ ЭТАЖА', '2. ЖДИТЕ'], bg=PAPER, colors=[RED, INK, INK, INK],
                  weights=[1, 0.8, 0.8, 0.6], border=(120, 110, 90), pad=2))
    R.decal(sc, (x0, y + 1.35, z0 + 0.55), (1, 0, 0), 0.6, 0.18, plate(60, 16, ['ЗДЕСЬ БЫЛ ГЕНА'], bg=(110, 80, 56), colors=[(250, 240, 180)],
                                                                         border=None, pad=1, hand=True, tilt=-5))
    R.decal(sc, (x0, y + 0.8, z0 + 0.9), (1, 0, 0), 0.4, 0.22, plate(40, 22, ['ВАЛЕРА', '+ НИНА'], bg=(110, 80, 56), colors=[(255, 160, 190), (255, 160, 190)],
                                                                      border=None, pad=1, hand=True, tilt=4))


def lobby():
    sc = R.Scene(sky=(26, 24, 30))
    sc.fog = (np.array((40, 36, 44), np.float32), 9.0, 22.0)
    sc.sun = np.array([0.3, 0.85, 0.45]); sc.sun /= np.linalg.norm(sc.sun)
    X0, X1, Z0, Z1, H = -3.2, 3.2, -2.4, 3.0, 2.9
    R.box(sc, X0, 0, Z0, X1, H, Z1, (230, 230, 220), inside=True, faces='LRTD', tex={'L': WALL_TEX, 'R': WALL_TEX, 'D': FLOOR_TEX},
          cols={'T': (220, 216, 200)}, tile={'L': (1.6, H), 'R': (1.6, H), 'D': (0.9, 0.9)})
    # back wall in three pieces around the lift doorway (x ±0.55, h 2.1)
    for (a, b, y0, y1) in ((X0, -0.55, 0, H), (0.55, X1, 0, H), (-0.55, 0.55, 2.1, H)):
        R.box(sc, a, y0, Z0 - 0.05, b, y1, Z0, (230, 230, 220), faces='F', tex={'F': WALL_TEX}, tile={'F': (1.6, None)} if y0 == 0 else None)
    for (a, b, y0, y1) in ((-0.65, -0.55, 0, 2.2), (0.55, 0.65, 0, 2.2), (-0.65, 0.65, 2.1, 2.2)):     # steel door frame
        R.box(sc, a, y0, Z0, b, y1, Z0 + 0.04, (110, 116, 120))
    cabin_interior(sc)
    R.decal(sc, (0, 2.42, Z0), (0, 0, 1), 0.34, 0.22, t_indicator(1))
    R.decal(sc, (0.85, 1.25, Z0), (0, 0, 1), 0.12, 0.22, t_panel(None)[:40])
    R.decal(sc, (-1.55, 1.45, Z0), (0, 0, 1), 0.9, 0.5, plate(90, 50, ['ЛИФТ РАБОТАЕТ!', 'НАЖИМАЙТЕ', 'КНОПКУ ЭТАЖА'], bg=(255, 236, 120),
                                                                colors=[RED, INK, INK], weights=[1, 0.8, 0.8], border=INK, pad=2.5, tilt=-2))
    R.decal(sc, (1.7, 1.55, Z0), (0, 0, 1), 0.7, 0.35, plate(70, 34, ['ПОВЕРКА', 'СЧЁТЧИКОВ — 5 000'], bg=PAPER, colors=[BLUE, INK],
                                                                 border=(120, 110, 90), pad=2, tilt=3))
    R.decal(sc, (2.6, 0.9, Z0), (0, 0, 1), 0.7, 0.2, plate(70, 18, ['НЕ КУРИТЬ!'], bg=(200, 40, 50), colors=[(255, 240, 220)], border=INK, pad=1.5))
    R.decal(sc, (-2.4, 0.75, Z0), (0, 0, 1), 0.7, 0.22, plate(70, 20, ['ЗИНА ВИДИТ ВСЁ'], bg=(120, 150, 120), colors=[(250, 250, 240)],
                                                                  border=None, pad=1, hand=True, tilt=-4))
    R.decal(sc, (X0, 1.25, -0.8), (1, 0, 0), 1.3, 0.55, t_mailboxes())
    R.decal(sc, (X0, 1.85, 1.2), (1, 0, 0), 0.8, 0.5, plate(80, 50, ['ОБЪЯВЛЕНИЕ', 'УК «УЮТ»: МАСТЕР', 'ПО ЛИФТАМ —', 'ПО ПОНЕДЕЛЬНИКАМ'],
                                                                  bg=PAPER, colors=[RED, INK, INK, RED], weights=[1, 0.6, 0.6, 0.6],
                                                                  border=(120, 110, 90), pad=2))
    R.box(sc, X1 - 0.25, 0.2, -1.6, X1 - 0.05, 0.85, -0.4, (196, 190, 176))                       # radiator
    for i in range(6): R.box(sc, X1 - 0.27, 0.22, -1.55 + i * 0.2, X1 - 0.24, 0.83, -1.48 + i * 0.2, (170, 164, 150))
    for i in range(5):                                                                             # stairs up on the right
        R.box(sc, 1.7, 0, 0.6 + i * 0.32, X1, 0.17 * (i + 1), 0.92 + i * 0.32, (150, 120, 100))
    R.box(sc, 1.62, 0, 0.6, 1.7, 1.1, 2.3, (90, 60, 40))                                          # banister
    R.cylinder(sc, -2.6, 2.3, 0.22, 0, 0.45, (170, 90, 60), n=8)                                    # ficus pot
    R.box(sc, -0.3, H - 0.06, 0.2, 0.3, H - 0.01, 0.5, (255, 240, 200))                           # ceiling lamp
    sc.lights.append(((0, 2.7, 0.3), (1.0, 0.85, 0.6), 7.0, 1.0))
    sc.lights.append(((0, 1.9, -3.1), (1.0, 0.95, 0.8), 3.0, 0.8))
    return sc


def door_leaves(open_=0.0, y=0.0):
    """the two sliding leaves (dynamic meshes): closed in the doorway, slide behind the wall when open"""
    out = []
    tx = t_door(1)
    for side in (-1, 1):
        m = R.Mesh()
        x0, x1 = (-0.55, 0.0) if side < 0 else (0.0, 0.55)
        z = -2.43
        m.quad((x0, 0, z), (x1, 0, z), (x1, 2.1, z), (x0, 2.1, z), (200, 200, 200), 900 + side, tx)
        out.append((m, (side * 0.56 * open_, y, 0)))
    return out


def cabin_scene(lamp_on=1.0, lit=None, speaker=0.0, t=0.0):
    """the cabin as a dollhouse cutaway hanging in the dark shaft: shaft walls behind, steel rim around the open front, cables"""
    sc = R.Scene(sky=(14, 12, 16))
    sc.fog = (np.array((20, 18, 24), np.float32), 7.0, 18.0)
    cabin_interior(sc, lamp_on=lamp_on, lit=lit, speaker=speaker, t=t)
    R.box(sc, -1.8, -4, -4.9, 1.8, 8, 0.5, (150, 150, 150), inside=True, faces='BLR', tex={'B': SHAFT_TEX, 'L': SHAFT_TEX, 'R': SHAFT_TEX},
          tile=(0.9, 0.9))
    e = CX + 0.08
    for (a, b, y0, y1) in ((-e, -CX, -0.1, ROOF), (CX, e, -0.1, ROOF), (-e, e, CH, ROOF), (-e, e, -0.12, 0.0)):
        R.box(sc, a, y0, CZ1, b, y1, CZ1 + 0.05, (150, 150, 140))
    R.box(sc, -CX - 0.04, -0.12, CZ0 - 0.05, CX + 0.04, -0.02, CZ1 + 0.03, (90, 90, 92), faces='F')
    for x in (-0.12, 0.0, 0.12): R.box(sc, x, ROOF, CZ0 + 0.1, x + 0.025, 9.0, CZ0 + 0.14, (40, 40, 44))
    for x in (-1.7, 1.6): R.box(sc, x, -4, CZM - 0.05, x + 0.05, 8, CZM + 0.05, (110, 114, 120))
    for n in (0, 1):
        R.decal(sc, (-1.8, 1.7 + n * FLOOR_H, -1.0), (1, 0, 0), 0.5, 0.5, plate(30, 30, [str(n + 1)], bg=(200, 200, 190), colors=[RED], border=None, pad=2))
    sc.lights.append(((0, 2.2, CZM), (1.0, 0.92, 0.75), 3.4, 0.9 * lamp_on + 0.1))
    sc.amb = 0.42 + 0.25 * lamp_on
    return sc


def shaft_scene():
    sc = R.Scene(sky=(8, 8, 12))
    sc.fog = (np.array((14, 14, 20), np.float32), 4.0, 26.0)
    x0, x1, z0, z1 = -1.1, 1.1, -4.45, -2.3
    R.box(sc, x0, -3, z0, x1, 30, z1, (180, 180, 180), inside=True, faces='BLR', tex={'B': SHAFT_TEX, 'L': SHAFT_TEX, 'R': SHAFT_TEX},
          tile=(0.9, 0.9))
    for x in (x0 + 0.06, x1 - 0.1):                                                                 # guide rails
        R.box(sc, x, -3, CZM - 0.05, x + 0.04, 30, CZM + 0.05, (120, 124, 130))
    R.box(sc, -0.55, -3, z0 + 0.02, -0.25, 30, z0 + 0.08, (60, 60, 66))                             # counterweight track
    for n in range(1, 10):
        y = (n - 1) * FLOOR_H
        R.decal(sc, (x0, y + 1.7, -3.6), (1, 0, 0), 0.5, 0.5, plate(30, 30, [str(n)], bg=(200, 200, 190), colors=[RED], border=None, pad=2))
        R.decal(sc, (x1, y + 1.7, -2.8), (-1, 0, 0), 0.5, 0.5, plate(30, 30, [str(n)], bg=(200, 200, 190), colors=[RED], border=None, pad=2))
        R.box(sc, x0, y - 0.05, z1 - 0.02, x1, y + 0.05, z1, (90, 90, 96))                         # floor slab edge
    sc.amb = 0.5
    return sc


def cabin_outside(y=0.0, hatch_open=True):
    """cabin exterior + roof (dynamic, rides up and down the shaft): steel box, hatch, cables, a red lamp"""
    m = R.Mesh()
    sc = R.Scene()
    R.box(sc, -CX - 0.04, -0.1, CZ0 - 0.05, CX + 0.04, ROOF, CZ1 + 0.03, (150, 150, 140), faces='TLRF', cols={'T': (110, 110, 104)})
    R.box(sc, -0.3, ROOF, CZM - 0.3, 0.3, ROOF + 0.015, CZM + 0.3, (20, 16, 14), faces='T')                 # the open hatch hole (centre)
    if hatch_open: R.box(sc, -0.32, ROOF, CZM - 0.92, 0.32, ROOF + 0.04, CZM - 0.32, (110, 86, 60))           # the lid lying open behind
    R.box(sc, -0.7, ROOF, CZ0 + 0.02, 0.7, ROOF + 0.2, CZ0 + 0.17, (80, 80, 86))                             # crossbeam at the back
    for x in (-0.12, 0.0, 0.12): R.box(sc, x, ROOF + 0.2, CZ0 + 0.07, x + 0.025, 40.0, CZ0 + 0.11, (40, 40, 44))
    R.box(sc, 0.6, ROOF, CZ1 - 0.18, 0.68, ROOF + 0.1, CZ1 - 0.08, (255, 60, 50))                            # red lamp
    for mm in sc.meshes:
        m.tris += mm.tris; m.cols += mm.cols; m.sids += mm.sids; m.uvs += mm.uvs; m.texs += mm.texs
    return [(m, (0, y, 0))]
