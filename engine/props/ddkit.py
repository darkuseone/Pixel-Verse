"""«DAD vs DECEMBER» episode kit: speaker colours, worlds (xAI backgrounds + dddecor) with depth maps (depth25), warm-home / snowy-night /
fluorescent / dawn / mall lights, falling snow and string-light bokeh, the CANDY-CANE title (red/white diagonal stripes, icy outline),
the knit ugly-sweater badge and cover plate (no «N/6» — Reels test 22.11.2026), phone/app/bill/chat screens, the 2.5D shot wrapper.
Coordinates: world px of the 1280x720 backgrounds; output 1080x1920. WS[name] = world px per hero sprite px at the main floor line."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import paths as P
import stage as ST
from stage import Light, view_at, OUT_W, OUT_H
from scene import sm, lerp
import overlays as O
import fx
import atmos as AT
import depth25 as D25
from props import ddpix as DP
from props import ddcast as C
from props import dddecor as DEC

SLUG = 'dad-vs-december'
COL = dict(ron=(255, 200, 90), tinsel=(120, 220, 255), linda=(255, 150, 190), kay=(190, 160, 255), chad=(255, 170, 60),
           fenwick=(120, 230, 140), happi=(120, 240, 255), phone=(255, 236, 170))
WS = dict(living=5.2, kitchen=5.0, yard=1.4, porch=4.9, office=4.6, lot=2.6, mall=3.2, returns=3.3)
RED, GREEN, CREAM, NAVY, ICE, GOLD = (214, 36, 52), (34, 120, 70), (250, 244, 232), (22, 26, 48), (150, 214, 255), (246, 200, 76)
INK = DP.INK


def A(fn, wx, wy, s, flip=False, pin=None, rim=(DP.WARM, DP.ICE), **kw):
    return DP.Act(fn, wx, wy, s_=s, flip=flip, pin=pin, rim=rim, **kw)


def wpt(v, ox, oy):
    """output px -> world px"""
    return v.X0 + ox / (3 * v.Z), v.Y0 + (oy / 3 - v.oy) / v.Z


def aout(act, v, name):
    """output px of a named sprite anchor of an actor that has been drawn"""
    sp = act.last
    px, py = sp.anchors[name]
    ox, oy = v.opt(act.wx, act.wy)
    sc = act.scale(v)
    if act.pin:
        qx, qy = sp.anchors[act.pin]
        ox -= (-qx if act.flip else qx) * sc; oy += qy * sc
    return ox + (-px if act.flip else px) * sc, oy - py * sc


# ---------------------------------------------------------------- worlds + depth
_W = {}


def world(name):
    if name not in _W:
        Wd = ST.ai_world(P.series(SLUG) / 'bg' / f'{name}.png', colors=128)
        DEC.dress(name, Wd)
        _W[name] = Wd
    return _W[name]


def depth(name):
    return D25.of(world(name), P.series(SLUG) / 'bg' / f'{name}.png')


def V(name, cx, cy, Z):
    return view_at(world(name), cx, cy, Z, ST.W // 2, ST.H // 2)


def S_of(v, name, z=1.0):
    """output px per hero sprite px for world `name` at depth scale z"""
    return WS[name] * 3 * v.Z * z


# ---------------------------------------------------------------- lights
def _keys(v, lamps):
    return [(*v.opt(x, y), r * v.Z, c, a) for (x, y, r, c, a) in lamps]


def light_home(v):
    return Light(amb=(1.0, 0.92, 0.86), keys=_keys(v, [(560, 330, 420, (255, 170, 90), 0.34), (150, 300, 380, (255, 120, 90), 0.20),
                                                        (420, 160, 380, (130, 180, 255), 0.18)]), grad=(1.02, 0.90))


def light_kitchen(v):
    return Light(amb=(0.98, 0.92, 0.88), keys=_keys(v, [(560, 60, 520, (255, 196, 120), 0.36), (470, 160, 300, (140, 190, 255), 0.22)]),
                 grad=(1.03, 0.90))


def light_night(v):
    return Light(amb=(0.74, 0.80, 1.04), keys=_keys(v, [(960, 380, 520, (255, 90, 120), 0.32), (300, 400, 360, (255, 200, 120), 0.30),
                                                         (640, 120, 700, (120, 170, 255), 0.22)]), grad=(1.0, 0.84))


def light_porch(v):
    return Light(amb=(0.98, 1.0, 1.06), keys=_keys(v, [(900, 200, 700, (200, 230, 255), 0.22), (400, 300, 300, (255, 200, 140), 0.18)]),
                 grad=(1.04, 0.94))


def light_office(v):
    return Light(amb=(0.96, 1.0, 0.98), keys=_keys(v, [(640, 60, 700, (220, 255, 240), 0.22), (1050, 400, 300, (255, 90, 90), 0.20),
                                                        (950, 360, 260, (255, 210, 100), 0.24)]), grad=(1.03, 0.92))


def light_dawn(v):
    return Light(amb=(0.86, 0.84, 1.0), keys=_keys(v, [(640, 200, 900, (255, 150, 120), 0.26), (230, 140, 300, (255, 200, 120), 0.30)]),
                 grad=(1.0, 0.86))


def light_mall(v):
    return Light(amb=(1.02, 0.98, 0.96), keys=_keys(v, [(420, 320, 400, (255, 80, 80), 0.24), (640, 80, 800, (200, 230, 255), 0.20),
                                                        (860, 360, 300, (255, 220, 140), 0.26)]), grad=(1.03, 0.92))


def light_returns(v):
    return Light(amb=(1.08, 1.06, 1.08), keys=_keys(v, [(700, 60, 700, (225, 240, 255), 0.26), (980, 300, 420, (170, 210, 255), 0.24),
                                                        (240, 60, 420, (255, 200, 120), 0.26)]), grad=(1.05, 0.94))


LIGHT = dict(living=light_home, kitchen=light_kitchen, yard=light_night, porch=light_porch, office=light_office, lot=light_dawn,
             mall=light_mall, returns=light_returns)


# ---------------------------------------------------------------- snow + string-light bokeh
def snow(big, t, n=90, seed=3, px=7, speed=1.0, par=0.0, a=0.95):
    """falling snow at output resolution: three depth layers (big & fast near, small & slow far), soft wobble"""
    r = np.random.default_rng(seed)
    H, W = big.shape[:2]
    for i in range(n):
        layer = i % 3
        sz = (px + 4, px, px - 3)[layer]
        vy = (260, 170, 100)[layer] * speed
        x0, y0, ph = r.random() * W, r.random() * H, r.random() * 6.28
        y = (y0 + t * vy) % (H + 40) - 20
        x = (x0 + math.sin(t * 1.3 + ph) * 18 + par * (1.6, 1.0, 0.5)[layer] + t * 12) % W
        xi, yi = int(x), int(y)
        if 0 <= xi < W - sz and 0 <= yi < H - sz:
            reg = big[yi:yi + sz, xi:xi + sz].astype(np.float32)
            k = a * (1.0, 0.85, 0.6)[layer]
            big[yi:yi + sz, xi:xi + sz] = np.clip(reg * (1 - k) + np.array((244, 250, 255)) * k, 0, 255).astype(np.uint8)


XMAS_BOKEH = ((255, 70, 80), (90, 230, 120), (255, 210, 90), (110, 190, 255))


# ---------------------------------------------------------------- the 2.5D shot
SNOWY = ('yard', 'lot', 'porch')


def shot(name, light=None, cx=640.0, cy=360.0, Z=1.0, acts=(), par=(0.0, 0.0), fx_=None, pre=None, t=0.0, kick=(0, 0), focus=None,
         dof_k=30.0, haze=None, motes=True, bokeh_=False, juice=True, front=(), bloom=(226, 20, 0.36), vig=0.20, emit=None, snow_=None):
    """depth25.shot25 on a «DAD vs DECEMBER» world + atmosphere: warm dust motes indoors / falling snow outdoors, string-light bokeh,
    the juicy grade (owner 12.11.2026)"""
    W_ = world(name)
    light = light or LIGHT[name]
    big = D25.shot25(W_, light, cx, cy, Z, depth(name), acts=acts, front=front, par=par, focus=focus, dof_k=dof_k, haze_=haze,
                     bloom_=bloom, pre=pre, emit=emit, fx_=None, sx=ST.W // 2, sy=ST.H // 2, vig=0, t=t, kick=(0, 0))
    if bokeh_: AT.bokeh(big, t, cols=XMAS_BOKEH, seed=int(cx) % 7)
    if (snow_ if snow_ is not None else name in SNOWY): snow(big, t, seed=int(cx) % 5, par=par[0] * 3)
    elif motes:
        AT.motes(big, t, n=26, col=(255, 222, 170), seed=int(cx * 3) % 11, par=par[0] * 3)
    if fx_: fx_(big, None)
    if juice: AT.juice(big, 1.28, 1.10)
    if vig: fx.vignette(big, vig)
    if kick[0] or kick[1]:
        dx, dy = int(round(kick[0])), int(round(kick[1]))
        big[:] = np.roll(np.roll(big, dy, 0), dx, 1)
    return big


def blur(big, r=8):
    return np.array(Image.fromarray(big).filter(ImageFilter.GaussianBlur(r)))


# ---------------------------------------------------------------- titles: candy-cane letters
def _dil(m, r, step=2):
    d = m.copy()
    for dx in range(-r, r + 1, step):
        for dy in range(-r, r + 1, step):
            if dx * dx + dy * dy <= r * r: d |= np.roll(np.roll(m, dy, 0), dx, 1)
    return d


def candy_title(lines, size=80, width=OUT_W, fg=None):
    """candy-cane letters: white with diagonal red stripes and a glossy top, icy-blue inner outline, pine-navy outer outline + drop,
    a little snow cap on top of each glyph row, snowflake glints. fg = solid colour instead of stripes"""
    f = O.pfont(size)
    out = np.zeros((len(lines) * (size + 64) + 64, width, 4), np.uint8)
    y = 30
    for line in lines:
        bb = f.getbbox(line); tw = bb[2] - bb[0]; th = bb[3] - bb[1]
        img = Image.new('L', (width, th + 70), 0); d = ImageDraw.Draw(img); d.fontmode = '1'
        d.text(((width - tw) // 2 - bb[0], 24 - bb[1]), line, font=f, fill=255)
        m = np.array(img) > 127
        o1 = _dil(m, 6, 1); o2 = _dil(m, 13)
        drop = np.roll(o2, 10, 0) & ~o2
        reg = out[y:y + m.shape[0]]
        reg[drop] = (8, 10, 26, 255); reg[o2] = INK + (255,); reg[o1 & ~m] = (150, 214, 255, 255)
        yy, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        st_w = max(6, size // 6)
        stripe = ((xx + yy) // st_w) % 2 == 0
        col = np.zeros(m.shape + (3,), np.uint8); col[:] = (252, 250, 246)
        if fg is None:
            col[stripe] = (220, 34, 50)
        else:
            col[:] = fg
        rr = np.where(m.any(1))[0]; r0, r1 = rr[0], rr[-1]
        gl = (yy - r0) < (r1 - r0) * 0.22                                 # glossy top band
        col = np.where(gl[..., None], np.clip(col.astype(np.int32) + 40, 0, 255), col).astype(np.uint8)
        reg[m, :3] = col[m]; reg[m, 3] = 255
        cap = m & ~np.roll(m, 1, 0)                                       # snow caps on top edges of glyphs
        cap = _dil(cap, 3, 1) & (yy <= np.roll(yy, 0)) & ~np.roll(m, -4, 0) | cap
        reg[cap & o1, :3] = (255, 255, 255); reg[cap & o1, 3] = 255
        for x_ in np.where(m.any(0))[0][::max(1, size)][:3]:
            cy_ = r0 + 6
            reg[max(0, cy_ - 9):cy_ + 10, x_ + 2:x_ + 5] = (255, 255, 255, 255); reg[cy_ + 2:cy_ + 5, max(0, x_ - 5):x_ + 12] = (255, 255, 255, 255)
        y += th + 64
    return out


def title_trim(a):
    m = a[..., 3] > 0
    r = np.where(m.any(1))[0]; c = np.where(m.any(0))[0]
    return a[r[0]:r[-1] + 1, c[0]:c[-1] + 1]


# ---------------------------------------------------------------- knit ugly-sweater plate: badge / cover plate / endcard label
def knit_plate(line1, line2=None, w=640, h=170):
    """an ugly-sweater knit patch: red knit field with V-stitch texture, white zigzag band + green border, cream title, gold line2"""
    S = 2
    W_, H_ = w // S, h // S
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rounded_rectangle([0, 0, W_ - 1, H_ - 1], 8, fill=(30, 92, 56, 255))
    d.rounded_rectangle([4, 4, W_ - 5, H_ - 5], 6, fill=(196, 34, 48, 255))
    a = np.array(im)
    yy, xx = np.mgrid[0:H_, 0:W_]
    inner = (a[..., 0] == 196)
    v = ((xx % 4 < 2) & ((yy + xx % 4) % 3 == 0)) | ((xx % 4 >= 2) & ((yy + 3 - xx % 4) % 3 == 0))
    a[inner & v, :3] = (160, 24, 38)
    zz = inner & (np.abs((yy - (H_ - 14)) - np.abs((xx % 10) - 5) + 2) <= 1)          # zigzag band near the bottom
    a[zz, :3] = (250, 246, 236)
    for x0 in range(10, W_ - 10, 20):                                                   # snowflake dots top band
        a[6:8, x0:x0 + 2, :3] = (250, 246, 236)
    im = Image.fromarray(a); d = ImageDraw.Draw(im); d.fontmode = '1'
    s1 = int(H_ * 0.34)
    while O.pfont(s1).getlength(line1) > W_ - 24 and s1 > 6: s1 -= 1
    y1 = 12 if line2 else (H_ - s1) // 2 - 4
    x1 = (W_ - O.pfont(s1).getlength(line1)) // 2
    d.text((x1 + 1, y1 + 2), line1, font=O.pfont(s1), fill=(60, 10, 20))
    d.text((x1, y1), line1, font=O.pfont(s1), fill=(252, 248, 236))
    if line2:
        s2 = int(s1 * 0.5)
        while O.pfont(s2).getlength(line2) > W_ - 24 and s2 > 5: s2 -= 1
        d.text(((W_ - O.pfont(s2).getlength(line2)) // 2, y1 + s1 + 8), line2, font=O.pfont(s2), fill=GOLD)
    return np.array(im.resize((W_ * S, H_ * S), Image.NEAREST))


def badge():
    return knit_plate('DAD vs DECEMBER', None, w=420, h=70)


# ---------------------------------------------------------------- the per-episode overlay pass
class Show:
    def __init__(s, epi, hook, hook_t=(0.10, 2.4), stickers=(), flashes=(), mosaics=(), cap_y=None, cap_default=1180, hook_y=300,
                 hook_size=78):
        s.epi = epi
        s.badge = badge()
        s.hook = candy_title(hook, hook_size) if hook else None
        s.hook_t, s.hook_y = hook_t, hook_y
        s.stickers = list(stickers); s.flashes = list(flashes); s.mosaics = list(mosaics)
        s.cap_y = cap_y or {}; s.cap_default = cap_default

    def apply(s, big, t, shot_):
        for img, t0, t1, cx, cy in s.stickers: O.draw_sticker(big, img, t, t0, t1, cx, cy)
        O.overlay(big, s.badge, 36, 96, 1.0)
        if s.hook is not None and s.hook_t[0] <= t < s.hook_t[1]:
            k = min(1.0, (t - s.hook_t[0]) / 0.1) * (1 - sm((t - (s.hook_t[1] - 0.2)) / 0.2))
            O.overlay(big, s.hook, 0, s.hook_y, k)
            if ST.LOG[0] is not None: ST.log('title', bbox=(0, s.hook_y, OUT_W, s.hook_y + s.hook.shape[0]))
        s.epi.captions.draw(big, t, s.cap_y.get(shot_, s.cap_default))
        for fa in s.flashes:
            if fa <= t < fa + 0.15: O.flash(big, 0.7 * (1 - (t - fa) / 0.15))
        for ma in s.mosaics:
            if ma <= t < ma + 0.3: O.mosaic(big, int(lerp(40, 1, (t - ma) / 0.3)))
        return big


def st(text, fg=(255, 214, 80), size=58):
    return O.sticker(text, fg=fg, size=size)


# ---------------------------------------------------------------- covers (profile grid rule 10.10.2026)
GRID = (240, 1680)
SAFE_BOTTOM = 1520


def cover_make(frame, title, out='cover.png', title_size=96, sub='UNDER $500 • SEASON 1'):
    big = frame.copy()
    p = knit_plate('DAD vs DECEMBER', sub, w=640, h=170)
    py = GRID[0] + 22
    t = candy_title(title, title_size)
    ty = py + p.shape[0] - 14
    y1 = ty + t.shape[0]
    shade = np.zeros((big.shape[0], 1, 1), np.float32); shade[:y1, 0, 0] = 0.30
    n_ = len(shade[y1:y1 + 140]); shade[y1:y1 + n_, 0, 0] = np.linspace(0.30, 0.0, 140)[:n_]
    big = (big * (1 - shade)).astype(np.uint8)
    O.overlay(big, p, (big.shape[1] - p.shape[1]) // 2, py, 1.0)
    O.overlay(big, t, 0, ty, 1.0)
    Image.fromarray(big).save(out)
    g = big[GRID[0]:GRID[1]].copy()
    g[SAFE_BOTTOM - GRID[0]:] = (g[SAFE_BOTTOM - GRID[0]:] * 0.45).astype(np.uint8)
    Image.fromarray(g).resize((270, 360), Image.LANCZOS).save(str(out).replace('.png', '_grid.png'))
    return big


# ---------------------------------------------------------------- UI screens (phone apps, bills, chat)
def _phone(w, h, S=4, bg=(250, 250, 252), bezel=(28, 28, 34)):
    im = Image.new('RGBA', (w // S, h // S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.rounded_rectangle([0, 0, w // S - 1, h // S - 1], 16, fill=bezel + (255,), outline=(10, 10, 14, 255), width=2)
    d.rounded_rectangle([6, 14, w // S - 7, h // S - 15], 8, fill=bg + (255,))
    d.rounded_rectangle([w // S // 2 - 14, 5, w // S // 2 + 14, 10], 3, fill=(10, 10, 14, 255))
    return im, d


def _fit(d, text, size, maxw):
    while size > 5 and O.pfont(size).getlength(text) > maxw: size -= 1
    return O.pfont(size)


def app_screen(t, title, rows, bar=(230, 0, 35), bg=(250, 250, 252), w=720, h=1180, stamp=None, t_stamp=None, stamp_col=(255, 70, 90)):
    """a phone app: coloured title bar + rows. rows = [(t_appear, text, colour, size)] (size in phone px, ~6..16), each slams in.
    text starting with '>' = a right-aligned chat bubble (user), '<' = a left bubble (bot), '#' = a big centred number"""
    S = 4
    im, d = _phone(w, h, S, bg)
    W_ = w // S
    d.rectangle([6, 16, W_ - 7, 40], fill=bar + (255,))
    f = _fit(d, title, 10, W_ - 24)
    d.text(((W_ - f.getlength(title)) // 2, 23), title, font=f, fill=(255, 255, 255))
    y = 50
    for (ta, text, col, size) in rows:
        if t < ta: continue
        if text.startswith('>') or text.startswith('<'):
            me = text[0] == '>'; body = text[1:].strip()
            words = body.split(); lines_ = []; cur = ''
            ff = O.pfont(size)
            for wd in words:
                if ff.getlength((cur + ' ' + wd).strip()) > W_ - 70: lines_.append(cur); cur = wd
                else: cur = (cur + ' ' + wd).strip()
            lines_.append(cur)
            bw = max(ff.getlength(l) for l in lines_) + 14; bh = len(lines_) * (size + 4) + 10
            x0 = W_ - 14 - bw if me else 14
            d.rounded_rectangle([x0, y, x0 + bw, y + bh], 6, fill=((60, 130, 255) if me else (232, 232, 238)) + (255,))
            for i, l in enumerate(lines_):
                d.text((x0 + 7, y + 5 + i * (size + 4)), l, font=ff, fill=(255, 255, 255) if me else (30, 30, 40))
            y += bh + 8
        elif text.startswith('#'):
            body = text[1:]
            ff = _fit(d, body, size, W_ - 24)
            d.text(((W_ - ff.getlength(body)) // 2, y), body, font=ff, fill=col)
            y += size + 12
        else:
            ff = _fit(d, text, size, W_ - 28)
            d.text((14, y), text, font=ff, fill=col)
            y += size + 8
    a = np.array(im.resize((W_ * S, (h // S) * S), Image.NEAREST))
    base = Image.new('RGBA', (a.shape[1] + 200, a.shape[0]), (0, 0, 0, 0)); base.paste(Image.fromarray(a), (100, 0))
    if stamp and t_stamp is not None and t >= t_stamp:
        k = min(1.0, (t - t_stamp) / 0.12); sc = 1.0 + 0.6 * (1 - k)
        st_ = Image.fromarray(O.sticker(stamp, fg=stamp_col, size=int(44 * sc))).rotate(-9, expand=True, resample=Image.NEAREST)
        if st_.width > base.width: st_ = st_.resize((base.width, int(st_.height * base.width / st_.width)), Image.NEAREST)
        base.alpha_composite(st_, ((base.width - st_.width) // 2, int(base.height * 0.58)))
    return np.array(base)


def paper_screen(t, title, rows, w=860, h=1100, stamp=None, t_stamp=None, total=None, t_total=None, head=(30, 80, 160)):
    """a printed bill / certificate on paper: header band, rows [(t_appear, label, value)], optional TOTAL and a red stamp"""
    S = 4
    W_, H_ = w // S, h // S
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.polygon([(4, 2), (W_ - 3, 0), (W_ - 1, H_ - 4), (2, H_ - 1)], fill=(252, 250, 240, 255), outline=(150, 140, 120, 255))
    d.rectangle([10, 10, W_ - 11, 34], fill=head + (255,))
    f = _fit(d, title, 10, W_ - 28)
    d.text(((W_ - f.getlength(title)) // 2, 17), title, font=f, fill=(255, 255, 255))
    y = 46
    for (ta, lab, val) in rows:
        if t < ta: continue
        f = O.pfont(9)
        d.text((16, y), lab, font=_fit(d, lab, 9, W_ - 90), fill=(40, 40, 60))
        d.text((W_ - 16 - f.getlength(val), y), val, font=f, fill=(20, 20, 30))
        y += 20
    if total and t_total is not None and t >= t_total:
        d.line([(16, y + 2), (W_ - 16, y + 2)], fill=(40, 40, 60), width=2)
        f = O.pfont(16)
        d.text((16, y + 12), 'TOTAL', font=f, fill=(200, 30, 40)); d.text((W_ - 16 - f.getlength(total), y + 12), total, font=f, fill=(200, 30, 40))
    a = np.array(im.resize((W_ * S, H_ * S), Image.NEAREST))
    base = Image.new('RGBA', (a.shape[1] + 200, a.shape[0]), (0, 0, 0, 0)); base.paste(Image.fromarray(a), (100, 0))
    if stamp and t_stamp is not None and t >= t_stamp:
        k = min(1.0, (t - t_stamp) / 0.12); sc = 1.0 + 0.6 * (1 - k)
        st_ = Image.fromarray(O.sticker(stamp, fg=(255, 60, 70), size=int(44 * sc))).rotate(-9, expand=True, resample=Image.NEAREST)
        if st_.width > base.width: st_ = st_.resize((base.width, int(st_.height * base.width / st_.width)), Image.NEAREST)
        base.alpha_composite(st_, ((base.width - st_.width) // 2, int(base.height * 0.62)))
    return np.array(base)


def insert(name, img, t, u, y=380, k=0.92, cx=640.0, cy=360.0, Z=1.4, wob=8.0, zoom=0.0):
    """an app / paper card floating over the softly blurred world"""
    def pre(big, _): big[:] = blur(big, 12)
    big = shot(name, None, cx, cy, Z, pre=pre, dof_k=0, t=t, motes=False, snow_=False)
    kk = k * (1 + zoom * u)
    im = np.array(Image.fromarray(img).resize((int(img.shape[1] * kk), int(img.shape[0] * kk)), Image.NEAREST)) if kk != 1 else img
    x0 = (OUT_W - im.shape[1]) // 2; y0 = int(y + wob * math.sin(t * 2))
    O.overlay(big, im, x0, y0, 1.0)
    if ST.LOG[0] is not None: ST.log('card', bbox=(x0 + 100 * kk, y0, x0 + im.shape[1] - 100 * kk, y0 + im.shape[0]))
    return big


# ---------------------------------------------------------------- the elf (Tinsel) helper: scale relative to the heroes
def tinsel_s(v, name, z=1.0):
    return S_of(v, name, z) * C.TINSEL_K


def flashlight(big, x, y, ang, t, length=900, spread=0.28, a=0.22):
    """a phone flashlight cone in the dark (additive warm-white wedge)"""
    H, W = big.shape[:2]
    yy, xx = np.mgrid[0:H:4, 0:W:4]
    dx, dy = xx - x, yy - y
    r = np.hypot(dx, dy) + 1e-3
    da = np.abs(((np.arctan2(dy, dx) - ang + math.pi) % (2 * math.pi)) - math.pi)
    k = np.clip(1 - da / spread, 0, 1) * np.clip(1 - r / length, 0, 1) * (0.9 + 0.1 * math.sin(t * 13))
    k = np.repeat(np.repeat(k, 4, 0), 4, 1)[:H, :W]
    add = (k[..., None] * np.array((255, 246, 210)) * a)
    big[:] = np.clip(big.astype(np.float32) + add, 0, 255).astype(np.uint8)


def darken(big, k=0.45, tint=(0.70, 0.80, 1.10)):
    """2 a.m. — the house is dark: dim and cool the frame"""
    big[:] = np.clip(big.astype(np.float32) * (1 - k) * np.array(tint), 0, 255).astype(np.uint8)
