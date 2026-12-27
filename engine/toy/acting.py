"""Acting by keys (long films, 27.12.2026): a pose glides from key to key, every key hangs on a spoken line or on a shot.
  K = Keys(base, [('v05', +.1, dict(head=…, _d=.2)), …], when)      when(anchor) -> seconds;  K.at(t) -> the pose
Special fields (taken out before .set): rest = the mouth when silent, sh = trembling (m), st = steps (0..1), nod = how much the voice moves the head."""
import math
import numpy as np
from .kit import s01


def mix(a, b, k):
    if k >= 1: return b
    if k <= 0: return a
    if isinstance(a, tuple) and isinstance(b, tuple) and len(a) == len(b): return tuple(mix(x, y, k) for x, y in zip(a, b))
    if isinstance(a, tuple) and isinstance(b, (int, float)): return mix(a, (b,) * len(a), k)
    if isinstance(b, tuple) and isinstance(a, (int, float)): return mix((a,) * len(b), b, k)
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool): return a * (1 - k) + b * k
    return b if k > .5 else a


class Keys:
    def __init__(s, base, seq, when):
        s.b = base; s.k = sorted(((when(a) + o, i, d) for i, (a, o, d) in enumerate(seq)), key=lambda q: q[:2])

    def at(s, t):
        cur = dict(s.b)
        for j, (t0, _, d) in enumerate(s.k):
            if t0 > t: break
            e = min(t, s.k[j + 1][0] if j + 1 < len(s.k) else t); dur = d.get('_d', .3); k = s01(0, dur, e - t0) if dur > 0 else 1
            for n, v in d.items():
                if n != '_d': cur[n] = mix(cur.get(n, v), v, k)
        return cur


def alive(p, t, loud, talk, seed=0, cat=False):
    """breath, blinks, voice and trembling on top of a pose; returns the arguments of .set"""
    p = dict(p); rest, sh, st, nod = p.pop('rest', 1), p.pop('sh', 0), p.pop('st', 0), p.pop('nod', 1.0); bl = max(0, 1 - abs((t * .41 + seed) % 1 - .5) / .035); L = p.get('lid', .36); p['lid'] = tuple(max(x, bl) for x in L) if isinstance(L, tuple) else max(L, bl); h = p.get('head', (0, 0, 0)); q = sh * math.sin(t * 72 + seed)
    p['head'] = (h[0] + 1.6 * math.sin(t * 1.7 + seed) + 160 * q, h[1] + nod * (7 if not cat else 5) * loud + math.sin(t * 2.1 + seed), h[2] + 1.8 * math.sin(t * 1.3 + seed) + nod * 2.5 * loud * math.sin(t * 9)); p['mouth'] = talk(t, rest); p['bob'] = p.get('bob', 0) + .005 * math.sin(t * 2.6 + seed) - .008 * loud * nod + abs(math.sin(t * 13)) * .03 * st; p['x'] = p.get('x', 0) + q
    if st > 0:
        a = math.sin(t * 13); w = .11 if not cat else .06; f = ((-.13, w * a * st, .07 * st * max(0, math.cos(t * 13)), 0), (.13, -w * a * st, .07 * st * max(0, -math.cos(t * 13)), 0)); p['feet'] = f if not cat else tuple((q * .085, -.03 + y, z * .6) for q, (_, y, z, _) in zip((-1, 1), f)); p['roll'] = p.get('roll', 0) + 3 * a * st
    if cat: p.setdefault('tail', 1.1 * math.sin(t * 2.2 + seed)); p.setdefault('tw', .8 * math.sin(t * 1.6))
    return p
