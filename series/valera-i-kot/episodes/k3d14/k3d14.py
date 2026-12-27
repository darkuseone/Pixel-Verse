"""3D-скетч 14 «КТО ПОЁТ В ТРИ НОЧИ?!» (Валера и кот 3D, неделя 3 «Новые тарифы», серия 3, 20.12.2026). Three.js world, v2 post chain.
03:00. The ceiling thumps «Ой, мороз»: «Три часа ночи! Сейчас я им устрою!» — up to Lyuba's door: «Валерочка! Пришёл! Садись, у меня
юбилей!» — «Я пришёл ругаться!» — Zina with a plate: «Ругаться потом. Сначала холодец.» — the cat: «Пошёл ругаться.» — TWIST 03:40:
Valera on a chair with the mic: «Ой, мороз, моро-оз!» — Gena in the doorway with a pillow: «Николаич! Три часа ночи!» — «Гена, заходи!
Тут холодец!» — the cat: «Гена тоже пришёл ругаться.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import math
import numpy as np
import gl3d
gl3d.enable(hi=2)
import stage as ST
import r3d as R
import overlays as O
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import w3kit as W
ZOOM = 1.5                              # sprites read ~1.5× the naive vis estimate: frame wider


def KV(t, p, g, v, z=None): return W.KV(t, p, g, v * (ZOOM if z is None else z))


import set as S
import timeline as TL

V.MID = 0.85
V.comic()
R.SPRITE_Z = True

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ДАЛЬШЕ: ОТКРОЙ! ЭТО Я!'))
T0 = TL.T0
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'angry'), ('clock', 0, 'shout'), ('door', 0, 'angry'), ('valera', 0, 'shout'),
                                         ('holo', 0, 'stunned'), ('twist', 0, 'joy'), ('wave', 0, 'joy')]})
ROOM = S.build()
POST = W.Post(KIT)
cine = POST.cine


# ------------------------------------------------------------------ props in hands (2D, in the sprite)
def mic2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx, hy + 0.2), (hx, hy - 1.6), 0.28, 0.24, (30, 30, 34))
    F.cap(L_, (hx, hy - 1.9), (hx, hy - 1.9), 0.55, 0.55, (170, 174, 184))
    F.cap(L_, (hx - 0.15, hy - 2.05), (hx - 0.15, hy - 2.05), 0.18, 0.18, (236, 240, 246))


def holo2d(L_, h, t=0.0):
    hx, hy = h
    F.cap(L_, (hx - 1.9, hy - 0.2), (hx + 1.9, hy - 0.2), 0.35, 0.35, (250, 250, 250))                  # the plate
    w = 0.12 * math.sin(t * 17.0)                                                                        # the jelly trembles
    F.cap(L_, (hx - 1.2 + w, hy - 0.85), (hx + 1.2 + w, hy - 0.85), 0.6, 0.6, (214, 176, 120))
    F.cap(L_, (hx - 0.6 + w, hy - 1.0), (hx + 0.3 + w, hy - 1.0), 0.18, 0.18, (240, 120, 60))
    F.cap(L_, (hx + 0.7 + w * 1.4, hy - 1.15), (hx + 0.7 + w * 1.4, hy - 1.15), 0.14, 0.14, (250, 240, 200))


def pillow2d(L_, h):
    hx, hy = h
    F.cap(L_, (hx - 1.8, hy - 1.0), (hx + 1.8, hy - 1.0), 1.3, 1.3, (244, 240, 232))
    F.cap(L_, (hx - 1.2, hy - 1.4), (hx + 1.0, hy - 0.6), 0.25, 0.25, (220, 214, 204))


def valera(t, pos, pose='stand', **kw):
    kw.setdefault('base', (0.6, 0.0))
    sp = KIT.valera(t, pos, pose, outfit='home', **kw)
    sp['tint'] = (0.95, 0.94, 0.98); sp['side'] = None
    return sp


def valera_mic(t, pos, flip=False, **kw):
    return valera(t, pos, 'phone', flip=flip, hand_n=F.H(2.4, 18.6), prop_n=mic2d, **kw)


def granny(who, t, pos, expr='joy', plate=False, flip=False, **kw):
    if plate: kw.update(hand_n=F.H(3.4, 13.5), prop_n=lambda L_, h: holo2d(L_, h, t))
    sp = getattr(KIT, who)(t, pos, expr=expr, pose='stand', flip=flip, **kw)
    sp['tint'] = (1.0, 0.96, 0.92); sp['side'] = None
    return sp


def gena(t, pos, expr='shout', pillow=True, flip=False, plate=False, **kw):
    if pillow: kw.update(hand_n=F.H(3.0, 13.0), prop_n=pillow2d)
    if plate: kw.update(hand_n=F.H(3.4, 13.5), prop_n=lambda L_, h: holo2d(L_, h, t))
    sp = KIT.gena(t, pos, F.VPOSE['stand'], flip=flip, expr=expr, hat=False, **kw)
    sp['tint'] = (1.0, 0.96, 0.92); sp['side'] = None
    return sp


def cat(t, pos=S.CATD, pose='sit', **kw):
    sp = KIT.cat(t, pos, pose=pose, **kw)
    sp['tint'] = (1.0, 0.96, 0.92); sp['side'] = None
    return sp


def bop(t, k=1.0):
    """the party bobs to the beat"""
    return 0.02 * k * abs(math.sin(t * 2 * math.pi * 1.1))


def disco(t, on=True):
    """the two coloured disco lights sweep the room; the bedroom light stays still"""
    if not on: return dict(points=[None, dict(intensity=0.9), dict(intensity=0.0), dict(intensity=0.0), dict(intensity=0.0),
                                   dict(intensity=0.0)])
    a = t * 2.2
    hue = lambda ph: [0.5 + 0.5 * math.sin(a + ph), 0.5 + 0.5 * math.sin(a + ph + 2.1), 0.5 + 0.5 * math.sin(a + ph + 4.2)]
    return dict(points=[dict(intensity=0.0), dict(intensity=0.0), None, None,
                        dict(pos=[12.1 + 1.2 * math.cos(a), 2.3, -0.8 + 0.9 * math.sin(a)], color=hue(0.0), intensity=2.2),
                        dict(pos=[12.1 - 1.2 * math.cos(a * 0.8), 2.2, -0.8 - 0.9 * math.sin(a * 0.8)], color=hue(3.0), intensity=1.8)])


def shot(cam, t, spr, party=True, **kw):
    dyn = [S.screen(t)] if party else []
    return POST.shot(ROOM, cam, t, spr, look=kw.pop('look', 'night'), night=True, dyn=dyn, lights=disco(t, party), sat=1.2, **kw)


# ------------------------------------------------------------------ shots
VB = (S.VBED[0], 0.08, S.VBED[2])


def r_hook(t, u):
    """«Три часа ночи!» — Valera bolts upright in bed, moonlight, the ceiling lamp trembling to the bass"""
    tg = (VB[0], 1.3, VB[2])
    thump = 0.012 * abs(math.sin(t * 2 * math.pi * 1.1)) ** 6
    cam = cine([KV(0.0, (VB[0] + 1.0, 1.25, VB[2] + 1.6), tg, 1.75), KV(1.75, (VB[0] + 0.85, 1.25, VB[2] + 1.35), tg, 1.45)], u,
               hand=0.01 + thump, seed=1)
    return shot(cam, t, [valera(t, VB, 'sit', base=(0.5, 0.25))], party=False, focus=V.dist(cam, tg), dof=0.25,
                whip=V.whip_in(u, 0.1))


def r_clock(t, u):
    """«Сейчас я им устрою!» — the red «3:00», then the camera climbs to his furious face and the thumping ceiling"""
    ck = (0.35, 0.58, -2.165)
    tg1 = (VB[0], 1.3, VB[2])
    cam = cine([KV(0.0, (0.5, 0.68, -1.6), ck, 0.5, 1), KV(0.7, (0.55, 0.75, -1.55), ck, 0.55, 1),
                KV(2.13, (0.75, 1.3, -0.2), tg1, 1.9)], u, hand=0.008, seed=2)
    return shot(cam, t, [valera(t, VB, 'fist', base=(0.5, 0.25))], party=False, whip=V.whip_in(u, 0.1))


DOORP = (9.55, 0.0, 0.2)            # Valera on the landing, in the doorway
LY = (10.45, 0.0, 0.95)


def r_door(t, u):
    """«Валерочка! Пришёл!» — inside: Lyuba throws the door wide, the party behind the camera, Valera dark and angry on the landing"""
    tg = (10.0, 1.15, 0.45)
    cam = cine([KV(0.0, (12.4, 1.5, 0.55), tg, 2.2), KV(2.3, (12.1, 1.45, 0.5), tg, 1.95)], u, hand=0.008, seed=3)
    return shot(cam, t, [valera(t, DOORP, 'fist', flip=True), granny('lyuba', t, LY, 'joy', look=-0.6)], whip=V.whip_in(u, 0.1))


def r_party(t, u):
    """«Садись, у меня юбилей!» — fly over the feast: холодец, оливье, the «80» cake, Zina and Raisa, balloons, the karaoke"""
    cam = cine([KV(0.0, (10.8, 1.8, 1.6), (11.7, 1.2, -1.4), 2.8), KV(2.18, (12.9, 1.7, 1.3), (12.3, 1.2, -1.6), 2.8)], u,
               hand=0.006, seed=4)
    spr = [granny('zina', t, (S.ZT[0], bop(t), S.ZT[2]), 'joy'), granny('raisa', t, (S.RT[0], bop(t + 0.3), S.RT[2]), 'smug', flip=True),
           granny('lyuba', t, (10.75, 0.0, 0.1), 'joy', look=0.5)]
    return shot(cam, t, spr, whip=V.whip_in(u, 0.12))


VIN = (10.5, 0.0, 0.3)             # Valera just inside the door


def r_valera(t, u):
    """«Я пришёл ругаться!» — Valera, stern, finger up, the garlands blinking behind him"""
    tg = (VIN[0], 1.6, VIN[2])
    cam = cine([KV(0.0, (11.75, 1.55, 1.1), tg, 1.55), KV(2.0, (11.6, 1.55, 1.0), tg, 1.35)], u, hand=0.006, seed=5)
    return shot(cam, t, [valera(t, VIN, 'point', flip=True)], focus=V.dist(cam, tg), dof=0.3, whip=V.whip_in(u, 0.12))


ZP = (11.1, 0.0, 0.05)


def r_holo(t, u):
    """«Ругаться потом. Сначала холодец.» — Zina pushes the trembling холодец under his nose"""
    tg = ((ZP[0] + VIN[0]) / 2, 1.35, 0.15)
    cam = cine([KV(0.0, (11.35, 1.45, 2.3), tg, 2.0), KV(2.84, (11.2, 1.42, 2.0), tg, 1.7)], u, hand=0.006, seed=6)
    return shot(cam, t, [valera(t, VIN, 'stand', flip=True), granny('zina', t, ZP, 'smug', plate=True, flip=True)],
                whip=V.whip_in(u, 0.12))


def r_cat(t, u):
    """«Пошёл ругаться.» — the cat at the door, deadpan, the legs and the feast behind"""
    tg = (S.CATD[0], 0.35, S.CATD[2])
    cam = cine([KV(0.0, (11.35, 0.55, 1.45), tg, 1.0), KV(1.43, (11.25, 0.5, 1.35), tg, 0.85)], u, hand=0.004, seed=7)
    return shot(cam, t, [cat(t)], focus=V.dist(cam, tg), dof=0.45, whip=V.whip_in(u, 0.12))


CH = S.CHAIR


def r_twist(t, u):
    """TWIST 03:40 — flash: Valera on the chair with the mic, the grannies clapping, the karaoke blazing"""
    tg = (CH[0], 1.6, CH[2])
    cam = cine([KV(0.0, (12.0, 1.9, 1.6), tg, 2.3), KV(0.9, (12.0, 1.7, 1.15), tg, 1.9)], u,
               hand=0.008 + (0.02 if 0.3 < u < 0.6 else 0.0), seed=8)
    fl = max(0.0, 1 - abs(u - 0.4) / 0.12) * 0.7
    spr = [valera_mic(t, CH), granny('zina', t, (S.ZT[0], bop(t), S.ZT[2]), 'joy'), granny('raisa', t, (S.RT[0], bop(t + 0.3), S.RT[2]), 'joy')]
    return shot(cam, t, spr, flash=fl, whip=V.whip_in(u, 0.14))


def r_sing(t, u):
    """«Ой, мороз, моро-оз!» — close on him singing, eyes shut, the karaoke lyrics behind"""
    tg = (CH[0], CH[1] + 1.55, CH[2])
    cam = cine([KV(0.0, (11.35, 2.0, 1.05), tg, 1.55), KV(1.9, (11.5, 1.95, 0.85), tg, 1.3)], u, hand=0.006, seed=9)
    return shot(cam, t, [valera_mic(t, CH)], focus=V.dist(cam, tg), dof=0.25, whip=V.whip_in(u, 0.12))


def r_dance(t, u):
    """«Не морозь меня!» — wide: the whole jubilee sways, Lyuba dances by the door, disco light sweeping"""
    cam = cine([KV(0.0, (13.7, 1.8, 2.1), (11.8, 1.3, -0.9), 2.9), KV(1.93, (12.9, 1.8, 2.4), (11.6, 1.35, -0.9), 2.9)], u,
               hand=0.008, seed=10)
    spr = [valera_mic(t, CH), granny('zina', t, (S.ZT[0], bop(t), S.ZT[2]), 'joy'), granny('raisa', t, (S.RT[0], bop(t + 0.3), S.RT[2]), 'joy'),
           granny('lyuba', t, (10.75 + 0.12 * math.sin(t * 4), bop(t, 2), 0.1), 'joy')]
    return shot(cam, t, spr, whip=V.whip_in(u, 0.12))


GD = (9.6, 0.0, 0.2)


def r_gena(t, u):
    """«Николаич! Три часа ночи!» — Gena in the doorway: pyjama vest, pillow under the arm, furious"""
    tg = (GD[0], 1.3, GD[2])
    cam = cine([KV(0.0, (11.8, 1.5, 0.95), tg, 2.1), KV(2.42, (11.5, 1.45, 0.8), tg, 1.8)], u, hand=0.008, seed=11)
    return shot(cam, t, [gena(t, GD, 'shout', flip=True)], whip=V.whip_in(u, 0.12))


def r_wave(t, u):
    """«Гена, заходи! Тут холодец!» — Valera from the chair waves him in with the mic, Gena hesitating in the door"""
    tg = (11.3, 1.35, 0.0)
    cam = cine([KV(0.0, (13.0, 1.7, 2.7), tg, 2.5), KV(3.02, (12.8, 1.65, 2.5), tg, 2.3)], u, hand=0.008, seed=12)
    gx = GD[0] + 0.9 * min(1.0, max(0.0, (u / 3.02 - 0.12) / 0.5))
    spr = [valera(t, CH, 'point', flip=True), gena(t, (gx, 0.0, GD[2]), 'normal' if u < 1.7 else 'happy', flip=True)]
    return shot(cam, t, spr, whip=V.whip_in(u, 0.12))


def r_button(t, u):
    """«Гена тоже пришёл ругаться.» — the cat in the foreground; behind: Gena with холодец, Valera singing, pillow forgotten"""
    cp = (11.7, 0.0, 0.7)
    tg = (11.45, 0.85, -0.2)
    cam = cine([KV(0.0, (12.0, 0.75, 2.4), tg, 2.2), KV(3.13, (11.95, 0.75, 2.2), tg, 2.0)], u, hand=0.005, seed=13)
    spr = [cat(t, cp), gena(t, (11.1, bop(t), -0.45), 'joy', pillow=False, plate=True), valera_mic(t, CH),
           granny('lyuba', t, (10.6, 0.0, 0.3), 'joy', look=0.6)]
    return shot(cam, t, spr, whip=V.whip_in(u, 0.12))


SHOT = dict(hook=r_hook, clock=r_clock, door=r_door, party=r_party, valera=r_valera, holo=r_holo, cat=r_cat, twist=r_twist, sing=r_sing,
            dance=r_dance, gena=r_gena, wave=r_wave, button=r_button)


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 1, ['3 ЧАСА НОЧИ!'], hook_t=(0.06, 2.0), hook_y=150,
              stickers=[(O.sticker('ЮБИЛЕЙ 80!', fg=(255, 220, 90), size=64), T0['party'] + 0.3, T0['valera'] + 0.4, 540, 380),
                        (O.sticker('03:40', fg=(255, 120, 100), size=84), TL.TWIST + 0.35, T0['dance'], 540, 380),
                        (O.sticker('УЖЕ НЕ РУГАЕТСЯ', fg=(140, 210, 255), size=56), T0['wave'] + 0.6, T0['button'] + 0.6, 540, 380)],
              flashes=[TL.TWIST + 0.35], mosaics=[T0['door'], T0['gena']], cap_y={'button': 1650}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
