"""Shared helpers for «DAD vs DECEMBER» episodes (timeline lines with measured durations, faces, close-ups, clipped actors, night
looks). Audio rule (owner 12.11.2026): voices loud and clear, music low (bed <= 0.14..0.2, VGAIN >= 2.0, no echo on voices)."""
import sys, pathlib, subprocess, math, functools
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'engine'))
import numpy as np
import paths as P
from stage import Light
from props import ddkit as K, ddcast as C, mimic as M

SLUG = 'dad-vs-december'
TAB = (C.XTRA, C.EXPR)
VGAIN = {'ron': 2.0, 'tinsel': 2.3, 'linda': 2.2, 'kay': 2.1, 'chad': 2.1, 'fenwick': 2.1, 'happi': 2.0}
VFX = {'happi': 'highpass=f=180,lowpass=f=7500', 'tinsel': 'highpass=f=90'}
MUSIC = 'series/dad-vs-december/music/xmas_bright.mp3'
MUSIC_DIP = 'equalizer=f=1500:t=q:w=1.6:g=-9'
X = 'series/dad-vs-december/sfx/'
L = 'library/cc0/sfx/'
EP = 'ep01'


@functools.lru_cache(None)
def dur(ep, key):
    f = P.series(SLUG) / 'voice' / f'{ep}_t' / f'{key}.mp3'
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)],
                                capture_output=True, text=True).stdout) - 0.02


def seq(items, start=0.0, gap=0.10):
    """items: (key, who, text) | (key, who, text, extra_pause_before) | (key, who, text, pause, src_ep); -> VOICE rows, end time"""
    out, t = [], start
    for it in items:
        key, who, text = it[:3]
        t += it[3] if len(it) > 3 else 0.0
        src = it[4] if len(it) > 4 else EP
        d = dur(src, key)
        out.append((key + ('' if src == EP else '_' + src), f'{src}_t', key, round(t, 2), 0.0, round(d, 2), who, text))
        t += d + gap
    return out, round(t - gap, 2)


class Faces:
    def __init__(s, epi, tracks):
        s.epi = epi
        s.F = {who: M.Face(tr, TAB, seed=i * 3 + 1) for i, (who, tr) in enumerate(tracks.items())}

    def __call__(s, who, t, base=(0.7, 0.0), **kw):
        m = M.mouth(s.epi.talk, who, t)
        F = s.F[who]
        return dict(expr=F.speak(t, m), mouth_=m, blink=F.blink(t), look=F.look(t, base), **kw), M.bob(t, m)


class Clip:
    """draw an actor only inside a world rectangle (the elf inside the sink, a face in a car window)"""
    direct = True

    def __init__(s, act, rect):
        s.a, s.rect = act, rect
        s.wx, s.wy = act.wx, act.wy

    def __call__(s, big, v, lt):
        tmp = big.copy()
        s.a(tmp, v, lt)
        x0, y0 = v.opt(s.rect[0], s.rect[1]); x1, y1 = v.opt(s.rect[2], s.rect[3])
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(big.shape[1], int(x1)), min(big.shape[0], int(y1))
        if x0 < x1 and y0 < y1: big[y0:y1, x0:x1] = tmp[y0:y1, x0:x1]
        s.last = getattr(s.a, 'last', None)


def dark_light(keys=(), amb=(0.50, 0.56, 0.86)):
    """2 a.m. light: cold dim ambient + warm keys in OUTPUT px [(x, y, r, col, a)]"""
    return lambda v: Light(amb=amb, keys=list(keys), grad=(1.0, 0.85))


def cu(name, light, fn, t, cx, cy, Z, head, s, kw, flip=False, blur=7, fx_=None, back=(), front=(), kick=(0, 0), rim=None, bokeh=True,
       dark=0.0, pin='head'):
    """close-up: hero's head pinned at output `head`, s output px per sprite px, background softly out of focus (dark: dims the room)"""
    v = K.V(name, cx, cy, Z)
    a = K.A(fn, *K.wpt(v, *head), s, pin=pin, t=t, flip=flip, **({'rim': rim} if rim else {}), **kw)
    a.near = 0.995
    def pre(big, _):
        big[:] = K.blur(big, blur)
        if dark: K.darken(big, dark)
    return K.shot(name, light, cx, cy, Z, acts=list(back) + [a] + list(front), focus=0.99, dof_k=0, pre=pre, fx_=fx_, t=t, kick=kick,
                  bokeh_=bokeh), a, v


def overlay_scaled(big, img, x, y, k=1.0):
    from PIL import Image
    import overlays as O
    if k != 1.0: img = np.array(Image.fromarray(img).resize((int(img.shape[1] * k), int(img.shape[0] * k)), Image.NEAREST))
    O.overlay(big, img, int(x), int(y), 1.0)
    return img.shape


def glow(big, x, y, r, col=(255, 240, 220), a=0.5):
    """additive radial glow at output px (ring light, phone screen, lamp)"""
    H, W = big.shape[:2]
    x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r)), max(0, int(y - r)), min(H, int(y + r))
    if x0 >= x1 or y0 >= y1: return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    k = np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 2 * a
    reg = big[y0:y1, x0:x1].astype(np.float32)
    big[y0:y1, x0:x1] = np.clip(reg + k[..., None] * np.array(col, np.float32), 0, 255).astype(np.uint8)


def ring(big, x, y, r, t, a=1.0):
    """a ring light seen from the front: a glowing white donut"""
    H, W = big.shape[:2]
    glow(big, x, y, r * 2.4, (255, 240, 230), 0.45 * a)
    x0, x1, y0, y1 = max(0, int(x - r - 8)), min(W, int(x + r + 8)), max(0, int(y - r - 8)), min(H, int(y + r + 8))
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d = np.hypot(xx - x, yy - y)
    m = (d < r) & (d > r * 0.72)
    big[y0:y1, x0:x1][m] = (255, 252, 244)


def beds(DUR, amb, music=True, t_cut=None, amb_vol=0.40, mvol=0.18):
    b = [(amb, 8.0, 0.0, DUR, amb_vol, True)] if amb else []
    if music:
        if t_cut:
            b += [(MUSIC, 15.0, 0.0, t_cut, mvol, True, MUSIC_DIP), (MUSIC, 15.0, t_cut + 0.6, DUR, mvol, True, MUSIC_DIP)]
        else:
            b.append((MUSIC, 15.0, 0.0, DUR, mvol, True, MUSIC_DIP))
    return b


def marsh_pile(big, x0, x1, y0, t, n=46, seed=3):
    """a heap of mini marshmallows (rounded pixel pillows with a shaded bottom) along a rim at output y0"""
    rng = np.random.default_rng(seed)
    H, W = big.shape[:2]
    for i in range(n):
        mx = x0 + rng.random() * (x1 - x0); my = y0 - rng.random() ** 2 * 70 + 3 * math.sin(t * 2 + i)
        rw, rh = 12 + rng.random() * 8, 9 + rng.random() * 5
        xa, xb, ya, yb = int(mx - rw - 3), int(mx + rw + 3), int(my - rh - 3), int(my + rh + 3)
        if xa < 0 or ya < 0 or xb >= W or yb >= H: continue
        yy, xx = np.mgrid[ya:yb, xa:xb]
        d = ((xx - mx) / rw) ** 2 + ((yy - my) / rh) ** 2
        reg = big[ya:yb, xa:xb]
        reg[d < 1.25] = (70, 60, 70)
        reg[d < 1.0] = (250, 248, 244)
        reg[(d < 1.0) & (yy > my + rh * 0.35)] = (220, 212, 214)
        reg[(d < 0.25) & (yy < my)] = (255, 255, 255)
