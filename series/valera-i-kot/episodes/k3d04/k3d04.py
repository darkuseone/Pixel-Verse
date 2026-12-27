"""3D-скетч 4 «Плацкарт» (Валера и кот 3D, 10.12.2026). Valera on the upper bunk: «Двадцать лет в армии! Сплю где угодно!» — Raisa
below: «Мужчина, яичко будете? А курочку?» — «Благодарю. Я сплю.» Gena snores, Tamara the conductor rolls the cart: «Чай! Бельё! Бельё
— девяносто!» — «Третий час не сплю.» — cat: «Так точно. Плацкарт.» Silence; he finally falls asleep. TWIST: lights on, Tamara:
«Конечная! Подъём! Сдаём бельё!» — he falls off the bunk: «Как конечная?! Я только уснул!» — cat: «Так точно. Приехали.» — Gena,
refreshed: «О-о! Выспался! Отлично доехали!» — Raisa hands him a foil bundle: «А я вам курочку завернула. Обратно ехать долго.» CUT."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine')); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math
import numpy as np
import stage as ST
import r3d as R
import overlays as O
import atmos as A
from scene import sm, lerp
from episode import Episode
from props import folk as F
from props import vikit as K
from props import vik3d as V
from props import vikfest as VF
import set as S
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: ГАРАЖНЫЙ КОНСИЛИУМ'))
T0 = TL.T0
CUTS, NAMES = TL.CUTS + [TL.DUR], TL.NAMES
KIT = V.Kit3D(EPI, T0, faces={'valera': [(0.0, 0, 'proud'), ('polite', 0, 'annoyed'), ('tamara', 0, 'tired'), ('awake', 0, 'tired'),
                                         ('twist', 0, 'shock'), ('fall', 0, 'panic'), ('gena', 0, 'defeated'), ('bundle', 0, 'stunned')]})
NIGHT, DAY = S.build(True), S.build(False)
VU = (0.0, 1.67, 1.5)                             # Valera on the upper side bunk (along the aisle)
GL = (0.0, 0.57, 1.5)                             # Gena snoring on the lower side bunk
RP = (0.9, S.LOW, -0.35)                          # Raisa on the lower bay bunk (bench anchor = seat)
CP = (0.25, 0.76, -1.3)                           # the cat on the table
VA = (0.1, 0, 0.75)                               # Valera standing in the aisle after the fall
HEAD = (VU[0] - 0.6, VU[1] + 0.3, VU[2])          # where his head is (head to screen-right = −x seen from the bay)


def KV(t, pos, tgt, vis):
    d = math.dist(pos, tgt)
    return (t, pos, tgt, math.degrees(2 * math.atan(vis / 2 / d)))


def lying(sp, pos, ang=90.0, rest=200.0):
    sp = V.tilt(sp, ang, rest); sp['pos'] = pos
    return sp


def valera_lying(t, expr=None, ang=90.0, pos=VU):
    sp = KIT.valera(t, (0, 0, 0), dict(F.VPOSE['stand'], n=(-4.0, 13.0), f=(-3.0, 12.0)), base=(0.0, -0.6), expr=expr)
    return lying(sp, pos, ang)


def gena_lying(t, snore=True):
    sp = KIT.gena(t, (0, 0, 0), F.VPOSE['stand'], expr='sleep' if False else 'happy')
    sp = lying(sp, GL, 90.0, 230.0)
    return sp


def raisa(t, expr='smug', **kw):
    return KIT.raisa(t, RP, expr, look=-0.7, flip=True, pose='sit', **kw)


def tamara(t, x, expr='bored'):
    return KIT.tamara(t, (x, 0, 1.12), expr, gum=0.0)


def zzz(big, c2, t, p, col=(200, 220, 255)):
    x, y = V.project(c2, p)
    for i in range(3):
        k = (t * 0.7 + i / 3) % 1.0
        st = O.sticker('z', fg=col, size=int(30 + 30 * k))
        h, w = st.shape[:2]; x0, y0 = int(x + 60 * k + i * 6), int(y - 160 * k)
        if 0 <= x0 < big.shape[1] - w and 0 <= y0 < big.shape[0] - h:
            a = st[..., 3:4] / 255.0 * (1 - k)
            big[y0:y0 + h, x0:x0 + w] = (big[y0:y0 + h, x0:x0 + w] * (1 - a) + st[..., :3] * a).astype(np.uint8)


def window_lights(big, c2, t):
    """lights of passing stations sliding across the window"""
    vz = c2.view(np.array([(-0.55, 1.7, -1.49), (0.55, 1.0, -1.49)], np.float32))[:, 2]
    if (vz < 0.3).any(): return
    x0, y0 = V.project(c2, (-0.55, 1.7, -1.49)); x1, y1 = V.project(c2, (0.55, 1.0, -1.49))
    xa, xb = sorted((int(x0), int(x1))); ya, yb = sorted((int(y0), int(y1)))
    xa, xb = max(0, xa), min(big.shape[1], xb); ya, yb = max(0, ya), min(big.shape[0], yb)
    if xb - xa < 10 or yb - ya < 10: return
    for i in range(4):
        u = ((t * 0.9 + i * 0.27) % 1.0)
        x = int(xb - u * (xb - xa)); y = int(ya + (0.3 + 0.15 * i) * (yb - ya))
        r = max(4, (xb - xa) // 40)
        big[max(ya, y - r):min(yb, y + r), max(xa, x - 3 * r):min(xb, x + 3 * r)] = (255, 220, 140) if i % 2 else (200, 230, 255)


def shot(scene, cam, t, spr, dark=True, **kw):
    ex0 = kw.pop('extra', None)

    def ex(big, zb, c2):
        if dark: window_lights(big, c2, t)
        if ex0: ex0(big, zb, c2)
        if dark: V.night(0.82, tint=(0.9, 0.92, 1.12))(big, zb, c2)
    return KIT.shot(scene, cam, t, spr, extra=ex, **kw)


def r_hook(t, u):
    """«Двадцать лет в армии! Сплю где угодно!» — from his face on the upper side bunk the camera pulls back across the bay"""
    keys = [KV(0.0, (-0.4, 1.9, 0.1), HEAD, 1.4), KV(3.8, (0.1, 1.7, -1.0), (0.0, 1.3, 1.3), 2.6)]
    cam = R.cine(keys, u, hand=0.012, seed=1)
    spr = [valera_lying(t), gena_lying(t), raisa(t), KIT.cat(t, CP)]
    return shot(NIGHT, cam, t, spr, focus=V.dist(cam, HEAD), dof=0.3, extra=lambda b, z, c: zzz(b, c, t, (GL[0] - 0.6, 0.95, GL[2])))


def r_raisa(t, u):
    """«Мужчина, яичко будете? А курочку?» — Raisa below holds up an egg to him; over her shoulder to the bunk"""
    keys = [KV(0.0, (-0.3, 1.25, 0.7), (0.85, 1.0, -0.35), 1.8), KV(3.2, (-0.25, 1.25, 0.6), (0.85, 1.05, -0.35), 1.6)]
    cam = R.cine(keys, u, hand=0.01, seed=2)
    egg = lambda L_, h: VF.ornament(L_, h, 0.5, col=(250, 246, 236))
    foil = lambda L_, h: VF.gift_bag(L_, h, 0.8, col=(230, 230, 236), bow=(210, 150, 70))
    spr = [raisa(t, hand_n=F.H(4.5, 17.0) if u < 1.6 else F.H(5.0, 15.0), prop_n=egg if u < 1.6 else foil), valera_lying(t), KIT.cat(t, CP)]
    return shot(NIGHT, cam, t, spr, focus=V.dist(cam, (RP[0], 1.0, RP[2])), dof=0.4)


def r_polite(t, u):
    keys = [KV(0.0, (-0.5, 1.9, 0.2), HEAD, 1.4), KV(2.8, (-0.52, 1.9, 0.3), HEAD, 1.25)]
    cam = R.cine(keys, u, hand=0.008, seed=3)
    return shot(NIGHT, cam, t, [valera_lying(t)], focus=V.dist(cam, HEAD), dof=0.5)


def r_tamara(t, u):
    """«Чай! Бельё! Бельё — девяносто!» — Tamara rolls the cart down the aisle under his bunk; the camera crabs with her"""
    tx = lerp(-1.6, 0.6, u / 3.5)
    keys = [KV(0.0, (tx + 0.5, 1.4, -1.0), (tx, 1.3, 0.9), 2.4), KV(3.5, (tx + 0.4, 1.4, -1.0), (tx, 1.35, 0.9), 2.2)]
    cam = R.cine(keys, u, hand=0.012, seed=4)
    spr = [KIT.tamara(t, (tx, 0, 0.95), 'bored'), valera_lying(t), gena_lying(t)]
    return shot(NIGHT, cam, t, spr, dyn=[S.cart_at(tx + 0.15, 0.55)], focus=V.dist(cam, (tx, 1.3, 0.95)), dof=0.3)


def r_awake(t, u):
    """«Третий час не сплю.» — close on his wide-open eyes"""
    keys = [KV(0.0, (-0.6, 1.95, 0.5), HEAD, 1.1), KV(1.9, (-0.6, 1.95, 0.55), HEAD, 1.0)]
    cam = R.cine(keys, u, hand=0.006, seed=5)
    return shot(NIGHT, cam, t, [valera_lying(t)], focus=V.dist(cam, HEAD), dof=0.5)


def r_cat(t, u):
    keys = [KV(0.0, (0.6, 1.05, -0.5), (CP[0], 1.0, CP[2]), 0.95), KV(2.0, (0.55, 1.05, -0.55), (CP[0], 1.0, CP[2]), 0.85)]
    cam = R.cine(keys, u, hand=0.006, seed=6)
    return shot(NIGHT, cam, t, [KIT.cat(t, CP, lid=0.6)], focus=V.dist(cam, (CP[0], 1.0, CP[2])), dof=0.9)


def r_sleep(t, u):
    """silence: he finally falls asleep — eyes shut, snores, a slow push"""
    keys = [KV(0.0, (-0.3, 1.8, -0.2), (VU[0] - 0.3, 1.85, VU[2]), 1.5), KV(1.3, (-0.35, 1.85, 0.0), (VU[0] - 0.4, 1.9, VU[2]), 1.2)]
    cam = R.cine(keys, u, hand=0.004, seed=7)
    spr = [valera_lying(t, expr='tired' if u < 0.4 else 'whisper'), gena_lying(t)]
    return shot(NIGHT, cam, t, spr, focus=V.dist(cam, HEAD), dof=0.3, extra=lambda b, z, c: zzz(b, c, t, (HEAD[0] - 0.1, HEAD[1] + 0.25, HEAD[2])))


def r_twist(t, u):
    """TWIST «Конечная! Подъём! Сдаём бельё!» — the lights slam on, Tamara shouts right into his ear; whip from him to her"""
    keys = [KV(0.0, (-0.5, 1.9, 0.3), HEAD, 1.3), KV(0.35, (0.2, 1.55, -0.6), (-0.3, 1.55, 1.0), 1.8),
            KV(3.0, (0.2, 1.55, -0.5), (-0.35, 1.55, 1.0), 1.6)]
    cam = R.cine(keys, u, hand=0.02, seed=8, ease=False)
    spr = [KIT.tamara(t, (-0.15, 0, 0.95), 'annoyed'), valera_lying(t, expr='shock')]
    return shot(DAY, cam, t, spr, dark=False, dyn=[S.cart_at(0.8, 0.55)], focus=V.dist(cam, (-0.2, 1.5, 1.0)), dof=0.3, whip=V.whip_in(abs(u - 0.2), 0.15))


def r_fall(t, u):
    """«Как конечная?! Я только уснул!» — he rolls off the upper bunk and lands on his feet in the aisle"""
    k = sm((u - 0.15) / 0.55)
    ang = 90 * (1 - k)
    pos = (lerp(VU[0], VA[0], k), lerp(VU[1], 0.0, k * k), lerp(VU[2], VA[2], k))
    keys = [KV(0.0, (0.3, 1.4, -1.2), (0.0, 1.2, 1.0), 2.8), KV(2.9, (0.3, 1.4, -1.1), (VA[0], 1.2, VA[2]), 2.3)]
    cam = R.cine(keys, u, hand=0.02 if u < 0.9 else 0.01, seed=9)
    v = valera_lying(t, ang=ang, pos=pos) if k < 1 else KIT.valera(t, VA, 'shout', base=(0.0, 0.0))
    spr = [v, gena_lying(t), raisa(t, 'joy'), KIT.tamara(t, (-1.3, 0, 0.95), 'bored')]
    return shot(DAY, cam, t, spr, dark=False, focus=V.dist(cam, (pos[0], 1.2, pos[2])), dof=0.2)


def r_cat2(t, u):
    keys = [KV(0.0, (0.6, 1.05, -0.5), (CP[0], 1.0, CP[2]), 1.0), KV(2.0, (0.55, 1.05, -0.55), (CP[0], 1.0, CP[2]), 0.9)]
    cam = R.cine(keys, u, hand=0.006, seed=10)
    return shot(DAY, cam, t, [KIT.cat(t, CP, lid=0.5)], dark=False, focus=V.dist(cam, (CP[0], 1.0, CP[2])), dof=0.9)


def r_gena(t, u):
    """«О-о! Выспался! Отлично доехали!» — Gena gets up from the lower side bunk, stretches, beaming; Valera wrecked next to him"""
    keys = [KV(0.0, (0.2, 1.3, -1.0), (-0.3, 1.1, 1.1), 2.6), KV(3.9, (0.1, 1.3, -0.9), (-0.3, 1.15, 1.1), 2.3)]
    cam = R.cine(keys, u, hand=0.01, seed=11)
    up = sm(u / 0.6)
    g = (lying(KIT.gena(t, (0, 0, 0), F.VPOSE['overhead'], expr='happy'), GL, 90 * (1 - up), 230.0) if up < 1 else
         KIT.gena(t, (-0.6, 0, 1.0), F.VPOSE['overhead'], expr='happy'))
    spr = [g, KIT.valera(t, (0.35, 0, 0.7), 'stand', base=(-0.6, 0.0))]
    return shot(DAY, cam, t, spr, dark=False, focus=V.dist(cam, (-0.2, 1.2, 0.9)), dof=0.2)


def r_bundle(t, u):
    """«А я вам курочку завернула. Обратно ехать долго.» — Raisa presses a foil bundle into his hands; CUT"""
    keys = [KV(0.0, (-0.8, 1.35, -1.2), (0.35, 1.2, 0.35), 2.4), KV(3.3, (-0.75, 1.35, -1.1), (0.35, 1.25, 0.35), 2.1)]
    cam = R.cine(keys, u, hand=0.01, seed=12)
    foil = lambda L_, h: VF.gift_bag(L_, h, 1.0, col=(226, 230, 236), bow=(200, 150, 80))
    spr = [KIT.raisa(t, (0.75, 0, 0.0), 'smug', look=0.6, flip=False, pose='stand', hand_n=F.H(6.0, 15.0), prop_n=foil),
           KIT.valera(t, (0.1, 0, 0.75), 'stand', base=(0.8, 0.0))]
    return shot(DAY, cam, t, spr, dark=False, focus=V.dist(cam, (0.4, 1.2, 0.4)), dof=0.2)


SHOT = dict(hook=r_hook, raisa=r_raisa, polite=r_polite, tamara=r_tamara, awake=r_awake, cat=r_cat, sleep=r_sleep, twist=r_twist,
            fall=r_fall, cat2=r_cat2, gena=r_gena, bundle=r_bundle, end=lambda t, u: r_bundle(t, u + 3.3))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 4, ['ПЛАЦКАРТ'], hook_t=(0.06, 2.6), hook_y=150,
              stickers=[(O.sticker('ЯИЧКО?', fg=(255, 236, 120), size=76), T0['raisa'] + 0.4, T0['polite'], 540, 420),
                        (O.sticker('3:00 НОЧИ', fg=(160, 200, 255), size=70), T0['awake'] + 0.2, T0['sleep'], 540, 420),
                        (O.sticker('КОНЕЧНАЯ!', fg=(255, 120, 120), size=80), TL.TWIST + 0.3, T0['fall'], 540, 420)],
              flashes=[TL.TWIST], mosaics=[T0['tamara'], T0['gena']], cap_y={}, cap_default=1560)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • 3D')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = np.ascontiguousarray(SHOT[s['name']](t, t - s['t0']))
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
