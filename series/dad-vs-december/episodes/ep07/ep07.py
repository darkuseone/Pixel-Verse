"""S01 BONUS (E07) «NO RECEIPT?!» (Dec 26, twist ≈ 50 %: both hide the same secret). Ron returns Linda's gift (a bathroom scale)
without a receipt and sends her a sweet voice message to fish for it — his own voice plays back from the line right behind him:
Linda is there returning HIS gift, a vacuum. Clue: the giant box with uggs and an iced coffee stands behind Ron from shot 3 on.
Loop: the last line «Did you keep the receipt?» -> the first line «No receipt, no REFUND?!».
  python3 ep07.py test 1 5 | frames 1 5 | all      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import common as CM
import math
import numpy as np
import overlays as O
from stage import OUT_W, OUT_H
from scene import sm, lerp
from cam25 import glide, kick
from episode import Episode
from props import ddcast as C, ddkit as K, decals as D
from timeline import DUR, FPS, VOICE, SLUG, CUTS, NAMES, TWIST, T, E

EPI = Episode('ep07', VOICE, DUR, FPS, colors=K.COL, slug=SLUG, endcard=dict(style='dd', lang='us', promise='SEASON 2: TAX SEASON'))
FACE = CM.Faces(EPI, dict(
    ron=[(0.0, 'shout'), (T['r2'], 'stunned'), (T['r3'], 'whisper'), (T['r3'] + 1.9, 'system'), (T['r4'], 'beaming'),
         (E['r4'] + 0.1, 'smug'), (T['p1'] + 0.7, 'stunned'), (T['r5'], 'desperate'), (T['l3'] - 0.05, 'sheepish'),
         (T['r7'] - 0.1, 'hurt'), (E['r7'] + 0.3, 'sad'), (T['l4'] - 0.4, 'sheepish'), (T['r8'] - 0.05, 'whisper'),
         (E['r8'] + 0.15, 'beaming')],
    linda=[(0.0, 'deadpan'), (T['l3'], 'furious'), (T['l3'] + 1.0, 'deadpan'), (T['r7'], 'bored'), (T['l4'] - 0.4, 'smug'),
           (E['r8'] + 0.12, 'dead')],
    fenwick=[(0.0, 'beaming'), (T['f1'] + 1.6, 'smug'), (T['f2'], 'beaming')],
    tinsel=[(0.0, 'noir')]))
W = 'returns'
RON = (572.0, 612.0)                      # at the counter
FEN = (420.0, 496.0)                      # behind the counter
LIN = (684.0, 598.0)                      # next in line, hidden by her box
NEAR_FEN = 0.44                           # behind the counter, in front of the shelves


class Soft:
    """draw an actor out of focus (someone further back in the line)"""
    direct = True

    def __init__(s, act, r): s.a, s.r = act, r

    def __call__(s, big, v, lt):
        tmp = big.copy(); s.a(tmp, v, lt)
        m = np.any(tmp != big, axis=2)
        if not m.any(): return
        ys, xs = np.where(m); q = s.r * 3
        y0, y1, x0, x1 = max(0, ys.min() - q), min(big.shape[0], ys.max() + q), max(0, xs.min() - q), min(big.shape[1], xs.max() + q)
        big[y0:y1, x0:x1] = K.blur(tmp[y0:y1, x0:x1].copy(), s.r)


def ron(v, t, x=RON[0], y=RON[1], flip=True, base=(0.8, 0.0), world=W, **kw):
    k, dy = FACE('ron', t, base, **kw)
    a = K.A(C.ron, x, y + dy, K.S_of(v, world), t=t, flip=flip, **k)
    a.near = 0.93
    return a


def linda(v, t, up=1.0, x=LIN[0], y=LIN[1], flip=True, base=(0.8, 0.0), **kw):
    k, dy = FACE('linda', t, base, **kw)
    a = K.A(C.linda_box, x, y + dy, K.S_of(v, W, 0.97), t=t, flip=flip, up=up, **k)
    a.near = 0.90
    return a


def fenwick(v, t, **kw):
    k, dy = FACE('fenwick', t, (0.9, 0.0), **kw)
    a = K.A(C.fenwick, FEN[0], FEN[1] + dy * 2, K.S_of(v, W, 0.93), t=t, **k)
    a.near = NEAR_FEN
    return a


def cu(fn, who, t, head, s, base=(0.8, 0.0), cx=600.0, cy=330.0, Z=1.4, kick_=(0, 0), flip=False, name=W, back=(), **kw):
    k, dy = FACE(who, t, base, **kw)
    big, a, v = CM.cu(name, None, fn, t, cx, cy, Z, (head[0], head[1] + dy * 10), s, k, kick=kick_, flip=flip, back=list(back))
    return big


def tinsel_on(t, u, wx, wy, Z=3.0, dx=6.0, dy_=-52.0):
    cx, cy, zz = wx + dx, wy + dy_ + 4 * u, Z * (1 + 0.012 * u)
    v = K.V(W, cx, cy, zz)
    k, dy = FACE('tinsel', t, (0.95, 0.0), pad=True)
    a = K.A(C.tinsel, wx, wy, K.tinsel_s(v, W) * 1.8, t=t, **k)
    a.near = 0.995
    return K.shot(W, None, cx, cy, zz, acts=[a], t=t, focus=0.75, dof_k=26, bokeh_=True)


def waves(big, x, y, t, t0, n=3, col=(255, 236, 170)):
    """sound rings popping out of the box (the phone is somewhere behind it)"""
    H, W_ = big.shape[:2]
    yy, xx = np.mgrid[0:H:3, 0:W_:3]
    d = np.hypot(xx - x, yy - y)
    for i in range(n):
        q = ((t - t0) * 1.5 - i / n) % 1.0
        if t < t0 + i / n / 1.5: continue
        m = (np.abs(d - (190 + 330 * q)) < 9 * (1 - q) + 3) & (np.abs(yy - y) < np.abs(xx - x) * 1.1)
        m = np.repeat(np.repeat(m, 3, 0), 3, 1)[:H, :W_]
        k = 0.85 * (1 - q)
        big[m] = (big[m] * (1 - k) + np.array(col) * k).astype(np.uint8)


# ================================================================== shots
def r_hook(t, u):
    return cu(C.ron, 'ron', t, (665, 900), 20.0 * (1 + 0.015 * u), (0.9, 0.2), cx=620, cy=416, flip=True, hand_n=(17.5, 41.0 + 1.0 * math.sin(t * 9)),
              prop_n=C.scale_box, sweat=2.0, kick_=kick(t, [(0.12, 1.4), (1.1, 1.0)]))


def r_credit(t, u):
    Z = lerp(1.84, 1.92, glide(u / 3.2)); cx, cy = 462.0, 362.0
    v = K.V(W, cx, cy, Z)
    big = K.shot(W, None, cx, cy, Z, acts=[fenwick(v, t, hand_n=(15.0, 46.0), prop_n=C.terminal)], t=t, focus=0.5, dof_k=10, bokeh_=True)
    O.draw_sticker(big, ST_PRICE, t, T['f1'] + 1.75, CUTS[2], 540, 1290)
    return big


def r_sixty(t, u):
    Z = 0.90; cx, cy = 524.0, 364.0
    v = K.V(W, cx, cy, Z)
    return K.shot(W, None, cx, cy, Z, acts=[fenwick(v, t), linda(v, t), ron(v, t, hand_n=(20.0, 38.0), prop_n=C.scale_box)], t=t,
                  focus=0.85, dof_k=8, bokeh_=True, kick=kick(t, [(T['r2'] + 0.25, 1.3)]))


def r_wife(t, u):
    big = tinsel_on(t, u, 520.0, 409.0, Z=3.4)
    O.draw_sticker(big, ST_DEC, t, T['t1'] + 0.1, T['t1'] + 1.5, 540, 1290)
    O.draw_sticker(big, ST_SECRET, t, T['t1'] + 2.5, CUTS[4], 540, 1290)
    return big


def r_scale(t, u):
    cx, cy, Z = 760.0, 330.0, 1.4
    v = K.V(W, cx, cy, Z)
    k, dy = FACE('linda', t, (0.4, 0.0))
    ln = K.A(C.linda_box, *K.wpt(v, 890, 1470), 9.6, t=t, flip=True, up=1.0, **k)
    big = cu(C.ron, 'ron', t, (420, 890), 17.0 * (1 + 0.02 * u), (0.75, 0.1), cx=cx, cy=cy, Z=Z, back=[Soft(ln, 3)], hand_n=(16.0, 40.0),
             prop_n=C.scale_box)
    O.draw_sticker(big, ST_SYSTEM, t, T['r3'] + 2.5, CUTS[5], 540, 1290)
    return big


def r_voicemsg(t, u):
    Z = lerp(1.18, 1.27, glide(u / 5.0)); cx, cy = 632.0, 452.0 - 6 * glide(u / 5.0)
    v = K.V(W, cx, cy, Z)
    big = K.shot(W, None, cx, cy, Z, acts=[linda(v, t), ron(v, t, hand_n=(17.5, 54.0), prop_n=C.phone, hand_f=(-14.0, 34.0),
                                                                 prop_f=None)], t=t, focus=0.85, dof_k=16, bokeh_=True)
    O.draw_sticker(big, ST_REC, t, T['r4'] + 0.1, E['r4'], 540, 330)
    O.draw_sticker(big, ST_SENT, t, E['r4'] + 0.1, CUTS[6], 540, 330)
    return big


def r_ding(t, u):
    Z = 1.95 * (1 + 0.03 * u); cx, cy = 686.0, 448.0
    v = K.V(W, cx, cy, Z)
    ox, oy = v.opt(686.0, 398.0)
    big = K.shot(W, None, cx, cy, Z, acts=[linda(v, t)], t=t, focus=0.88, dof_k=26, bokeh_=True, kick=kick(t, [(T['p1'] - 0.52, 0.9)]),
                 fx_=lambda b, _: waves(b, ox, oy, t, T['p1'] - 0.55))
    O.draw_sticker(big, ST_NEW, t, T['p1'] - 0.5, CUTS[7], 540, 1290)
    return big


def r_freeze(t, u):
    return cu(C.ron, 'ron', t, (590, 930), 21.0 * (1 + 0.05 * u), (-0.9, 0.0), cx=640, cy=416, flip=True, sweat=2.0, hand_n=(14.0, 38.0),
              prop_n=C.phone, kick_=kick(t, [(CUTS[7] + 0.05, 1.3)]))


def r_twist(t, u):
    Z = 1.75; cx, cy = 684.0, 435.0
    v = K.V(W, cx, cy, Z)
    up = 1.0 - sm((u - 0.04) / 0.26)
    big = K.shot(W, None, cx, cy, Z, acts=[linda(v, t, up=up)], t=t, focus=0.88, dof_k=22, bokeh_=True, kick=kick(t, [(TWIST + 0.3, 1.6)]))
    O.draw_sticker(big, ST_LINDA, t, T['l1'], CUTS[9], 540, 330)
    return big


def r_yoga(t, u):
    return cu(C.ron, 'ron', t, (420, 920), 20.0 * (1 + 0.02 * u), (0.95, 0.1), cx=560, cy=420, hand_n=(18.0, 40.0), prop_n=C.scale_box,
              sweat=2.0, kick_=kick(t, [(T['r5'] + 0.9, 1.0)]))


def r_work(t, u):
    big = cu(C.linda_box, 'linda', t, (600, 850), 21.0 * (1 + 0.02 * u), (0.9, 0.0), cx=800, cy=330, flip=True, up=0.0)
    return big


def r_vacuum(t, u):
    q = glide(u / 4.6)
    Z = lerp(1.16, 1.36, q); cx, cy = 630.0, lerp(450.0, 440.0, q)
    v = K.V(W, cx, cy, Z)
    big = K.shot(W, None, cx, cy, Z, acts=[linda(v, t, up=0.0, base=(0.9, 0.0)), ron(v, t, flip=False, base=(0.9, 0.0), hand_n=(17.0, 40.0),
                                                                                       prop_n=C.scale_box)], t=t, focus=0.85, dof_k=16,
                 bokeh_=True, kick=kick(t, [(T['l3'] + 1.0, 1.0), (T['r7'] + 0.85, 1.4)]))
    O.draw_sticker(big, ST_VAC, t, T['l3'] + 0.7, T['r7'] - 0.05, 540, 330)
    O.draw_sticker(big, ST_SCALE, t, T['r7'] + 0.55, CUTS[12], 540, 330)
    return big


def r_zero(t, u):
    big = tinsel_on(t, u, 857.0, 408.0, Z=3.0 if t < T['t3'] - 0.05 else 3.9)
    O.draw_sticker(big, ST_ZERO, t, T['t2'] + 1.3, T['t3'] - 0.05, 540, 1290)
    O.draw_sticker(big, ST_SEND, t, T['t3'] + 0.4, CUTS[13], 540, 1290)
    return big


def goods_vac(sp, t=0.0, **_): C.vac_box(sp, 0.0, 16.0, cup=False)
def goods_scale(sp, t=0.0, **_): C.scale_box(sp, (-1.0, 2.0))


def r_eleven(t, u):
    Z = lerp(1.32, 1.42, glide(u / 3.0)); cx, cy = 446.0, 420.0
    v = K.V(W, cx, cy, Z)
    up = abs(math.sin(t * 7)) * 3
    fen = fenwick(v, t, hand_n=(17.0, 60.0 + up), hand_f=(-17.0, 60.0 + up))
    vac = K.A(goods_vac, 522.0, 424.0, K.S_of(v, W, 0.9), t=t); vac.near = 0.99
    sc = K.A(goods_scale, 372.0, 430.0, K.S_of(v, W, 0.95), t=t); sc.near = 0.99
    big = K.shot(W, None, cx, cy, Z, acts=[fen], front=[vac, sc], t=t, focus=0.55, dof_k=8, bokeh_=True)
    O.draw_sticker(big, ST_ELEVEN, t, T['f2'] + 0.75, CUTS[14], 540, 330)
    return big


PLATE = D.plate(64, 26, ['SANTA: GONE', 'TIL NOVEMBER'], bg=(250, 244, 232), fg=(200, 34, 48), border=(200, 34, 48))


def plate_at(big, v, img, wx, wy):
    from PIL import Image
    k_ = v.Z * 3 / D.WS
    im = np.array(Image.fromarray(img).resize((max(1, int(img.shape[1] * k_)), max(1, int(img.shape[0] * k_))), Image.LANCZOS))
    x, y = v.opt(wx, wy)
    O.overlay(big, im, int(x), int(y), 1.0)


def pretzel_acts(v, t, bite):
    kl, dl = FACE('linda', t, (0.9, 0.1) if t < E['r8'] + 0.1 else (1.0, 0.0), hand_n=(15.0, 55.0) if not bite else (15.0, 50.0),
                  prop_n=lambda sp, h: C.pretzel(sp, h, bite=bite))
    lin = K.A(C.linda, 680.0, 662.0 + dl, K.S_of(v, 'mall'), t=t, flip=True, **kl)
    rn = ron(v, t, x=566.0, y=664.0, flip=False, base=(0.9, 0.1), world='mall', hand_n=(17.0, 36.0))
    return [rn, lin]


def r_pretzel(t, u):
    Z = lerp(1.08, 1.16, glide(u / 3.0)); cx, cy = 622.0, 425.0
    v = K.V('mall', cx, cy, Z)
    return K.shot('mall', None, cx, cy, Z, acts=pretzel_acts(v, t, t > T['l4'] - 0.3), t=t, dof_k=5, bokeh_=True,
                  pre=lambda b, _: plate_at(b, v, PLATE, 466.0, 416.0))


def r_receipt(t, u):
    Z = lerp(1.62, 1.74, glide(u / 2.4)); cx, cy = 624.0, 478.0
    v = K.V('mall', cx, cy, Z)
    return K.shot('mall', None, cx, cy, Z, acts=pretzel_acts(v, t, True), t=t, dof_k=12, bokeh_=True,
                  kick=kick(t, [(E['r8'] + 0.12, 0.8)]))


ST_PRICE = K.st('$60 → $4', fg=(255, 110, 130), size=78)
ST_DEC = K.st('DECEMBER 26', fg=(150, 214, 255), size=62)
ST_SECRET = K.st("SHE DOESN'T KNOW", fg=(255, 214, 80), size=54)
ST_SYSTEM = K.st('A SYSTEM™', fg=(255, 214, 80), size=62)
ST_REC = K.st('REC: TO WIFE', fg=(255, 110, 130), size=60)
ST_SENT = K.st('SENT!', fg=(120, 240, 150), size=78)
ST_NEW = K.st('1 NEW VOICE MSG', fg=(255, 236, 170), size=56)
ST_LINDA = K.st('THE WIFE?!', fg=(255, 150, 190), size=74)
ST_VAC = K.st('GIFT: VACUUM', fg=(255, 150, 190), size=62)
ST_SCALE = K.st('GIFT: SCALE', fg=(255, 214, 80), size=62)
ST_ZERO = K.st('0 RECEIPTS', fg=(255, 110, 130), size=70)
ST_SEND = K.st('SEND THIS TO HIM', fg=(150, 214, 255), size=56)
ST_ELEVEN = K.st('$4 + $7 = $11', fg=(120, 240, 150), size=70)
ST_Q = K.st('WORSE: VACUUM OR SCALE?', fg=(255, 214, 80), size=42)
R = [r_hook, r_credit, r_sixty, r_wife, r_scale, r_voicemsg, r_ding, r_freeze, r_twist, r_yoga, r_work, r_vacuum, r_zero, r_eleven,
     r_pretzel, r_receipt]
assert len(R) == len(CUTS) - 1 == len(NAMES)

SHOW = K.Show(EPI, ['NO', 'RECEIPT?!'], hook_t=(0.10, 2.6), hook_y=230, hook_size=92, flashes=[TWIST + 0.02],
              stickers=[(ST_Q, T['l4'] + 1.0, DUR - 1.0, 540, 1290)], cap_y={i: 1480 for i in range(len(R))})


def render(t):
    i = max(0, min(len(R) - 1, int(np.searchsorted(CUTS, t, side='right')) - 1))
    big = R[i](t, t - CUTS[i])
    return SHOW.apply(big, t, i)


if __name__ == '__main__':
    EPI.main(render, __file__)
