"""Pixel figure engine v2 (owner 23.12.2026: «тела смотрятся как склеенные фигуры … должна быть адекватная анатомия»).

The rule of this module: A BODY IS ONE SILHOUETTE. Limbs, torso and neck are unioned into masks first, inked once and shaded once.
No part gets its own closed contour; an arm over the torso leaves its contour open at the shoulder (`gap`), so the sleeve flows
into the shirt. Limbs follow a bent centre line with a muscle profile, hands have a palm, four fingers and a thumb.

Units: x to the right, h UP, the floor is h = 0, a man ≈ 25 units = 1.75 m. `Cv.u` = px per unit (pixel size of the art)."""
import math
import numpy as np
from PIL import Image, ImageDraw

INK = (34, 22, 30)


def _c(v): return tuple(int(max(0, min(255, x))) for x in v)


def tones(c, d=1.0):
    """(base, highlight, shadow, deep shadow) — highlights go warm, shadows cool"""
    r, g, b = c
    return (c, _c((r + (255 - r) * 0.34 * d + 5, g + (250 - g) * 0.30 * d + 2, b + (225 - b) * 0.20 * d)),
            _c((r * (1 - 0.24 * d), g * (1 - 0.31 * d), b * (1 - 0.20 * d) + 5)), _c((r * (1 - 0.42 * d), g * (1 - 0.50 * d), b * (1 - 0.34 * d) + 8)))


def spl(pts, closed=True, n=7):
    """Catmull–Rom through the points; a point (x, h, 1) is a sharp corner"""
    P = [(p[0], p[1]) for p in pts]; C = [len(p) > 2 and p[2] for p in pts]; N = len(P); out = []
    rng = range(N) if closed else range(N - 1)
    for i in rng:
        p0, p1, p2, p3 = (P[(i - 1) % N] if closed or i > 0 else P[i]), P[i], P[(i + 1) % N], (P[(i + 2) % N] if closed or i + 2 < N else P[(i + 1) % N])
        t1 = (0, 0) if C[i] else ((p2[0] - p0[0]) / 2, (p2[1] - p0[1]) / 2)
        t2 = (0, 0) if C[(i + 1) % N] else ((p3[0] - p1[0]) / 2, (p3[1] - p1[1]) / 2)
        for k in range(n):
            t = k / n; a = 2 * t ** 3 - 3 * t * t + 1; b = t ** 3 - 2 * t * t + t; c = -2 * t ** 3 + 3 * t * t; d = t ** 3 - t * t
            out.append((a * p1[0] + b * t1[0] + c * p2[0] + d * t2[0], a * p1[1] + b * t1[1] + c * p2[1] + d * t2[1]))
    if not closed: out.append(P[-1])
    return out


def jag(poly, amp=0.12, step=0.35, seed=1):
    """a furry / torn edge: tufts along a closed polygon"""
    rng = np.random.default_rng(seed); out = []; acc = 0.0; up = 1
    N = len(poly); area = sum(poly[i][0] * poly[(i + 1) % N][1] - poly[(i + 1) % N][0] * poly[i][1] for i in range(N)); sg = -1 if area > 0 else 1
    for i in range(N):
        a, b = poly[i], poly[(i + 1) % N]; L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 1e-6: continue
        nx, ny = -(b[1] - a[1]) / L * sg, (b[0] - a[0]) / L * sg; s = 0.0
        while acc + (L - s) >= step:
            s += step - acc; acc = 0.0; k = (amp * rng.uniform(0.6, 1.2)) if up else -amp * 0.25; up ^= 1
            out.append((a[0] + (b[0] - a[0]) * s / L + nx * k, a[1] + (b[1] - a[1]) * s / L + ny * k))
        acc += L - s
    return out if len(out) > 3 else poly


class Limb:
    """a bent limb: a → b → c with a rounded joint; prof = [(s, outer, inner)], s 0..1 upper, 1..2 lower; `side` = which side is outer"""
    def __init__(s, a, b, c, prof, side=1, round_=0.3, n=30):
        def at(v):
            if v <= 1 - round_: q = v; return (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
            if v >= 1 + round_: q = v - 1; return (b[0] + (c[0] - b[0]) * q, b[1] + (c[1] - b[1]) * q)
            k = (v - 1 + round_) / (2 * round_); p0 = (a[0] + (b[0] - a[0]) * (1 - round_), a[1] + (b[1] - a[1]) * (1 - round_))
            p2 = (b[0] + (c[0] - b[0]) * round_, b[1] + (c[1] - b[1]) * round_)
            return tuple((1 - k) ** 2 * p0[i] + 2 * k * (1 - k) * b[i] + k * k * p2[i] for i in (0, 1))
        s.at, s.side = at, side
        S_, O, I = zip(*prof); s.S, s.O, s.I = S_, O, I
        s.v = [2 * i / n for i in range(n + 1)]

    def w(s, v): return float(np.interp(v, s.S, s.O)), float(np.interp(v, s.S, s.I))

    def nrm(s, v):
        p, q = s.at(max(0, v - 0.05)), s.at(min(2, v + 0.05)); L = math.hypot(q[0] - p[0], q[1] - p[1]) + 1e-6
        return (-(q[1] - p[1]) / L * s.side, (q[0] - p[0]) / L * s.side)

    def pt(s, v, k):
        """point on the limb: k = +1 the outer edge … −1 the inner edge"""
        o, i = s.w(v); p = s.at(v); nx, ny = s.nrm(v); d = o * k if k >= 0 else i * k
        return (p[0] + nx * d, p[1] + ny * d)

    def quads(s, v0=0.0, v1=2.0, grow=0.0):
        vs = [v0] + [v for v in s.v if v0 < v < v1] + [v1]
        L = [s._g(v, 1, grow) for v in vs]; R = [s._g(v, -1, grow) for v in vs]
        return [[L[i], L[i + 1], R[i + 1], R[i]] for i in range(len(vs) - 1)]

    def _g(s, v, k, g):
        p = s.pt(v, k); nx, ny = s.nrm(v); return (p[0] + nx * g * k, p[1] + ny * g * k)

    def edge(s, k, v0, v1, n=8): return [s.pt(v0 + (v1 - v0) * i / n, k) for i in range(n + 1)]


def ik(o, tgt, l1, l2, side=1, prefer=None):
    """2-bone IK; the elbow goes outward (side) and down unless prefer = ±1"""
    dx, dy = tgt[0] - o[0], tgt[1] - o[1]; d = max(abs(l1 - l2) + 0.3, min(math.hypot(dx, dy), l1 + l2 - 0.05)); a = math.atan2(dy, dx)
    q = math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d))))
    c = [(o[0] + math.cos(a + z * q) * l1, o[1] + math.sin(a + z * q) * l1) for z in (1, -1)]
    k = max(c, key=lambda p: side * p[0] - 0.95 * p[1]) if prefer is None else c[0 if prefer > 0 else 1]
    return k, (o[0] + math.cos(a) * d, o[1] + math.sin(a) * d)


class Cv:
    def __init__(s, w=30.0, h=31.0, u=20.0, ox=None, floor=1.5, flip=False):
        s.u = float(u); s.W, s.H = int(w * u), int(h * u); s.ox = s.W / 2 if ox is None else ox * u; s.oy = s.H - floor * u; s.flip = flip
        s.col = np.zeros((s.H, s.W, 3), np.uint8); s.m = np.zeros((s.H, s.W), bool)
        s.T = [(1.0, 0.0, 0.0, 0.0, 1.0)]                                                   # cos, sin, tx, th, scale
        yy, xx = np.mgrid[0:s.H, 0:s.W]; s.ck = ((xx + yy) & 1).astype(bool); s.ck4 = ((xx + 2 * yy) % 4 == 0); s.xx, s.yy = xx, yy
        s.lx = 1 if flip else -1                                                            # the light stays top-left on screen after a flip

    # ---- transforms
    def push(s, x, h, ang=0.0, k=1.0):
        c0, s0, x0, h0, k0 = s.T[-1]; X, H_ = x0 + k0 * (c0 * x - s0 * h), h0 + k0 * (s0 * x + c0 * h); a = math.atan2(s0, c0) + ang
        s.T.append((math.cos(a), math.sin(a), X, H_, k0 * k))

    def pop(s): s.T.pop()

    def P(s, pts):
        c, sn, x, h, k = s.T[-1]
        return [(s.ox + (x + k * (c * p[0] - sn * p[1])) * s.u, s.oy - (h + k * (sn * p[0] + c * p[1])) * s.u) for p in pts]

    def wpt(s, p):
        """local → figure units"""
        c, sn, x, h, k = s.T[-1]; return (x + k * (c * p[0] - sn * p[1]), h + k * (sn * p[0] + c * p[1]))

    # ---- masks
    def poly(s, *polys):
        im = Image.new('1', (s.W, s.H)); d = ImageDraw.Draw(im)
        for p in polys:
            if len(p) > 2: d.polygon(s.P(p), fill=1)
        return np.array(im)

    def blob(s, *ptss): return s.poly(*[spl(p) for p in ptss])

    def limb(s, L, v0=0.0, v1=2.0, grow=0.0): return s.poly(*L.quads(v0, v1, grow))

    def ell(s, x, h, rx, ry, a=0.0):
        n = 28; c, sn = math.cos(a), math.sin(a)
        return s.poly([(x + rx * math.cos(q) * c - ry * math.sin(q) * sn, h + rx * math.cos(q) * sn + ry * math.sin(q) * c) for q in [2 * math.pi * i / n for i in range(n)]])

    def stroke(s, pts, w0=0.1, w1=None, curve=True):
        """a tapered brush stroke (thick in the middle when w1 is None)"""
        q = spl(pts, closed=False) if curve and len(pts) > 2 else list(pts); N = len(q); L, R = [], []
        for i, p in enumerate(q):
            a, b = q[max(0, i - 1)], q[min(N - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6; t = i / max(1, N - 1)
            w = w0 * (0.35 + 0.65 * math.sin(math.pi * t)) if w1 is None else w0 + (w1 - w0) * t
            nx, ny = -(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w; L.append((p[0] + nx, p[1] + ny)); R.append((p[0] - nx, p[1] - ny))
        return s.poly(L + R[::-1])

    @staticmethod
    def shift(m, dx, dy):
        o = np.zeros_like(m); H, W = m.shape
        if abs(dx) >= W or abs(dy) >= H: return o
        o[max(0, dy):H + min(0, dy), max(0, dx):W + min(0, dx)] = m[max(0, -dy):H - max(0, dy), max(0, -dx):W - max(0, dx)]
        return o

    def grow(s, m, r):
        o = m.copy(); r = int(round(r))
        for i in range(r):
            p = o.copy(); p[1:] |= o[:-1]; p[:-1] |= o[1:]; p[:, 1:] |= o[:, :-1]; p[:, :-1] |= o[:, 1:]
            if i % 2: p[1:, 1:] |= o[:-1, :-1]; p[:-1, :-1] |= o[1:, 1:]; p[1:, :-1] |= o[:-1, 1:]; p[:-1, 1:] |= o[1:, :-1]
            o = p
        return o

    # ---- paint
    def ink(s, m, w=0.1, col=INK, gap=()):
        """one contour around a mask; gap = [(x, h, r)]: no line inside these discs (a sleeve flowing into the shirt)"""
        r = s.grow(m, max(1, w * s.u)) & ~m
        for x, h, q in gap: r &= ~s.ell(x, h, q, q)
        s.col[r] = col; s.m |= r

    def paint(s, m, c, clip=None):
        if clip is not None: m = m & clip
        s.col[m] = c; s.m |= m

    def shade(s, m, T, d=0.5, hi=0.16, deep=False, dither=True):
        """form shading that follows the contour: shadow on the side away from the light, a thin lit rim towards it"""
        s.paint(m, T[0]); u = s.u; q = s.lx
        a = max(1, int(round(d * u))); b = max(1, int(round(d * 1.45 * u)))
        sh = m & ~s.shift(m, int(round(q * a * 0.8)), -int(round(a * 0.55)))
        if dither: s.col[m & ~s.shift(m, int(round(q * b * 0.8)), -int(round(b * 0.55))) & ~sh & s.ck] = T[2]
        s.col[sh] = T[2]
        if deep:
            e = max(1, int(round(d * 0.42 * u))); s.col[m & ~s.shift(m, int(round(q * e * 0.8)), -int(round(e * 0.55)))] = T[3]
        if hi:
            h1 = max(1, int(round(hi * u))); s.col[m & ~s.shift(m, -q * h1, h1) & ~sh] = T[1]

    def dark(s, m, k=0.78, tint=(0.96, 0.92, 1.06)):
        """a cast shadow over whatever is painted"""
        m = m & s.m; s.col[m] = np.clip(s.col[m].astype(np.float32) * k * np.array(tint, np.float32), 0, 255).astype(np.uint8)

    def line(s, pts, w=0.055, c=INK, clip=None, w1=None, curve=True): s.paint(s.stroke(pts, w, w1, curve), c, clip)

    def out(s, ppu_m=1.75 / 25):
        img = np.zeros((s.H, s.W, 4), np.uint8); img[..., :3] = s.col; img[..., 3] = s.m * 255; ax = s.ox
        if s.flip: img = np.ascontiguousarray(img[:, ::-1]); ax = s.W - s.ox
        return dict(img=img, anchor=(ax, s.oy), ppm=s.u / ppu_m)


# ---------------------------------------------------------------------------------------------------------------- hands
def hand(cv, w, d, side, pose, T, k=1.0, nails=False, ink=INK, wob=0.0):
    """w = wrist, d = direction angle of the hand, side = +1 thumb to the left of the direction, −1 to the right.
    pose: open | fist | point | relax | flat"""
    cv.push(w[0], w[1], d - math.pi / 2, k)                                                 # local: h along the hand
    q = side if pose in ('open', 'fist', 'point') and math.sin(d) > 0 else -side            # a raised palm faces us: the thumb points to the head

    def fing(x, h, a, l, r=0.2):
        c, sn = math.cos(a), math.sin(a); f = lambda t, o: (x + sn * l * t * 1 + c * o, h + c * l * t - sn * o)
        return spl([f(-0.12, -r), f(0.5, -r * 1.04), f(0.88, -r * 0.86), f(1.04, 0), f(0.88, r * 0.86), f(0.5, r * 1.04), f(-0.12, r)])
    palm = [(-0.42, -0.35), (-0.62, 0.35), (-0.66, 0.95), (-0.4, 1.22), (0.2, 1.25), (0.58, 1.08), (0.62, 0.5), (0.42, -0.35)]
    pl = lambda p: [(x * q, h) for x, h in p]; F_ = lambda x, h, a, l, r=0.2: [(px * q, ph) for px, ph in fing(x, h, a, l, r)]
    seams = []
    if pose == 'open':
        fs = [(-0.52, 1.02, -0.34 - wob, 0.98, 0.19), (-0.18, 1.18, -0.1, 1.18, 0.2), (0.18, 1.18, 0.12, 1.12, 0.2), (0.48, 1.0, 0.36 + wob, 0.86, 0.18)]
        th = (-0.5, 0.3, -1.0, 1.0, 0.23)
        # thumb on the −x side of the local frame, little finger on +x
        m = cv.poly(spl(pl(palm)), *[F_(*f) for f in fs], F_(*th)); cv.ink(m, 0.09, ink); cv.shade(m, T, 0.24, 0.09)
        for x, h, a, l, r in fs[:3]: seams.append([(x + 0.2, h + 0.18), (x + 0.17, h - 0.1)])
        cv.line(pl([(-0.42, 0.55), (-0.1, 0.72), (0.4, 0.66)]), 0.045, T[2]); cv.line(pl([(-0.3, 0.05), (-0.12, 0.38), (-0.14, 0.72)]), 0.045, T[2])
    elif pose in ('relax', 'flat'):
        b = 0.0 if pose == 'flat' else 0.16
        fs = [(-0.44, 1.0, -b * 0.4, 0.95, 0.19), (-0.14, 1.12, b * 0.4, 1.08, 0.2), (0.16, 1.1, b, 1.02, 0.19), (0.42, 0.98, b * 1.5, 0.82, 0.17)]
        th = (-0.5, 0.35, -0.42 if pose == 'relax' else -0.18, 0.86, 0.21)
        m = cv.poly(spl(pl(palm)), *[F_(*f) for f in fs], F_(*th)); cv.ink(m, 0.09, ink); cv.shade(m, T, 0.24, 0.09)
        for x, h, a, l, r in fs[:3]: seams.append([(x + 0.16 + a * 0.9, h + 0.85), (x + 0.15, h - 0.02)])
        seams.append([(-0.62, 1.08), (-0.4, 0.62)])
    else:                                                                                   # fist / point: curled fingers, the thumb across
        fist = [(-0.4, -0.35), (-0.6, 0.2), (-0.72, 0.75), (-0.62, 1.22), (-0.2, 1.36), (0.3, 1.32), (0.66, 1.12), (0.7, 0.6), (0.56, 0.1), (0.42, -0.35)]
        ps = [spl(pl(fist))]
        if pose == 'point': ps.append(F_(-0.42, 1.12, -0.04, 1.35, 0.2))
        m = cv.poly(*ps); cv.ink(m, 0.09, ink); cv.shade(m, T, 0.26, 0.1)
        for i, x in enumerate((-0.34, 0.0, 0.33)): seams.append([(x, 1.26 - 0.04 * i), (x + 0.03, 0.74)])
        seams.append([(-0.5, 0.72), (0.0, 0.66), (0.5, 0.62)])
        t_ = cv.poly(spl(pl([(-0.66, 0.2), (-0.72, 0.55), (-0.36, 0.78), (0.16, 0.74), (0.3, 0.52), (0.1, 0.38), (-0.3, 0.3)])))
        cv.ink(t_ , 0.05, T[3]); cv.shade(t_, T, 0.12, 0.08)
        cv.line(pl([(0.1, 0.68), (0.2, 0.55)]), 0.04, T[1])
    for s_ in seams: cv.line(pl(s_), 0.05, T[3], curve=len(s_) > 2)
    cv.pop()


# ---------------------------------------------------------------------------------------------------------------- faces
def eye(cv, x, h, rx, ry, X, lk, skin, iris=(92, 70, 50), side=1, bag=True, lash=False, k=1.0):
    """an eye with a lid, an iris and a glint; X = the emotion dict (folk.VX)"""
    eo = X.get('eo', 1.0) * (1.0 - X.get('blink', 0.0)); sq = X.get('sq', 0.0); mc = X.get('mc', 0.0); lx, ly = (lk if isinstance(lk, (tuple, list)) else (lk, 0.0))
    if bag:
        cv.line([(x - rx * 0.95, h - ry * 1.12), (x + 0.02, h - ry * 1.55), (x + rx * 0.95, h - ry * 1.18)], 0.06, skin[2])
    if eo < 0.24:                                                                            # shut; a happy arc
        b = 0.2 if mc > 0.3 else -0.13
        cv.line([(x - rx * 1.1, h - b * 0.6), (x, h + b), (x + rx * 1.1, h - b * 0.6)], 0.11)
        if mc > 0.3: cv.line([(x + side * rx * 1.2, h + 0.1), (x + side * rx * 1.75, h + 0.3)], 0.05, skin[3]); cv.line([(x + side * rx * 1.25, h - 0.08), (x + side * rx * 1.8, h - 0.1)], 0.05, skin[3])
        return
    H_ = ry * (0.55 + 0.5 * min(1.6, eo)); R = rx * (1 + 0.1 * max(0, eo - 1))
    e = cv.blob([(x - R, h - 0.04), (x - R * 0.55, h + H_ * 0.82), (x + R * 0.2, h + H_), (x + R * 0.85, h + H_ * 0.6), (x + R, h), (x + R * 0.5, h - H_ * 0.8), (x - R * 0.45, h - H_ * 0.82)])
    cv.ink(e, 0.055); cv.paint(e, (250, 248, 240)); cv.paint(e & ~cv.shift(e, 0, max(1, int(0.13 * cv.u))), (206, 206, 220))
    pu = X.get('pu', 1.0); ir = min(R, H_) * 0.62; px, ph = x + lx * (R - ir) * 0.95, h + ly * 0.25 * H_ + 0.02
    cv.paint(cv.ell(px, ph, ir * (0.6 + 0.4 * pu), ir * (0.6 + 0.4 * pu)), iris, e); cv.paint(cv.ell(px, ph, ir * 0.56 * pu + 0.03, ir * 0.62 * pu + 0.03), (16, 12, 18), e)
    cv.paint(cv.ell(px - 0.1 * (1 if not cv.flip else -1), ph + ir * 0.4, max(0.07, ir * 0.26), max(0.07, ir * 0.26)), (255, 255, 255), e)
    lid = h + H_ - 2 * H_ * min(0.75, sq * 0.62 + max(0.0, 0.85 - eo) * 0.3)
    if lid < h + H_ - 0.03:
        c = cv.poly([(x - R * 1.4, h + H_ * 1.4), (x + R * 1.4, h + H_ * 1.4), (x + R * 1.4, lid - 0.02), (x, lid + 0.05), (x - R * 1.4, lid - 0.02)]) & e
        cv.paint(c, skin[0]); cv.paint(c & ~cv.shift(c, 0, -max(1, int(0.1 * cv.u))), skin[2])
        cv.line([(x - R * 1.04, lid - 0.04), (x, lid + 0.05), (x + R * 1.04, lid - 0.04)], 0.085, INK, cv.grow(e, 1), 0.085)
    else:
        cv.line([(x - R * 1.06, h + H_ * 0.12), (x - R * 0.5, h + H_ * 0.92), (x + R * 0.25, h + H_ * 1.08), (x + R * 0.92, h + H_ * 0.6), (x + R * 1.08, h + H_ * 0.1)], 0.1)
        if eo > 1.2: cv.line([(x - R * 0.6, h + H_ * 1.3), (x + R * 0.2, h + H_ * 1.42), (x + R * 0.9, h + H_ * 1.05)], 0.045, skin[2])
    if lash:
        for a in (0.3, 0.75, 1.15): cv.line([(x + side * R * (0.5 + a * 0.45), h + H_ * (1.05 - a * 0.45)), (x + side * R * (0.75 + a * 0.6), h + H_ * (1.45 - a * 0.5))], 0.05, INK, None, 0.03)


def brow(cv, x, h, w, X, side, c, th=0.24, base=0.0):
    """a bushy brow; side = +1 for the screen-right eye (its inner end is on the left)"""
    bt, bl = X.get('bt', 0.0), X.get('bl', 0.0); y = h + base + bl * 0.42; inn, out = y - bt * 0.42, y + bt * 0.22 - 0.05
    a, b = (inn, out) if side > 0 else (out, inn)
    m = cv.blob([(x - w, a - th * 0.4), (x - w * 0.75, a + th * 0.75), (x, (a + b) / 2 + th * 1.35), (x + w * 0.75, b + th * 0.8), (x + w, b - th * 0.35), (x + w * 0.3, (a + b) / 2 + 0.02), (x - w * 0.4, (a + b) / 2 - 0.02)])
    T = tones(c); cv.ink(m, 0.045); cv.paint(m, T[0])
    for i in (-0.5, 0.0, 0.5): cv.line([(x + i * w, (a + b) / 2 + th * 0.2), (x + i * w + 0.12 * side, (a + b) / 2 + th * 0.85)], 0.04, T[1], m)


def mouth(cv, x, h, w, op, mc, teeth=True, gap=False, lip=None, skin=None, tilt=0.0):
    """op = 0 shut … 1 wide open; mc = corners (+ smile)"""
    c = 0.32 * mc * w
    if op < 0.09:
        cv.line([(x - w, h + c - tilt), (x - w * 0.4, h - c * 0.35), (x + w * 0.4, h - c * 0.35), (x + w, h + c + tilt)], 0.08, INK, None, None)
        for s in (-1, 1): cv.line([(x + s * w * 1.02, h + c + 0.13), (x + s * w * 1.12, h + c - 0.1)], 0.05, INK)
        if lip: cv.line([(x - w * 0.45, h - 0.26 - c * 0.35), (x, h - 0.33 - c * 0.35), (x + w * 0.45, h - 0.26 - c * 0.35)], 0.055, lip)
        return
    ww = w * (1.0 + 0.12 * abs(mc) - 0.12 * op); o = 0.22 + 0.95 * op
    m = cv.blob([(x - ww, h + c, 0), (x - ww * 0.45, h + 0.16 + 0.1 * op), (x + ww * 0.45, h + 0.16 + 0.1 * op), (x + ww, h + c), (x + ww * 0.72, h - o * 0.62), (x, h - o), (x - ww * 0.72, h - o * 0.62)])
    if lip: cv.ink(m, 0.13, lip)
    cv.ink(m, 0.07); cv.paint(m, (92, 22, 34)); cv.paint(cv.ell(x + 0.05, h - o * 1.02, ww * 0.62, o * 0.5), (226, 96, 104), m); cv.paint(cv.ell(x - 0.05, h - o * 0.86, ww * 0.3, o * 0.16), (244, 140, 140), m)
    if teeth:
        th = min(0.34, 0.16 + o * 0.22); t = cv.poly([(x - ww * 0.8, h + 0.6), (x + ww * 0.8, h + 0.6), (x + ww * 0.72, h + 0.16 - th), (x - ww * 0.72, h + 0.16 - th)]) & m
        cv.paint(t, (250, 244, 224))
        for i in (-0.36, 0.0, 0.36): cv.line([(x + i * ww, h + 0.3), (x + i * ww, h + 0.16 - th)], 0.03, (206, 190, 170), t, 0.03, False)
        if gap: cv.paint(cv.poly([(x + 0.02, h + 0.6), (x + ww * 0.34, h + 0.6), (x + ww * 0.34, h - 0.3), (x + 0.02, h - 0.3)]) & t, (70, 16, 28))


def tear(cv, x, h, k):
    if k > 0.05: m = cv.blob([(x, h, 1), (x + 0.16, h - 0.35 * k - 0.1), (x, h - 0.55 * k - 0.2), (x - 0.16, h - 0.35 * k - 0.1)]); cv.ink(m, 0.04, (60, 110, 170)); cv.paint(m, (150, 214, 255))
