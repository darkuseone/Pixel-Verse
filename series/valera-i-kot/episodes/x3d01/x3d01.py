"""Спецвыпуск 3D «Лифт застрял?!» (owner 02.12.2026: «как в том видео — свой мир в 3D, камера летает, герои в своей одежде,
постсоветский антураж, ~30–40 с, новая серия»). Flat 2D heroes from the S01 folk rig (live faces, S03 body) as billboards inside a
low-poly 3D world (engine/r3d.py): the lift cabin, the shaft, the ground-floor lobby; the camera never stops.
Story: the lift stops with a clunk — «Застряли! Между этажами!» Valera, Zina (her serial in 5 minutes) and the cat. The alarm bell,
the dispatcher (Nina) through a crackling speaker: «Ожидайте мастера. — Сколько?! — До понедельника.» «Операция "Люк"!» — Valera
climbs out through the roof hatch into the dark shaft. TWIST: the doors slide open from outside — Gena: «О, Зина! А вы чего стоите?
Кнопку нажать забыли?» The lift has been standing on the ground floor all along. Zina, looking up at the hatch: «Валера. Мы на
первом.» — «Отставить! Я… проверяю шахту!» — Gena steps in, presses 9: «Ну проверь! Мне на девятый!» The cabin rushes up with Valera on
the roof: «Стой! Сто-о-ой!» Cat inside: «Лифт. Поехал.» CUT.
  python3 x3d01.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
import stage as ST
import r3d as R
import overlays as O
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import folkgena as G
from props import vikit as K
from props import mimic as M
from props import vikfest as VF
import atmos as A
import set3d as S3
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЕЩЁ 3D? ПИШИ «ДА»'))
talk = EPI.talk
T0 = TL.T0
CANVAS = np.zeros((640, 360, 3), np.uint8)

LOBBY = S3.lobby()
SHAFT = S3.shaft_scene()
_CAB = {}


def cabin(lamp, lit, spk, t):
    key = (round(lamp, 1), lit, round(spk, 1), int(t * 12) if spk > 0 else 0)
    if key not in _CAB:
        if len(_CAB) > 40: _CAB.clear()
        _CAB[key] = S3.cabin_scene(lamp_on=lamp, lit=lit, speaker=spk, t=t)
    return _CAB[key]


# ---------------------------------------------------------------- faces
def _tr(pairs): return [(T0[n] + dt if isinstance(n, str) else n, e) for n, dt, e in pairs]


FV = M.Face(_tr([(0.0, 0, 'panic'), ('zina', 0, 'stunned'), ('bell', 0, 'command'), ('speaker', 0, 'stunned'), ('v_shout', 0, 'shout'),
                 ('speaker2', 0, 'shock'), ('hatch', 0, 'proud'), ('roof', 0, 'command'), ('gena', 0, 'proud'), ('gena', 1.5, 'stunned'),
                 ('zina_up', 0, 'shock'), ('v_roof', 0, 'command'), ('v_roof', 1.2, 'proud'), ('gena_press', 0, 'stunned'),
                 ('rush', 0, 'panic')]), (F.VX,), seed=2)


def mouth(who, t, k=1.7): return M.mouth(talk, who, t, k)


BW, BH = 720, 1280                               # hero canvas: big enough that no pose (arms up, hat) is ever cut by its edge
_BGRID = None


def bake(fn, unit=None, feet=None):
    """draw a folk-rig hero on a 720×1280 canvas → RGBA billboard (fixed: the old 360×640 canvas cut heads/hands with a straight
    edge on close-ups — owner 03.12.2026). Hero: 25 units = 1.75 m, unit 42 → 1050 px tall, feet at (360, 1200)."""
    global _BGRID
    import scene as SC
    unit, feet = 42.0, (360.0, 1200.0)
    if _BGRID is None:
        yy, xx = [a.astype(np.float32) + 0.5 for a in np.mgrid[0:BH, 0:BW]]
        _BGRID = (xx, yy)
    ST.set_px(1)
    SC.W, SC.H = BW, BH; SC.XX, SC.YY = _BGRID
    try:
        CH = ST.Chars()
        fn(CH, _cam(feet, unit))
        img = np.zeros((BH, BW, 4), np.uint8); img[..., :3] = CH.col; img[..., 3] = CH.m * 255
    finally:
        ST.set_px(1)
    return dict(img=img, anchor=feet, ppm=unit * 25 / 1.75)


def _cam(feet, unit):
    """the same mapping as View.cam: unit coords (1000 ± x, 1000 − h) → canvas px around the feet"""
    return ST.ACam(1000.0, 1000.0, feet[0], feet[1], unit)


def tint(sp, k):
    sp = dict(sp); im = sp['img'].copy()
    im[..., :3] = np.clip(im[..., :3].astype(np.float32) * np.array(k, np.float32), 0, 255).astype(np.uint8)
    sp['img'] = im
    return sp


def valera(t, pos, pose='stand', flip=False, unit=22.0, base=(0.6, 0.0), cut_y=None, cu=False, **kw):
    m = mouth('valera', t); E = FV.speak(t, m); E['blink'] = 1.0 if FV.blink(t) else 0.0
    P = F.VPOSE[pose] if isinstance(pose, str) else pose
    kw.setdefault('hat', 'ushanka')
    sp = bake(lambda CH, c: F.valera(CH, ST.ACam(c.ax, c.ay, c.sx, c.sy, c.sc, flip) if flip else c, P, t, m, E, 'home',
                                     look=FV.look(t, base), body='s3', **kw))
    sp['pos'] = (pos[0], pos[1] + M.bob(t, m) * 0.004, pos[2])
    if cut_y is not None: sp['cut_y'] = cut_y
    return sp


def zina(t, pos, expr='smug', look=0.4, unit=22.0, flip=False, cu=False):
    sp = bake(lambda CH, c: F.babushka(CH, ST.ACam(c.ax, c.ay, c.sx, c.sy, c.sc, flip) if flip else c, t, 'zina', 'stand',
                                       mouth('zina', t, 2.0), expr, look=look))
    sp['pos'] = pos; return sp


def gena(t, pos, pose=None, unit=22.0, flip=False, expr='happy', cu=False):
    P = pose or F.VPOSE['stand']
    sp = bake(lambda CH, c: G.gena(CH, ST.ACam(c.ax, c.ay, c.sx, c.sy, c.sc, flip) if flip else c, P, t, mouth('gena', t), expr))
    sp['pos'] = pos; return sp


def cat(t, pos, pose='sit', unit=22.0, lid=None, cu=False):
    m = mouth('cat', t, 2.0)
    l = lid if lid is not None else (1.0 if (t % 4.3) < 0.1 else max(0.25, 0.55 - 0.25 * m))
    sp = bake(lambda CH, c: F.cat(CH, ST.ACam(c.ax, c.ay, c.sx, c.sy, c.sc * 0.42, False), t=t, pose=pose, mouth=m, lid=l))
    sp['pos'] = pos
    return sp


# ---------------------------------------------------------------- frame
def finish(big, t, bokeh=6, warm=0.08, dust=True):
    if dust: A.motes(big, t, n=30, col=(255, 236, 190), seed=3, px=4, a=0.55)
    VF.festive(big, t, bokeh=bokeh, motes=0, sat=1.25, con=1.08, warm=warm)
    return big


def shot(scene, cam, t, sprites, dyn=(), lamp_flicker=0.0, bokeh=4, warm=0.08, focus=None, dof=0.0, whip=0.0):
    """cam: r3d.Cam (low res); sprites: list or fn(cam2) -> list (so a hand can be aimed at a 3D point through the camera);
    focus/dof: depth of field (metres, strength); whip: whip-pan smear 0..1"""
    c2 = R.scaled(cam)
    spr = sprites(c2) if callable(sprites) else sprites
    big, zb, _ = R.render_hi(scene, cam, spr, dyn=dyn)
    if dof and focus: R.dof(big, zb, focus, dof)
    if lamp_flicker and (int(t * 17) % 7 == 0): big[:] = (big * 0.6).astype(np.uint8)
    finish(big, t, bokeh, warm)
    if whip: R.whip(big, whip)
    return big


def whip_in(u, d=0.14):
    return max(0.0, 1 - u / d) if u < d else 0.0


def dist(cam, p):
    return float(np.linalg.norm(np.array(p, np.float32) - cam.pos))


CZM, ROOF = S3.CZM, S3.ROOF
POS_V, POS_Z, POS_C = (-0.38, 0, -3.45), (0.42, 0, -3.8), (0.42, 0, -2.85)
BELL = (0.79, 1.07, -2.7)                         # the yellow alarm button at the bottom of the panel (right wall)
B9 = (0.79, 1.21, -2.64)                          # button «9»
HATCH = (0.0, S3.CH, CZM)


def cab_sprites(t, vpose='stand', vflip=False, zexpr='smug', valera_in=True, zlook=-0.5):
    s = [zina(t, POS_Z, zexpr, zlook, flip=True), cat(t, POS_C)]
    if valera_in: s.insert(0, valera(t, POS_V, vpose, vflip))
    return s


def hand_to(c2, pos, world, pose, key='n', flip=False):
    """pose with the near (or far) hand aimed at a 3D point"""
    dx, dy = R.aim(c2, dict(pos=pos, ppm=42 * 25 / 1.75), world)
    P = dict(F.VPOSE[pose] if isinstance(pose, str) else pose)
    P[key] = ((-dx if flip else dx), dy)
    return P


# ================================================================ shots
def r_hook(t, u):
    """«Застряли! Между этажами!» — crane down the dark shaft onto the hanging cabin (dollhouse cutaway), it jolts; swoop into Valera"""
    jolt = 0.06 * math.sin(t * 55) * max(0, 1 - u / 0.5)
    keys = [(0.0, (1.9, 4.2, 2.6), (0.0, 1.0, CZM), 52), (1.2, (1.2, 2.4, 0.9), (-0.1, 1.2, CZM), 48),
            (2.95, (0.35, 1.6, -1.15), (-0.3, 1.45, POS_V[2]), 42)]
    cam = R.cine(keys, u, hand=0.015 + jolt, seed=1, roll=lambda tt: 4 * jolt * 10)
    pose = dict(F.VPOSE['shout'], n=(6.0 + 1.5 * math.sin(t * 18), 24.0))
    return shot(cabin(0.7, None, 0.0, t), cam, t, cab_sprites(t, pose, zexpr='angry'), lamp_flicker=1.0,
                focus=dist(cam, POS_V) if u > 2.0 else None, dof=0.8)


def r_zina(t, u):
    """«У меня сериал через пять минут!» — a slow orbit round Zina, background soft"""
    keys = [(0.0, (-0.3, 1.5, -1.6), (POS_Z[0], 1.4, POS_Z[2]), 40), (1.3, (0.05, 1.45, -1.45), (POS_Z[0], 1.42, POS_Z[2]), 38),
            (2.6, (0.45, 1.4, -1.6), (POS_Z[0], 1.44, POS_Z[2]), 36)]
    cam = R.cine(keys, u, hand=0.012, seed=2)
    return shot(cabin(0.75, None, 0.0, t), cam, t, [zina(t, POS_Z, 'angry', -0.6, flip=True), cat(t, POS_C)], focus=dist(cam, POS_Z), dof=1.0)


def r_bell(t, u):
    """«Без паники! Двадцать лет в армии!» — over Valera's shoulder the camera arcs to the panel; his finger jabs the ALARM button"""
    vp = (0.32, 0, -3.0)
    keys = [(0.0, (-0.55, 1.75, -1.5), (0.55, 1.25, -2.85), 48), (1.8, (-0.15, 1.55, -1.75), (0.7, 1.2, -2.75), 42),
            (3.7, (0.25, 1.35, -1.9), (0.78, 1.12, -2.7), 36)]
    cam = R.cine(keys, u, hand=0.01, seed=3)
    jab = 0.06 * abs(math.sin(t * 9))
    lit = 9 if int(t * 6) % 2 else None

    def spr(c2):
        tgt = (BELL[0] - 0.02 - jab, BELL[1], BELL[2])
        return [valera(t, vp, hand_to(c2, vp, tgt, 'point'), False, base=(0.9, 0.0)), cat(t, POS_C)]
    return shot(cabin(0.8, lit, 0.0, t), cam, t, spr, whip=whip_in(u), focus=dist(cam, BELL), dof=0.7)


def r_speaker(t, u, k=1.0):
    """insert: the dispatcher speaks through the speaker grille (equaliser lit); slow push with a slight Dutch tilt"""
    lvl = min(1.0, mouth('nina', t, 2.2))
    sp = (0.8, 1.62, -2.7)
    keys = [(0.0, (-0.05, 1.7, -2.05), sp, 44), (2.7, (0.25, 1.64, -2.35), sp, 32)]
    cam = R.cine(keys, u, hand=0.006, seed=4, roll=-6 if k > 1 else 5)
    return shot(cabin(0.8, None, max(0.05, lvl), t), cam, t, [], focus=dist(cam, sp), dof=1.2)


def r_v_shout(t, u):
    """«Сколько ждать?!» — a fast low-angle punch-in on Valera, Dutch angle"""
    keys = [(0.0, (0.55, 1.05, -1.3), (POS_V[0], 1.6, POS_V[2]), 50), (1.4, (0.25, 1.25, -2.15), (POS_V[0], 1.62, POS_V[2]), 44)]
    cam = R.cine(keys, u, hand=0.02, seed=5, roll=-8)
    return shot(cabin(0.8, None, 0.0, t), cam, t, [valera(t, POS_V, 'fist', False, base=(0.9, 0.0)), zina(t, POS_Z, 'angry', -0.6, flip=True)],
                whip=whip_in(u), focus=dist(cam, POS_V), dof=1.0)


def r_hatch(t, u):
    """«Операция "Люк"! Эвакуирую гражданских!» — a crane up from the floor following his arms to the ceiling hatch;
    the camera stays outside the cutaway so the whole cabin is in frame (real proportions: 1.75 m man, 2.4 m cabin)"""
    vp = (0.0, 0.06 * sm((u - 0.9) / 0.4), CZM + 0.25)
    keys = [(0.0, (0.9, 0.5, 0.3), (0.0, 1.0, CZM), 54), (1.6, (0.7, 1.4, 0.2), (0.0, 1.6, CZM), 52),
            (3.0, (0.5, 2.3, -0.2), (0.0, 2.1, CZM), 50)]
    cam = R.cine(keys, u, hand=0.012, seed=6)
    up = sm((u - 1.2) / 0.5)

    def spr(c2):
        tgt = (HATCH[0] + 0.12, HATCH[1] - 0.02 + 0.1 * up, HATCH[2] + 0.1)
        P = hand_to(c2, vp, tgt, 'overhead')
        P = hand_to(c2, vp, (tgt[0] - 0.25, tgt[1], tgt[2]), P, key='f')
        return [valera(t, vp, P, False, base=(0.3, 0.8)), zina(t, POS_Z, 'stunned', -0.3, flip=True), cat(t, POS_C)]
    return shot(cabin(0.8, None, 0.0, t), cam, t, spr)


def r_cat(t, u):
    """«Так точно. Герой.» — the cat on the floor; behind it Valera's legs dangle as he climbs out"""
    keys = [(0.0, (0.75, 0.5, -1.75), (POS_C[0], 0.42, POS_C[2]), 40), (2.4, (0.55, 0.48, -1.95), (POS_C[0], 0.45, POS_C[2]), 34)]
    cam = R.cine(keys, u, hand=0.008, seed=7)
    lift = 0.8 + 0.6 * sm(u / 2.0)
    return shot(cabin(0.8, None, 0.0, t), cam, t, [cat(t, POS_C), valera(t, (0.0, lift, CZM + 0.25), 'overhead', False, base=(0.3, 0.8))],
                focus=dist(cam, POS_C), dof=1.3)


def r_roof(t, u, dur=0.6):
    """the shaft: the camera dives down from above as Valera's head and shoulders pop out of the hatch"""
    up = sm(u / 0.5)
    vp = (0.0, ROOF - 1.15 + 0.45 * up, CZM + 0.28)
    keys = [(0.0, (1.0, ROOF + 2.6, -1.0), (0.0, ROOF + 0.3, CZM), 52), (dur, (0.9, ROOF + 1.3, -0.9), (0.0, ROOF + 0.4, CZM), 50)]
    cam = R.cine(keys, u, hand=0.01, seed=8)
    sp = valera(t, vp, 'proud', False, base=(0.6, 0.3), cut_y=ROOF + 0.01)
    return shot(SHAFT, cam, t, [sp], dyn=S3.cabin_outside(0.0), warm=-0.05)


def r_gena(t, u):
    """TWIST: «vertigo» (dolly zoom) on Zina as the doors slide open from the lobby — the world stretches; then Gena walks in"""
    op = sm(u / 0.6)
    if u < 1.3:
        cam = R.dolly_zoom((POS_Z[0], 1.35, POS_Z[2]), (-0.25, 0.08, 1.0), 26, 62, 6.0, u / 1.3)
    else:
        keys = [(1.3, (-1.6, 1.6, 2.0), (0.0, 1.2, -2.8), 62), (4.3, (-0.6, 1.5, 2.4), (0.1, 1.25, -2.8), 50)]
        cam = R.cine(keys, u, hand=0.012, seed=9)
    gz = lerp(0.9, -1.6, sm((u - 1.2) / 2.4))
    gx = lerp(1.5, 0.6, sm((u - 1.2) / 2.4))
    spr = [zina(t, POS_Z, 'stunned', 0.5), cat(t, POS_C)]
    if u > 1.1: spr.insert(0, gena(t, (gx, 0, gz), F.VPOSE['overhead'] if 2.2 < u < 3.4 else F.vwalk(t, 7.0, 0.4), flip=True))
    return shot(LOBBY, cam, t, spr, dyn=S3.door_leaves(op), bokeh=6, whip=whip_in(u))


def r_zina_up(t, u):
    """«Валера. Мы на первом.» — Zina, then the camera tilts up her gaze to the open hatch (Valera's boots dangle in it)"""
    keys = [(0.0, (0.15, 1.4, -1.6), (POS_Z[0], 1.38, POS_Z[2]), 40), (1.2, (0.05, 1.25, -1.75), (0.2, 1.7, -3.5), 46),
            (2.3, (0.0, 1.1, -1.9), (0.0, 2.25, CZM), 52)]
    cam = R.cine(keys, u, hand=0.01, seed=10)
    return shot(cabin(0.85, 1, 0.0, t), cam, t, [zina(t, POS_Z, 'smug', 0.0, flip=True), cat(t, POS_C)], focus=dist(cam, POS_Z), dof=0.6)


def r_v_roof(t, u):
    """«Отставить! Я… проверяю шахту!» — Valera standing on the cabin roof; a heroic low-angle orbit round him"""
    vp = (0.0, ROOF, CZM + 0.3)
    keys = [(0.0, (1.3, ROOF + 0.6, 0.0), (0.0, ROOF + 1.1, CZM), 50), (1.5, (0.2, ROOF + 0.4, 0.3), (0.0, ROOF + 1.15, CZM), 48),
            (3.0, (-1.0, ROOF + 0.7, 0.0), (0.0, ROOF + 1.1, CZM), 46)]
    cam = R.cine(keys, u, hand=0.01, seed=11)
    sp = valera(t, vp, 'salute' if u > 1.2 else 'proud', False, base=(0.6, 0.4)); sp['eps'] = 0.7
    return shot(SHAFT, cam, t, [sp], dyn=S3.cabin_outside(0.0), warm=-0.05, focus=dist(cam, vp), dof=0.7)


def r_gena_press(t, u):
    """«Ну проверь! Мне на девятый!» — inside the cabin over Gena's shoulder: his finger lands on «9», the doors slide shut"""
    cl = sm((u - 1.5) / 0.6)
    gp = (0.35, 0, -2.95)
    keys = [(0.0, (-0.75, 1.75, -0.9), (0.5, 1.35, -2.85), 50), (2.4, (-0.45, 1.6, -1.25), (0.7, 1.25, -2.7), 42)]
    cam = R.cine(keys, u, hand=0.01, seed=12)

    def spr(c2):
        P = hand_to(c2, gp, (B9[0] - 0.02, B9[1], B9[2]), dict(F.VPOSE['point']))
        return [gena(t, gp, P, flip=False), zina(t, POS_Z, 'smug', 0.3), cat(t, POS_C)]
    return shot(cabin(0.85, 9 if u > 0.9 else None, 0.0, t), cam, t, spr, focus=dist(cam, B9), dof=0.6)


def r_rush(t, u):
    """the camera waits at floor 3 in the shaft; the cabin with Valera on the roof rushes up past the lens; whip at the end"""
    y = 9.5 * sm(u / 2.3) ** 1.6
    vp = (0.0, y + ROOF, CZM + 0.3)
    sp = valera(t, vp, 'shout', False, base=(0.4, 0.8)); sp['eps'] = 0.7
    cy = 2 * S3.FLOOR_H + 1.2 + min(y, 7.0) * 0.55
    keys = [(0.0, (1.0, cy, -0.6), (0.0, y + ROOF + 1.0, CZM), 58)]
    cam = R.cine(keys, 0.0, hand=0.02 + 0.03 * sm(u / 1.5), seed=13, roll=lambda tt: 6 * math.sin(tt * 3))
    return shot(SHAFT, cam, t, [sp], dyn=S3.cabin_outside(y), warm=-0.05, whip=max(0.0, (u - 2.1) / 0.3) * 0.8)


def r_cat_end(t, u):
    """«Лифт. Поехал.» — inside the speeding cabin: the cat looks into the lens, the cabin shudders; CUT"""
    keys = [(0.0, (0.7, 0.5, -1.65), (POS_C[0], 0.45, POS_C[2]), 40), (2.1, (0.6, 0.5, -1.85), (POS_C[0], 0.47, POS_C[2]), 34)]
    cam = R.cine(keys, u, hand=0.02, seed=14, roll=lambda tt: 2 * math.sin(tt * 31))
    return shot(cabin(0.9, 9, 0.0, t), cam, t, [cat(t, POS_C)], focus=dist(cam, POS_C), dof=1.3)


SHOT = dict(hook=r_hook, zina=r_zina, bell=r_bell, speaker=r_speaker, v_shout=r_v_shout, speaker2=r_speaker, hatch=r_hatch, cat=r_cat,
            roof=r_roof, gena=r_gena, zina_up=r_zina_up, v_roof=r_v_roof, gena_press=r_gena_press, rush=r_rush, cat_end=r_cat_end,
            end=lambda t, u: r_cat_end(t, u + 1.9))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['ЛИФТ ЗАСТРЯЛ?!'], hook_t=(0.06, 2.5), hook_y=150,
              stickers=[(O.sticker('ДО ПОНЕДЕЛЬНИКА', fg=(255, 236, 120), size=60), T0['speaker2'] + 0.9, T0['hatch'], 540, 420),
                        (O.sticker('ОПЕРАЦИЯ «ЛЮК»', fg=(120, 220, 255), size=58), T0['hatch'] + 0.3, T0['cat'], 540, 420),
                        (O.sticker('1 ЭТАЖ', fg=(255, 120, 110), size=90), TL.TWIST + 0.4, T0['zina_up'] + 0.6, 540, 420),
                        (O.sticker('9 ЭТАЖ', fg=(255, 236, 120), size=80), T0['rush'] + 0.6, T0['cat_end'], 540, 420)],
              flashes=[TL.TWIST, T0['rush']], mosaics=[T0['roof']],
              cap_y={'speaker': 1560, 'speaker2': 1560, 'cat': 1600, 'cat_end': 1600, 'roof': 1600, 'v_roof': 1600, 'rush': 1600},
              cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    big = np.ascontiguousarray(big)
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
