"""3D-скетч 3 «Я только спросить» (Валера и кот 3D, 09.12.2026). A polyclinic queue. «Граждане! Я только спросить!» — Zina: «Мы тут все —
только спросить. С шести утра.» — Lyuba: «А я спросить — ещё с прошлого вторника.» — «Двадцать лет в армии! Ветеранам — без очереди!» —
Zina: «А мы — ветераны очереди.» — «Тогда — по-пластунски.» He crawls under the grannies' feet into the room. Nina in a white coat:
«Слушаю.» TWIST: «Я только спросить: кто последний?» — «Вы. Следующий!» The queue: «Ну?! Что сказали?!» — «Последний — я.» — Lyuba:
«А мы тогда — кто?» — Zina: «А мы — только спросить.» — the cat on the next chair with a ticket: «А я — после тебя.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
import stage as ST
import r3d as R
import overlays as O
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
import set as S
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ПЛАЦКАРТ'))
T0 = TL.T0
CUTS, NAMES = TL.CUTS + [TL.DUR], TL.NAMES          # per-shot render (python3 kNN.py shots <i|name>)
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'proud'), ('zina', 0, 'stunned'), ('veteran', 0, 'proud'), ('row', 0, 'stunned'),
                                         ('crawl', 0, 'command'), ('doctor', 0, 'joy'), ('twist', 0, 'tender'), ('exit', 0, 'tired'),
                                         ('last', 0, 'defeated')]})
SC = S.build()
CZ = S.CZ
ZP, LP = (-0.5, 0.47, CZ + 0.05), (-1.15, 0.47, CZ + 0.05)            # grannies on chairs (bench anchor = seat)
DX, DZ = S.DESK
NP = (DX, 0.78, DZ - 0.25)                                             # Nina behind the desk (desk line)
LAST = S.CHAIRS[0]                                                     # the last chair of the queue


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


VS = (0.6, 0, 0.3)                                                     # Valera standing by the queue


def queue(t, look=0.5, zexpr='smug', lexpr='tired' if False else 'normal'):
    """the regulars: Zina and Lyuba on chairs, Semenych and Kolyan standing at the wall, a pensioner Gena on a chair"""
    return [KIT.zina(t, ZP, zexpr, look=look, pose='sit'), KIT.lyuba(t, LP, lexpr, look=look, pose='sit'),
            KIT.semenych(t, (-2.45, 0, CZ + 0.25), F.VPOSE['stand'], flip=look < 0), KIT.kolyan(t, (-3.4, 0, CZ + 0.3), F.VPOSE['stand'], flip=look < 0)]


def crawl_sprite(t, pos, flip=False):
    """Valera on his belly: the standing billboard turned 90° (head first)"""
    sp = KIT.valera(t, (0, 0, 0), dict(F.VPOSE['point'], n=(12.0, 20.0), f=(10.0, 19.0)), base=(0.9, 0.0), expr='command')
    img = np.rot90(sp['img'], -1 if not flip else 1)
    sp['img'] = np.ascontiguousarray(img)
    h, w = img.shape[:2]
    sp['anchor'] = (w / 2 - 0.0, h * 0.5 + 190.0)
    sp['pos'] = pos
    return sp


def r_hook(t, u):
    """«Граждане! Я только спросить!» — Valera marches along the queue; the camera crabs back in front of him"""
    vx = lerp(-3.8, VS[0], sm(u / 2.6))
    keys = [KV(0.0, (-2.0, 1.5, 1.9), (-3.6, 1.4, 0.3), 1.8), KV(2.7, (1.6, 1.5, 2.0), (0.0, 1.25, 0.0), 2.6)]
    cam = R.cine(keys, u, hand=0.015, seed=1)
    spr = [KIT.valera(t, (vx, 0, 0.3), F.vwalk(t, 9.0, 0.5) if u < 2.5 else 'point', base=(0.0, 0.0))] + queue(t, 0.6)
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (vx, 1.4, 0.3)), dof=0.4)


def r_zina(t, u):
    keys = [KV(0.0, (-0.9, 1.15, 1.2), (ZP[0], 1.0, ZP[2]), 1.5), KV(3.4, (-0.8, 1.15, 1.0), (ZP[0], 1.05, ZP[2]), 1.3)]
    cam = R.cine(keys, u, hand=0.01, seed=2)
    spr = queue(t, 0.6) + [KIT.valera(t, VS, 'stand', base=(-0.9, 0.3))]
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (ZP[0], 1.0, ZP[2])), dof=0.6)


def r_lyuba(t, u):
    keys = [KV(0.0, (-0.4, 1.0, 1.0), (LP[0], 1.0, LP[2]), 1.4), KV(3.5, (-0.6, 1.05, 0.9), (LP[0], 1.05, LP[2]), 1.25)]
    cam = R.cine(keys, u, hand=0.01, seed=3)
    spr = queue(t, 0.6, lexpr='sad')
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (LP[0], 1.0, LP[2])), dof=0.6)


def r_veteran(t, u):
    """«Двадцать лет в армии! Ветеранам — без очереди!» — low hero angle, push-in"""
    keys = [KV(0.0, (1.3, 0.8, 2.2), (VS[0], 1.3, VS[2]), 2.3), KV(3.9, (1.1, 0.85, 1.9), (VS[0], 1.4, VS[2]), 1.8)]
    cam = R.cine(keys, u, hand=0.01, seed=4)
    spr = [KIT.valera(t, VS, 'proud', base=(-0.9, 0.0))] + queue(t, 0.6)
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (VS[0], 1.4, VS[2])), dof=0.5)


def r_row(t, u):
    """«А мы — ветераны очереди.» — the whole row from the front, everybody turns to him; slow truck"""
    keys = [KV(0.0, (-0.6, 1.3, 2.2), (-1.3, 0.95, CZ), 2.6), KV(2.3, (-1.0, 1.3, 2.2), (-1.3, 0.95, CZ), 2.5)]
    cam = R.cine(keys, u, hand=0.01, seed=5)
    spr = queue(t, 0.7) + [KIT.valera(t, VS, 'stand', base=(-0.9, 0.0))]
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (-1.2, 1.0, CZ)), dof=0.4)


def r_crawl(t, u):
    """«Тогда — по-пластунски.» — he drops and crawls under their feet to the door; a patient leaves, he slips in"""
    cx = lerp(0.2, 2.0, sm((u - 0.8) / 1.6))
    cz = lerp(0.25, -1.4, sm((u - 2.1) / 0.6))
    ang = 85 * sm((u - 1.7) / 0.4)
    keys = [KV(0.0, (1.2, 1.5, 2.0), (VS[0], 1.35, VS[2]), 2.1), KV(0.8, (1.0, 0.5, 1.6), (0.6, 0.4, 0.1), 1.6),
            KV(2.7, (3.0, 0.55, 1.4), (2.0, 0.45, -0.6), 1.9)]
    cam = R.cine(keys, u, hand=0.015, seed=6)
    v = (KIT.valera(t, VS, 'salute', base=(-0.9, 0.0)) if u < 0.8 else crawl_sprite(t, (cx, 0, cz)))
    spr = queue(t, -0.6) + [v]
    return KIT.shot(SC, cam, t, spr, dyn=S.door(ang), whip=V.whip_in(abs(u - 0.8), 0.12) if u > 0.7 else 0.0)


def r_doctor(t, u):
    """«Слушаю.» — inside: Nina in the white coat at the desk, Valera pops up in front of it"""
    keys = [KV(0.0, (3.2, 1.5, -1.6), (DX, 1.25, DZ), 2.0), KV(1.3, (3.1, 1.5, -1.7), (DX, 1.3, DZ), 1.8)]
    cam = R.cine(keys, u, hand=0.01, seed=7)
    spr = [KIT.nina(t, NP, 'bored', look=0.5, outfit='doctor'), KIT.valera(t, (DX - 0.45, 0, DZ + 0.75), 'stand', base=(0.6, -0.2))]
    return KIT.shot(SC, cam, t, spr, dyn=S.door(85), focus=V.dist(cam, (DX, 1.3, DZ)), dof=0.5)


def r_twist(t, u):
    """TWIST «Я только спросить: кто последний?» — «Вы. Следующий!»: push on Valera's polite face, swing to Nina"""
    n2 = T0['twist'] + (TL.CLIP['v4'] + TL.PAD) - t
    keys = [KV(0.0, (1.0, 1.5, -1.5), (DX - 0.45, 1.5, DZ + 0.75), 1.6), KV(2.8, (1.1, 1.5, -1.6), (DX - 0.45, 1.55, DZ + 0.75), 1.25),
            KV(3.4, (2.9, 1.45, -1.8), (DX, 1.3, DZ - 0.25), 1.3), KV(4.8, (2.8, 1.45, -1.9), (DX, 1.3, DZ - 0.25), 1.15)]
    cam = R.cine(keys, u, hand=0.01, seed=8, ease=False)
    spr = [KIT.nina(t, NP, 'bored' if n2 > 0 else 'stern', look=0.5, outfit='doctor'),
           KIT.valera(t, (DX - 0.45, 0, DZ + 0.75), 'stand', base=(0.6, -0.2))]
    fp = (DX - 0.45, 1.5, DZ + 0.75) if u < 3.1 else (DX, 1.3, DZ - 0.25)
    return KIT.shot(SC, cam, t, spr, dyn=S.door(85), focus=V.dist(cam, fp), dof=0.4, whip=V.whip_in(abs(u - 3.1), 0.15))


def r_exit(t, u):
    """«Ну?! Что сказали?!» — he comes out; the whole queue leans to him"""
    keys = [KV(0.0, (0.5, 1.4, 2.3), (0.0, 1.0, -0.6), 3.6), KV(1.7, (0.3, 1.4, 2.2), (0.0, 1.05, -0.6), 3.3)]
    cam = R.cine(keys, u, hand=0.015, seed=9)
    spr = queue(t, -0.8, 'shock', 'shock') + [KIT.valera(t, (lerp(2.0, 1.1, sm(u / 0.8)), 0, -0.3), 'stand', base=(-0.9, 0.0))]
    return KIT.shot(SC, cam, t, spr, dyn=S.door(lerp(85, 0, sm(u / 0.6))), focus=V.dist(cam, (0.3, 1.1, -0.5)), dof=0.3)


def r_last(t, u):
    """«Последний — я.» — Valera on the very last chair, defeated; slow push"""
    keys = [KV(0.0, (LAST + 1.0, 1.2, 1.4), (LAST, 1.0, CZ), 2.0), KV(1.8, (LAST + 0.8, 1.15, 1.3), (LAST, 1.05, CZ), 1.7)]
    cam = R.cine(keys, u, hand=0.01, seed=10)
    spr = [KIT.valera(t, (LAST, 0.05, CZ + 0.1), 'sit', base=(0.4, 0.2))] + queue(t, -0.6)
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (LAST, 1.0, CZ)), dof=0.5)


def r_callback(t, u):
    """«А мы тогда — кто?» — «А мы — только спросить.» — the two grannies, a slow arc"""
    keys = [KV(0.0, (-1.6, 1.0, 1.1), (LP[0], 1.0, CZ), 1.5), KV(1.8, (-1.0, 1.0, 1.2), (-0.85, 1.0, CZ), 1.7), KV(3.8, (-0.1, 1.0, 1.1), (ZP[0], 1.0, CZ), 1.5)]
    cam = R.cine(keys, u, hand=0.01, seed=11)
    spr = queue(t, -0.4, 'smug', 'shock')
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (-0.85, 1.0, CZ)), dof=0.5)


def r_cat(t, u):
    """«А я — после тебя.» — the cat on the chair next to him with a queue ticket; deadpan into the lens; CUT"""
    cx = LAST - 0.65
    keys = [KV(0.0, (cx + 0.35, 0.95, 1.0), (cx + 0.12, 0.8, CZ), 1.15), KV(2.0, (cx + 0.3, 0.95, 0.9), (cx + 0.12, 0.8, CZ), 1.0)]
    cam = R.cine(keys, u, hand=0.01, seed=12)

    def ex(big, zb, c2):
        x, y = V.project(c2, (cx + 0.18, 0.75, CZ + 0.2))
        tk = O.sticker('ТАЛОН №2', fg=(255, 255, 255), size=40)
        h, w = tk.shape[:2]; x0, y0 = int(x - w / 2), int(y - h / 2)
        if 0 <= x0 and x0 + w < big.shape[1] and 0 <= y0 and y0 + h < big.shape[0]:
            a = tk[..., 3:4] / 255.0
            big[y0:y0 + h, x0:x0 + w] = (big[y0:y0 + h, x0:x0 + w] * (1 - a) + tk[..., :3] * a).astype(np.uint8)
    spr = [KIT.cat(t, (cx, 0.47, CZ + 0.05), pose='sit'), KIT.valera(t, (LAST, 0.05, CZ + 0.1), 'sit', base=(-0.6, 0.2), expr='defeated')]
    return KIT.shot(SC, cam, t, spr, dyn=S.door(0), focus=V.dist(cam, (cx, 0.8, CZ)), dof=0.6, extra=ex)


SHOT = dict(hook=r_hook, zina=r_zina, lyuba=r_lyuba, veteran=r_veteran, row=r_row, crawl=r_crawl, doctor=r_doctor, twist=r_twist,
            exit=r_exit, last=r_last, callback=r_callback, cat=r_cat, end=lambda t, u: r_cat(t, u + 1.78))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 3, ['Я ТОЛЬКО', 'СПРОСИТЬ!'], hook_t=(0.06, 2.6), hook_y=150,
              stickers=[(O.sticker('С 6:00', fg=(255, 236, 120), size=76), T0['zina'] + 1.6, T0['lyuba'], 540, 420),
                        (O.sticker('ПО-ПЛАСТУНСКИ', fg=(120, 230, 140), size=64), T0['crawl'] + 1.0, T0['doctor'], 540, 420),
                        (O.sticker('КТО ПОСЛЕДНИЙ?', fg=(255, 140, 190), size=64), TL.TWIST + 1.2, T0['exit'], 540, 420)],
              flashes=[TL.TWIST + 1.0], mosaics=[T0['doctor'], T0['exit']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
