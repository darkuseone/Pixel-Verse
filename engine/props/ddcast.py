"""«DAD vs DECEMBER» cast + props in the «Tinsel & Frost» manner (props/ddpix.py). Coordinates: sprite px, feet anchor at (0, 0),
x right = facing side, y UP. Rim light and the ink outline are added by ddpix.Act / ddpix.draw — draw functions do NOT outline.
Silhouettes (none repeats another series): RON «a snowman in a dad sweater» (two balls: belly + head, short legs), LINDA «a
marshmallow on chopsticks» (huge puffer vest, thin leggings), KAYLEIGH «a phone with a ponytail» (knee-long hoodie, phone up),
TINSEL «a felt doll with a dunce-cap» (the shelf elf, 1/6 of Ron), CHAD «a candy cane» (very tall, thin, a hooked hair swoop),
FENWICK «a hand bell» (short, wide at the bottom, an elf hat on a bald head)."""
import math
import numpy as np
from props import dibspix as DX
from props.dibspix import dark, mix, erode, dilate, ik, EXPR
from props.ddpix import tones, thin, stroke, INK, WHITE, WARM, ICE

# ---------------------------------------------------------------- palette
SKIN_R = (240, 186, 150)           # Ron: ruddy
CHEEK = (232, 104, 96)
HAIR_R = (44, 34, 34)              # flat-top + push-broom moustache
SWEATER = (200, 38, 52)            # ugly sweater red
SW_G = (36, 120, 70)               # cuffs / hem green
SW_W = (250, 246, 236)
DEER = (150, 96, 56)
JEANS_R = (96, 122, 170)           # dad jeans (light wash)
SNEAK = (248, 248, 246)
PLAID = (186, 40, 50)
SANTA = (206, 30, 44)
FUR = (252, 250, 246)
SKIN_L = (236, 196, 168)           # Linda
HAIR_L = (150, 104, 66)
PUFF = (54, 74, 110)               # navy puffer vest
KNIT_L = (238, 228, 210)           # cream turtleneck
LEGG = (34, 34, 44)
UGG = (196, 150, 104)
SKIN_K = (226, 172, 136)           # Kayleigh
HAIR_K = (92, 58, 40)
HOOD = (170, 150, 232)             # lavender hoodie
SCRUN = (255, 120, 170)
FELT = (214, 34, 48)               # Tinsel: red felt
FELT_W = (250, 248, 240)
SKIN_T = (250, 214, 184)
SKIN_C = (214, 160, 120)           # Chad: tanned
HAIR_C = (196, 140, 64)
QZIP = (70, 84, 104)
JEANS_C = (40, 46, 64)
GOGG = (255, 150, 40)
SKIN_F = (236, 190, 164)           # Fenwick
VEST_F = (178, 34, 48)
SHIRT_F = (246, 246, 240)
TIE_F = (40, 130, 80)
ELFHAT = (40, 150, 80)
KHAKI = (196, 172, 128)
GOLD = (246, 200, 76)
PHONE = (34, 34, 42)
TINSEL_K = 0.30                    # elf sprite scale vs the hero scale (doll 30 cm vs Ron 1.75 m with its big design head)

XTRA = dict(
    system=dict(eo=0.8, pu=0.6, bt=0.3, bl=0.1, mo=0.0, mc=0.8, lid=0.3, teeth=True),          # «Relax. I got a SYSTEM.»
    whisper=dict(eo=1.25, pu=0.35, bt=-0.5, bl=0.6, mo=0.25, mc=-0.1),
    hurt=dict(eo=1.0, pu=0.65, bt=-0.8, bl=0.3, mo=0.0, mc=-0.6),
    dead=dict(eo=0.6, pu=0.55, bt=-0.1, bl=0.0, mo=0.0, mc=-0.25, lid=0.5),
    triumph=dict(eo=1.15, pu=0.6, bt=-0.3, bl=0.6, mo=0.9, mc=1.0),
    scheme=dict(eo=0.55, pu=0.55, bt=0.55, bl=-0.1, mo=0.0, mc=0.7, lid=0.45),
    determined=dict(eo=0.85, pu=0.5, bt=0.6, bl=-0.2, mo=0.0, mc=-0.2, lid=0.2),
    furious=dict(eo=1.0, pu=0.35, bt=0.9, bl=-0.4, mo=0.9, mc=-0.6),
    sheepish=dict(eo=0.9, pu=0.6, bt=-0.5, bl=0.2, mo=0.0, mc=0.35, lid=0.2),
    bored=dict(eo=0.6, pu=0.6, bt=0.0, bl=0.0, mo=0.0, mc=-0.1, lid=0.6),
    noir=dict(eo=0.55, pu=0.55, bt=0.15, bl=-0.1, mo=0.0, mc=-0.15, lid=0.62),
    beaming=dict(eo=1.05, pu=0.62, bt=-0.35, bl=0.5, mo=0.4, mc=1.0, teeth=True),
    desperate=dict(eo=1.2, pu=0.5, bt=-0.85, bl=0.7, mo=0.5, mc=-0.5),
    bro=dict(eo=0.9, pu=0.6, bt=-0.2, bl=0.3, mo=0.0, mc=1.0, teeth=True),
)


def X(expr):
    if isinstance(expr, dict): return dict(expr)                  # smooth mimic (props/mimic.py) passes a ready dict
    return dict(XTRA.get(expr) or EXPR.get(expr, EXPR['normal']))


def _blush(sp, x, y, rx, ry, col, *_a, **_k):
    """solid soft cheek tint (no dither checkerboard: it reads as noise on small faces)"""
    m = sp.m_ell(x, y, rx, ry)[0] & sp.m & ~sp.keep
    c = sp.col.astype(np.float32); c[m] = c[m] * 0.55 + np.array(col, np.float32) * 0.45
    sp.col = c.astype(np.uint8)


def _near_arm_outline(sp, before):
    new = sp.m & ~before
    o = dilate(new) & ~sp.m & before
    sp.col[o] = INK


# ================================================================================ hand props
def phone_light(sp, h):
    """a phone held up with its flashlight on (the light cone itself is drawn by the kit at output resolution)"""
    x, y = h
    sp.sup(x + 0.6, y + 3.2, 1.8, 3.6, tones(PHONE), n=4.0)
    sp.blob(x + 1.6, y + 5.6, 0.7, (255, 255, 230), keep=True)
    sp.anchors['phone'] = (x + 1.6, y + 5.6)


def phone(sp, h, lit=True, face_out=False):
    """a phone held vertically (screen glows cyan toward the holder; face_out = screen toward the camera)"""
    x, y = h
    sp.sup(x + 0.6, y + 3.4, 2.2, 4.0, tones(PHONE), n=4.0)
    if face_out or lit:
        sp.fill(sp.m_super(x + 0.6, y + 3.4, 1.6, 3.2, 4.0)[0], (120, 220, 255) if face_out else (90, 150, 200))
    sp.anchors['phone'] = (x + 0.6, y + 3.4)


def marsh_bag(sp, h, pour=0.0):
    """a big bag of mini marshmallows (blank label box, white puffs spilling when pour > 0)"""
    x, y = h
    b = sp.sup(x + 1.0, y + 4.0, 4.0, 5.2, tones((236, 236, 246)), n=3.4)
    sp.fill(sp.m_super(x + 1.0, y + 4.4, 2.8, 2.0, 4.0)[0] & b, (90, 170, 230))
    for q in range(int(6 * pour)):
        sp.blob(x + 4.0 + q * 0.9, y + 2.0 - q * 1.3, 0.8, (255, 255, 255))
    sp.anchors['bag'] = (x + 1.0, y + 4.0)


def plunger(sp, h):
    x, y = h
    thin(sp, (x, y - 8.0), (x + 0.4, y + 10.0), (190, 150, 90), 0.55)
    sp.ell(x + 0.4, y + 11.0, 3.4, 2.2, tones((200, 40, 50)))
    sp.anchors['plunger'] = (x + 0.4, y + 11.0)


def gold_box(sp, h, open_=0.0):
    """the white-elephant grand prize: a shiny gold box with a red bow (open_ lifts the lid)"""
    x, y = h
    sp.sup(x, y + 4.0, 6.0, 5.0, tones(GOLD), n=5.0, gloss=1.0)
    thin(sp, (x, y - 1.0), (x, y + 9.0), (220, 40, 50), 0.8)
    ly = y + 9.6 + 5.0 * open_
    sp.sup(x - 1.0 * open_, ly, 6.6, 1.4, tones(GOLD), n=5.0)
    sp.ell(x - 1.6, ly + 1.8, 2.0, 1.2, tones((226, 40, 50))); sp.ell(x + 1.6, ly + 1.8, 2.0, 1.2, tones((226, 40, 50)))
    sp.star(x + 4.0, y + 7.0, 1.0)
    sp.anchors['box'] = (x, y + 4.0)


def paper(sp, h, lines=('BILL',), col=(250, 248, 238), ink=(30, 30, 40), w=7.0, hgt=9.0):
    x, y = h
    sp.sup(x + 1.0, y + 4.0, w / 2, hgt / 2, tones(col), n=6.0, stripes=False)
    sp.txt_box(list(lines), (x + 1.0 - w / 2 + 0.6, y + 4.0 - hgt / 2 + 0.6, x + 1.0 + w / 2 - 0.6, y + 4.0 + hgt / 2 - 0.6), ink, pad=0.2)
    sp.anchors['paper'] = (x + 1.0, y + 4.0)


def coffee(sp, h):
    """iced coffee in December: clear cup, brown coffee, ice cubes, green straw"""
    x, y = h
    cup = sp.sup(x + 0.6, y + 4.0, 2.4, 4.4, [(150, 110, 80), (176, 128, 90), (210, 170, 130)], n=3.0)
    sp.fill(cup & (DX.YC > y + 6.4), (226, 236, 246))
    for q in range(2): sp.blob(x - 0.2 + q * 1.6, y + 5.8 - q * 1.4, 0.55, (236, 246, 255))
    thin(sp, (x + 1.2, y + 8.0), (x + 2.2, y + 11.6), (60, 170, 110), 0.4)
    sp.anchors['cup'] = (x + 0.6, y + 4.0)


def gloomie(sp, h, scale=1.0):
    """the hot toy: GLOOMIE — a grumpy-cute purple fuzzball with big teeth in a window box"""
    x, y = h
    k = scale
    sp.sup(x, y + 5.0 * k, 5.6 * k, 6.4 * k, tones((250, 236, 120)), n=5.0)
    win = sp.m_super(x, y + 5.0 * k, 4.4 * k, 4.8 * k, 5.0)[0]
    sp.fill(win, (200, 230, 250))
    fz = sp.ell(x, y + 4.6 * k, 3.4 * k, 3.4 * k, tones((150, 80, 200)), clip=win)
    sp.dot(x - 1.2 * k, y + 5.6 * k, (255, 255, 255)); sp.dot(x + 1.2 * k, y + 5.6 * k, (255, 255, 255))
    sp.dot(x - 1.2 * k, y + 5.6 * k, (20, 20, 30)) if k < 1.5 else None
    thin(sp, (x - 1.6 * k, y + 3.4 * k), (x + 1.6 * k, y + 3.4 * k), (255, 255, 255), 0.4 * k)
    sp.anchors['toy'] = (x, y + 5.0 * k)


def rock(sp, h):
    x, y = h
    sp.sup(x + 0.6, y + 2.4, 3.0, 2.4, tones((150, 146, 150)), n=2.2)
    sp.dot(x - 0.4, y + 3.2, (200, 200, 204))


def card(sp, h):
    x, y = h
    sp.sup(x + 1.4, y + 1.6, 2.4, 1.6, tones((60, 120, 220)), n=6.0)
    sp.fill(sp.m_super(x + 0.6, y + 1.8, 0.7, 0.5, 4.0)[0], GOLD)


def mic(sp, h):
    x, y = h
    thin(sp, (x, y - 1.0), (x + 0.6, y + 5.0), (40, 40, 50), 0.7)
    sp.ell(x + 0.8, y + 6.4, 1.6, 1.8, tones((200, 204, 214)), gloss=1.0)


def remote(sp, h):
    x, y = h
    sp.sup(x + 1.0, y + 1.0, 3.0, 1.6, tones((50, 54, 64)), n=4.0)
    thin(sp, (x - 1.0, y + 2.0), (x - 1.6, y + 5.4), (80, 80, 90), 0.3)


def napkin(sp, h):
    """a napkin with a box drawn on it in marker (E04)"""
    x, y = h
    sp.sup(x + 1.0, y + 4.0, 4.4, 4.4, tones((252, 250, 244)), n=6.0, stripes=False)
    thin(sp, (x - 1.4, y + 2.4), (x + 2.6, y + 2.4), (30, 40, 120), 0.3); thin(sp, (x + 2.6, y + 2.4), (x + 2.6, y + 5.6), (30, 40, 120), 0.3)
    thin(sp, (x - 1.4, y + 2.4), (x - 1.4, y + 5.6), (30, 40, 120), 0.3); thin(sp, (x - 1.4, y + 5.6), (x + 2.6, y + 5.6), (30, 40, 120), 0.3)
    thin(sp, (x - 1.4, y + 5.6), (x - 0.2, y + 6.8), (30, 40, 120), 0.3); thin(sp, (x + 2.6, y + 5.6), (x + 3.8, y + 6.8), (30, 40, 120), 0.3)
    thin(sp, (x - 0.2, y + 6.8), (x + 3.8, y + 6.8), (30, 40, 120), 0.3)


def terminal(sp, h):
    """a card terminal held out"""
    x, y = h
    sp.sup(x + 1.6, y + 3.0, 2.6, 3.6, tones((40, 42, 52)), n=4.0)
    sp.fill(sp.m_super(x + 1.6, y + 4.4, 1.8, 1.2, 4.0)[0], (120, 230, 160))


def scale_box(sp, h):
    """E07: the bathroom scale Linda gave Ron — a flat white box with a picture of a scale, a label and a red bow still on"""
    x, y = h
    b = sp.sup(x + 1.0, y + 4.4, 7.6, 6.4, tones((236, 242, 250)), n=7.0, stripes=False)
    sp.fill(sp.m_super(x + 1.0, y + 6.6, 5.6, 2.9, 5.0)[0] & b, (120, 190, 226))                # the scale picture
    sp.fill(sp.m_super(x + 1.0, y + 7.6, 2.4, 1.1, 4.0)[0] & b, (252, 252, 250))
    thin(sp, (x + 1.0, y + 7.0), (x + 2.0, y + 8.2), (220, 40, 50), 0.25)
    sp.txt_box(['SCALE'], (x - 5.6, y - 1.0, x + 7.6, y + 3.0), (30, 40, 80), pad=0.3)
    for s_ in (-1, 1): sp.ell(x + 1.0 + s_ * 2.6, y + 12.2, 2.7, 1.7, tones((220, 34, 48)), ang=0.0)
    sp.ell(x + 1.0, y + 11.8, 1.2, 1.2, tones((180, 24, 38)))
    sp.anchors['scale'] = (x + 1.0, y + 4.4)


def vac_box(sp, x, y, cup=True):
    """E07: the vacuum Ron gave Linda — a big cardboard box (centre x, y) with a picture, a label and a ribbon; her iced coffee rides on top"""
    w, h_ = 14.6, 16.0
    if cup: coffee(sp, (x - 6.0, y + h_ + 0.6))
    b = sp.sup(x, y, w, h_, tones((206, 160, 104)), n=9.0, stripes=False)
    sp.fill(b & (np.abs(DX.XC - (x + 8.6)) < 1.3), (206, 34, 48))                                # ribbon
    for s_ in (-1, 1): sp.ell(x + 8.6 + s_ * 3.0, y + h_ + 1.4, 3.0, 1.8, tones((224, 36, 50)))
    sp.ell(x + 8.6, y + h_ + 1.0, 1.3, 1.3, tones((180, 24, 38)))
    pic = sp.m_super(x - 3.4, y + 5.6, 8.6, 7.4, 6.0)[0] & b
    sp.fill(pic, (250, 236, 190))
    G = tones((52, 156, 96)); K_ = tones((66, 70, 88))
    sp.cap((x - 3.0, y + 8.0), (x + 0.6, y + 12.0), 0.7, 0.6, K_, clip=pic)                       # handle
    sp.cap((x + 0.6, y + 12.0), (x + 2.6, y + 11.2), 0.7, 0.7, K_, clip=pic)
    sp.sup(x - 4.0, y + 5.8, 2.5, 3.9, G, n=3.0, clip=pic)                                        # upright body
    sp.sup(x - 4.0, y + 0.9, 5.2, 1.6, G, n=4.0, clip=pic)                                        # wide floor head
    sp.fill(sp.m_super(x - 4.0, y + 6.4, 1.2, 1.9, 3.0)[0] & pic, (190, 230, 246))                # dust window
    for q in range(3): sp.blob(x + 2.8 + q * 1.3, y + 0.4 + (q % 2) * 0.9, 0.35, (150, 120, 90), mask=pic)
    sp.txt_box(['VACUUM'], (x - 11.4, y - 9.4, x + 6.4, y - 3.4), (150, 24, 36), pad=0.2)
    sp.txt_box(['FOR HER ♥'], (x - 11.4, y - 14.0, x + 6.4, y - 10.4), (60, 44, 34), alt=(['FOR HER'],), pad=0.2)
    sp.anchors['vac'] = (x, y)


def linda_box(sp, t=0.0, up=1.0, **kw):
    """Linda carrying the vacuum box: up=1 — it hides her down to the leggings (only uggs and the straw show), up=0 — lowered to the belly"""
    cy = 38.0 + 24.0 * up + 0.5 * math.sin(t * 2.2)
    linda(sp, t=t, prop_n=None, hand_n=(14.0, cy - 6.0 - 7.0 * up), hand_f=(-13.0, cy - 6.0 - 7.0 * up), **kw)
    vac_box(sp, 1.0, cy)
    for s_ in (-1, 1):                                                                              # mittens gripping the edges
        sp.ell(1.0 + s_ * 14.4, cy - 6.0 - 7.0 * up, 2.3, 2.6, tones(SKIN_L if s_ > 0 else dark(SKIN_L, 0.9)))


def pretzel(sp, h, bite=False):
    """E07: one soft pretzel for eleven dollars of store credit"""
    x, y = h[0] + 1.6, h[1] + 7.4
    C1, C2 = tones((198, 118, 50)), tones((222, 146, 72))
    def rope(P_, c, r=1.5):
        for a, b in zip(P_, P_[1:]): sp.cap((x + a[0], y + a[1]), (x + b[0], y + b[1]), r, r, c)
    # the heart-shaped loop: two round lobes on top, a dip in the middle, a wide bottom
    L = []
    for q in range(25):
        a = math.pi * 2 * q / 24
        L.append((7.0 * math.sin(a) ** 3 * 0.6 + 7.0 * math.sin(a) * 0.4, 5.6 * math.cos(a) - 2.2 * math.cos(2 * a) - 0.5 * math.cos(3 * a)))
    rope(L, C1)
    rope([(-1.0, 1.6), (0.6, 0.0), (2.6, -2.4), (4.0, -4.4)], C2, 1.25)                              # the twist
    rope([(1.0, 1.6), (-0.6, 0.0), (-2.6, -2.4), (-4.0, -4.4)], C2, 1.25)
    for (dx, dy) in ((-6.2, 1.6), (-4.0, 4.6), (-5.4, -2.6), (-1.6, -6.6), (2.2, -6.6), (5.2, -3.2), (0.0, 0.6)):
        sp.blob(x + dx, y + dy, 0.45, (255, 252, 240))
    if bite:                                                                                        # a small bite out of the outer lobe
        for (dx, dy) in ((6.6, 4.6), (7.6, 2.8)): sp.m[sp.m_ell(x + dx, y + dy, 1.5, 1.5)[0]] = False
    sp.anchors['pretzel'] = (x, y)


# ================================================================================ shared head bits
def _jaw(sp, mx, my, E, m, w, maxh):
    """extra part for the head union: the chin drops with an open mouth, so the mouth never hangs off the face"""
    mo, mc = max(m, E['mo']), E['mc']
    if mo <= 0.10: return []
    hw = w / 2 * (0.75 + 0.25 * mo) + max(0.0, mc) * 1.0
    hh = 1.0 + mo * maxh / 2
    return [sp.m_ell(mx - 0.5, my - hh * 0.35 + mc * 0.6, hw + 1.7, hh + 1.7)]


def _mouth(sp, mx, my, w, E, m, lipc, skin, maxh, teeth=(255, 255, 252)):
    """open — DX.mouth; closed — one solid smooth line (DX draws it with loose dots, at hi-res they fall apart)"""
    if max(m, E['mo']) > 0.10 or E.get('round_mouth'):
        return DX.mouth(sp, mx, my, w, E, m, lipc, inside=(90, 24, 34), teeth=teeth, skin=skin, maxh=maxh)
    mc, grin = E['mc'], E.get('teeth') and E['mc'] > 0.5
    face = sp.m.copy(); mx = mx - 0.9                                                               # the line ends at the cheek, never in the air
    hw = w / 2 + (1.0 if grin else 0.0)
    P = [(mx + hw * u, my + mc * (1.8 if grin else 1.6) * u * u) for u in np.linspace(-1, 1, 9)]
    if grin:
        band = sp.m_poly([(x, y + 1.1) for x, y in P] + [(x, y - 0.9 * (1 - abs(u) ** 3)) for (x, y), u in list(zip(P, np.linspace(-1, 1, 9)))[::-1]])
        sp.fill(band, teeth, keep=True)
        for a, b in zip(P, P[1:]): thin(sp, (a[0], a[1] + 1.1), (b[0], b[1] + 1.1), lipc, 0.35)
        for (a, u), (b, w_) in zip(list(zip(P, np.linspace(-1, 1, 9))), list(zip(P, np.linspace(-1, 1, 9)))[1:]):
            thin(sp, (a[0], a[1] - 0.9 * (1 - abs(u) ** 3)), (b[0], b[1] - 0.9 * (1 - abs(w_) ** 3)), lipc, 0.35)
    else:
        for a, b in zip(P, P[1:]): thin(sp, a, b, lipc, 0.5)
    sp.m &= face


def _face_3q(sp, hx, hy, E, look, blink, skin, iris, lash, brow_c, mouth_, eye_w=(4.2, 3.6), eye_dy=1.4, bold=1, lipc=(150, 70, 60),
             mouth_w=5.0, maxh=5.4, brow_th=2, bushy=False, teeth=(255, 255, 252)):
    lx, ly = look
    DX.eye(sp, hx + 4.2, hy + eye_dy, eye_w[0], eye_w[0] * 0.92, E, iris, (lx, ly), blink, lash=lash, skin=skin, bold=bold)
    DX.eye(sp, hx - 0.8, hy + eye_dy, eye_w[1], eye_w[1] * 0.95, E, iris, (lx, ly), blink, lash=lash, skin=skin, bold=bold)
    face = sp.m.copy()
    DX.brow(sp, hx + 4.2, hy + eye_dy + 3.8, eye_w[0], E, +1, brow_c, th=brow_th, bushy=bushy)
    DX.brow(sp, hx - 0.8, hy + eye_dy + 3.7, eye_w[1], E, -1, brow_c, th=brow_th, bushy=bushy)
    sp.m &= face                                                                                     # brows stay on the face (no spikes through the hair)
    mx, my = hx + 3.6, hy - 5.0
    _mouth(sp, mx, my, mouth_w, E, mouth_, lipc, skin, maxh, teeth)
    return mx, my


# ================================================================================ RON
def ron(sp, t=0.0, expr='normal', mouth_=0.0, look=(0.6, 0.0), blink=None, hand_n=None, hand_f=None, prop_n=None, prop_f=None, legs=True,
        ox=0.0, oy=0.0, walk=None, pants='jeans', glasses_on=False, santa=False, beard=1.0, sweat=0.0, flash=0.0, tears=0.0, crouch=0.0):
    """RON PICKETT — «a snowman in a dad sweater». pants='jeans' | 'boxers'; santa=True: the Santa suit + beard + hat"""
    E = X(expr)
    if blink is None: blink = ((t + 1.3) % 4.3) < 0.12
    br = 0.35 * math.sin(t * 2.0)
    bob = abs(math.sin(walk)) * 1.0 if walk is not None else 0.0
    cr = crouch * 6.0
    def Q(x, y): return (x + ox, y + oy + (bob if y > 10 else 0.3 * bob) - (cr if y > 12 else cr * y / 12))
    swing = math.sin(walk) * 4.0 if walk is not None else 0.0
    top = SANTA if santa else SWEATER
    # far arm
    shF = Q(-13.0, 50.0 + br * 0.3)
    hf = hand_f if hand_f is not None else Q(-17.0 - swing * 0.6, 32.0)
    kF, eF = ik(shF, hf, 9.0, 8.5, -1.0)
    sp.cap(shF, kF, 4.4, 3.8, tones(dark(top, 0.8)))
    sp.cap(kF, eF, 3.6, 3.2, tones(dark(top, 0.8)))
    sp.ell(eF[0], eF[1] + 0.6, 3.0, 1.4, tones(dark(FUR if santa else SW_G, 0.85)))
    sp.ell(eF[0], eF[1] - 0.4, 2.8, 2.6, tones(dark(SKIN_R, 0.86)))
    if prop_f: prop_f(sp, eF)
    sp.anchors['hand_f'] = eF
    # legs: short
    if legs:
        sw = math.sin(walk) * 2.6 if walk is not None else 0.0
        for k_, dx in enumerate((-4.6, 4.6)):
            near = k_ == 1
            s_ = sw if near else -sw
            fx_, fy_ = dx + s_ * 0.7 + ox, 2.4 + max(0.0, s_) * 0.5 + oy
            if pants == 'boxers':
                sp.cap(Q(dx, 18.0), (fx_, fy_ + 3.0), 2.6, 2.2, tones(SKIN_R if near else dark(SKIN_R, 0.86)))
                sp.cap(Q(dx, 22.0), Q(dx * 1.05, 14.0), 4.6, 4.4, tones(PLAID if near else dark(PLAID, 0.85)))
                sp.sup(fx_ + 1.6, fy_, 4.0, 1.8, tones((200, 140, 110) if near else dark((200, 140, 110), 0.85)), n=2.4)   # bare feet / slippers
            else:
                c = (SANTA if santa else JEANS_R) if near else dark(SANTA if santa else JEANS_R, 0.86)
                sp.cap(Q(dx, 22.0), (fx_, fy_ + 3.6), 4.6, 3.6, tones(c))
                sh = (24, 20, 22) if santa else (SNEAK if near else dark(SNEAK, 0.88))
                s2 = sp.sup(fx_ + 2.0, fy_, 5.0, 2.4, tones(sh), n=2.6)
                if not santa: sp.fill(s2 & (DX.YC < fy_ - 1.2), (176, 176, 184))
    # belly ball + sweater
    bx, by = Q(1.0, 36.0)
    body = sp.union([sp.m_ell(bx, by, 17.0, 16.5), sp.m_ell(*Q(0.0, 50.0), 12.0, 6.0)], tones(top))
    if santa:
        sp.fill(body & (np.abs(DX.YC - (by - 5.0)) < 2.0), (30, 26, 30))                               # belt
        sp.fill(sp.m_super(bx + 2.0, by - 5.0, 2.2, 1.8, 3.0)[0], GOLD)
        sp.fill(body & (np.abs(DX.XC - (bx + 3.0)) < 1.4) & (DX.YC > by - 3.0), dark(FUR, 0.94))       # fur placket
        sp.fill(body & (DX.YC < by - 13.6), FUR)
    else:
        band = body & (np.abs(DX.YC - (by + 9.0)) < 2.2)
        sp.fill(band, SW_W)
        for q in range(-6, 7):                                                                          # zigzag band (inside the belly, never on the sleeve)
            xx = bx + q * 2.2
            sp.dot(xx, by + 9.0 + (0.8 if q % 2 else -0.8), SW_G)
        sp.fill(body & (DX.YC < by - 13.4), SW_G)                                                       # hem
        dx_, dy_ = bx + 3.0, by - 3.0                                                                   # the reindeer patch
        sp.ell(dx_, dy_, 4.4, 4.0, tones(DEER), clip=body)
        sp.ell(dx_ + 0.6, dy_ - 2.0, 2.6, 2.0, tones(dark(DEER, 1.15)), clip=body)
        sp.blob(dx_ + 0.8, dy_ - 2.6, 1.1, (255, 50, 50))                                               # red nose
        sp.dot(dx_ - 1.4, dy_ + 1.0, (20, 20, 20)); sp.dot(dx_ + 2.2, dy_ + 1.0, (20, 20, 20))
        for s_ in (-1, 1):
            thin(sp, (dx_ + s_ * 2.6, dy_ + 3.0), (dx_ + s_ * 4.8, dy_ + 7.2), (120, 80, 40), 0.5)
            thin(sp, (dx_ + s_ * 4.0, dy_ + 5.2), (dx_ + s_ * 6.2, dy_ + 5.8), (120, 80, 40), 0.4)
        for (sx, sy) in ((bx - 10, by + 2), (bx - 6, by - 8), (bx + 11, by + 3), (bx + 9, by - 9)):         # snowflakes
            sp.blob(sx, sy, 0.6, SW_W, mask=body)
    # head ball
    hx, hy = Q(3.0, 63.0)
    sp.cap(Q(2.6, 51.0), Q(3.0, 56.0), 4.0, 4.0, tones(dark(SKIN_R, 0.9)))
    head = sp.union([sp.m_ell(hx, hy, 9.6, 9.8)] + _jaw(sp, hx + 3.6, hy - 5.0, E, mouth_, 5.4, 6.0), tones(SKIN_R))
    sp.ell(hx - 7.4, hy - 0.4, 1.8, 2.6, tones(dark(SKIN_R, 0.92)))                                    # ear
    _blush(sp, hx + 6.2, hy - 2.4, 2.4, 1.6, CHEEK)
    _blush(sp, hx - 2.2, hy - 2.6, 1.8, 1.4, CHEEK)
    mx, my = _face_3q(sp, hx, hy, E, look, blink, SKIN_R, (70, 110, 160), INK, HAIR_R, mouth_, eye_w=(4.4, 3.8), bold=1,
                      mouth_w=5.4, maxh=6.0, brow_th=2, bushy=True)
    sp.ell(hx + 9.0, hy - 1.4, 2.4, 2.6, tones(dark(SKIN_R, 0.97)), gloss=1.0)                         # potato nose
    sp.dot(hx + 8.4, hy - 3.2, dark(SKIN_R, 0.6))
    if santa and beard > 0:
        bm = sp.union([sp.m_ell(hx + 2.4, hy - 6.4, 9.0, 7.6 * beard), sp.m_ell(hx - 3.6, hy - 2.0, 3.6, 5.0)], tones(FUR),
                      exclude=sp.m_ell(mx, my - 0.6, 2.6 + 1.6 * max(mouth_, E['mo']), 0.8 + 2.6 * max(mouth_, E['mo']))[0])
        for q in range(5): thin(sp, (hx - 2.0 + q * 2.4, hy - 3.0), (hx - 1.6 + q * 2.6, hy - 12.0), dark(FUR, 0.84), 0.2, mask=bm)
        sp.union([sp.m_ell(mx + 0.4, my + 1.8, 4.6, 1.6)], tones(FUR))                                    # white moustache
    else:
        ms = sp.union([sp.m_super(mx + 0.2, my + 2.2, 4.8, 1.7, 2.8)], tones(HAIR_R))                    # push-broom moustache
        for q in range(-3, 4): thin(sp, (mx + q * 1.2, my + 3.4), (mx + q * 1.3, my + 1.0), dark(HAIR_R, 0.6), 0.16, mask=ms)
    # flat-top + glasses on the forehead (always — the gag); glasses_on = on the eyes
    if santa:
        hat = sp.poly([Q(-8.4, 70.0), Q(12.4, 70.5), Q(4.0, 82.0), Q(-10.0, 78.0)], tones(SANTA), grad=(Q(0, 82.0)[1], Q(0, 70.0)[1]))
        sp.union([sp.m_super(hx + 1.6, hy + 7.6, 11.0, 2.0, 3.0)], tones(FUR))
        sp.ell(*Q(-11.0, 76.0), 2.2, 2.2, tones(FUR))
    else:
        sp.union([sp.m_super(hx + 0.4, hy + 8.4, 9.4, 3.4, 5.0)], tones(HAIR_R),
                 exclude=None)
        sp.fill(sp.m_super(hx - 7.0, hy + 3.6, 1.4, 3.2, 3.0)[0] & head, mix(HAIR_R, (150, 150, 150), 0.4))  # grey temple
        gy = hy + 1.4 if glasses_on else hy + 6.8
        for (ex, w) in ((hx + 4.2, 4.6), (hx - 0.8, 3.8)):
            m_ = sp.m_super(ex, gy, w * 0.62, 1.6, 4.0)[0]
            e = m_ & ~erode(m_)
            if glasses_on:
                col = sp.col.astype(np.float32); col[m_] = col[m_] * 0.8 + np.array((200, 230, 255)) * 0.2
                sp.col = col.astype(np.uint8); sp.m |= m_
            else:
                sp.fill(m_, (200, 226, 246))
                sp.star(ex + 0.8, gy + 0.4, 0.6)
            sp.fill(e, (40, 40, 50))
        thin(sp, (hx + 0.9, gy + 0.2), (hx + 1.6, gy + 0.2), (40, 40, 50), 0.3)
    if sweat > 0:
        for i, (x, y) in enumerate(((hx - 3.0, hy + 5.0), (hx + 6.6, hy + 4.2))[:int(1 + sweat)]):
            yy = y - ((t * 4.0 + i * 1.3) % 3.5)
            sp.ell(x, yy, 0.6, 1.0, tones((170, 220, 255)), ol=False)
    if tears > 0:
        for i in range(2):
            yy = hy + 0.4 - ((t * 2.5 + i * 0.5) % 1.0) * 7.0 * tears
            sp.ell(hx + 4.4, yy, 0.6, 1.0, tones((150, 210, 255)), ol=False)
    sp.anchors.update(head=(hx, hy), mouth=(mx, my), eyes=(hx + 1.8, hy + 1.4), chest=Q(2.0, 44.0), belly=(bx, by))
    # near arm
    before = sp.m.copy()
    shN = Q(14.0, 50.0 + br * 0.3)
    hn = hand_n if hand_n is not None else Q(19.0 + swing * 0.6, 31.0)
    kN, eN = ik(shN, hn, 9.0, 8.5, -1.0)
    sp.cap(shN, kN, 4.6, 4.0, tones(top))
    sp.cap(kN, eN, 3.8, 3.4, tones(top))
    sp.ell(eN[0] - (eN[0] - kN[0]) * 0.12, eN[1] - (eN[1] - kN[1]) * 0.12, 3.2, 1.6, tones(FUR if santa else SW_G))
    if prop_n and getattr(prop_n, 'behind', False): prop_n(sp, eN)
    sp.ell(eN[0], eN[1] - 0.4, 3.0, 2.8, tones(SKIN_R))
    if prop_n and not getattr(prop_n, 'behind', False): prop_n(sp, eN)
    sp.anchors['hand'] = eN
    _near_arm_outline(sp, before)


# ================================================================================ LINDA
def linda(sp, t=0.0, expr='bored', mouth_=0.0, look=(0.6, 0.0), blink=None, hand_n=None, hand_f=None, prop_n=coffee, legs=True,
          ox=0.0, oy=0.0, walk=None):
    """LINDA PICKETT — «a marshmallow on chopsticks»: a huge quilted puffer vest, thin black leggings, uggs, a bob, iced coffee"""
    E = X(expr)
    if blink is None: blink = ((t + 0.4) % 3.9) < 0.12
    br = 0.3 * math.sin(t * 1.8)
    def Q(x, y): return (x + ox, y + oy)
    shF = Q(-10.0, 58.0 + br)
    hf = hand_f if hand_f is not None else Q(-12.0, 38.0)
    kF, eF = ik(shF, hf, 10.0, 9.0, -1.0)
    sp.cap(shF, kF, 3.0, 2.6, tones(dark(KNIT_L, 0.8)))
    sp.cap(kF, eF, 2.6, 2.2, tones(dark(KNIT_L, 0.8)))
    sp.ell(eF[0], eF[1] - 0.3, 2.2, 2.0, tones(dark(SKIN_L, 0.86)))
    if legs:
        for k_, dx in enumerate((-2.6, 2.8)):
            c = LEGG if k_ else dark(LEGG, 0.86)
            sp.cap(Q(dx, 34.0), Q(dx * 0.8, 6.0), 2.4, 2.0, tones(c))
            sp.sup(*Q(dx * 0.8 + 1.0, 3.4), 3.4, 3.6, tones(UGG if k_ else dark(UGG, 0.86)), n=3.0)
    # turtleneck sleeves/torso under the vest
    tor = sp.sup(*Q(0.0, 47.0), 10.0, 13.0, tones(KNIT_L), n=3.0)
    vest = sp.union([sp.m_super(*Q(0.4, 46.0), 13.4, 14.4, 2.8)], tones(PUFF),
                    exclude=sp.m_poly([Q(1.6, 60.0), Q(5.2, 60.0), Q(3.4, 38.0)]))
    for q in range(6):                                                                     # quilting lines
        yy = Q(0, 35.0 + q * 4.4)[1]
        sp.fill(vest & (np.abs(DX.YC - yy) < 0.35), dark(PUFF, 0.62))
    thin(sp, Q(3.4, 32.0), Q(3.4, 58.0), (200, 204, 214), 0.3)                             # zipper
    # head: bob
    hx, hy = Q(2.4, 69.0)
    sp.cap(Q(2.2, 58.0), Q(2.4, 62.0), 2.6, 2.6, tones(KNIT_L))                             # turtleneck collar
    head = sp.union([sp.m_ell(hx, hy, 6.6, 7.6)] + _jaw(sp, hx + 3.6, hy - 5.0, E, mouth_, 4.8, 4.8), tones(SKIN_L))
    _blush(sp, hx + 5.0, hy - 1.4, 1.3, 0.9, (236, 140, 140))
    mx, my = _face_3q(sp, hx, hy, E, look, blink, SKIN_L, (90, 120, 80), INK, dark(HAIR_L, 0.7), mouth_, eye_w=(3.8, 3.2),
                      lipc=(180, 80, 90), mouth_w=4.8, maxh=4.8)
    sp.ell(hx + 6.8, hy - 1.0, 1.4, 1.8, tones(dark(SKIN_L, 0.97)), gloss=1.0)
    hair = sp.union([sp.m_ell(hx - 0.6, hy + 3.4, 7.6, 5.6), sp.m_super(hx - 4.6, hy - 1.6, 4.0, 6.6, 3.0),
                     sp.m_super(hx + 4.4, hy + 4.6, 3.6, 2.4, 3.0)], tones(HAIR_L),
                    exclude=head & (DX.YC < hy + 4.2) & (DX.XC > hx - 2.6))
    for q in range(4): thin(sp, (hx - 6.0 + q * 2.4, hy + 7.4), (hx - 6.6 + q * 2.2, hy - 6.0), dark(HAIR_L, 0.8), 0.18, mask=hair)
    sp.anchors.update(head=(hx, hy), mouth=(mx, my), eyes=(hx + 1.8, hy + 1.4))
    before = sp.m.copy()
    shN = Q(10.0, 58.0 + br)
    hn = hand_n if hand_n is not None else Q(13.0, 44.0)
    kN, eN = ik(shN, hn, 10.0, 9.0, -1.0)
    sp.cap(shN, kN, 3.0, 2.6, tones(KNIT_L))
    sp.cap(kN, eN, 2.6, 2.2, tones(KNIT_L))
    sp.ell(eN[0], eN[1] - 0.3, 2.3, 2.1, tones(SKIN_L))
    if prop_n: prop_n(sp, eN)
    sp.anchors['hand'] = eN
    _near_arm_outline(sp, before)


# ================================================================================ KAYLEIGH
def kay(sp, t=0.0, expr='bored', mouth_=0.0, look=(0.6, 0.0), blink=None, hand_n=None, phone_up=True, legs=True, ox=0.0, oy=0.0,
        sit=False, ring=False):
    """KAYLEIGH — «a phone with a ponytail»: a knee-long lavender hoodie, a high ponytail with a scrunchie, braces, the phone up.
    sit=True: sitting on a step (knees up); ring: a ring light glowing behind her phone"""
    E = X(expr)
    if blink is None: blink = ((t + 2.0) % 4.4) < 0.12
    br = 0.3 * math.sin(t * 2.2)
    def Q(x, y): return (x + ox, y + oy)
    if legs:
        if sit:
            for k_, dx in enumerate((-1.6, 2.6)):
                c = (60, 60, 80) if k_ else dark((60, 60, 80), 0.86)
                sp.cap(Q(dx - 4.0, 12.0), Q(dx + 5.0, 18.0), 2.6, 2.4, tones(c))
                sp.cap(Q(dx + 5.0, 18.0), Q(dx + 5.6, 3.0), 2.4, 2.0, tones(c))
                sp.sup(*Q(dx + 7.0, 1.6), 3.2, 1.8, tones((240, 240, 246)), n=2.4)
        else:
            for k_, dx in enumerate((-2.4, 2.4)):
                c = (60, 60, 80) if k_ else dark((60, 60, 80), 0.86)
                sp.cap(Q(dx, 22.0), Q(dx, 4.0), 2.2, 1.9, tones(c))
                sp.sup(*Q(dx + 1.2, 1.8), 3.2, 1.8, tones((240, 240, 246)), n=2.4)
    hb = 10.0 if sit else 18.0
    hood = sp.union([sp.m_super(*Q(0.0, hb + 14.0), 9.6, 15.0, 2.4)], tones(HOOD))
    sp.fill(sp.m_super(*Q(2.0, hb + 9.0), 5.0, 2.6, 3.0)[0] & hood, dark(HOOD, 0.86))                  # kangaroo pocket
    for s_ in (-1, 1): thin(sp, Q(2.0 + s_ * 1.4, hb + 27.0), Q(2.4 + s_ * 1.6, hb + 21.0), WHITE, 0.25)   # strings
    hx, hy = Q(1.8, hb + 36.0)
    head = sp.union([sp.m_ell(hx, hy, 6.4, 7.0)] + _jaw(sp, hx + 3.6, hy - 5.0, E, mouth_, 4.0, 4.4), tones(SKIN_K))
    _blush(sp, hx + 5.0, hy - 1.2, 1.3, 0.9, (240, 140, 150))
    mx, my = _face_3q(sp, hx, hy, E, look, blink, SKIN_K, (110, 80, 50), INK, dark(HAIR_K, 0.8), mouth_, eye_w=(4.0, 3.4),
                      lipc=(190, 90, 100), mouth_w=4.0, maxh=4.4)
    if max(mouth_, E['mo']) > 0.25:                                                                  # braces
        for q in range(-1, 2): sp.dot(mx + q * 1.2, my - 0.2, (170, 180, 200), keep=True)
    sp.ell(hx + 6.4, hy - 1.0, 1.2, 1.6, tones(dark(SKIN_K, 0.97)), gloss=1.0)
    hair = sp.union([sp.m_ell(hx - 0.4, hy + 3.6, 7.0, 4.6), sp.m_super(hx - 5.0, hy - 0.4, 2.0, 5.6, 3.0)], tones(HAIR_K),
                    exclude=head & (DX.YC < hy + 4.4) & (DX.XC > hx - 3.0))
    pt = Q(-3.0, hb + 46.0)
    sw = 1.2 * math.sin(t * 3.0)
    sp.union([sp.m_cap(pt, (pt[0] - 5.0 + sw, pt[1] - 9.0), 2.6, 1.6)], tones(HAIR_K))                 # high ponytail
    sp.ell(pt[0] + 0.2, pt[1] + 0.2, 2.2, 1.4, tones(SCRUN))
    sp.anchors.update(head=(hx, hy), mouth=(mx, my), eyes=(hx + 1.6, hy + 1.4))
    before = sp.m.copy()
    shN = Q(8.0, hb + 26.0 + br)
    hn = hand_n if hand_n is not None else (Q(11.0, hb + 34.0) if phone_up else Q(10.0, hb + 12.0))
    kN, eN = ik(shN, hn, 7.0, 6.5, -1.0)
    sp.cap(shN, kN, 2.8, 2.6, tones(HOOD))
    sp.cap(kN, eN, 2.6, 2.4, tones(HOOD))
    sp.ell(eN[0], eN[1] - 0.2, 1.8, 1.7, tones(SKIN_K))
    if phone_up:
        phone(sp, (eN[0] + 0.4, eN[1] - 1.0), face_out=False)
        sp.blob(eN[0] + 1.6, eN[1] + 3.6, 0.5, (255, 255, 230), keep=True)                            # camera dot
    sp.anchors['hand'] = eN
    _near_arm_outline(sp, before)


# ================================================================================ TINSEL (the shelf elf)
def tinsel(sp, t=0.0, expr='noir', mouth_=0.0, look=(0.9, 0.0), blink=None, pose='sit', hand_n=None, pad=False, buried=0.0, snow_cap=False):
    """TINSEL — a 30 cm felt doll in the classic shelf-elf pose: red felt body, white petal collar, a tall red pointy hat, pink
    circle cheeks, half-lidded painted eyes that DO move. Design units ~44 px tall sitting; drawn at TINSEL_K x the hero scale.
    pose 'sit' (legs forward and dangling off an edge at y=0; feet anchor = the seat edge) | 'stand'. buried 0..1 hides the body
    (marshmallows up to the neck); pad = the little notebook in the hand"""
    E = X(expr)
    if blink is None: blink = ((t + 0.7) % 5.1) < 0.12
    sw = 1.2 * math.sin(t * 2.3)
    if buried < 0.95:
        if pose == 'sit':
            for k_, dx in enumerate((-1.0, 3.0)):
                c = FELT if k_ else dark(FELT, 0.82)
                sp.cap((dx - 2.0, 1.4), (dx + 7.0, 1.8), 2.2, 2.0, tones(c))                         # thighs on the edge
                sp.cap((dx + 7.0, 1.8), (dx + 8.4 + sw * (1 if k_ else -1) * 0.5, -10.0), 2.0, 1.8, tones(c))    # dangling shins
                sp.ell(dx + 9.4 + sw * (1 if k_ else -1) * 0.5, -11.0, 2.4, 1.6, tones(FELT_W))         # white felt shoe
        else:
            for k_, dx in enumerate((-2.0, 2.0)):
                c = FELT if k_ else dark(FELT, 0.82)
                sp.cap((dx, 14.0), (dx, 1.6), 2.0, 1.8, tones(c))
                sp.ell(dx + 1.4, 0.8, 2.6, 1.4, tones(FELT_W))
        by = 10.0 if pose == 'sit' else 20.0
        body = sp.union([sp.m_super(0.0, by, 6.0, 8.6, 2.6)], tones(FELT))
        thin(sp, (1.6, by - 8.0), (1.6, by + 7.0), dark(FELT, 0.7), 0.25)
        for s_ in (-1, 1):                                                                           # arms along the body
            sp.cap((s_ * 5.6, by + 6.0), (s_ * 6.4 + (2.0 if s_ > 0 and pad else 0.0), by - 2.6), 1.8, 1.6, tones(FELT if s_ > 0 else dark(FELT, 0.82)))
            sp.ell(s_ * 6.6 + (2.0 if s_ > 0 and pad else 0.0), by - 3.6, 1.6, 1.6, tones(SKIN_T))
        if pad:
            sp.sup(9.6, by - 2.4, 2.6, 3.2, tones((250, 246, 220)), n=5.0, stripes=False)
            for q in range(3): thin(sp, (8.2, by - 1.0 - q * 1.0), (11.0, by - 1.0 - q * 1.0), (120, 120, 150), 0.15)
        cy0 = by + 8.0
    else:
        cy0 = 12.0
    # petal collar
    for q in range(8):
        a = math.pi * (q / 7.0)
        sp.ell(math.cos(a) * 5.6, cy0 + 0.6 - math.sin(a) * 0.6, 1.8, 1.4, tones(FELT_W), ol=False)
    hx, hy = 0.6, cy0 + 8.0
    head = sp.union([sp.m_ell(hx, hy, 7.4, 7.0)] + _jaw(sp, hx + 2.2, hy - 4.0, E, mouth_, 3.6, 3.6), tones(SKIN_T))
    sp.ell(hx - 7.0, hy, 1.4, 2.0, tones(dark(SKIN_T, 0.9)))                                         # ear
    sp.ell(hx - 7.6, hy + 1.6, 0.8, 1.2, tones(dark(SKIN_T, 0.9)))                                   # pointy ear tip
    for cx_ in (hx + 4.6, hx - 3.0):                                                                 # painted pink circle cheeks
        sp.fill(sp.m_ell(cx_, hy - 2.6, 1.8, 1.4)[0], (246, 140, 150))
    lx, ly = look
    DX.eye(sp, hx + 3.0, hy + 1.2, 3.4, 3.0, E, (60, 110, 170), (lx, ly), blink, lash=INK, skin=SKIN_T, bold=1)
    DX.eye(sp, hx - 2.2, hy + 1.2, 3.0, 2.8, E, (60, 110, 170), (lx, ly), blink, lash=INK, skin=SKIN_T, bold=1)
    DX.brow(sp, hx + 3.0, hy + 4.2, 3.2, E, +1, (110, 70, 50), th=1)
    DX.brow(sp, hx - 2.2, hy + 4.1, 2.8, E, -1, (110, 70, 50), th=1)
    sp.dot(hx + 6.4, hy - 0.4, dark(SKIN_T, 0.8))                                                    # button nose
    mx, my = hx + 2.2, hy - 4.0
    _mouth(sp, mx, my, 3.6, E, mouth_, (170, 60, 70), SKIN_T, 3.6)
    # tall pointy hat leaning back
    tip = (hx - 8.0 - sw * 0.6, hy + 20.0)
    sp.poly([(hx - 7.2, hy + 4.6), (hx + 7.4, hy + 5.0), tip], tones(FELT), grad=(tip[1], hy + 4.6))
    sp.union([sp.m_super(hx, hy + 5.0, 7.8, 1.6, 3.0)], tones(FELT_W))
    if snow_cap: sp.union([sp.m_ell(tip[0] + 2.0, tip[1] - 3.0, 3.0, 1.4)], tones((246, 250, 255)))
    if buried > 0:                                                                                   # marshmallows up to the neck
        mm = np.zeros_like(sp.m)
        g = np.random.default_rng(5)
        for q in range(26):
            x, y = g.uniform(-10, 10), g.uniform(-2, cy0 + 1.0)
            m_, _, _ = sp.m_super(x, y, 1.8, 1.4, 2.6); mm |= m_
        sp.paint(mm, tones((252, 250, 246)), DX.lit(np.zeros_like(DX.XC), np.zeros_like(DX.XC) + 0.3), ol=True)
    sp.anchors.update(head=(hx, hy), mouth=(mx, my), eyes=(hx + 0.4, hy + 1.2), hat=tip)


# ================================================================================ CHAD
def chad(sp, t=0.0, expr='bro', mouth_=0.0, look=(0.6, 0.0), blink=None, hand_n=None, hand_f=None, prop_n=None, legs=True, ox=0.0, oy=0.0,
         wave=False):
    """CHAD BRANDT — «a candy cane»: very tall and thin, a hooked golden hair swoop, ski goggles on the forehead, a quarter-zip,
    veneers, white earbuds"""
    E = X(expr)
    if blink is None: blink = ((t + 3.1) % 4.9) < 0.12
    br = 0.3 * math.sin(t * 1.9)
    def Q(x, y): return (x + ox, y + oy)
    shF = Q(-8.0, 70.0 + br)
    hf = hand_f if hand_f is not None else Q(-10.0, 46.0)
    kF, eF = ik(shF, hf, 12.0, 11.0, -1.0)
    sp.cap(shF, kF, 2.6, 2.2, tones(dark(QZIP, 0.8)))
    sp.cap(kF, eF, 2.2, 2.0, tones(dark(QZIP, 0.8)))
    sp.ell(eF[0], eF[1] - 0.3, 2.0, 1.9, tones(dark(SKIN_C, 0.86)))
    if legs:
        for k_, dx in enumerate((-2.2, 2.4)):
            c = JEANS_C if k_ else dark(JEANS_C, 0.86)
            sp.cap(Q(dx, 44.0), Q(dx, 5.0), 2.4, 2.0, tones(c))
            sp.sup(*Q(dx + 1.6, 2.0), 4.0, 2.0, tones((240, 240, 236) if k_ else (210, 210, 206)), n=2.4)
    tor = sp.union([sp.m_super(*Q(0.0, 58.0), 8.4, 14.0, 3.0)], tones(QZIP))
    sp.fill(sp.m_super(*Q(2.4, 71.0), 3.6, 2.0, 3.0)[0], (220, 224, 230))                         # zip collar
    thin(sp, Q(2.4, 70.0), Q(2.4, 62.0), (220, 224, 230), 0.3)
    hx, hy = Q(2.0, 80.0)
    sp.cap(Q(1.8, 70.0), Q(2.0, 74.0), 2.0, 2.0, tones(SKIN_C))
    head = sp.union([sp.m_super(hx, hy, 6.0, 7.6, 2.6)] + _jaw(sp, hx + 3.6, hy - 5.0, E, mouth_, 4.6, 4.8), tones(SKIN_C))
    sp.fill(sp.m_super(hx + 2.6, hy - 6.0, 3.6, 1.6, 3.0)[0] & head, dark(SKIN_C, 0.9))              # square jaw
    mx, my = _face_3q(sp, hx, hy, E, look, blink, SKIN_C, (60, 150, 200), INK, dark(HAIR_C, 0.7), mouth_, eye_w=(3.6, 3.0),
                      lipc=(150, 80, 70), mouth_w=4.6, maxh=4.8)
    sp.ell(hx + 6.4, hy - 0.8, 1.4, 2.0, tones(dark(SKIN_C, 0.97)), gloss=1.0)
    sp.blob(hx - 5.6, hy - 0.4, 0.8, WHITE)                                                         # earbud
    # the hooked swoop (candy-cane top)
    sw = 0.6 * math.sin(t * 2.7)
    hair = sp.union([sp.m_ell(hx - 0.6, hy + 6.6, 6.8, 3.6), sp.m_cap((hx - 2.0, hy + 8.0), (hx + 5.0, hy + 13.0 + sw), 3.4, 2.6),
                     sp.m_ell(hx + 7.4, hy + 11.0 + sw, 2.4, 2.4)], tones(HAIR_C))
    for q in range(3): thin(sp, (hx - 4.0 + q * 2.4, hy + 7.0), (hx + 4.0 + q * 1.2, hy + 12.4 + sw), (240, 200, 120), 0.2, mask=hair)
    gm = sp.m_super(hx + 0.6, hy + 6.0, 6.4, 1.6, 4.0)[0]                                          # ski goggles on the forehead
    sp.paint(gm, [(200, 90, 20), GOGG, (255, 220, 120)], np.clip((DX.XC - hx + 6) / 12.0, 0, 1), stripes=False)
    sp.star(hx + 3.6, hy + 6.4, 0.8)
    sp.anchors.update(head=(hx, hy), mouth=(mx, my), eyes=(hx + 1.6, hy + 1.4))
    before = sp.m.copy()
    shN = Q(8.0, 70.0 + br)
    hn = hand_n if hand_n is not None else (Q(15.0, 88.0 + 2.0 * math.sin(t * 9)) if wave else Q(10.0, 46.0))
    kN, eN = ik(shN, hn, 12.0, 11.0, -1.0)
    sp.cap(shN, kN, 2.6, 2.2, tones(QZIP))
    sp.cap(kN, eN, 2.2, 2.0, tones(QZIP))
    sp.ell(eN[0], eN[1] - 0.3, 2.1, 2.0, tones(SKIN_C))
    if prop_n: prop_n(sp, eN)
    sp.anchors['hand'] = eN
    _near_arm_outline(sp, before)


# ================================================================================ FENWICK
def fenwick(sp, t=0.0, expr='beaming', mouth_=0.0, look=(0.6, 0.0), blink=None, hand_n=None, hand_f=None, prop_n=None, legs=True,
            ox=0.0, oy=0.0, kneel=0.0):
    """MR. FENWICK — «a hand bell»: short, wide at the bottom, a red cardigan vest, a snowman tie, round glasses, a green elf hat
    with a bell on a bald head, a name badge REGIONAL MANAGER"""
    E = X(expr)
    if blink is None: blink = ((t + 1.9) % 3.7) < 0.12
    br = 0.3 * math.sin(t * 2.4)
    kd = kneel * 8.0
    def Q(x, y): return (x + ox, y + oy - kd)
    shF = Q(-11.0, 40.0 + br)
    hf = hand_f if hand_f is not None else Q(-14.0, 24.0)
    kF, eF = ik(shF, hf, 7.5, 7.0, -1.0)
    sp.cap(shF, kF, 2.8, 2.4, tones(dark(SHIRT_F, 0.8)))
    sp.cap(kF, eF, 2.4, 2.2, tones(dark(SHIRT_F, 0.8)))
    sp.ell(eF[0], eF[1] - 0.3, 2.2, 2.0, tones(dark(SKIN_F, 0.86)))
    if legs:
        for k_, dx in enumerate((-4.0, 4.0)):
            c = KHAKI if k_ else dark(KHAKI, 0.86)
            if kneel > 0.5:
                sp.cap(Q(dx, 12.0), Q(dx + 6.0, 9.0), 3.0, 2.6, tones(c)); sp.cap(Q(dx + 6.0, 9.0 - 0.0), (dx + 6.0 + ox, 1.6 + oy), 2.6, 2.4, tones(c))
            else:
                sp.cap(Q(dx, 14.0), Q(dx, 4.0), 3.0, 2.6, tones(c))
                sp.sup(*Q(dx + 1.6, 2.0), 3.8, 2.0, tones((70, 46, 34)), n=2.4)
    _pm = sp.m_poly([Q(-8.0, 46.0), Q(9.0, 46.0), Q(15.0, 12.0), Q(-13.0, 12.0)])
    _bx = np.clip((DX.XC - Q(1, 0)[0]) / 14.0, -0.9, 0.9)
    body = sp.union([(_pm, _bx, _bx * 0.0), sp.m_ell(*Q(1.0, 14.0), 14.0, 4.0)],
                    tones(SHIRT_F))
    vest = body & ~sp.m_poly([Q(0.0, 47.0), Q(6.0, 47.0), Q(3.0, 28.4)])
    sp.paint(vest, tones(VEST_F), DX.lit(np.clip((DX.XC - Q(1, 0)[0]) / 14.0, -0.9, 0.9), np.clip((DX.YC - Q(0, 30)[1]) / 18.0, -0.9, 0.9)))
    for q in range(3): sp.blob(*Q(3.0, 15.5 + q * 4.2), 0.8, GOLD)
    sp.poly([Q(2.0, 45.0), Q(4.0, 45.0), Q(4.4, 30.0), Q(3.0, 27.0), Q(1.6, 30.0)], tones(TIE_F), stripes=False)
    for q in range(2): sp.blob(*Q(3.0, 41.0 - q * 6.0), 0.8, WHITE)                                   # snowmen on the tie
    sp.sup(*Q(-4.4, 42.4), 3.4, 1.8, tones(WHITE), n=5.0, stripes=False)                              # name badge
    sp.txt_box(['MGR'], (Q(-7.6, 0)[0], Q(0, 40.8)[1], Q(-1.2, 0)[0], Q(0, 44.0)[1]), (200, 30, 40), pad=0.1)
    hx, hy = Q(1.6, 54.0)
    sp.cap(Q(1.4, 45.0), Q(1.6, 48.0), 2.8, 2.8, tones(SKIN_F))
    head = sp.union([sp.m_ell(hx, hy, 7.6, 7.4)] + _jaw(sp, hx + 3.6, hy - 5.0, E, mouth_, 5.0, 5.0), tones(SKIN_F))
    sp.ell(hx - 7.2, hy - 0.4, 1.4, 2.0, tones(dark(SKIN_F, 0.92)))
    sp.fill(sp.m_ell(hx - 5.4, hy + 0.4, 2.0, 3.2)[0] & head, (176, 176, 180))                       # grey fringe
    _blush(sp, hx + 4.4, hy - 2.6, 1.8, 1.2, (236, 130, 120))
    mx, my = _face_3q(sp, hx, hy, E, look, blink, SKIN_F, (80, 110, 90), INK, (150, 150, 156), mouth_, eye_w=(3.4, 3.0),
                      lipc=(170, 80, 80), mouth_w=5.0, maxh=5.0)
    for (ex, w) in ((hx + 4.2, 2.6), (hx - 0.8, 2.2)):                                                # round glasses
        r_ = sp.m_ell(ex, hy + 1.4, w, w)[0]
        sp.fill(r_ & ~erode(r_), (60, 50, 40))
    thin(sp, (hx + 1.4, hy + 1.6), (hx + 1.8, hy + 1.6), (60, 50, 40), 0.3)
    sp.ell(hx + 7.4, hy - 1.0, 1.6, 2.0, tones(dark(SKIN_F, 0.97)), gloss=1.0)
    tip = (hx + 13.0 + 0.8 * math.sin(t * 3), hy + 13.0)
    sp.poly([(hx - 7.2, hy + 4.6), (hx - 6.4, hy + 8.4), (hx - 4.2, hy + 12.4), (hx - 0.8, hy + 15.6), (hx + 3.4, hy + 17.2),
             (hx + 7.4, hy + 17.0), (hx + 10.8, hy + 15.4), (tip[0] + 0.4, tip[1] + 0.8), (tip[0] - 0.6, tip[1] - 0.8),
             (hx + 9.6, hy + 12.0), (hx + 7.4, hy + 11.0), (hx + 6.8, hy + 8.4), (hx + 7.2, hy + 5.4)],
            tones(ELFHAT), grad=(hy + 17.0, hy + 4.0))
    thin(sp, (hx + 7.2, hy + 11.2), (hx + 3.4, hy + 13.2), dark(ELFHAT, 0.62), 0.35)                  # the fold where it flops over
    sp.union([sp.m_super(hx, hy + 5.0, 7.6, 1.4, 3.0)], tones((230, 50, 60)))
    sp.ell(tip[0] + 0.8, tip[1] - 0.4, 1.4, 1.4, tones(GOLD), gloss=1.0)
    sp.anchors.update(head=(hx, hy), mouth=(mx, my), eyes=(hx + 1.6, hy + 1.4))
    before = sp.m.copy()
    shN = Q(11.0, 40.0 + br)
    hn = hand_n if hand_n is not None else Q(14.0, 24.0)
    kN, eN = ik(shN, hn, 7.5, 7.0, -1.0)
    sp.cap(shN, kN, 2.8, 2.4, tones(SHIRT_F))
    sp.cap(kN, eN, 2.4, 2.2, tones(SHIRT_F))
    sp.ell(eN[0], eN[1] - 0.3, 2.2, 2.0, tones(SKIN_F))
    if prop_n: prop_n(sp, eN)
    sp.anchors['hand'] = eN
    _near_arm_outline(sp, before)


CAST = dict(ron=ron, linda=linda, kay=kay, tinsel=tinsel, chad=chad, fenwick=fenwick)
