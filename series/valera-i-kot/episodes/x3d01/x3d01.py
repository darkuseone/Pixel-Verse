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


def shot(scene, keys, t, u, sprites, dyn=(), lamp_flicker=0.0, bokeh=4, warm=0.08):
    cam = R.cam_at([(k[0], k[1], k[2], k[3]) for k in keys], u)
    big, zb, c2 = R.render_hi(scene, cam, sprites, dyn=dyn)
    if lamp_flicker and (int(t * 17) % 7 == 0): big[:] = (big * 0.6).astype(np.uint8)
    return finish(big, t, bokeh, warm)


CAB_Z = -3.15                                    # depth of the middle of the cabin
POS_V, POS_Z, POS_C = (-0.28, 0, -3.25), (0.32, 0, -3.55), (0.28, 0, -2.85)


def cab_sprites(t, vpose='stand', vflip=False, zexpr='smug', valera_in=True, zlook=-0.5):
    s = [zina(t, POS_Z, zexpr, zlook, flip=True), cat(t, POS_C)]
    if valera_in: s.insert(0, valera(t, POS_V, vpose, vflip))
    return s


# ================================================================ shots
CC = (0.0, 1.15, -3.15)                          # cabin centre


def wide(t0x=0.9, z=-0.4, y=1.5, fov=50):
    return ((t0x, y, z), CC, fov)


def r_hook(t, u):
    """«Застряли! Между этажами!» — dollhouse cutaway of the cabin in the dark shaft; it jolts; the camera pushes in on Valera"""
    jolt = 0.05 * math.sin(t * 60) * max(0, 1 - t / 0.6)
    keys = [(0.0, (1.6, 2.1 + jolt, 2.2), (0.0, 1.2, -3.15), 50), (2.6, (0.5, 1.6 + jolt, -0.6), (-0.2, 1.4, -3.2), 46)]
    pose = dict(F.VPOSE['shout'], n=(6.0 + 1.5 * math.sin(t * 18), 24.0))
    return shot(cabin(0.7, None, 0.0, t), keys, t, u, cab_sprites(t, pose, zexpr='angry'), lamp_flicker=1.0)


def r_zina(t, u):
    keys = [(0.0, (-0.1, 1.45, -1.3), (0.3, 1.35, -3.55), 46), (3.0, (-0.25, 1.4, -1.45), (0.3, 1.4, -3.55), 42)]
    return shot(cabin(0.75, None, 0.0, t), keys, t, u, [zina(t, (0.3, 0, -3.55), 'angry', -0.6, flip=True, cu=True), cat(t, POS_C)])


def r_bell(t, u):
    """«Без паники! Двадцать лет в армии!» — Valera jabs the alarm button; the camera arcs round him to the panel"""
    keys = [(0.0, (-0.6, 1.45, -0.9), (0.3, 1.3, -2.8), 52), (2.9, (-0.2, 1.4, -1.3), (0.45, 1.25, -2.75), 46)]
    jab = abs(math.sin(t * 9))
    pose = dict(F.VPOSE['point'], n=(8.0 + 2.5 * jab, 15.5))
    lit = 9 if int(t * 6) % 2 else None
    return shot(cabin(0.8, lit, 0.0, t), keys, t, u, [valera(t, (0.0, 0, -3.0), pose, False, base=(0.9, 0.0)), cat(t, POS_C)])


def r_speaker(t, u, k=1.0):
    """the dispatcher speaks through the speaker grille (equaliser lit); slow push-in"""
    lvl = min(1.0, mouth('nina', t, 2.2))
    keys = [(0.0, (-0.2, 1.62, -2.0), (0.62, 1.6, -2.7), 46), (2.7, (0.05, 1.62, -2.3), (0.62, 1.62, -2.7), 38)]
    return shot(cabin(0.8, None, max(0.05, lvl), t), keys, t, u, [])


def r_v_shout(t, u):
    keys = [(0.0, (0.35, 1.55, -1.45), (-0.25, 1.65, -3.25), 44), (1.5, (0.3, 1.6, -1.6), (-0.25, 1.7, -3.25), 40)]
    return shot(cabin(0.8, None, 0.0, t), keys, t, u, [valera(t, POS_V, 'fist', False, base=(0.9, 0.0), cu=True)])


def r_hatch(t, u):
    """«Операция "Люк"!» — low angle from outside the cut-away cabin: Valera pushes the ceiling hatch open"""
    up = sm((u - 1.1) / 0.5)
    keys = [(0.0, (0.6, 0.35, -0.7), (-0.05, 1.8, -3.2), 60), (3.0, (0.3, 0.45, -1.0), (-0.05, 1.9, -3.2), 56)]
    pose = dict(F.VPOSE['overhead'], n=(1.5, 28.5 + 2 * up), f=(-0.5, 28.0 + 2 * up))
    return shot(cabin(0.8, None, 0.0, t), keys, t, u, [valera(t, (-0.05, 0.05 * up, -3.0), pose, False, base=(0.3, 0.8)), cat(t, POS_C)])


def r_cat(t, u):
    keys = [(0.0, (0.35, 0.55, -1.6), (0.28, 0.45, -2.85), 40), (2.4, (0.25, 0.5, -1.8), (0.28, 0.45, -2.85), 36)]
    return shot(cabin(0.8, None, 0.0, t), keys, t, u, [cat(t, POS_C, cu=True)])


def r_roof(t, u, dur=0.6):
    """Valera's head and torso pop out of the hatch into the dark shaft"""
    up = sm(u / 0.5)
    sp = valera(t, (0.0, 2.22 - 1.15 + 0.4 * up, -3.15), 'proud', False, base=(0.6, 0.3), cut_y=2.23)
    keys = [(0.0, (1.3, 3.6, 0.6), (0.1, 2.6, -3.15), 52), (dur, (1.1, 3.5, 0.3), (0.1, 2.65, -3.15), 50)]
    return shot(SHAFT, keys, t, u, [sp], dyn=S3.cabin_outside(0.0), warm=-0.05)


def r_gena(t, u):
    """TWIST: the lobby — the doors slide open from outside, Gena walks in, indicator «1» above the doorway; the camera cranes round"""
    op = sm(u / 0.6)
    keys = [(0.0, (-1.6, 1.8, 2.7), (0.0, 1.2, -2.6), 56), (4.2, (-0.6, 1.6, 2.2), (0.0, 1.25, -2.8), 50)]
    gz = lerp(0.8, -1.6, sm(u / 3.0))
    spr = [gena(t, (lerp(1.4, 0.6, sm(u / 3.0)), 0, gz), F.VPOSE['overhead'] if 1.0 < u < 2.6 else F.vwalk(t, 7.0, 0.4), flip=True),
           zina(t, POS_Z, 'stunned', 0.5), cat(t, POS_C)]
    return shot(LOBBY, keys, t, u, spr, dyn=S3.door_leaves(op), bokeh=6)


def r_zina_up(t, u):
    """«Валера. Мы на первом.» — Zina looks up at the open hatch; the camera tilts up after her gaze"""
    keys = [(0.0, (0.1, 1.35, -0.9), (0.3, 1.35, -3.55), 46), (2.3, (0.0, 1.2, -1.1), (0.1, 1.9, -3.3), 54)]
    return shot(cabin(0.85, 1, 0.0, t), keys, t, u, [zina(t, (0.3, 0, -3.55), 'smug', 0.0, flip=True, cu=True), cat(t, POS_C)])


def r_v_roof(t, u):
    """«Отставить! Я… проверяю шахту!» — Valera on the cabin roof, saluting with dignity"""
    sp = valera(t, (0.0, 2.22, -3.0), 'salute' if u > 1.2 else 'stand', False, base=(0.6, 0.4)); sp['eps'] = 0.7
    keys = [(0.0, (1.2, 3.4, 0.4), (0.2, 3.0, -3.1), 48), (3.0, (0.8, 3.3, -0.4), (0.2, 3.05, -3.1), 44)]
    return shot(SHAFT, keys, t, u, [sp], dyn=S3.cabin_outside(0.0), warm=-0.05)


def r_gena_press(t, u):
    """«Ну проверь! Мне на девятый!» — Gena in the cabin presses 9; the doors slide shut on the camera"""
    cl = sm((u - 1.6) / 0.5)
    keys = [(0.0, (0.9, 1.5, 0.9), (0.0, 1.25, -3.0), 50), (2.4, (0.2, 1.45, -0.2), (0.0, 1.25, -3.0), 46)]
    spr = [gena(t, (0.05, 0, -2.85), dict(F.VPOSE['point'], n=(9.0, 15.0)), flip=False), zina(t, POS_Z, 'smug', 0.3), cat(t, POS_C)]
    return shot(LOBBY, keys, t, u, spr, dyn=S3.door_leaves(1 - cl), bokeh=6)


def r_rush(t, u):
    """the cabin rushes up the shaft with Valera on the roof, floor numbers fly past; the camera chases it from the side"""
    y = 9.0 * sm(u / 2.4) ** 1.4
    sp = valera(t, (0.0, y + 2.22, -3.0), 'shout', False, base=(0.4, 0.8)); sp['eps'] = 0.7
    cy = y * 0.9 + 2.6
    keys = [(0.0, (1.2, cy + 0.8, 0.6), (0.1, y + 2.6, -3.15), 56)]
    return shot(SHAFT, keys, t, 0.0, [sp], dyn=S3.cabin_outside(y), warm=-0.05)


def r_cat_end(t, u):
    """«Лифт. Поехал.» — inside the cabin, the cat looks into the camera; the light trembles; CUT"""
    keys = [(0.0, (0.35, 0.55, -1.55), (0.28, 0.45, -2.85), 40), (2.1, (0.3, 0.52, -1.75), (0.28, 0.45, -2.85), 36)]
    return shot(cabin(0.9, 9, 0.0, t), keys, t, u, [cat(t, POS_C, cu=True)], lamp_flicker=0.0)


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
