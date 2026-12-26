"""«Валера и кот 3D» — shared kit for the 3D sketches (06.12.2026): heroes of the S01 folk rig as billboards in an r3d world.
    K = Kit3D(EPI, T0, faces={'valera': [('hook', 0, 'panic'), ...]})
    sp = K.valera(t, pos, pose, flip=False)            # also zina/lyuba/raisa/gena/semenych/cat/nina/tamara
    big = K.shot(scene, cam, t, sprites, dof=.., focus=.., whip=..)
Rules learnt on «Лифт застрял?!» (owner 02–03.12.2026):
  * heroes are baked on a 720×1280 canvas (nothing gets cut by a straight edge); hero = 1.75 m;
  * a hand that touches a 3D thing is aimed through the camera (hand_to / r3d.aim);
  * a hero standing on a floor/roof never uses cut_y; eps 0.7 when the floor is in front of the feet;
  * real proportions: rooms and props in real metres; the camera keeps the whole set readable, close-ups via fov, not by
    shoving the lens into the hero;
  * the camera never stands still: r3d.cine (curved crane/orbit paths, handheld, Dutch angle), dolly_zoom on the twist, dof, whip."""
import math
import numpy as np
import stage as ST
import scene as SC
import r3d as R
import atmos as A
from props import folk as F
from props import folkgena as G
from props import folkmates as FM
from props import mimic as M
from props import vikfest as VF
import os as _os
if _os.environ.get('PV_GL'):                     # three.js world (engine/gl3d.py, owner 19.12.2026)
    import gl3d as _gl; _gl.enable()

BW, BH = 720, 1420                 # 1420: Gena's hard hat fits (owner 12.12: «half a head» = the hat cut by the canvas)
UNIT = 42.0
FEET = (360.0, 1340.0)
PPM = UNIT * 25 / 1.75
_GRID = None


def _cam(flip=False, k=1.0):
    return ST.ACam(1000.0, 1000.0, FEET[0], FEET[1], UNIT * k, flip)


def bake(fn):
    """fn(CH, cam) draws a folk-rig hero → RGBA billboard dict (img, anchor, ppm)"""
    global _GRID
    if _GRID is None:
        yy, xx = [a.astype(np.float32) + 0.5 for a in np.mgrid[0:BH, 0:BW]]
        _GRID = (xx, yy)
    ST.set_px(1)
    SC.W, SC.H = BW, BH; SC.XX, SC.YY = _GRID
    F.RIM[0] = RIM
    try:
        CH = ST.Chars(); fn(CH)
        img = np.zeros((BH, BW, 4), np.uint8); img[..., :3] = CH.col; img[..., 3] = CH.m * 255
    finally:
        ST.set_px(1); F.RIM[0] = 0.0
    return dict(img=img, anchor=FEET, ppm=PPM)


RIM = 0.0          # comic ink inside the figure (units), see folk.RIM; week-2 episodes call comic()
MID = 0.0          # billboard reference height (m); week-2 episodes set V.MID = 0.85 (scale by the body's middle, see r3d.draw_sprite)


def comic(rim=0.1, ring=5, outline=2):
    """the comic-ink look (owner 12.12.2026): black contours inside the heroes, a boiling black ring round every billboard,
    2-px silhouettes in the world"""
    global RIM
    RIM = rim; R.RING = ring; R.OUTLINE_W = outline


def hand_to(c2, pos, world, pose, key='n', flip=False, mid=None):
    """a pose whose near ('n') or far ('f') hand lands on a 3D point as seen through camera c2"""
    dx, dy = R.aim(c2, dict(pos=pos, ppm=PPM, mid=MID if mid is None else mid), world)
    P = dict(F.VPOSE[pose] if isinstance(pose, str) else pose)
    P[key] = ((-dx if flip else dx), dy)
    return P


def dist(cam, p):
    return float(np.linalg.norm(np.array(p, np.float32) - cam.pos))


def whip_in(u, d=0.14):
    return max(0.0, 1 - u / d) if u < d else 0.0


class Kit3D:
    def __init__(s, epi, T0, faces=None):
        s.epi, s.T0 = epi, T0
        s.faces = {k: M.Face([(T0[n] + dt if isinstance(n, str) else n, e) for n, dt, e in tr], (F.VX,), seed=i + 2)
                   for i, (k, tr) in enumerate((faces or {}).items())}

    def mouth(s, who, t, k=1.7): return M.mouth(s.epi.talk, who, t, k)

    def _place(s, sp, pos, t=None, m=0.0, cut_y=None, eps=None):
        sp['pos'] = (pos[0], pos[1] + (M.bob(t, m) * 0.004 if t is not None else 0.0), pos[2])
        sp.setdefault('mid', MID)
        if cut_y is not None: sp['cut_y'] = cut_y
        if eps is not None: sp['eps'] = eps
        return sp

    # ------------------------------------------------------------ heroes
    def valera(s, t, pos, pose='stand', flip=False, base=(0.6, 0.0), outfit='home', cut_y=None, eps=None, expr=None, **kw):
        m = s.mouth('valera', t)
        FC = s.faces.get('valera')
        if expr is None and FC is not None:
            E = FC.speak(t, m); E['blink'] = 1.0 if FC.blink(t) else 0.0; lk = FC.look(t, base)
        else:
            E = dict(F.VX[expr or 'normal']); lk = base
        P = F.VPOSE[pose] if isinstance(pose, str) else pose
        kw.setdefault('hat', 'ushanka')
        sp = bake(lambda CH: F.valera(CH, _cam(flip), P, t, m, E, outfit, look=lk, body='s3' if outfit == 'home' else None, **kw))
        return s._place(sp, pos, t, m, cut_y, eps)

    def granny(s, t, pos, who='zina', expr='smug', look=0.4, flip=False, pose='stand', voice=None, **kw):
        m = s.mouth(voice or who, t, 2.0)
        sp = bake(lambda CH: F.babushka(CH, _cam(flip), t, who, pose, m, expr, look=look, **kw))
        return s._place(sp, pos)

    def zina(s, t, pos, expr='smug', look=0.4, flip=False, **kw): return s.granny(t, pos, 'zina', expr, look, flip, **kw)

    def lyuba(s, t, pos, expr='normal', look=0.4, flip=False, **kw): return s.granny(t, pos, 'lyuba', expr, look, flip, **kw)

    def raisa(s, t, pos, expr='smug', look=0.4, flip=False, **kw): return s.granny(t, pos, 'raisa', expr, look, flip, voice='raisa', **kw)

    def gena(s, t, pos, pose=None, flip=False, expr='happy', **kw):
        P = pose or F.VPOSE['stand']
        sp = bake(lambda CH: G.gena(CH, _cam(flip), P, t, s.mouth('gena', t), expr, **kw))
        return s._place(sp, pos)

    def semenych(s, t, pos, pose=None, flip=False, expr='normal', **kw):
        P = pose or F.VPOSE['stand']
        sp = bake(lambda CH: FM.semenych(CH, _cam(flip), P, t, s.mouth('semenych', t), expr, **kw))
        return s._place(sp, pos)

    def kolyan(s, t, pos, pose=None, flip=False, expr='normal', **kw):
        P = pose or F.VPOSE['stand']
        sp = bake(lambda CH: FM.kolyan(CH, _cam(flip), P, t, 0.0, expr, **kw))
        return s._place(sp, pos)

    def cat(s, t, pos, pose='sit', lid=None, expr='deadpan', **kw):
        m = s.mouth('cat', t, 2.0)
        l = lid if lid is not None else (1.0 if (t % 4.3) < 0.1 else max(0.25, 0.55 - 0.25 * m))
        sp = bake(lambda CH: F.cat(CH, _cam(False, 0.42), t=t, pose=pose, mouth=m, lid=l, expr=expr, **kw))
        if MID: sp['mid'] = 0.2
        return s._place(sp, pos)

    def nina(s, t, pos, expr='smug', look=0.4, flip=False, outfit='cardi', **kw):
        """Nina's rig is an upper body at a desk/bath line: pos = the desk-line point"""
        sp = bake(lambda CH: F.nina(CH, _cam(flip), t, s.mouth('nina', t), expr, bath=False, outfit=outfit, look=look, **kw))
        return s._place(sp, pos)

    def tamara(s, t, pos, expr='bored', flip=False, gum=0.0, **kw):
        sp = bake(lambda CH: F.tamara(CH, _cam(flip), t, s.mouth('tamara', t), expr, gum, **kw))
        return s._place(sp, pos)

    # ------------------------------------------------------------ frame
    def shot(s, scene, cam, t, sprites, dyn=(), bokeh=4, warm=0.08, focus=None, dof=0.0, whip=0.0, dust=True, sat=1.25, extra=None,
             flicker=0.0):
        R.BOIL = int(round(t * 30)) // 4                             # the ink «boils» at 7.5 drawings a second
        c2 = R.scaled(cam)
        spr = sprites(c2) if callable(sprites) else sprites
        big, zb, _ = R.render_hi(scene, cam, spr, dyn=dyn)
        if dof and focus: R.dof(big, zb, focus, dof)
        if flicker and (int(t * 17) % 7 == 0): big[:] = (big * (1 - flicker)).astype(np.uint8)
        if extra: extra(big, zb, c2)
        if dust: A.motes(big, t, n=30, col=(255, 236, 190), seed=3, px=4, a=0.5)
        VF.festive(big, t, bokeh=bokeh, motes=0, sat=sat, con=1.08, warm=warm)
        if whip: R.whip(big, whip)
        return big


def project(c2, p):
    """screen point (1080×1920 px) of a world point"""
    P = c2.project(c2.view(np.array([p], np.float32)))[0]
    return float(P[0]), float(P[1])


def night(k=0.42, glow=None, glow_col=(255, 214, 140), glow_r=26.0, tint=(0.85, 0.9, 1.25)):
    """`extra` for Kit3D.shot: the whole frame (heroes too — billboards are unlit) drops to a cold dim; optional warm glow spots
    at world points `glow` (a list) — a peephole, a lantern"""
    def ex(big, zb, c2):
        f = big.astype(np.float32) * (np.array(tint, np.float32) * k)
        if glow:
            H, W = big.shape[:2]; yy, xx = np.ogrid[:H, :W]
            for p in glow:
                x, y = project(c2, p)
                g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * glow_r ** 2))[..., None]
                f += g * np.array(glow_col, np.float32)
        big[:] = np.clip(f, 0, 255).astype(np.uint8)
    return ex


def beam(big, x, y, t, w=120.0, col=(255, 246, 200), a=0.55):
    """a heavenly light shaft from the top of the frame down to (x, y) px, gently pulsing"""
    H, W = big.shape[:2]
    yy, xx = np.ogrid[:H, :W]
    yn = np.clip(yy / max(1.0, y), 0, 1.2)
    half = w * (1.6 - 0.6 * yn)
    m = np.exp(-((xx - x) / half) ** 2) * (yy < y + 40) * (a * (0.85 + 0.15 * math.sin(t * 5)))
    f = big.astype(np.float32)
    f += m[..., None] * (np.array(col, np.float32) - f) * 0.8
    big[:] = np.clip(f, 0, 255).astype(np.uint8)


def tilt(sp, ang, rest=220.0, center=0.5):
    """lay a baked standing hero over: rotate the billboard by `ang` degrees (+ = head to screen-right, 90 = lying) around its body
    centre; the new anchor is `rest` px below the body centre (rotated), so pos = the surface he lies on (a bunk, the floor)."""
    from PIL import Image
    img = Image.fromarray(sp['img'])
    ax, ay = sp['anchor']
    hgt = UNIT * 25
    cx, cy = ax, ay - hgt * center                                   # body centre in the bake
    rot = img.rotate(-ang, resample=Image.NEAREST, expand=True)
    W0, H0 = img.size; W1, H1 = rot.size
    a = math.radians(ang)
    # where the centre lands in the expanded image: PIL expands around the image centre
    ox, oy = cx - W0 / 2, cy - H0 / 2
    nx = ox * math.cos(a) - oy * math.sin(a) + W1 / 2
    ny = ox * math.sin(a) + oy * math.cos(a) + H1 / 2
    w = min(1.0, abs(math.sin(a)))
    sp = dict(sp); sp['img'] = np.ascontiguousarray(np.array(rot))
    sp['anchor'] = (nx, ny + rest * w + (hgt * center) * (1 - w))
    return sp
