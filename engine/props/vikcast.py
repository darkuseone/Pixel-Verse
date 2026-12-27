"""«Валера и кот» — the cast v3 (owner 23.12.2026): whole drawn bodies on props/toon.py instead of the folk-rig capsules.
Valera (ushanka, telnyashka that does not reach the pants, stretched track pants, checked slippers), Zina (mohair beret, curlers,
poppy housecoat, knitted shawl), Gena (tank top two sizes too small, family boxers with ducks, one sock lower than the other),
the cat Dembel (a proper sitting cat with a torn ear and a demob medal). Design: series/valera-i-kot/design/cast3_*.

Every function returns a billboard dict (img, anchor, ppm). Poses: n / f = near (screen right) / far (screen left) hand targets in
units (x, h); hn / hf = hand shapes; nleg / fleg = (thigh angle, knee bend)."""
import math
import numpy as np
from props import toon as T
from props.toon import Cv, Limb, spl, jag, tones, ik, hand, INK

U = 20.0                                             # px per unit: a 25-unit man = 500 px (≤ 3.75 screen px per art pixel on a medium shot)
SKIN = tones((230, 168, 128), 0.85); SKIN_Z = tones((226, 176, 148), 0.8); SKIN_G = tones((226, 162, 130), 0.8)
WHITE = tones((230, 232, 240)); BLUE = tones((38, 76, 176)); NAVY = tones((52, 62, 112)); FUR = tones((112, 100, 96)); FUR2 = tones((86, 76, 76))
RED = tones((206, 40, 48)); GOLD = tones((236, 184, 56)); STEEL = tones((196, 202, 214))

POSE = dict(
    stand=dict(n=(5.5, 9.2), f=(-5.3, 9.4), hn='relax', hf='relax'),
    shrug=dict(n=(7.2, 16.2), f=(-6.6, 16.4), hn='open', hf='open', dn=0.75, df=2.4),
    shout=dict(n=(6.6, 23.6), f=(-6.2, 23.8), hn='open', hf='open'),
    head=dict(n=(5.6, 23.4), f=(-4.8, 23.6), hn='open', hf='open', dn=1.95, df=1.2),
    joy=dict(n=(6.4, 24.4), f=(-6.2, 24.2), hn='fist', hf='fist'),
    proud=dict(n=(2.0, 14.6), f=(-4.5, 10.4), hn='flat', hf='fist', dn=2.95),
    salute=dict(n=(2.9, 22.9), f=(-5.3, 9.4), hn='flat', hf='relax', dn=2.5),
    point=dict(n=(6.0, 22.0), f=(-4.4, 10.4), hn='point', hf='fist', dn=1.62),
)


def pose(name, **kw):
    P = dict(POSE[name] if isinstance(name, str) else name); P.update(kw); return P


def _leg(hip, th, kn, l1, l2, side):
    k = (hip[0] + math.sin(th) * l1, hip[1] - math.cos(th) * l1); a = th - kn
    return Limb(hip, k, (k[0] + math.sin(a) * l2, k[1] - math.cos(a) * l2), [(0, 1, 1), (2, 1, 1)], side)


def _arm(sh, tgt, l1, l2, side, prof, hl=0.75, prefer=None):
    """an arm whose palm lands on tgt; returns (Limb, wrist, forearm angle)"""
    el, e = ik(sh, tgt, l1, l2 + hl, side, prefer); d = math.atan2(e[1] - el[1], e[0] - el[0])
    w = (el[0] + math.cos(d) * l2, el[1] + math.sin(d) * l2)
    return Limb(sh, el, w, prof, side if math.sin(d) < 0.3 or True else -side), w, d


def _stripes(cv, m, L, v0, v1, n, c, phase=0.0, fill=0.5):
    """bands across a limb"""
    st = (v1 - v0) / n
    for i in range(n + 1):
        a = v0 + (i + phase) * st; b = a + st * fill
        if b > v0 and a < v1: cv.paint(cv.limb(L, max(v0, a), min(v1, b), 0.3), c, m)


def _shade_over(cv, m, d=0.6, k=0.74, hi=0.0):
    """a multiply shadow following the contour (for patterned cloth)"""
    a = max(1, int(d * cv.u)); q = cv.lx; s = m & ~cv.shift(m, int(q * a * 0.8), -int(a * 0.55)); b = int(a * 1.4)
    cv.dark(s | (m & ~cv.shift(m, int(q * b * 0.8), -int(b * 0.55)) & cv.ck), k)


def _slipper(cv, x, h, s, k=1.0, t=0.0):
    """a checked house slipper + a wool sock; s = toe direction"""
    cv.push(x, h, 0, k); q = s
    sock = cv.blob([(-0.62, 1.7), (-0.6, 0.5), (0.9 * q * q, 0.4), (0.62, 1.7)]); cv.ink(sock, 0.09); S = tones((176, 166, 150)); cv.shade(sock, S, 0.3)
    for i in range(3): cv.line([(-0.5, 1.45 - i * 0.24), (0.5, 1.45 - i * 0.24)], 0.035, S[2], sock, 0.035, False)
    p = [(-0.95 * q, 0.02, 1), (-1.0 * q, 0.5), (-0.6 * q, 0.95), (0.1 * q, 1.06), (0.9 * q, 0.98), (1.75 * q, 0.72), (2.05 * q, 0.3), (1.95 * q, 0.02, 1)]
    m = cv.blob(p); cv.ink(m, 0.1); C = tones((150, 74, 52)); cv.shade(m, C, 0.35, 0.12)
    for i in range(-3, 7): cv.line([((i * 0.42 - 0.3) * q, -0.1), ((i * 0.42 + 0.35) * q, 1.2)], 0.05, (226, 172, 84), m, 0.05, False); cv.line([((i * 0.42 + 0.3) * q, -0.1), ((i * 0.42 - 0.35) * q, 1.2)], 0.035, (70, 30, 34), m, 0.035, False)
    _shade_over(cv, m, 0.35, 0.72)
    c = cv.blob([(-1.02 * q, 0.42), (-0.62 * q, 1.06), (0.1 * q, 1.18), (0.72 * q, 1.08), (0.66 * q, 0.84), (0.0, 0.86), (-0.6 * q, 0.7)]); cv.ink(c, 0.06); cv.shade(c, tones((236, 222, 196)), 0.15)
    s_ = cv.poly([(-1.0 * q, 0.0), (2.0 * q, 0.0), (2.0 * q, 0.2), (-1.0 * q, 0.2)]); cv.paint(s_, (58, 40, 38), cv.grow(m, 1)); cv.pop()


# ================================================================================================================ VALERA
def _valera_head(cv, X, m, look, t, flap=0.0):
    S = SKIN
    sk = [(-2.0, 5.2), (-2.12, 3.4), (-1.98, 1.9), (-1.62, 0.85), (-0.75, 0.05), (0.55, -0.24), (1.75, 0.02), (2.6, 0.75), (2.86, 1.7), (2.68, 2.6), (2.46, 3.4), (2.4, 5.2)]
    mk = cv.blob(sk); cv.ink(mk, 0.11, INK, [(-0.2, -0.9, 1.0)]); cv.shade(mk, S, 0.55, 0.16)
    # stubble, jowl, cheeks
    jaw = cv.blob([(-1.9, 1.7), (-0.6, 1.25), (0.4, 0.95), (3.0, 1.35), (3.1, -0.4), (-1.6, -0.5)]) & mk
    cv.paint(jaw & cv.ck, (196, 146, 126)); cv.paint(jaw & cv.ck4, (150, 112, 108))
    cv.line([(-0.55, 0.42), (0.35, 0.18), (1.2, 0.36)], 0.06, S[3], mk)                                     # the double chin
    cv.paint(cv.ell(-0.75, 2.25, 0.72, 0.42, 0.15) & (cv.ck | cv.ell(-0.75, 2.25, 0.5, 0.26, 0.15)), (232, 128, 112), mk)
    cv.line([(-0.1, 2.3), (-0.42, 1.65), (-0.3, 1.15)], 0.055, S[3], mk)                                    # the nasolabial fold
    if X.get('bl', 0) > 0.35:
        for i in (0, 1): cv.line([(-0.6, 4.75 + i * 0.3), (0.6, 4.9 + i * 0.3), (1.7, 4.72 + i * 0.3)], 0.045, S[2], mk)
    T.eye(cv, 0.12, 3.42, 0.56, 0.5, X, look, S, (86, 120, 140), -1); T.eye(cv, 1.5, 3.4, 0.5, 0.5, X, look, S, (86, 120, 140), 1)
    T.brow(cv, 0.05, 4.18, 0.72, X, -1, (74, 56, 46), 0.25); T.brow(cv, 1.55, 4.16, 0.62, X, 1, (74, 56, 46), 0.25)
    # mouth, moustache, nose
    op = max(m, X.get('mo', 0.0)); T.mouth(cv, 0.98, 1.22, 0.8, op * 0.9, X.get('mc', 0.0), True)
    up = 0.1 * op + 0.08 * max(0, X.get('mc', 0)); W_ = 0.06 * math.sin(t * 9) * m
    mu = cv.blob([(1.06, 2.2 + up), (0.3, 2.12 + up), (-0.42, 1.72 + up), (-0.86, 1.02 + up + W_), (-0.72, 0.72 + W_, 1), (-0.2, 1.1 + up), (0.45, 1.34 + up), (1.05, 1.42 + up), (1.62, 1.34 + up), (2.0, 1.1 + up),
                  (2.24, 0.78 - W_, 1), (2.36, 1.1 + up - W_), (2.18, 1.74 + up), (1.75, 2.12 + up)])
    M = tones((92, 66, 48)); cv.ink(mu, 0.08); cv.shade(mu, M, 0.25, 0.1)
    for x0, x1, d in ((0.75, 0.25, -0.65), (0.4, -0.25, -0.72), (0.1, -0.6, -0.8), (1.35, 1.7, -0.62), (1.65, 2.1, -0.7), (1.9, 2.42, -0.8)): cv.line([(x0, 2.0 + up), ((x0 + x1) / 2, 1.78 + up), (x1, 2.0 + up + d)], 0.04, M[1 if x0 < 0.5 or x0 > 1.7 else 3], mu)
    N = tones((226, 110, 96)); n = cv.blob([(0.78, 3.2), (0.6, 2.72), (0.28, 2.4), (0.36, 2.0), (0.85, 1.86), (1.5, 1.86), (1.95, 2.08), (1.94, 2.5), (1.5, 2.8), (1.18, 3.2)])
    cv.ink(n, 0.075, INK, [(0.98, 3.25, 0.42)]); cv.shade(n, N, 0.26, 0.1); cv.paint(cv.ell(0.98, 3.12, 0.26, 0.3), S[0], n)
    cv.paint(cv.ell(1.28, 2.55, 0.2, 0.13), (255, 214, 196), n); cv.line([(0.52, 2.12), (0.72, 2.26), (0.9, 2.1)], 0.05, N[3], n); cv.line([(1.3, 2.08), (1.52, 2.2), (1.7, 2.06)], 0.05, N[3], n)
    T.tear(cv, 1.62, 2.95, X.get('tear', 0.0))
    # ushanka: a dome, a turned-up fur front, one flap down, the other sticking out like a wing
    fl = 0.12 * math.sin(t * 7) + flap
    r = jag([p for p in spl([(1.9, 5.7), (2.5, 5.75 + fl * 0.4), (3.5, 6.0 + fl), (4.35, 5.9 + fl * 1.6), (4.5, 5.35 + fl * 1.6), (3.7, 4.85 + fl), (2.7, 4.55), (2.0, 4.5)])], 0.13, 0.3, 4)
    mr = cv.poly(r); cv.ink(mr, 0.1); cv.shade(mr, FUR, 0.3, 0.12); cv.line([(4.3, 5.5 + fl * 1.6), (4.9, 5.2 + fl * 1.8), (4.75, 4.75 + fl)], 0.05, (60, 44, 40), None, 0.05)
    dome = cv.blob([(-2.35, 5.4), (-2.5, 6.6), (-1.9, 7.7), (-0.4, 8.3), (1.1, 8.15), (2.2, 7.4), (2.55, 6.4), (2.4, 5.4)]); D = tones((92, 100, 76))
    cv.ink(dome, 0.1); cv.shade(dome, D, 0.55, 0.16); cv.line([(0.1, 8.3), (0.0, 7.4), (0.15, 6.4)], 0.05, D[3], dome); cv.line([(-2.2, 6.9), (-1.2, 7.2), (-0.1, 7.1)], 0.045, D[2], dome); cv.line([(0.3, 7.1), (1.4, 7.2), (2.3, 6.8)], 0.045, D[2], dome)
    lf = cv.poly(jag(spl([(-1.75, 5.6), (-2.75, 5.5), (-3.05, 4.2), (-3.0, 2.6), (-2.75, 1.35), (-2.2, 1.0), (-1.75, 1.5), (-1.6, 2.8), (-1.55, 4.2)]), 0.13, 0.3, 3))
    cv.ink(lf, 0.1); cv.shade(lf, FUR, 0.4, 0.14)
    for i in range(6): a = -2.75 + (i % 2) * 0.6; h = 5.0 - i * 0.62; cv.line([(a, h), (a + 0.12, h - 0.4)], 0.05, FUR[2 if i % 2 else 1], lf)
    cv.line([(-2.4, 1.1), (-2.55, 0.3), (-2.3, -0.4 + 0.1 * math.sin(t * 6))], 0.05, (60, 44, 40), None, 0.05)
    fr = cv.poly(jag(spl([(-2.7, 4.7), (-2.85, 5.6), (-2.6, 6.45), (-1.2, 6.8), (0.6, 6.85), (2.2, 6.6), (2.8, 5.9), (2.72, 4.95), (2.2, 4.62), (0.6, 4.92), (-1.0, 4.78)]), 0.13, 0.3, 5))
    cv.ink(fr, 0.1); cv.shade(fr, FUR, 0.4, 0.14)
    rg = np.random.default_rng(7)
    for i in range(22): x, h = rg.uniform(-2.5, 2.5), rg.uniform(4.95, 6.6); cv.line([(x, h), (x + 0.1, h - 0.32)], 0.05, FUR[2 if i % 3 else 1], fr)
    c = cv.ell(0.35, 5.85, 0.52, 0.62); cv.ink(c, 0.06); cv.shade(c, GOLD, 0.2, 0.1); cv.paint(cv.ell(0.35, 5.85, 0.28, 0.35), (206, 40, 48)); cv.paint(cv.ell(0.35, 5.85, 0.11, 0.14), (255, 226, 120))


def valera(t=0.0, P='stand', X=None, m=0.0, look=0.0, u=None, flip=False, prop_n=None, prop_f=None, tilt=0.0, sit=False, w=30.0, prop_back=None):
    """P: a pose dict or a name; X: the emotion dict; prop_n / prop_f(cv, palm, hand angle): drawn under the fingers"""
    P = pose(P); X = X or {}; cv = Cv(w, 32.0, u or U, flip=flip); br = 0.12 * math.sin(t * 2.3); S = SKIN
    sway = P.get('sway', 0.0); hy = P.get('dy', 0.0)
    # ---- legs: trousers as one garment
    nl, fl = P.get('nleg', (0.1, 0.0)), P.get('fleg', (-0.1, 0.0)); H0 = 8.7 + hy
    LL = [_leg((1.65, H0), nl[0], nl[1], 3.7, 3.9, 1), _leg((-1.65, H0), fl[0], fl[1], 3.7, 3.9, -1)]
    if sit: LL = [Limb((s_ * 1.75, H0 - 0.2), (s_ * 3.35, H0 - 1.35), (s_ * 3.1, 1.1), [(0, 1, 1), (2, 1, 1)], s_, 0.4) for s_ in (1, -1)]
    leg_p = [(0, 2.0, 1.55), (0.45, 1.75, 1.35), (0.85, 1.4, 1.2), (1.0, 1.5, 1.35), (1.2, 1.35, 1.15), (1.7, 1.08, 0.95), (1.88, 1.12, 0.98), (2.0, 0.8, 0.75)]
    for i, L in enumerate(LL): L.S, L.O, L.I = zip(*leg_p)
    for i, L in list(enumerate(LL))[::-1]:
        a = L.at(2.0); s = 1 if (i == 0 or P.get('walk')) else -1; _slipper(cv, a[0] + 0.1 * s, a[1] - 1.05, s)
    pel = spl([(-3.35, 10.2 + hy), (-3.55, 9.0 + hy), (-3.3, 7.6 + hy), (-1.0, 6.6 + hy), (0.0, 6.3 + hy), (1.0, 6.6 + hy), (3.35, 7.6 + hy), (3.6, 9.0 + hy), (3.4, 10.2 + hy)])
    far = cv.limb(LL[1]); near = cv.limb(LL[0]); pm = cv.poly(pel)
    allm = far | near | pm; cv.ink(allm, 0.11); cv.shade(far | pm, NAVY, 0.5, 0.14); cv.ink(near & ~pm, 0.08, INK, [(1.4, H0 + 0.4, 2.1)]); cv.shade(near, NAVY, 0.5, 0.0)            # no light rim on the inner seam
    cv.line([(0.05, 9.2 + hy), (0.1, 7.6 + hy), (0.0, 6.35 + hy)], 0.06, NAVY[3], allm)
    for L, mm, sd in ((LL[0], near, 1), (LL[1], far, 1)):
        for k in (0.86, 0.58, 0.3): cv.line(L.edge(k, 0.12, 1.86, 14), 0.075, (232, 236, 246), mm, 0.075, False)
        for v, k0, k1 in ((0.94, 0.1, -0.95), (1.08, 0.2, -0.95), (1.66, 0.9, -0.2), (1.76, 0.1, -0.9), (0.3, -0.95, 0.0)): cv.line([L.pt(v, k0), L.pt(v + 0.05, (k0 + k1) / 2), L.pt(v - 0.02, k1)], 0.06, NAVY[3], mm)
        cv.paint(cv.limb(L, 1.86, 2.0), NAVY[2], mm)
    kp = LL[0].at(1.0); pt = cv.poly([(kp[0] - 0.75, kp[1] - 0.5), (kp[0] + 0.35, kp[1] - 0.62), (kp[0] + 0.45, kp[1] + 0.5), (kp[0] - 0.62, kp[1] + 0.62)]); Q = tones((188, 60, 62))
    cv.ink(pt, 0.05, NAVY[3]); cv.shade(pt, Q, 0.2, 0.0)
    for a_, b_ in (((-0.55, 0.0), (0.3, -0.08)), ((-0.15, -0.5), (-0.08, 0.5))): cv.line([(kp[0] + a_[0], kp[1] + a_[1]), (kp[0] + b_[0], kp[1] + b_[1])], 0.05, (246, 214, 120), pt, 0.05, False)
    # ---- torso: skin first (the belly under the vest), then the telnyashka
    cv.push(sway, hy + br * 0.5)
    neck = [(-1.75, 19.2), (-1.65, 17.9), (-2.4, 17.2), (2.4, 17.2), (1.75, 17.9), (1.8, 19.2)]
    bel = [(-3.55, 11.4), (-3.95, 10.4), (-3.5, 9.35), (-1.8, 8.75), (0.4, 8.5), (2.5, 8.7), (4.0, 9.5), (4.45, 10.6), (3.9, 11.6)]
    b = cv.blob(neck, bel); cv.ink(b, 0.11); cv.shade(b, S, 0.5, 0.0)
    cv.line([(0.45, 9.95), (0.62, 9.6), (0.9, 9.72)], 0.09, S[3], b)                                       # the navel
    for i in range(5): cv.line([(0.35 + i * 0.12, 9.4 - i * 0.14), (0.5 + i * 0.1, 9.2 - i * 0.14)], 0.04, (120, 82, 66), b)
    sh = [(-1.5, 18.35), (-2.9, 17.75), (-3.95, 16.9), (-4.05, 15.4), (-3.6, 14.3), (-3.75, 13.0), (-4.15, 11.7), (-4.05, 10.5), (-3.3, 9.95), (-1.5, 9.85), (0.2, 10.05), (2.0, 9.8), (3.8, 10.05), (4.6, 10.75), (4.75, 12.0),
          (4.3, 13.4), (3.9, 14.6), (4.15, 15.7), (4.0, 16.9), (2.9, 17.75), (1.5, 18.35), (0.9, 17.5), (0.0, 17.15), (-0.9, 17.5)]
    ts = cv.blob(sh); cv.ink(ts, 0.1); cv.paint(ts, WHITE[0])
    q = max(1, int(0.16 * cv.u))
    def tstripes(mask):
      for i in range(11):
        h = 17.55 - i * 0.78
        def bow(x, h=h): r = max(0.0, 1 - ((h - 11.6) / 5.2) ** 2); return h - 0.62 * r * (1 - ((x - 0.4) / 4.6) ** 2) + 0.12 * math.sin(x * 1.3 + i)
        xs = [-5 + j * 0.5 for j in range(21)]
        cv.paint(cv.poly([(x, bow(x)) for x in xs] + [(x, bow(x) - 0.39) for x in xs[::-1]]), BLUE[0], mask)
    tstripes(ts)
    _shade_over(cv, ts, 0.75, 0.76); cv.paint(ts & ~cv.shift(ts, 0, -max(1, int(0.12 * cv.u))) & cv.poly([(-6, 11.5), (6, 11.5), (6, 9), (-6, 9)]), (196, 202, 220))
    for a_ in ([(-3.3, 14.2), (-2.4, 13.9), (-1.6, 14.3)], [(3.6, 14.4), (2.8, 14.0), (2.0, 14.3)], [(-3.7, 11.2), (-2.7, 11.6), (-1.9, 11.3)], [(4.3, 11.4), (3.3, 11.9), (2.4, 11.6)], [(-0.4, 13.7), (0.2, 13.45), (0.9, 13.7)]): cv.line(a_, 0.06, (30, 40, 96), ts)
    # medal «ЗА ЭКОНОМИЮ» on a safety pin
    cv.line([(1.85, 15.75), (2.75, 15.7)], 0.06, (150, 154, 166), None, 0.06, False); rb = cv.poly([(1.95, 15.7), (2.65, 15.66), (2.5, 14.85), (2.08, 14.88)]); cv.ink(rb, 0.05); cv.paint(rb, (206, 40, 48)); cv.line([(2.3, 15.7), (2.29, 14.85)], 0.09, (250, 220, 90), rb, 0.09, False)
    me = cv.ell(2.3, 14.4, 0.5, 0.5); cv.ink(me, 0.06); cv.shade(me, GOLD, 0.18, 0.1); cv.line([(2.12, 14.4), (2.3, 14.62), (2.48, 14.4), (2.3, 14.18), (2.12, 14.4)], 0.05, GOLD[3], me, 0.05, False)
    nk = cv.blob([(-1.55, 18.6), (-1.0, 17.5), (0.0, 17.1), (1.0, 17.5), (1.6, 18.6)]); cv.paint(nk, S[2]); cv.line([(-1.35, 18.1), (-0.8, 17.35), (0.0, 17.0), (0.8, 17.35), (1.35, 18.1)], 0.11, BLUE[0], None, 0.11)
    for i in range(7): x = -0.7 + i * 0.24; cv.line([(x, 17.75), (x + 0.08, 17.42 + 0.05 * (i % 2))], 0.04, (110, 78, 64), nk)
    # drawstring
    cv.pop()
    for s in (-1, 1): cv.line([(0.3, 8.75 + hy), (0.3 + s * 0.35, 8.1 + hy), (0.3 + s * 0.22, 7.35 + hy)], 0.06, (240, 240, 240), None, 0.05)
    # ---- the head
    cv.push(0.05 + sway, 17.55 + hy + br, tilt, 0.98); cv.dark(cv.blob([(-1.9, 0.6), (-1.3, -0.8), (0.4, -1.15), (1.8, -0.6), (2.0, 0.6)]), 0.8); _valera_head(cv, X, m, look, t, P.get('flap', 0.0)); cv.pop()
    # ---- arms: a sleeve rolled to the elbow, a hairy forearm
    prof = [(0, 1.05, 1.0), (0.18, 1.2, 1.02), (0.5, 1.08, 1.0), (0.85, 0.98, 0.95), (1.05, 0.95, 0.9), (1.3, 0.92, 0.86), (1.55, 0.78, 0.74), (1.85, 0.54, 0.52), (2.0, 0.5, 0.5)]
    for side, key in (((1, 'n'), (-1, 'f')) if P.get('far_over') else ((-1, 'f'), (1, 'n'))):
        o = (3.0 * side + sway, 16.55 + hy + br * 0.6); tg = P[key]; L, w_, d = _arm(o, tg, 4.0, 3.7, side, prof, prefer=P.get('b' + key)); palm = (w_[0] + math.cos(d) * 0.75, w_[1] + math.sin(d) * 0.75)
        hd = P.get('d' + key); hd = d if hd is None else hd; pr = prop_n if key == 'n' else prop_f
        fa = cv.limb(L, 0.55, 2.0); cv.ink(fa, 0.1); cv.shade(fa, S, 0.36, 0.12)
        for i in range(9): v = 1.25 + i * 0.075; k = (0.75, 0.3, -0.2)[i % 3]; p0, p1 = L.pt(v, k), L.pt(v + 0.07, k + 0.1); cv.line([p0, p1], 0.035, (150, 98, 76), fa, 0.035, False)
        cv.line([L.pt(0.93, -0.85), L.pt(1.0, -0.3), L.pt(1.03, 0.1)], 0.055, S[3], fa); cv.line([L.pt(0.96, 0.92), L.pt(1.03, 0.55), L.pt(1.1, 0.75)], 0.05, S[2], fa)
        if key == 'f': a0 = L.at(1.42); cv.line([(a0[0], a0[1] + 0.3), (a0[0], a0[1] - 0.3)], 0.06, (62, 92, 130), fa, 0.06, False); cv.line([(a0[0] - 0.28, a0[1] - 0.08), (a0[0], a0[1] - 0.32), (a0[0] + 0.28, a0[1] - 0.08)], 0.06, (62, 92, 130), fa, 0.06); cv.line([(a0[0] - 0.18, a0[1] + 0.2), (a0[0] + 0.18, a0[1] + 0.2)], 0.05, (62, 92, 130), fa, 0.05, False)
        else: wb = cv.limb(L, 1.8, 1.93, 0.06); cv.ink(wb, 0.05); cv.shade(wb, tones((70, 50, 44)), 0.1, 0.0); c_ = L.at(1.865); wf = cv.ell(c_[0], c_[1], 0.4, 0.4); cv.ink(wf, 0.05); cv.paint(wf, (246, 240, 220)); cv.line([c_, (c_[0] + 0.05, c_[1] + 0.26)], 0.04, INK, wf, 0.04, False); cv.line([c_, (c_[0] + 0.18, c_[1] - 0.02)], 0.04, INK, wf, 0.04, False)
        if pr: pr(cv, palm, hd)
        hand(cv, w_, hd, side, P.get('h' + key, 'relax'), S, 1.12, wob=0.08 * math.sin(t * 13) if P.get('h' + key) == 'open' else 0)
        arm = cv.limb(L, 0.0, 0.68); cap_ = cv.ell(o[0], o[1], 1.02, 1.02); sl = arm | cap_; cv.ink(sl, 0.1, INK, [(o[0] - side * 0.75, o[1] + 0.35, 1.45)]); lower = cv.limb(L, 0.2, 0.68); up_ = sl & ~lower
        cv.paint(up_, WHITE[0]); cv.push(sway, hy + br * 0.5); tstripes(up_); cv.pop(); cv.paint(lower, WHITE[0]); _stripes(cv, lower, L, 0.2, 0.68, 3, BLUE[0], 0.32, 0.5)
        _shade_over(cv, lower, 0.45, 0.76)
        cf = cv.limb(L, 0.58, 0.72, 0.13); cv.ink(cf, 0.075); cv.paint(cf, WHITE[0]); cv.paint(cv.limb(L, 0.63, 0.67, 0.2), BLUE[0], cf); _shade_over(cv, cf, 0.3, 0.78)
        for v, a_, b_ in ((0.46, -0.95, -0.15),): cv.line([L.pt(v, a_), L.pt(v + 0.04, (a_ + b_) / 2), L.pt(v - 0.03, b_)], 0.055, (30, 40, 96), sl)
    return cv.out()


# ================================================================================================================ ZINA
def _poppies(cv, m, seed=3, n=26, box=(-5, 5, 2, 17), k=1.0):
    r = np.random.default_rng(seed)
    pts = []
    for _ in range(400):
        x, h = r.uniform(box[0], box[1]), r.uniform(box[2], box[3])
        if all((x - a) ** 2 + (h - b) ** 2 > 1.7 * k for a, b in pts): pts.append((x, h))
        if len(pts) >= n: break
    for i, (x, h) in enumerate(pts):
        c = ((232, 60, 62), (250, 190, 70), (240, 120, 150))[i % 3]
        for a in range(5): cv.paint(cv.ell(x + 0.24 * k * math.cos(a * 1.257 + i), h + 0.24 * k * math.sin(a * 1.257 + i), 0.19 * k, 0.19 * k), c, m)
        cv.paint(cv.ell(x, h, 0.13 * k, 0.13 * k), (60, 34, 50), m); cv.line([(x + 0.4 * k, h - 0.3 * k), (x + 0.7 * k, h - 0.5 * k)], 0.09 * k, (70, 150, 96), m)


def _zina_head(cv, X, m, look, t):
    S = SKIN_Z
    hair = tones((206, 202, 212)); hb = cv.blob([(-2.3, 3.0), (-2.35, 1.4), (-1.7, 0.5), (-1.2, 1.6), (-1.2, 4.2), (-2.0, 4.6)]); cv.ink(hb, 0.09); cv.shade(hb, hair, 0.3, 0.12)
    sk = [(-1.6, 4.8), (-1.78, 3.2), (-1.7, 1.9), (-1.4, 0.8), (-0.7, 0.02), (0.35, -0.38), (1.15, -0.2), (1.6, 0.42), (1.72, 1.2), (1.76, 2.2), (1.72, 3.3), (1.6, 4.8)]
    mk = cv.blob(sk); cv.ink(mk, 0.1, INK, [(-0.3, -0.9, 0.9)]); cv.shade(mk, S, 0.45, 0.14)
    for a in ([(-1.35, 2.0), (-1.05, 1.55), (-1.1, 1.0)], [(-0.75, 0.62), (0.2, 0.1), (1.0, 0.25)], [(-0.05, 1.7), (-0.35, 1.2), (-0.2, 0.75)], [(1.5, 1.5), (1.62, 1.1), (1.5, 0.75)]): cv.line(a, 0.05, S[2], mk)
    for i in (0, 1): cv.line([(-0.7, 4.0 + i * 0.28), (0.3, 4.15 + i * 0.28), (1.3, 3.98 + i * 0.28)], 0.04, S[2], mk)
    ck = cv.ell(-0.75, 1.72, 0.5, 0.36); cv.paint(ck & (cv.ck | cv.ell(-0.75, 1.72, 0.34, 0.22)), (240, 128, 128), mk); cv.paint(cv.ell(1.42, 1.7, 0.3, 0.32) & cv.ck, (240, 128, 128), mk)
    X2 = dict(X); X2['eo'] = X.get('eo', 1.0) * 1.05
    T.brow(cv, -0.15, 3.72, 0.55, X, -1, (150, 142, 150), 0.12, 0.1); T.brow(cv, 1.22, 3.7, 0.48, X, 1, (150, 142, 150), 0.12, 0.1)
    G = (108, 58, 40)
    for x, r in ((-0.1, 0.78), (1.2, 0.66)):                                                             # thick lenses: huge eyes
        g = cv.ell(x, 2.72, r + 0.13, 0.76); cv.ink(g, 0.05); cv.paint(g, G); cv.paint(cv.ell(x, 2.72, r, 0.63), (224, 236, 240)); le = cv.ell(x, 2.72, r, 0.63)
        cv.paint(le, S[1]); T.eye(cv, x + 0.04, 2.66, r * 0.72, 0.46, X2, look, S, (84, 132, 96), 1 if x > 0.5 else -1, bag=False, lash=False)
        cv.paint(cv.poly([(x - r * 0.75, 3.05), (x - r * 0.45, 3.22), (x - r * 0.75, 2.5), (x - r * 0.88, 2.6)]) & le, (255, 255, 255))
    cv.line([(0.72, 2.86), (0.82, 2.96), (0.62 + 0.3, 2.86)], 0.09, G, None, 0.09); cv.line([(-1.0, 2.8), (-1.75, 3.0)], 0.09, G, None, 0.09, False)
    tp = cv.poly([(-1.28, 2.62), (-0.98, 2.66), (-1.0, 3.1), (-1.3, 3.06)]); cv.ink(tp, 0.04); cv.paint(tp, (236, 226, 190))          # the taped hinge
    op = max(m, X.get('mo', 0.0)); T.mouth(cv, 0.72, 0.86, 0.6, op * 0.85, X.get('mc', 0.0), True, True, (206, 60, 84))
    n = cv.blob([(0.6, 2.6), (0.42, 2.0), (0.28, 1.62), (0.62, 1.4), (1.1, 1.38), (1.42, 1.58), (1.3, 1.92), (0.98, 2.6)]); cv.ink(n, 0.06, INK, [(0.8, 2.6, 0.5)]); cv.shade(n, tones((240, 172, 150)), 0.18, 0.08); cv.paint(cv.ell(0.9, 1.9, 0.12, 0.09), (255, 232, 216), n)
    cv.paint(cv.ell(1.5, 0.62, 0.09, 0.09), (130, 78, 66))                                             # the mole
    # curlers on the forehead, the mohair beret over them
    for i, (x, h, a) in enumerate(((-1.2, 4.35, 0.25), (-0.15, 4.62, 0.05), (0.95, 4.42, -0.2))):
        cv.push(x, h, a); c = cv.blob([(-0.5, -0.3), (-0.54, 0.28), (0.0, 0.36), (0.54, 0.28), (0.5, -0.3), (0.0, -0.36)]); C = tones(((240, 110, 160), (110, 200, 220), (240, 110, 160))[i]); cv.ink(c, 0.07); cv.shade(c, C, 0.18, 0.08)
        for j in (-0.25, 0.0, 0.25): cv.line([(j, -0.35), (j, 0.35)], 0.05, C[2], c, 0.05, False)
        cv.line([(-0.5, 0.05), (0.0, 0.14), (0.5, 0.05)], 0.07, hair[0], c, 0.07); cv.pop()
    B = tones((146, 62, 110)); be = cv.poly(jag(spl([(-1.9, 4.75), (-3.1, 4.3), (-3.95, 4.75), (-3.8, 5.75), (-2.6, 6.6), (-0.8, 6.85), (0.9, 6.45), (1.95, 5.65), (2.05, 5.0), (1.6, 4.82), (0.4, 5.08), (-0.9, 5.0)]), 0.16, 0.22, 9))
    cv.ink(be, 0.09); cv.shade(be, B, 0.5, 0.16); rg = np.random.default_rng(2)
    for i in range(26): x, h = rg.uniform(-3.6, 1.7), rg.uniform(4.6, 6.7); cv.line([(x, h), (x + 0.16, h + 0.14)], 0.045, B[1 if i % 2 else 2], be)
    st = cv.ell(-1.0, 6.98, 0.17, 0.24); cv.ink(st, 0.06); cv.paint(st, B[0]); cv.line([(-3.0, 4.75), (-2.0, 5.15), (-0.8, 5.35)], 0.06, B[3], be)
    er = cv.ell(-1.72, 1.55, 0.2, 0.26); cv.ink(er, 0.05); cv.shade(er, GOLD, 0.1, 0.06)


def zina(t=0.0, P='stand', X=None, m=0.0, look=0.0, u=None, flip=False, prop_n=None, prop_f=None, tilt=0.0, w=26.0):
    P = pose(P); X = X or {}; cv = Cv(w, 26.0, u or U, flip=flip); S = SKIN_Z; br = 0.1 * math.sin(t * 2.0 + 1)
    # legs: thick stockings, fluffy slippers with pompoms
    for s in (-1, 1):
        L = Limb((1.3 * s, 6.4), (1.38 * s, 3.4), (1.3 * s, 0.9), [(0, 1.1, 1.0), (0.8, 0.85, 0.8), (1.0, 0.82, 0.78), (1.35, 0.95, 0.72), (1.75, 0.62, 0.55), (2.0, 0.6, 0.55)], s); lm = cv.limb(L); C = tones((206, 158, 128)); cv.ink(lm, 0.09); cv.shade(lm, C, 0.35, 0.1)
        for v in (1.62, 1.74, 1.86): cv.line([L.pt(v, -0.95), L.pt(v - 0.05, 0), L.pt(v, 0.95)], 0.05, C[3], lm)
        cv.push(1.35 * s, 0.0); f = cv.poly(jag(spl([(-0.8 * s, 0.02), (-0.9 * s, 0.6), (-0.3 * s, 1.05), (0.7 * s, 1.0), (1.55 * s, 0.6), (1.6 * s, 0.02)]), 0.1, 0.25, 6)); cv.ink(f, 0.09); cv.shade(f, tones((240, 130, 170)), 0.3, 0.12)
        pp = cv.poly(jag(spl([(0.35 * s, 0.95), (0.65 * s, 1.35), (1.05 * s, 1.2), (1.1 * s, 0.8), (0.7 * s, 0.65)]), 0.08, 0.2, 8)); cv.ink(pp, 0.06); cv.shade(pp, WHITE, 0.15, 0.08); cv.pop()
    cv.push(0, br * 0.5)
    # housecoat: one bell of cloth from the shoulders to the shins
    ho = [(-1.2, 14.9), (-2.5, 14.3), (-3.3, 13.4), (-3.35, 11.8), (-3.1, 10.2), (-3.5, 8.4), (-3.95, 6.0), (-4.1, 3.6), (-3.8, 3.1, 1), (-2.2, 2.85), (-0.4, 3.0), (1.4, 2.8), (3.7, 3.1, 1), (4.15, 3.7), (4.1, 6.2), (3.8, 8.6), (3.35, 10.2), (3.6, 11.8), (3.45, 13.4), (2.6, 14.3), (1.3, 14.9)]
    hm = cv.blob(ho); cv.ink(hm, 0.11); R = tones((72, 86, 170)); cv.paint(hm, R[0]); _poppies(cv, hm); _shade_over(cv, hm, 0.7, 0.74)
    cv.line([(0.45, 13.6), (0.62, 9.0), (0.5, 3.0)], 0.07, R[3], hm, 0.07)
    for a in ([(-2.4, 7.6), (-2.6, 5.4), (-2.5, 3.2)], [(-1.0, 6.4), (-1.2, 4.8), (-1.1, 3.1)], [(2.0, 7.2), (2.3, 5.2), (2.2, 3.0)], [(3.0, 5.8), (3.2, 4.4), (3.1, 3.2)], [(-2.9, 10.1), (-1.6, 9.8), (0.2, 10.0)], [(3.1, 10.1), (2.0, 9.8), (0.9, 10.0)]): cv.line(a, 0.07, R[3], hm)
    for h in (8.6, 7.0, 5.4, 3.9): b_ = cv.ell(0.95, h, 0.18, 0.18); cv.ink(b_, 0.04); cv.paint(b_, (250, 226, 120))
    pk = cv.poly([(1.6, 8.3), (3.1, 8.2), (3.15, 6.5), (1.75, 6.4)]); cv.ink(pk, 0.05, R[3]); cv.paint(pk, R[1]); hk = cv.poly(jag(spl([(1.8, 8.2), (2.0, 9.0), (2.5, 8.8), (2.95, 9.05), (2.9, 8.2)]), 0.05, 0.3)); cv.ink(hk, 0.05); cv.paint(hk, (246, 246, 250))
    nk = cv.blob([(-1.1, 16.2), (-1.0, 14.6), (0.4, 13.2), (1.3, 14.6), (1.25, 16.2)]); cv.ink(nk, 0.06); cv.shade(nk, S, 0.3, 0.0); cv.line([(-0.3, 14.9), (0.0, 14.3)], 0.045, S[3], nk); cv.line([(0.7, 14.9), (0.5, 14.3)], 0.045, S[3], nk)
    for i in range(7): a = -1.05 + i * 0.35; be_ = cv.ell(a + 0.1, 14.45 - 0.75 * math.cos((a) * 1.2), 0.2, 0.2); cv.ink(be_, 0.04); cv.shade(be_, tones((230, 60, 70)), 0.08, 0.05)
    cv.pop()
    # head
    cv.push(0.15, 15.35 + br, tilt, 0.94); cv.dark(cv.blob([(-1.3, 0.3), (-0.8, -1.0), (0.4, -1.3), (1.4, -0.7), (1.5, 0.4)]), 0.8); _zina_head(cv, X, m, look, t); cv.pop()
    # the shawl over the shoulders + arms in one knitted cardigan
    K = tones((196, 120, 70)); prof = [(0, 1.0, 0.95), (0.3, 1.02, 0.95), (0.8, 0.92, 0.88), (1.0, 0.95, 0.85), (1.4, 0.85, 0.78), (1.8, 0.72, 0.68), (1.9, 0.76, 0.72), (2.0, 0.42, 0.42)]
    for side, key in ((-1, 'f'), (1, 'n')):
        o = (2.55 * side, 13.05 + br * 0.5); L, w_, d = _arm(o, P[key], 3.4, 3.1, side, prof, 0.65, P.get('b' + key)); hd = P.get('d' + key); hd = d if hd is None else hd; palm = (w_[0] + math.cos(d) * 0.65, w_[1] + math.sin(d) * 0.65); pr = prop_n if key == 'n' else prop_f
        if pr: pr(cv, palm, hd)
        hand(cv, w_, hd, side, P.get('h' + key, 'relax'), S, 0.92, wob=0.08 * math.sin(t * 13) if P.get('h' + key) == 'open' else 0)
        sl = cv.limb(L, 0, 1.93) | cv.ell(o[0], o[1], 1.0, 1.0); cv.ink(sl, 0.1, INK, [(o[0] - side * 0.7, o[1] + 0.5, 1.6)]); cv.shade(sl, K, 0.4, 0.13)
        for i in range(17): v = 0.12 + i * 0.105; cv.line([L.pt(v, 0.7), L.pt(v + 0.03, 0.1), L.pt(v, -0.7)], 0.04, K[2], sl)
        cf = cv.limb(L, 1.72, 1.93, 0.05); cv.ink(cf, 0.05, K[3]); cv.shade(cf, tones((160, 84, 56)), 0.2, 0.08)
        for v, a_, b_ in ((0.9, -0.95, 0.1), (1.05, -0.95, 0.2)): cv.line([L.pt(v, a_), L.pt(v + 0.03, (a_ + b_) / 2), L.pt(v, b_)], 0.06, K[3], sl)
    W = tones((226, 214, 196))
    for s in (-1, 1):
        sw = cv.poly(jag(spl([(0.35 * s, 13.3), (1.0 * s, 14.9), (2.2 * s, 14.75), (3.3 * s, 13.9), (3.75 * s, 12.6), (3.2 * s, 11.6), (2.2 * s, 11.7), (1.35 * s, 10.9), (0.55 * s, 9.9), (0.1 * s, 10.8)]), 0.16, 0.34, 11 + s)); cv.ink(sw, 0.09); cv.shade(sw, W, 0.45, 0.14)
        for i in range(-4, 9): cv.line([(s * (0.2 + i * 0.5), 15.2), (s * (0.2 + i * 0.5 - 1.6), 9.6)], 0.035, W[2], sw, 0.035, False); cv.line([(s * (i * 0.5 - 0.8), 15.2), (s * (i * 0.5 + 1.2), 9.6)], 0.035, W[2], sw, 0.035, False)
    kn = cv.blob([(-0.55, 10.9), (-0.45, 11.7), (0.3, 11.95), (0.75, 11.3), (0.45, 10.5), (-0.2, 10.35)]); cv.ink(kn, 0.08); cv.shade(kn, W, 0.25, 0.1)
    return cv.out()


# ================================================================================================================ GENA
def _gena_head(cv, X, m, look, t):
    S = SKIN_G
    ear = cv.blob([(-2.1, 3.4), (-2.75, 3.5), (-2.95, 2.8), (-2.65, 2.0), (-2.1, 1.9)]); cv.ink(ear, 0.09); cv.shade(ear, S, 0.2, 0.1); cv.line([(-2.25, 3.0), (-2.62, 2.95), (-2.5, 2.4)], 0.06, S[3], ear)
    sk = [(-1.7, 5.9), (-2.15, 4.8), (-2.25, 3.3), (-2.3, 2.0), (-2.35, 0.9), (-1.6, 0.05), (-0.2, -0.45), (1.1, -0.35), (2.05, 0.3), (2.4, 1.2), (2.3, 2.3), (2.12, 3.4), (2.15, 4.6), (1.7, 5.8), (0.2, 6.5)]
    mk = cv.blob(sk); cv.ink(mk, 0.11, INK, [(-0.2, -1.1, 1.2)]); cv.shade(mk, S, 0.6, 0.18)
    cv.paint(cv.blob([(-1.0, 5.9), (-0.4, 6.2), (0.3, 6.15), (0.0, 5.7), (-0.7, 5.5)]), (255, 236, 220), mk)
    H = tones((70, 50, 44)); hb = cv.poly(jag(spl([(-1.75, 5.2), (-2.35, 5.0), (-2.6, 4.0), (-2.4, 3.2), (-2.0, 3.3), (-1.75, 4.2)]), 0.1, 0.25, 5)); cv.ink(hb, 0.07); cv.shade(hb, H, 0.2, 0.1)
    for a in ([(-1.6, 5.3), (0.2, 6.75 + 0.1 * math.sin(t * 5)), (1.9, 5.6)], [(-1.7, 5.0), (0.0, 6.5), (1.7, 5.9)], [(-1.4, 5.7), (0.6, 7.1 + 0.15 * math.sin(t * 5 + 1)), (2.2, 6.4)]): cv.line(a, 0.055, H[0], None, 0.03)   # the comb-over
    jaw = cv.blob([(-2.3, 1.6), (-0.9, 1.35), (0.3, 1.5), (2.5, 1.5), (2.6, -0.6), (-2.2, -0.6)]) & mk; cv.paint(jaw & cv.ck4, (160, 120, 116)); cv.paint(jaw & cv.ck & cv.shift(cv.ck4, 1, 0), (196, 146, 134))
    for a in ([(-1.4, 0.6), (-0.2, 0.05), (1.3, 0.25)], [(-0.5, 2.05), (-0.85, 1.5), (-0.7, 0.95)], [(2.0, 1.9), (2.16, 1.45), (2.0, 1.0)]): cv.line(a, 0.06, S[3], mk)
    for x, r in ((-1.2, 0.62), (1.85, 0.4)): cv.paint(cv.ell(x, 1.95, r, 0.42) & (cv.ck | cv.ell(x, 1.95, r * 0.7, 0.26)), (238, 120, 112), mk)
    if X.get('bl', 0) > 0.2:
        for i in (0, 1): cv.line([(-0.9, 4.75 + i * 0.34), (0.3, 4.95 + i * 0.34), (1.6, 4.72 + i * 0.34)], 0.05, S[2], mk)
    T.eye(cv, -0.1, 3.18, 0.52, 0.5, X, look, S, (110, 74, 46), -1); T.eye(cv, 1.35, 3.16, 0.48, 0.5, X, look, S, (110, 74, 46), 1)
    T.brow(cv, 0.0, 3.98, 0.82, X, -1, (60, 42, 38), 0.26); T.brow(cv, 1.42, 3.96, 0.7, X, 1, (60, 42, 38), 0.26); cv.line([(0.55, 3.95), (0.72, 3.98), (0.9, 3.95)], 0.09, (60, 42, 38))
    op = max(m, X.get('mo', 0.0)); T.mouth(cv, 0.85, 1.05, 0.86, op, X.get('mc', 0.0), True, True)
    N = tones((240, 150, 130)); n = cv.blob([(0.48, 3.1), (0.3, 2.55), (-0.05, 2.15), (0.05, 1.7), (0.6, 1.55), (1.25, 1.55), (1.75, 1.78), (1.7, 2.2), (1.25, 2.55), (0.95, 3.1)]); cv.ink(n, 0.075, INK, [(0.72, 3.1, 0.5)]); cv.shade(n, N, 0.26, 0.1)
    cv.paint(cv.ell(1.0, 2.25, 0.2, 0.13), (255, 226, 208), n); cv.line([(0.22, 1.82), (0.42, 1.96), (0.6, 1.8)], 0.055, N[3], n); cv.line([(1.05, 1.8), (1.28, 1.92), (1.48, 1.78)], 0.055, N[3], n)
    T.tear(cv, 1.5, 2.7, X.get('tear', 0.0))


def gena(t=0.0, P='stand', X=None, m=0.0, look=0.0, u=None, flip=False, prop_n=None, prop_f=None, tilt=0.0, w=32.0):
    P = pose(P); X = X or {}; cv = Cv(w, 33.0, u or U, flip=flip); S = SKIN_G; br = 0.14 * math.sin(t * 1.9 + 2)
    # hairy legs, socks at different heights, slippers
    for s in (-1, 1):
        L = Limb((1.9 * s, 8.6), (2.05 * s, 4.7), (1.9 * s, 1.0), [(0, 1.7, 1.5), (0.6, 1.3, 1.15), (0.92, 0.95, 0.95), (1.05, 0.98, 0.92), (1.35, 1.12, 0.86), (1.75, 0.68, 0.62), (2.0, 0.6, 0.58)], s); lm = cv.limb(L); cv.ink(lm, 0.1); cv.shade(lm, S, 0.42, 0.14)
        cv.line([L.pt(0.96, 0.5), L.pt(1.06, 0), L.pt(0.96, -0.5)], 0.055, S[3], lm); r = np.random.default_rng(5 + s)
        for i in range(20): v, k = r.uniform(0.75, 1.6), r.uniform(-0.8, 0.8); p = L.pt(v, k); cv.line([p, (p[0] + 0.05, p[1] - 0.24)], 0.035, (138, 92, 78), lm, 0.035, False)
        v0 = 1.42 if s > 0 else 1.68; so = cv.limb(L, v0, 2.0, 0.07); K = tones((92, 110, 100)); cv.ink(so, 0.07); cv.shade(so, K, 0.25, 0.1)
        cv.paint(cv.limb(L, v0 + 0.06, v0 + 0.12, 0.2), (230, 90, 70), so); cv.paint(cv.limb(L, v0 + 0.17, v0 + 0.21, 0.2), (230, 90, 70), so)
        a = L.at(2.0); cv.push(a[0], 0, 0, 1.1); q = s; sl = cv.blob([(-0.9 * q, 0.02, 1), (-0.95 * q, 0.55), (-0.4 * q, 1.0), (0.7 * q, 1.0), (1.8 * q, 0.7), (2.1 * q, 0.3), (2.0 * q, 0.02, 1)]); cv.ink(sl, 0.09); cv.shade(sl, K, 0.3, 0.1)
        to = cv.blob([(0.35 * q, 0.05), (0.3 * q, 0.75), (0.55 * q, 1.12), (1.2 * q, 1.05), (1.95 * q, 0.72), (2.2 * q, 0.3), (2.1 * q, 0.05)]); cv.ink(to, 0.06); cv.shade(to, tones((60, 90, 150)), 0.25, 0.1); cv.line([(0.7 * q, 0.85), (1.3 * q, 0.75), (1.85 * q, 0.5)], 0.09, (240, 240, 246), to, 0.09); cv.paint(cv.poly([(-1.0 * q, 0), (2.15 * q, 0), (2.15 * q, 0.16), (-1.0 * q, 0.16)]), (40, 40, 60)); cv.pop()
    # family boxers with ducks
    bx = [(-4.0, 10.6), (-4.15, 9.2), (-4.2, 7.4), (-4.3, 5.75, 1), (-2.5, 5.45), (-0.45, 5.7, 1), (0.0, 7.0, 1), (0.45, 5.7, 1), (2.6, 5.45), (4.35, 5.75, 1), (4.3, 7.4), (4.2, 9.2), (4.05, 10.6)]
    bm = cv.blob(bx); B = tones((232, 214, 120)); cv.ink(bm, 0.11); cv.shade(bm, B, 0.55, 0.14); r = np.random.default_rng(4)
    for i, (x, h) in enumerate(((-3.2, 8.7), (-1.6, 7.6), (-3.0, 6.6), (-0.6, 9.0), (1.0, 8.2), (2.7, 9.0), (1.6, 6.7), (3.3, 7.1))):
        c = (240, 120, 40); d = cv.ell(x, h, 0.42, 0.26) | cv.ell(x + 0.34, h + 0.3, 0.2, 0.2); cv.ink(d, 0.04, B[3]); cv.paint(d, (255, 250, 236)); cv.paint(cv.ell(x + 0.6, h + 0.28, 0.13, 0.07), c, bm); cv.paint(cv.ell(x + 0.38, h + 0.34, 0.05, 0.05), INK)
    for a in ([(-4.0, 8.0), (-3.0, 7.7), (-2.0, 8.1)], [(4.0, 8.0), (3.2, 7.7), (2.2, 8.0)], [(0.0, 9.4), (0.12, 8.2), (0.0, 7.0)], [(-2.6, 7.0), (-2.4, 6.2), (-2.5, 5.5)], [(2.4, 7.2), (2.6, 6.2), (2.5, 5.5)]): cv.line(a, 0.06, B[3], bm)
    cv.push(0, br * 0.5)
    # the torso: one skin silhouette (neck, trapezius, chest, belly), the tank top on it
    bo = [(-1.9, 20.2), (-2.05, 19.2), (-3.4, 18.6), (-4.5, 17.8), (-4.75, 16.3), (-4.4, 14.9), (-4.5, 13.4), (-5.0, 12.0), (-5.05, 10.7), (-4.1, 9.55), (-1.8, 9.0), (0.6, 8.75), (3.0, 9.0), (4.9, 9.8), (5.55, 11.0), (5.4, 12.5), (4.75, 13.9), (4.55, 15.1), (4.8, 16.4), (4.55, 17.8), (3.5, 18.6), (2.1, 19.2), (2.0, 20.2)]
    b = cv.blob(bo); cv.ink(b, 0.11); cv.shade(b, S, 0.7, 0.18)
    tk = [(-2.9, 18.75), (-2.05, 18.95), (-1.6, 17.2), (-0.9, 16.15), (0.1, 15.85), (1.1, 16.15), (1.75, 17.2), (2.15, 18.95), (3.0, 18.75), (3.25, 17.0), (4.0, 15.4), (4.7, 14.0), (5.35, 12.6), (5.35, 11.6), (3.6, 10.85), (1.4, 10.6), (-1.0, 10.7), (-3.4, 10.95), (-4.95, 11.6), (-4.95, 12.4), (-4.5, 13.8), (-3.9, 15.4), (-3.1, 17.0)]
    tm = cv.blob(tk) & cv.grow(b, 1); cv.ink(tm, 0.07); W = tones((222, 220, 212)); cv.shade(tm, W, 0.7, 0.0, dither=True)
    for i in range(-10, 13): cv.line([(i * 0.48, 19), (i * 0.48 + 0.02 * i, 14), (i * 0.5, 10.4)], 0.03, W[2], tm, 0.03)
    for a in ([(-4.4, 12.2), (-3.0, 12.7), (-1.8, 12.4)], [(4.9, 12.3), (3.6, 12.8), (2.4, 12.4)], [(-3.6, 14.6), (-2.6, 14.2), (-1.7, 14.5)], [(3.9, 14.7), (2.9, 14.25), (2.0, 14.55)]): cv.line(a, 0.06, W[3], tm)
    cv.paint(cv.blob([(1.6, 13.6), (2.3, 13.9), (2.7, 13.3), (2.2, 12.7), (1.5, 12.9)]) & tm, (222, 150, 90)); cv.paint(cv.ell(2.8, 12.5, 0.2, 0.24) & tm, (222, 150, 90)); cv.paint(cv.ell(1.25, 12.4, 0.14, 0.14) & tm, (222, 150, 90))   # borscht
    r = np.random.default_rng(8); ch = cv.blob([(-1.3, 17.4), (0.1, 16.0), (1.4, 17.4), (0.1, 18.2)])
    for i in range(26): x, h = r.uniform(-1.3, 1.4), r.uniform(16.0, 17.9); cv.line([(x, h), (x + r.uniform(-0.2, 0.2), h - 0.28)], 0.04, (138, 92, 78), ch)
    cv.line([(0.45, 10.25), (0.62, 9.85), (0.95, 9.98)], 0.1, S[3], b); cv.line([(-2.6, 9.75), (-1.0, 9.35), (0.4, 9.3)], 0.05, S[2], b)
    for i in range(6): cv.line([(0.55 + 0.1 * (i % 2), 9.65 - i * 0.13), (0.72, 9.45 - i * 0.13)], 0.04, (138, 92, 78), b)
    cv.line([(-2.3, 18.75), (-1.2, 18.35), (-0.4, 18.45)], 0.055, S[3], b); cv.line([(2.4, 18.75), (1.3, 18.35), (0.6, 18.45)], 0.055, S[3], b); cv.pop()
    cv.push(0.1, 19.5 + br, tilt, 0.98); cv.dark(cv.blob([(-1.9, 0.4), (-1.3, -0.9), (0.4, -1.3), (1.8, -0.8), (2.0, 0.4)]) & ~cv.poly([(-9, -9), (9, -9), (9, -1.5), (-9, -1.5)]), 0.8); _gena_head(cv, X, m, look, t); cv.pop()
    prof = [(0, 1.15, 1.05), (0.2, 1.38, 1.1), (0.5, 1.22, 1.15), (0.85, 0.95, 0.95), (1.0, 0.98, 0.9), (1.28, 1.08, 0.95), (1.6, 0.82, 0.78), (1.88, 0.58, 0.56), (2.0, 0.55, 0.55)]
    for side, key in ((-1, 'f'), (1, 'n')):
        o = (3.75 * side, 17.0 + br * 0.5); L, w_, d = _arm(o, P[key], 4.3, 4.0, side, prof, 0.8, P.get('b' + key)); hd = P.get('d' + key); hd = d if hd is None else hd; palm = (w_[0] + math.cos(d) * 0.8, w_[1] + math.sin(d) * 0.8); pr = prop_n if key == 'n' else prop_f
        am = cv.limb(L) | cv.ell(o[0], o[1], 1.15, 1.15); cv.ink(am, 0.1, INK, [(o[0] - side * 0.7, o[1] + 0.35, 1.6)]); cv.shade(am, S, 0.45, 0.15); r = np.random.default_rng(9 + side)
        for i in range(18): v, k = r.uniform(1.1, 1.8), r.uniform(-0.6, 0.85); p, q = L.pt(v, k), L.pt(min(2, v + 0.07), k); cv.line([p, q], 0.035, (150, 100, 84), am, 0.035, False)
        cv.line([L.pt(0.92, -0.9), L.pt(1.0, -0.35), L.pt(1.02, 0.1)], 0.06, S[3], am); cv.line([L.pt(0.42, 0.95), L.pt(0.55, 0.45), L.pt(0.75, 0.3)], 0.05, S[2], am)
        if P[key][1] >= 17:                                                                               # the armpit
            for i in range(5): cv.line([(o[0] + side * (0.1 + i * 0.14), o[1] - 1.0), (o[0] + side * (0.05 + i * 0.16), o[1] - 1.45)], 0.04, (120, 78, 66), None, 0.03)
        if pr: pr(cv, palm, hd)
        hand(cv, w_, hd, side, P.get('h' + key, 'relax'), S, 1.22, wob=0.08 * math.sin(t * 13) if P.get('h' + key) == 'open' else 0)
    return cv.out()


# ================================================================================================================ THE CAT
CAT_M = 0.052                                          # metres per cat unit: 9.6 units sitting ≈ 0.5 m


def cat(t=0.0, X=None, m=0.0, look=0.0, lid=0.5, u=26.0, tail=None, flip=False):
    """Dembel sitting, facing us: haunches, chest, front paws, a wide tomcat head"""
    cv = Cv(16.0, 13.0, u, flip=flip, floor=1.2); O = tones((236, 138, 44)); D = tones((186, 84, 30)); C = tones((255, 240, 220)); br = 0.05 * math.sin(t * 2.4); wag = math.sin(t * 1.7) if tail is None else tail
    # tail: from behind the right haunch, curling round to the paws
    tp = [(-2.2, 1.0), (-3.6, 0.75), (-4.7, 0.95 + 0.1 * wag), (-5.3, 1.7 + 0.3 * wag), (-4.95, 2.6 + 0.5 * wag), (-4.3, 2.7 + 0.55 * wag)]
    tl = cv.stroke(tp, 0.52, 0.4); tl |= cv.ell(tp[-1][0], tp[-1][1], 0.42, 0.42); cv.ink(tl, 0.11); cv.shade(tl, O, 0.32, 0.12)
    q = spl(tp, False); n = len(q)
    for k in (0.4, 0.55, 0.7, 0.84): i = int(k * n); a, b = q[i], q[min(n - 1, i + 2)]; L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; nx, ny = -(b[1] - a[1]) / L * 0.7, (b[0] - a[0]) / L * 0.7; cv.line([(a[0] - nx, a[1] - ny), (a[0] + nx, a[1] + ny)], 0.14, D[0], tl, 0.14, False)
    cv.paint(cv.ell(tp[-1][0], tp[-1][1], 0.5, 0.5), C[0], tl)
    # body: one furry silhouette — neck, shoulders, belly, two haunches
    body = spl([(-1.35, 6.3), (-1.75, 5.2), (-2.15, 4.1), (-2.75, 3.0), (-3.15, 1.9), (-3.0, 0.85), (-2.35, 0.2), (-0.9, 0.1), (0.9, 0.1), (2.35, 0.2), (3.0, 0.85), (3.15, 1.9), (2.75, 3.0), (2.15, 4.1), (1.75, 5.2), (1.35, 6.3)])
    b = cv.poly(jag(body, 0.07, 0.42, 3)); cv.ink(b, 0.12); cv.shade(b, O, 0.55, 0.16)
    for s in (-1, 1):
        for h, l in ((4.6, 0.75), (3.75, 0.85), (2.9, 0.9)): cv.line([(s * (2.5 + (4.6 - h) * 0.3), h - 0.15), (s * (1.9 + (4.6 - h) * 0.3), h), (s * (2.6 + (4.6 - h) * 0.3 - l * 1.3), h - 0.28)], 0.13, D[0], b)
        cv.line([(s * 1.45, 2.75), (s * 2.35, 2.75), (s * 2.75, 1.7), (s * 2.3, 0.75)], 0.07, D[3], b)            # the haunch
        for h in (2.2, 1.6): cv.line([(s * 3.05, h), (s * 2.6, h + 0.12), (s * 2.15, h - 0.05)], 0.1, D[0], b)
    ch = cv.poly(jag(spl([(-1.1, 6.2), (-1.35, 4.9), (-1.15, 3.5), (-0.7, 2.3), (0.0, 1.7), (0.7, 2.3), (1.15, 3.5), (1.35, 4.9), (1.1, 6.2)]), 0.14, 0.4, 5)) & b; cv.shade(ch, C, 0.35, 0.0)
    for x, h in ((-0.4, 4.4), (0.45, 4.1), (0.0, 3.4), (-0.35, 2.8), (0.4, 2.9), (0.05, 4.9)): cv.line([(x - 0.14, h + 0.16), (x, h - 0.1), (x + 0.14, h + 0.16)], 0.045, C[2], ch)
    # hind paws, then front legs
    for s in (-1, 1):
        hp = cv.blob([(s * 1.35, 0.05), (s * 1.3, 0.55), (s * 1.9, 0.85), (s * 2.7, 0.7), (s * 2.95, 0.3), (s * 2.7, 0.02)]); cv.ink(hp, 0.08); cv.shade(hp, C, 0.22, 0.08)
        for i in (0, 1): cv.line([(s * (1.72 + i * 0.4), 0.08), (s * (1.75 + i * 0.4), 0.4)], 0.05, C[3], hp, 0.05, False)
    for s in (-1, 1):
        fl = cv.blob([(s * 0.3, 3.7), (s * 0.24, 2.2), (s * 0.2, 0.75), (s * 0.12, 0.28), (s * 0.45, -0.02), (s * 1.15, -0.02), (s * 1.5, 0.28), (s * 1.38, 0.75), (s * 1.28, 2.2), (s * 1.5, 3.7), (s * 0.9, 4.4)])
        cv.ink(fl, 0.085, D[3], [(s * 0.9, 4.1, 1.05)]); cv.shade(fl, O, 0.25, 0.1); fade = cv.blob([(s * 0.0, 4.7), (s * 0.1, 3.4), (s * 0.9, 3.5), (s * 1.7, 3.6), (s * 1.6, 4.8)]) & fl
        cv.paint(cv.poly([(s * 0.0, -0.2), (s * 1.8, -0.2), (s * 1.8, 0.75), (s * 1.1, 0.95), (s * 0.7, 0.75), (s * 0.3, 0.95), (s * 0.0, 0.8)]) & fl, C[0])
        for h in (2.7, 2.0, 1.35): cv.line([(s * 1.45, h), (s * 0.95, h + 0.12), (s * 0.55, h)], 0.08, D[0], fl)
        for i in (0, 1): cv.line([(s * (0.6 + i * 0.4), 0.02), (s * (0.62 + i * 0.38), 0.36)], 0.05, C[3], fl, 0.05, False)
    # demob collar with a medal
    cl = cv.stroke([(-1.55, 5.75), (-0.8, 5.2), (0.0, 5.05), (0.8, 5.2), (1.55, 5.75)], 0.24, 0.24); cv.ink(cl, 0.07); cv.shade(cl, RED, 0.15, 0.08); md = cv.ell(0.0, 4.5, 0.42, 0.42); cv.ink(md, 0.07); cv.shade(md, GOLD, 0.15, 0.08); cv.line([(-0.16, 4.5), (0.0, 4.7), (0.16, 4.5), (0.0, 4.3), (-0.16, 4.5)], 0.045, GOLD[3], md, 0.045, False)
    # ---- the head
    cv.push(0.0, 5.7 + br, 0.0, 1.0); tw = 0.12 if (t % 3.1) < 0.14 else 0.0
    for s in (-1, 1):                                                                                        # ears; the left one has a clean nick
        e = [(s * 0.75, 3.35, 1), (s * 1.35, 4.35), (s * (1.95 + tw), 5.05, 1), (s * 2.35, 3.9), (s * 2.45, 2.55, 1), (s * 1.6, 2.7)]
        if s < 0: e = [(-0.75, 3.35, 1), (-1.35, 4.35), (-1.95 - tw, 5.05, 1), (-2.16, 4.45, 1), (-1.88, 4.12, 1), (-2.32, 3.85, 1), (-2.45, 2.55, 1), (-1.6, 2.7)]
        em = cv.blob(e); cv.ink(em, 0.11); cv.shade(em, O, 0.25, 0.1); cv.paint(cv.blob([(s * 1.2, 3.35), (s * 1.6, 4.1), (s * 1.86, 4.45, 1), (s * 2.0, 3.6), (s * 2.0, 2.9)]) & em, (246, 160, 150)); cv.line([(s * 1.3, 3.2), (s * 1.55, 3.85)], 0.09, C[0], em, 0.03)
    hd = spl([(0.0, 3.72), (-1.1, 3.6), (-2.1, 3.05), (-2.68, 2.15), (-2.85, 1.2), (-2.5, 0.35), (-1.65, -0.22), (-0.7, -0.45), (0.0, -0.48), (0.7, -0.45), (1.65, -0.22), (2.5, 0.35), (2.85, 1.2), (2.68, 2.15), (2.1, 3.05), (1.1, 3.6)])
    h_ = cv.poly(jag(hd, 0.045, 0.4, 6)); cv.ink(h_, 0.12); cv.shade(h_, O, 0.5, 0.15)
    for x, l in ((0.0, 1.15), (-0.55, 0.9), (0.55, 0.9)): cv.line([(x, 3.7), (x * 0.92, 3.7 - l * 0.5), (x * 0.75, 3.7 - l)], 0.17, D[0], h_)
    for s in (-1, 1):
        cv.line([(s * 2.95, 1.2), (s * 2.55, 1.1), (s * 2.2, 0.9)], 0.13, D[0], h_); cv.line([(s * 2.75, 0.55), (s * 2.35, 0.55), (s * 2.0, 0.42)], 0.12, D[0], h_)
    mz = cv.blob([(0.0, 1.5), (-0.45, 1.4), (-1.15, 1.05), (-1.3, 0.45), (-0.8, 0.0), (0.0, -0.38), (0.8, 0.0), (1.3, 0.45), (1.15, 1.05), (0.45, 1.4)]) & h_; cv.shade(mz, C, 0.2, 0.0)
    lx = look[0] if isinstance(look, (tuple, list)) else look
    for s in (-1, 1):                                                                                        # heavy-lidded green eyes
        x, h = s * 1.2, 1.98; e = cv.ell(x, h, 0.86, 0.8); cv.ink(e, 0.1); cv.paint(e, (252, 250, 236)); ir = cv.ell(x + 0.2 * lx, h, 0.62, 0.68) & e; cv.paint(ir, (74, 142, 40)); cv.paint(cv.ell(x + 0.2 * lx, h - 0.06, 0.52, 0.56) & e, (142, 206, 58)); cv.paint(cv.ell(x + 0.2 * lx, h - 0.26, 0.36, 0.3) & e, (206, 238, 104))
        cv.paint(cv.ell(x + 0.24 * lx, h, 0.21, 0.52), (18, 14, 18), e); ly = h + 0.86 - 1.3 * min(1.0, lid); lm = cv.poly([(x - 1.1, h + 1.2), (x + 1.1, h + 1.2), (x + 1.1, ly + 0.1 * s), (x, ly + 0.03), (x - 1.1, ly - 0.1 * s)]) & e; cv.paint(lm, O[2]); cv.paint(lm & cv.shift(lm, 0, max(1, int(0.14 * u))), O[0])
        cv.line([(x - 0.86, ly - 0.08 * s), (x, ly + 0.05), (x + 0.86, ly + 0.08 * s)], 0.11, INK, cv.grow(e, 1), 0.11)
        if lid < 0.95: cv.paint(cv.ell(x - 0.2, min(h + 0.3, ly - 0.16), 0.14, 0.14), (255, 255, 255), e); cv.paint(cv.ell(x + 0.26, h - 0.34, 0.08, 0.08), (255, 255, 255), e)
        cv.line([(x - s * 0.7, h + 1.0), (x, h + 1.22), (x + s * 0.7, h + 1.08)], 0.14, D[0], h_)
    nz = cv.blob([(-0.34, 1.42), (0.0, 1.5), (0.34, 1.42), (0.2, 1.12), (0.0, 1.0), (-0.2, 1.12)]); cv.ink(nz, 0.05); cv.shade(nz, tones((236, 130, 130)), 0.1, 0.06)
    if m > 0.08:
        mo = cv.blob([(-0.5, 0.72), (0.0, 0.8), (0.5, 0.72), (0.42, 0.45 - 0.5 * m), (0.0, 0.3 - 0.62 * m), (-0.42, 0.45 - 0.5 * m)]); cv.ink(mo, 0.06); cv.paint(mo, (110, 28, 40)); cv.paint(cv.ell(0.0, 0.3 - 0.55 * m, 0.3, 0.24), (238, 120, 124), mo)
        for s in (-1, 1): cv.paint(cv.poly([(s * 0.2, 0.9), (s * 0.42, 0.9), (s * 0.31, 0.45)]) & mo, (255, 255, 250))
    cv.line([(0.0, 1.02), (0.0, 0.76)], 0.05, INK, None, 0.05, False)
    for s in (-1, 1):
        cv.line([(0.0, 0.76), (s * 0.4, 0.5), (s * 0.86, 0.66), (s * 1.02, 0.86)], 0.06, INK, None, 0.04)
        for h, y in ((0.95, 1.25), (0.75, 0.75), (0.55, 0.25)): cv.line([(s * 1.05, h), (s * 2.3, (h + y) / 2 + 0.12), (s * 3.45, y)], 0.045, (255, 252, 244), None, 0.025)
        for i in range(3): cv.paint(cv.ell(s * (0.55 + 0.22 * i), 0.95 - 0.13 * (i % 2), 0.045, 0.045), D[2])
    cv.pop()
    sp = cv.out(CAT_M); return sp


# ================================================================================================================ props in the hand: f(cv, palm, angle)
def pot(cv, h, a, k=1.0):
    """an enamel saucepan held by one ear, bottom up (the drum)"""
    cv.push(h[0], h[1], 0.1, k); D = tones((52, 46, 52)); R = tones((208, 44, 50))
    for x0, q in ((0.6, -1), (6.6, 1)):
        e = cv.blob([(x0 + 0.3 * -q, -0.35), (x0 + 0.65 * q, -0.55), (x0 + 0.95 * q, 0.1), (x0 + 0.65 * q, 0.7), (x0 + 0.3 * -q, 0.55)]); cv.ink(e, 0.09); cv.shade(e, D, 0.2, 0.1)
    b = cv.blob([(0.62, -1.9, 1), (0.6, 0.4), (0.75, 1.7), (1.35, 2.25), (3.6, 2.45), (5.85, 2.25), (6.45, 1.7), (6.6, 0.4), (6.58, -1.9, 1), (3.6, -2.15)]); cv.ink(b, 0.11); cv.shade(b, R, 0.7, 0.2)
    bt = cv.blob([(0.95, 1.95), (1.6, 2.3), (3.6, 2.48), (5.6, 2.3), (6.25, 1.95), (3.6, 1.72)]) & b; cv.paint(bt, D[0]); cv.line([(1.2, 1.88), (3.6, 1.68), (6.0, 1.88)], 0.05, R[3], b, 0.05)
    rim = cv.blob([(0.4, -1.75), (0.38, -2.2), (3.6, -2.5), (6.82, -2.2), (6.8, -1.75), (3.6, -2.0)]); cv.ink(rim, 0.08); cv.shade(rim, tones((240, 234, 220)), 0.15, 0.06)
    for x in (1.75, 3.6, 5.45):
        for q in range(5): cv.paint(cv.ell(x + 0.42 * math.cos(q * 1.257 + 0.3), -0.2 + 0.42 * math.sin(q * 1.257 + 0.3), 0.28, 0.28), (250, 240, 224), b)
        cv.paint(cv.ell(x, -0.2, 0.22, 0.22), (250, 196, 60), b)
    cv.paint(cv.blob([(5.7, -1.2), (6.15, -0.9), (6.4, -1.3), (6.0, -1.55)]) & b, (60, 40, 50)); cv.line([(1.05, 1.2), (0.98, -1.3)], 0.13, R[1], b); cv.pop()


def ladle(cv, h, a, ang=2.6, k=1.0):
    cv.push(h[0], h[1], ang - math.pi / 2, k); st = cv.stroke([(0.0, -0.9), (0.05, 1.2), (0.0, 3.0)], 0.16, 0.14); cv.ink(st, 0.08); cv.paint(st, STEEL[0])
    b = cv.blob([(-0.75, 3.3), (-0.7, 3.95), (0.0, 4.25), (0.7, 3.95), (0.75, 3.3), (0.35, 2.85), (-0.35, 2.85)]); cv.ink(b, 0.1); cv.shade(b, STEEL, 0.25, 0.14); cv.pop()


def glass(cv, h, a, lvl=0.0):
    cv.push(h[0], h[1], 0.06); st = cv.poly([(-0.08, -0.9), (0.08, -0.9), (0.1, 1.0), (-0.1, 1.0)]); cv.ink(st, 0.05, (90, 110, 130)); cv.paint(st, (220, 236, 246)); ba = cv.blob([(-0.6, -1.0), (0.0, -0.85), (0.6, -1.0), (0.0, -1.15)]); cv.ink(ba, 0.05, (90, 110, 130)); cv.paint(ba, (220, 236, 246))
    b = cv.blob([(-0.12, 0.95), (-0.55, 1.6), (-0.62, 3.3, 1), (0.0, 3.4), (0.62, 3.3, 1), (0.55, 1.6), (0.12, 0.95)]); cv.ink(b, 0.07); cv.paint(b, (232, 244, 250)); w = cv.poly([(-1, 0.5), (1, 0.5), (1, 2.75 + lvl), (-1, 2.75 - lvl)]) & b; cv.shade(w, tones((248, 206, 84)), 0.2, 0.08)
    for x, y in ((-0.2, 1.5), (0.18, 2.0), (-0.1, 2.4)): cv.paint(cv.ell(x, y, 0.07, 0.07), (255, 250, 220), b)
    cv.line([(-0.4, 1.7), (-0.44, 3.0)], 0.05, (255, 255, 255), b); cv.pop()


def spoon(cv, h, a, load=True, ang=2.2):
    cv.push(h[0], h[1], ang - math.pi / 2); st = cv.stroke([(0.0, -0.7), (0.0, 1.0), (0.0, 1.7)], 0.13, 0.1); cv.ink(st, 0.06); cv.paint(st, STEEL[0]); b = cv.blob([(0.0, 1.55), (-0.38, 1.95), (-0.34, 2.5), (0.0, 2.75), (0.34, 2.5), (0.38, 1.95)]); cv.ink(b, 0.07); cv.shade(b, STEEL, 0.15, 0.1)
    if load:
        l_ = cv.blob([(-0.42, 2.0), (-0.45, 2.45), (0.0, 2.8), (0.45, 2.45), (0.42, 2.0), (0.0, 1.8)]); cv.ink(l_, 0.05); cv.shade(l_, tones((244, 230, 176)), 0.15, 0.08)
        for x, y, c in ((-0.15, 2.3, (110, 180, 74)), (0.18, 2.45, (236, 130, 60)), (0.05, 2.08, (240, 130, 130))): cv.paint(cv.ell(x, y, 0.1, 0.1), c)
    cv.pop()


# ================================================================================================================ the kit
from props import vik3d as V                             # noqa: E402
from props import folk as F                              # noqa: E402

EXTRA = dict(happy=dict(eo=0.75, pu=1.0, bt=-0.3, bl=0.3, mo=0.12, mc=0.85, sq=0.15, teeth=1))


class Cast(V.Kit3D):
    """Kit3D with the drawn cast: valera / zina / gena / cat take a pose (vikcast.POSE name or dict), an emotion name and u = px per unit"""
    def _x(s, who, t, expr, m, seed, base):
        fc = s.faces.get(who)
        if expr is None and fc is not None: E = fc.speak(t, m)
        else: E = dict(F.VX.get(expr) or EXTRA.get(expr) or F.VX['normal'])
        if not hasattr(s, '_bl'): s._bl = {}
        b = fc or s._bl.setdefault(who, V.M.Face([(0.0, 'normal')], (F.VX,), seed=seed)); E['blink'] = 1.0 if b.blink(t) and E.get('eo', 1) > 0.24 else 0.0
        return E, b.look(t, base)

    def _tilt(s, t, m, k=1.0): return k * (0.035 * math.sin(t * 1.9) + 0.05 * m * math.sin(t * 8.5))

    def valera(s, t, pos, pose='stand', flip=False, expr=None, base=(0.45, 0.0), cut_y=None, eps=None, **kw):
        m = s.mouth('valera', t); X, lk = s._x('valera', t, expr, m, 3, base); kw.setdefault('tilt', s._tilt(t, m))
        return s._place(valera(t, pose, X, m, lk, flip=flip, **kw), pos, t, m, cut_y, eps)

    def zina(s, t, pos, pose='stand', flip=False, expr='smug', base=(0.45, 0.0), **kw):
        m = s.mouth('zina', t, 2.0); X, lk = s._x('zina', t, expr, m, 11, base); kw.setdefault('tilt', s._tilt(t + 1, m)); sp = s._place(zina(t, pose, X, m, lk, flip=flip, **kw), pos); return sp

    def gena(s, t, pos, pose='stand', flip=False, expr='happy', base=(0.45, 0.0), **kw):
        m = s.mouth('gena', t); X, lk = s._x('gena', t, expr, m, 17, base); kw.setdefault('tilt', s._tilt(t + 2, m)); return s._place(gena(t, pose, X, m, lk, flip=flip, **kw), pos)

    def cat(s, t, pos, lid=None, look=0.0, **kw):
        m = s.mouth('cat', t, 2.0); l = lid if lid is not None else (1.0 if (t % 4.3) < 0.1 else max(0.28, 0.48 - 0.2 * m)); sp = cat(t, None, m, look, l, **kw); sp['mid'] = 0.2; return s._place(sp, pos)
