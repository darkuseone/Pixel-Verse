"""«DAD vs DECEMBER» — sprite manner «Tinsel & Frost» (series/dad-vs-december/design/philosophy.md).
Same sprite canvas / IK / face kit / blit as props/dibspix.py (one sprite px = one visible square, 2x..6x for close-ups) and the fast
local rasterisers + fitted Press Start 2P text of props/taigapix.Spr, but its own look:
  * key light = a WARM LAMP / string lights from the upper left (candle gold on the lit side), shadows sink into pine-navy;
  * tone borders break into KNIT STITCHES — little «V» chevrons in columns, like an ugly Christmas sweater (not the sunset blinds of
    STILL 1986, not dither);
  * every hero gets a DUAL RIM: the lamp side glows candle gold, the window side glows icy moon-blue (snow light) — Act(rim=...);
  * glints are tiny six-ray SNOWFLAKES; ink outline = deep pine-navy, 1 sprite px.
Usage: Act(fn, wx, wy, s_=.., rim=(warm, cold) | None, **params) like dibspix.Act (depth25.shot25 direct actor)."""
import numpy as np
from props import dibspix as DX
from props import taigapix as TX
from props.dibspix import dark, mix, erode, dilate, res, res_for, blit, rotate

INK = (22, 26, 48)                                      # pine-navy ink
LDIR_LAMP = np.array([-0.58, 0.52, 0.63], np.float32)   # warm lamp from the upper left
WARM = (255, 196, 112)                                  # candle / string-light rim
ICE = (150, 214, 255)                                   # snow / moonlight rim
RED = (226, 44, 58)
WHITE = (255, 253, 248)
_KN = {}


def tones(base, k=0.30):
    """3-tone ramp (shadow, base, light): shadow pine-navy, light warm candle"""
    b = np.array(base, np.float32)
    d = b * 0.54 + np.array((8, 14, 40))
    l = b + (255 - b) * k + np.array((16, 8, -14))
    return [tuple(int(v) for v in np.clip(x, 0, 255)) for x in (d, b, l)]


def knit(shape, k):
    """knit-stitch mask: columns of «V» chevrons (2 sprite px wide, 2 tall), fixed in the canvas -> no boiling between frames"""
    key = (shape, k)
    if key not in _KN:
        rr = np.arange(shape[0])[:, None] // max(1, k)
        cc = np.arange(shape[1])[None, :] // max(1, k)
        col = cc % 4                                     # a stitch column is 4 px: \ \ / /
        v = np.where(col < 2, (rr + col) % 3 == 0, (rr + 3 - col) % 3 == 0)
        _KN[key] = np.broadcast_to(v, shape).copy()
    return _KN[key]


class lamp_light:
    """the shared dibspix lit() reads DX.LDIR at call time: swap it while a «DAD vs DECEMBER» sprite is being drawn"""
    def __enter__(s): s.prev = DX.LDIR; DX.LDIR = LDIR_LAMP; return s
    def __exit__(s, *a): DX.LDIR = s.prev


class Spr(TX.Spr):
    def paint(s, mask, pal, val=None, dither=None, bands=(0.30, 0.70), ol=True, olc=None, bounce=None, gloss=0.0, stripes=True):
        if not mask.any(): return mask
        pal = list(pal)
        if len(pal) == 4: pal = [pal[0], pal[2], pal[3]]
        if len(pal) == 2: pal = [pal[0], pal[1], pal[1]]
        if len(pal) == 1: pal = [dark(pal[0], 0.6), pal[0], pal[0]]
        Pp = np.array(pal, np.uint8)
        if val is None:
            idx = np.ones(mask.shape, np.int32)
        else:
            v = np.asarray(val, np.float32)
            idx = np.searchsorted(np.array(bands, np.float32), v).astype(np.int32)
            if stripes:                                                    # knit stitches across each tone border
                kn = knit(mask.shape, s.k)
                for b in bands:
                    idx[(v >= b) & (v < b + 0.12) & kn] -= 1
        s.col[mask] = Pp[np.clip(idx, 0, 2)[mask]]
        if gloss and val is not None:
            g = mask & (np.asarray(val, np.float32) > 1.0 - gloss * 0.10)
            s.col[g] = WHITE
        s.m |= mask
        s.keep[mask] = False
        if ol:
            e = mask & ~erode(mask)
            s.col[e] = olc if olc is not None else mix(pal[0], INK, 0.55)
        return mask

    def ell(s, cx, cy, rx, ry, pal, ang=0.0, flat=0.0, ol=True, olc=None, dither=None, clip=None, gloss=0.0, stripes=True):
        m, nx, ny = s.m_ell(cx, cy, rx, ry, ang)
        if clip is not None: m = m & clip
        return s.paint(m, pal, DX.lit(nx, ny, flat), ol=ol, olc=olc, gloss=gloss, stripes=stripes)

    def sup(s, cx, cy, rx, ry, pal, n=2.6, flat=0.0, ol=True, olc=None, clip=None, gloss=0.0, stripes=True):
        m, nx, ny = s.m_super(cx, cy, rx, ry, n)
        if clip is not None: m = m & clip
        return s.paint(m, pal, DX.lit(nx * 0.92, ny * 0.92, flat), ol=ol, olc=olc, gloss=gloss, stripes=stripes)

    def cap(s, a, b, r0, r1, pal, flat=0.0, ol=True, olc=None, clip=None, gloss=0.0, stripes=True):
        m, nx, ny = s.m_cap(a, b, r0, r1)
        if clip is not None: m = m & clip
        return s.paint(m, pal, DX.lit(nx, ny, flat), ol=ol, olc=olc, gloss=gloss, stripes=stripes)

    def union(s, parts, pal, flat=0.0, ol=True, olc=None, dither=None, exclude=None, gloss=0.0, stripes=True):
        M = np.zeros((s.H, s.W), bool); V = np.full((s.H, s.W), -1.0, np.float32); Z = np.full((s.H, s.W), -1.0, np.float32)
        for m, nx, ny in parts:
            nz = np.sqrt(np.clip(1.0 - nx * nx - ny * ny, 0.0, 1.0))
            take = m & (nz > Z)
            V[take] = DX.lit(nx * 0.92, ny * 0.92, flat)[take]; Z[take] = nz[take]; M |= m
        if exclude is not None: M &= ~exclude
        return s.paint(M, pal, V, ol=ol, olc=olc, gloss=gloss, stripes=stripes)

    def poly(s, pts, pal, val=None, ol=True, olc=None, grad=None, stripes=True):
        m = s.m_poly(pts)
        if grad is not None:
            y0, y1 = grad
            val = np.clip((DX.YC - y1) / max(1e-3, (y0 - y1)), 0, 1) * 0.7 + 0.15 - (DX.XC * 0.006)
        return s.paint(m, pal, val, ol=ol, olc=olc, stripes=stripes)

    def star(s, x, y, r=1.0, col=WHITE):
        """a tiny six-ray snowflake glint"""
        import math
        for a in (0.0, 1.047, 2.094):
            TX.thin(s, (x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), col, 0.15, keep=True)
        s.blob(x, y, 0.3, col, keep=True)

    def outline(s, c=INK, w=1):
        TX.Spr.outline(s, c, w)

    def rim(s, left=WARM, right=ICE, a=0.58, top=0.40):
        """dual rim on the SILHOUETTE: left edge (lamp side) warm, right edge (window / snow side) icy; top edge a softer warm glow.
        Eye whites / teeth (keep) stay clean. Call before outline()."""
        m = s.m; k = s.k
        def edge(dy, dx):
            nb = m.copy()
            for q in range(1, k + 1): nb &= np.roll(np.roll(m, dy * q, 0), dx * q, 1)
            return m & ~nb & ~s.keep
        col = s.col.astype(np.float32)
        def gap(dx):
            """0..1: light can't reach an edge that looks into a narrow slit (arm / torso, leg / leg) — fades in with the slit width"""
            w = np.ones(m.shape, np.float32)
            for q in range(9, 1, -1): w[np.roll(m, dx * q * k, 1)] = max(0.0, (q - 4) / 6.0)
            return w
        for msk, c, aa, dx in ((edge(1, 0), left, a * top, 0), (edge(0, 1), left, a, 1), (edge(0, -1), right, a, -1)):
            if c is None or not msk.any(): continue
            if dx: aa = (gap(dx)[msk] * aa)[:, None]
            col[msk] = col[msk] * (1 - aa) + np.array(c, np.float32) * aa
        s.col = np.clip(col, 0, 255).astype(np.uint8)


thin, stroke = TX.thin, TX.stroke


class Act(DX.Act):
    """direct-draw actor: paints a ddpix Spr under the warm lamp, adds the dual rim (warm + icy) and the ink outline, then blits it
    like dibspix.Act. rim=(left, right) in SCREEN terms (swapped for flipped sprites), None = no rim."""
    def __init__(s, fn, wx, wy, s_=None, rim=(WARM, ICE), **kw):
        s.rimc = rim
        DX.Act.__init__(s, fn, wx, wy, s_=s_, **kw)

    def __call__(s, big, v, lt):
        sc = s.scale(v)
        with res(res_for(sc, s.hires)), lamp_light():
            sp = Spr()
            sp.mirror_text = s.flip
            s.fn(sp, **s.P)
            if s.post: s.post(sp)
            if s.rimc:
                l, r = s.rimc
                if s.flip: l, r = r, l
                sp.rim(l, r)
            if not getattr(sp, 'no_outline', False): sp.outline(INK, 1)
            if s.rot: rotate(sp, s.rot, s.pivot)
        ox, oy = v.opt(s.wx, s.wy)
        if s.pin:
            px, py = sp.anchors[s.pin]
            ox -= (-px if s.flip else px) * sc; oy += py * sc
        blit(big, sp, ox, oy, sc, lt, s.flip, s.alpha, s.ghost, s.shadow)
        s.last = sp


def draw(fn, s=6.0, flip=False, hires=None, rim=(WARM, ICE), rot=0.0, pivot=(0.0, 0.0), **P_):
    with res(res_for(s, hires)), lamp_light():
        sp = Spr(); sp.mirror_text = flip
        fn(sp, **P_)
        if rim:
            l, r = rim
            if flip: l, r = r, l
            sp.rim(l, r)
        if not getattr(sp, 'no_outline', False): sp.outline(INK, 1)
        if rot: rotate(sp, rot, pivot)
    return sp


def render(fn, s=6, bg=(30, 36, 60), size=(1080, 1920), at=None, flip=False, **P_):
    big = np.zeros((size[1], size[0], 3), np.uint8); big[:] = bg
    sp = draw(fn, s, flip=flip, **P_)
    ox, oy = at or (size[0] // 2, size[1] - 60)
    blit(big, sp, ox, oy, s, None, flip)
    return big
