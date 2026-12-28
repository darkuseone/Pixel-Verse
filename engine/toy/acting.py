"""Acting by keys (long films, 27.12.2026): a pose glides from key to key, every key hangs on a spoken line or on a shot.
  K = Keys(base, [('v05', +.1, dict(head=…, _d=.2)), …], when)      when(anchor) -> seconds;  K.at(t) -> the pose
Special fields (taken out before .set): rest = the mouth when silent, sh = trembling (m), nod = how much the voice moves the head.
A hero never slides (owner, 28.12.2026): a key with x / y / z / yaw is a cut (_d <= .05), a jump (_jump = height) or real STEPS; _d = how long the walk takes, _via = (x, y) bends its path,
_step = length of a step."""
import math
import numpy as np
from .kit import s01


def wrap(a): return (a + 180) % 360 - 180
def rot(yaw, x, y): a = math.radians(yaw); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


class Walk:
    """footprints first, the body after them: a foot on the floor does not move, the body rides between the feet, turns by stepping, leans over the standing leg.
    p0, p1 = (x, y, yaw); at(u) -> fields for .set; the last footprints are the resting stance, so the walk ends without a jump"""
    def __init__(s, p0, p1, D, cat=False, step=None, via=None, arm=.5, hold=False):
        s.D, s.cat, s.arm, s.w, s.fy, s.lift, s.toe = D, cat, arm, .085 if cat else .13, -.03 if cat else 0, .04 if cat else .075, 0 if cat else 12; a, b = np.array(p0[:2], 'f8'), np.array(p1[:2], 'f8'); y0, y1 = p0[2], p1[2]
        k = np.linspace(0, 1, 200)[:, None]; c = np.array(via, 'f8') if via else (a + b) / 2; C = (1 - k) ** 2 * a + 2 * k * (1 - k) * c + k * k * b; q = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); S = q[-1]
        n = max(1, round(S / (step or (.18 if cat else .36)))) if S > .03 else 0; P = [(*a, y0), (*a, y0)]; turn = lambda y, z: max(0, math.ceil(abs(wrap(z - y)) / 50) - 1); pt = lambda d: np.array([np.interp(d, q, C[:, 0]), np.interp(d, q, C[:, 1])])
        def head(d): v = pt(min(S, d + .02)) - pt(max(0, d - .02)); return math.degrees(math.atan2(v[0], -v[1]))
        y = y0
        if n and (S < .25 or hold):                                                       # a small shift: sideways or back, without turning into it
            for j in range(1, n + 1): P.append((*pt(S * j / n), y0 + wrap(y1 - y0) * j / (n + 1)))
        elif n:
            h = head(0); m = turn(y, h); P += [(*a, y0 + wrap(h - y0) * (j + 1) / (m + 1)) for j in range(m)]
            for j in range(1, n + 1): h = head(S * j / n); y = P[-1][2]; P.append((*pt(S * j / n), y + wrap(h - y)))
        y = P[-1][2]; m = max(1, turn(y, y1)); e = wrap(y1 - y)
        for j in range(m + 1): P.append((*b, y + e * min(1, (j + 1) / m)))
        s.P, s.N = np.array(P), len(P) - 2; s.first = 1 if wrap(P[2][2] - y0) > 0 else 0; s.v = S / D; s.end = P[-1][2]

    def at(s, u):
        x = min(max(u / s.D, 0), 1); x -= .25 * math.sin(2 * math.pi * x) / (2 * math.pi); F = x * s.N; k = min(int(F), s.N - 1); f = F - k; env = min(1, F, s.N - F); i = (k + s.first) % 2      # i = the foot in the air: 0 = right (x < 0)
        g = s01(.10, .90, f); A, B, Z = s.P[k + 1], s.P[k], s.P[k + 2]; body = (A + B + (Z - B) * f) / 2; yaw = body[2]; sd = 1 if i == 0 else -1; b = math.sin(math.pi * f) * env; bx, by = rot(yaw, sd * (.012 if s.cat else .022) * b, 0); x0, y0 = body[0] + bx, body[1] + by; ft = [0, 0]
        for j, q in ((1 - i, A), (i, B + (Z - B) * g)):
            r = -1 if j == 0 else 1; ox, oy = rot(q[2], r * s.w, s.fy); lx, ly = rot(-yaw, q[0] + ox - x0, q[1] + oy - y0); up = s.lift * math.sin(math.pi * g) if j == i else 0; ft[j] = (lx, ly, up) if s.cat else (lx, ly, up, r * s.toe + q[2] - yaw, (-22 * math.sin(2 * math.pi * g) if j == i else 0) * min(1, s.v))
        go = env * min(1, s.v / (.5 if s.cat else .8)); return dict(x=x0, y=y0, yaw=yaw, feet=tuple(ft), _bob=(.012 if s.cat else .02) * (b - (.7 if s.cat else .1) * env), _side=sd * (3.0 if s.cat else 2.5) * b, _turn=0 if s.cat else 60 * (ft[0][1] - ft[1][1]) * go, _lean=go * (5 if s.cat else 4), _arm=(s.arm * ft[1][1] * go, s.arm * ft[0][1] * go), step=k)


class Jump:
    """crouch, fly, land: p0, p1 = (x, y, z, yaw)"""
    def __init__(s, p0, p1, D, h, cat=False): s.p, s.q, s.D, s.h, s.cat = np.array(p0, 'f8'), np.array(p1, 'f8'), D, h, cat; s.q[3] = s.p[3] + wrap(s.q[3] - s.p[3]); s.end = s.q[3]

    def at(s, u):
        f = min(max(u / s.D, 0), 1); g = min(max((f - .25) / .5, 0), 1); p = s.p + (s.q - s.p) * g; c = s01(0, .2, f) * (1 - s01(.22, .34, f)) + s01(.72, .82, f) * (1 - s01(.84, 1, f)); air = 4 * g * (1 - g); w, y = (.085, -.03) if s.cat else (.13, 0)
        return dict(x=p[0], y=p[1], z=p[2] + s.h * air, yaw=p[3], feet=tuple((r * w, y + .03 * air, .03 * air, r * 12) for r in (-1, 1)), _bob=-(.035 if s.cat else .06) * c + .012 * air, _side=0, _turn=0, _lean=6 * c, _arm=(0, 0))


def mix(a, b, k):
    if k >= 1: return b
    if k <= 0: return a
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(mix(x, y, k) for x, y in zip(a, b))
    if isinstance(a, tuple) and isinstance(b, (int, float)): return mix(a, (b,) * len(a), k)
    if isinstance(b, tuple) and isinstance(a, (int, float)): return mix((a,) * len(b), b, k)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return a * (1 - k) + b * k
    return b if k > .5 else a


class Keys:
    def __init__(s, base, seq, when, cat=False):
        s.b = dict(base); s.k = []; s.m = []; P = [s.b.get('x', 0), s.b.get('y', 0), s.b.get('z', 0), s.b.get('yaw', 0)]; s.b.update(zip(('x', 'y', 'z', 'yaw'), P)); free = -1e9; s.p0 = tuple(P)
        for t, i, d in sorted(((when(a) + o, i, d) for i, (a, o, d) in enumerate(seq)), key=lambda q: q[:2]):
            d = dict(d); D = d.get('_d', .3); Q = [d.pop(n, v) for n, v in zip(('x', 'y', 'z', 'yaw'), P)]; h, via, step, arm = (d.pop(n, v) for n, v in (('_jump', None), ('_via', None), ('_step', None), ('_arm', .5)))
            if Q != P:
                far = math.hypot(Q[0] - P[0], Q[1] - P[1])
                if D <= .05: g = None
                else:
                    assert t >= free - 1e-6, f'a move starts before the last one ends: {t:.2f} < {free:.2f} {Q}'
                    g = Jump(P, Q, D, h, cat) if h is not None else Walk((P[0], P[1], P[3]), (Q[0], Q[1], Q[3]), D, cat, step, via, arm) if far > .03 or abs(wrap(Q[3] - P[3])) > 24 else ('glide', tuple(P), D)
                    if isinstance(g, Walk) and g.N / D > 9: print(f'walk at {t:.2f}: {g.N / D:.1f} steps a second')
                    Q[3] = g.end if not isinstance(g, tuple) else Q[3]; free = t + D
                if g is None: free = t
                s.m.append((t, tuple(Q), g)); P = Q
            s.k.append((t, i, d))

    def at(s, t):
        cur = dict(s.b)
        for j, (t0, _, d) in enumerate(s.k):
            if t0 > t: break
            e = min(t, s.k[j + 1][0] if j + 1 < len(s.k) else t); dur = d.get('_d', .3); k = s01(0, dur, e - t0) if dur > 0 else 1
            for n, v in d.items():
                if n != '_d': cur[n] = mix(cur.get(n, v), v, k)
        m = next((q for q in reversed(s.m) if q[0] <= t), None)
        if not m: return cur
        t0, Q, g = m; cur.update(zip(('x', 'y', 'z', 'yaw'), Q))
        if isinstance(g, tuple): k = s01(0, g[2], t - t0); cur.update(zip(('x', 'y', 'z', 'yaw'), (a + (b - a) * k for a, b in zip(g[1], Q))))
        elif g is not None and t < t0 + g.D: cur = ride(cur, g.at(t - t0))
        return cur


def ride(p, g):
    """puts a step of Walk / Jump under a pose"""
    p = dict(p); g = dict(g); b, sd, tu, le, ar = (g.pop(n) for n in ('_bob', '_side', '_turn', '_lean', '_arm')); g.pop('step', 0); p.update(g); p['bob'] = p.get('bob', 0) + b; p['side'] = p.get('side', 0) + sd; p['lean'] = p.get('lean', 0) + le
    if tu: p['turn'] = p.get('turn', 0) + tu
    h = p.get('head', (0, 0, 0)); p['head'] = (h[0], h[1] + .6 * le, h[2] - .7 * sd)                      # the head stays level
    for n, a in zip(('pr', 'pl') if 'pr' in p else ('hr', 'hl'), ar):
        if n in p: x, y, z = p[n]; p[n] = (x, y + a, z)
    return p


def alive(p, t, loud, talk, seed=0, cat=False):
    """breath, blinks, voice and trembling on top of a pose; returns the arguments of .set"""
    p = dict(p); rest, sh, nod = p.pop('rest', 1), p.pop('sh', 0), p.pop('nod', 1.0); bl = max(0, 1 - abs((t * .41 + seed) % 1 - .5) / .035); L = p.get('lid', .36); p['lid'] = tuple(max(x, bl) for x in L) if isinstance(L, tuple) else max(L, bl); h = p.get('head', (0, 0, 0)); q = sh * math.sin(t * 72 + seed)
    p['head'] = (h[0] + 1.6 * math.sin(t * 1.7 + seed) + 160 * q, h[1] + nod * (7 if not cat else 5) * loud + math.sin(t * 2.1 + seed), h[2] + 1.8 * math.sin(t * 1.3 + seed) + nod * 2.5 * loud * math.sin(t * 9)); p['mouth'] = talk(t, rest); p['bob'] = p.get('bob', 0) + .005 * math.sin(t * 2.6 + seed) - .008 * loud * nod; p['x'] = p.get('x', 0) + q
    if cat: p.setdefault('tail', 1.1 * math.sin(t * 2.2 + seed)); p.setdefault('tw', .8 * math.sin(t * 1.6))
    return p
