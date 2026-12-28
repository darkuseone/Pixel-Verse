"""The set: Valera's living room on New Year's Eve (toy 3D). x right, y to the window, z up; floor on z = 0.
R = Room(); R.tree(M) moves the whole tree, R.snow(t) the snow behind the window, R.lights(t) the garlands."""
import math
import numpy as np
import bpy, bmesh
from PIL import Image, ImageDraw, ImageFont
from .core import *
from .cast import cached, cone_mesh
import paths as P

F1 = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W0, W1, Y0, Y1, HH = -2.5, 2.5, -2.7, 1.9, 2.75
RND = np.random.RandomState


def box(name, c, size, m, r=.015, parent=None, M=None, seg=3):
    me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts)
    if r: bmesh.ops.bevel(b, geom=b.edges[:], offset=min(r, min(size) * .49), segments=seg, profile=.5, affect='EDGES')
    b.to_mesh(me); b.free(); me.shade_smooth(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.matrix_local = T(*c) @ (M or Matrix()); return o


def plane(name, c, w, h, face, m, parent=None, tilt=0):
    """an upright picture w x h; face = the direction it looks to, degrees about z (0 = -y)"""
    V = np.array([[-w / 2, 0, -h / 2], [w / 2, 0, -h / 2], [w / 2, 0, h / 2], [-w / 2, 0, h / 2]], 'f4'); o = obj(name, V, np.array([[0, 1, 2, 3]], 'i4'), m, parent, uv=np.array([[0, 0], [1, 0], [1, 1], [0, 1]], 'f4'), smooth=False)
    o.matrix_local = T(*c) @ Rz(face * pi / 180) @ Ry(tilt * pi / 180); return o


def txt(w, h, bg, items, border=None):
    """items = [(text, size, colour, cx, cy)] in pixels -> an array"""
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    if border: d.rounded_rectangle((border[1], border[1], w - border[1], h - border[1]), 12, outline=border[0], width=border[1])
    for t, z, c, x, y in items: d.multiline_text((x, y), t, font=ImageFont.truetype(F1, z), fill=c, anchor='mm', align='center', spacing=4)
    return im


def arr(im): return np.asarray(im.convert('RGB'), 'f4') / 255
def pic(name, im, rough=.6, emit=0, **k): return mat(name, rough=rough, img=image(name, arr(im) if isinstance(im, Image.Image) else im), emit=emit, **k)


def parquet():
    n = 1024; k = 64; Y, X = np.mgrid[0:n, 0:n]; r = RND(2); L = 4; c = np.zeros((n, n, 3), 'f4'); H = np.ones((n, n), 'f4'); i, j = X // k, Y // k; s = (i - j) % (2 * L)
    hor = s < L; a = np.where(hor, i - s, i); b = np.where(hor, j, j - (2 * L - 1 - s)); T_ = r.uniform(0, 1, (256, 256)); t = T_[(a * 7 + b * 3) % 16 + (a // 16 % 1) * 16, (b * 5 + a) % 16]; u = np.where(hor, X - a * k, Y - b * k) / (L * k); v = np.where(hor, Y % k, X % k) / k
    base = np.array((.86, .5, .2)) * .82; gr = .5 + .5 * np.sin(v * 24 + 3 * np.sin(u * 5 + t * 40) + t * 60); c = base * (.78 + .42 * t[..., None]) * (.93 + .1 * gr[..., None]); e = np.minimum(np.minimum(v, 1 - v) * k, np.minimum(u, 1 - u) * L * k); H = ss(0, 4, e); return np.clip(c * (.45 + .55 * H[..., None]), 0, 1), H


def carpet(w=512, h=768):
    X, Y = np.meshgrid(np.abs(np.arange(w) - w / 2 + .5), np.abs(np.arange(h) - h / 2 + .5)); ex, ey = w / 2 - X, h / 2 - Y; e = np.minimum(ex, ey); c = np.ones((h, w, 3), 'f4') * (.78, .05, .09); C = lambda *a: np.array(a, 'f4')
    c[e < 78] = C(.10, .16, .42); m = (e < 70) & (((X // 18 + Y // 18) % 2) == 0); c[m] = C(.98, .72, .2); c[(e > 78) & (e < 88)] = C(1, .9, .7); c[e < 14] = C(.62, .03, .07); d = X / 130 + Y / 215
    for a, col in ((1, (.98, .72, .2)), (.9, (.09, .3, .5)), (.66, (1, .9, .72)), (.56, (.78, .05, .09)), (.32, (.98, .72, .2)), (.2, (.1, .16, .42))): c[d + .045 * np.sign(np.sin(X / 13) * np.sin(Y / 13)) < a] = C(*col)
    for x0, y0 in ((112, 215), (135, 90)): q = np.abs(X - x0) + np.abs(Y - y0); c[q < 34] = C(1, .9, .72); c[q < 24] = C(.1, .3, .5); c[q < 11] = C(.98, .72, .2)
    k = 4; return c[::1, ::1] * (.9 + .1 * (np.indices((h, w)).sum(0) % k < 2))[..., None]


class Room:
    def __init__(s):
        s.pq = parquet(); fl = mat('floor', rough=.28, img=image('floor', s.pq[0]), himg=image('floorh', s.pq[1], True), scale=(2.6, 2.4), coat=.35, hstr=.5, hdist=.004); Q = np.array([[0, 1, 2, 3]], 'i4'); uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], 'f4')
        obj('floor', np.array([[W0, Y0, 0], [W1, Y0, 0], [W1, Y1, 0], [W0, Y1, 0]], 'f4'), Q, fl, uv=uv); obj('ceil', np.array([[W0, Y0, HH], [W0, Y1, HH], [W1, Y1, HH], [W1, Y0, HH]], 'f4'), Q, mat('ceil', '#fff2dc', .9))
        n = 512; Y, X = np.mgrid[0:n, 0:n] / n; w = np.ones((n, n, 3), 'f4') * (.03, .62, .60); x, y = np.abs(((X * 2 + .5 * (np.floor(Y * 2) % 2)) % 1) - .5) * 2, np.abs((Y * 2 % 1) - .5) * 2; q = (x / .55) ** 1.3 + (y / .8) ** 1.6; pt = ((q < 1) & (q > .72)) | ((x / .2) ** 2 + (y / .42) ** 2 < 1) & ~((x / .1) ** 2 + (y / .26) ** 2 < 1) | (np.hypot(x - .72, y - .9) < .1); w[pt] = (.16, .76, .70); w[np.abs((X * 4) % 1 - .5) > .485] = (.08, .70, .66)
        wall = mat('wall', rough=.75, img=image('wall', w), himg=image('wallh', pt.astype('f4'), True), scale=(5, 3), hstr=.3, hdist=.003); s.wallm = wall; white = mat('white', '#ffffff', .6); s.white = white; wood = mat('wood', '#8a4a20', .35, bump=(9, .1, .01), coat=.4); s.wood = wood; g = mat('gold', '#ffc23a', .22, metal=.9)
        wx, ww, z0, z1 = -1.05, .72, .85, 2.2                                 # the window: centre x, half width, bottom, top
        for a, b, c, d in ((W0, wx - ww, 0, HH), (wx + ww, W1, 0, HH), (wx - ww, wx + ww, 0, z0), (wx - ww, wx + ww, z1, HH)): f = lambda x, z: ((x - W0) / 5, z / 3); obj('back', np.array([[a, Y1, c], [b, Y1, c], [b, Y1, d], [a, Y1, d]], 'f4'), Q, wall, uv=np.array([f(a, c), f(b, c), f(b, d), f(a, d)], 'f4'))
        for x, sg in ((W0, 1), (W1, -1)): obj('side', np.array([[x, Y0, 0], [x, Y1, 0], [x, Y1, HH], [x, Y0, HH]], 'f4'), Q, wall, uv=np.array([[0, 0], [.92, 0], [.92, .92], [0, .92]], 'f4'))
        obj('front', np.array([[W0, Y0, 0], [W1, Y0, 0], [W1, Y0, HH], [W0, Y0, HH]], 'f4'), Q, wall, uv=np.array([[0, 0], [1, 0], [1, .92], [0, .92]], 'f4'))
        for c, z in (((0, Y1 - .015, .06), (5, .03, .12)), ((W0 + .015, -.4, .06), (.03, 4.6, .12)), ((W1 - .015, -.4, .06), (.03, 4.6, .12)), ((0, Y0 + .015, .06), (5, .03, .12))): box('skirt', c, z, white, .008)
        s._window(wx, ww, z0, z1); s._things(); s._tree(); s._garlands()

    def _window(s, wx, ww, z0, z1, cur="#ffb400", tie="#e0182c"):
        n = (640, 640); im = Image.new('RGB', n, '#0d1a4a'); d = ImageDraw.Draw(im); r = RND(5)
        for y in range(640): d.line((0, y, 640, y), fill=(int(12 + y * .07), int(22 + y * .06), int(80 + y * .09)))
        d.ellipse((470, 60, 550, 140), fill='#fff3c0')
        for x, w, h in ((-10, 150, 330), (150, 120, 420), (285, 170, 290), (470, 190, 380)):
            d.rectangle((x, 640 - h, x + w, 640), fill=('#2b3a78', '#24306a', '#34468a', '#2a3772')[x % 4]); d.rectangle((x, 640 - h - 9, x + w, 640 - h), fill='#eef4ff')
            for i in range(x + 14, x + w - 22, 34):
                for j in range(640 - h + 18, 632, 40): d.rectangle((i, j, i + 20, j + 24), fill=('#ffd35a', '#ffb03a', '#1b2658', '#7fd8ff', '#ffe9a0', '#ff8a6a')[r.randint(6)] if r.uniform() < .72 else '#1b2658')
        plane('city', (wx, Y1 + .5, 1.55), 2.5, 2.3, 0, pic('city', im, 1, emit=1.5)); m = s.white; fr = Y1 - .01
        for c, z in (((wx, fr, z0), (2 * ww + .14, .1, .09)), ((wx, fr, z1), (2 * ww + .14, .1, .09)), ((wx - ww, fr, (z0 + z1) / 2), (.09, .094, z1 - z0)), ((wx + ww, fr, (z0 + z1) / 2), (.09, .094, z1 - z0)), ((wx + .12, fr, (z0 + z1) / 2), (.07, .08, z1 - z0)), ((wx, fr - .1, z0 - .05), (2 * ww + .3, .28, .05))): box('frame', c, z, m, .015)
        V, F = ball(.016, n=6, m=8); s.flk = [obj(f'flake{i}', V, F, mat('snowf', '#ffffff', emit=1.2)) for i in range(46)]; s.fp = r.uniform(0, 1, (46, 4)); s.win = (wx, ww, z0, z1)
        cm = mat("curt" + cur, cur, .7, sheen=.5, bump=(160, .2, .002))
        for q in (-1, 1):                                                     # curtains: a wavy sheet gathered by a band
            t = np.linspace(0, 1, 60); z = np.linspace(2.42, .06, 40); Tt, Z = np.meshgrid(t, z); k = 1 - .55 * np.exp(-((Z - 1.05) / .32) ** 2); X = q * (ww + .36 - Tt * .52 * k); Yc = Y1 - .13 + .04 * np.sin(Tt * 34) * (.6 + .4 * k)
            V = np.stack([wx + X, Yc, Z], -1).reshape(-1, 3); obj('curtain', V, grid_faces(40, 60, False), cm); box('tie', (wx + q * (ww + .25), Y1 - .15, 1.05), (.28, .14, .06), mat("tie" + tie, tie, .5), .03)
        V, F, _ = sweep([(wx - 1.2, Y1 - .13, 2.46), (wx, Y1 - .13, 2.46), (wx + 1.2, Y1 - .13, 2.46)], .022, 12); obj('rod', V, F, mat('gold', '#ffc23a', .22, metal=.9))
        box('radi', (wx, Y1 - .09, .42), (1.1, .06, .5), m, .02); [box('rib', (wx - .5 + i * .1, Y1 - .13, .42), (.055, .06, .46), m, .025) for i in range(11)]

    def _things(s):
        rug = pic('rug', carpet(), .9, sheen=.4, bump=(140, .5, .004)); V = np.array([[-1.5, -1.35, .018], [1.15, -1.35, .018], [1.15, .35, .018], [-1.5, .35, .018]], 'f4'); obj('rugo', V, np.array([[0, 1, 2, 3]], 'i4'), rug, uv=np.array([[0, 0], [0, 1], [1, 1], [1, 0]], 'f4')); box('ruge', (-.175, -.5, .008), (2.66, 1.71, .018), mat('ruge', '#a00d20', .9), .008)
        V, F, _, _ = merge([sweep([(x, y, .012), (x + q * .07, y + .008 * math.sin(i * 7), .008)], .007, 6)[:2] for q, x in ((-1, -1.5), (1, 1.15)) for i, y in enumerate(np.linspace(-1.33, .33, 60))]); obj('fringe', V, F, mat('fringe', '#ffe6b0', .9))
        plane('wallrug', (W0 + .02, -.35, 1.72), 1.75, 1.15, 90, mat('rug2', rough=.9, img=image('rug2', np.rot90(carpet()).copy()), sheen=.4))
        sm = mat('sofa', '#8e2bd0', .8, sheen=.5, bump=(120, .4, .004)); sx = W0 + .48; [box('sofa', c, z, sm, r, seg=5) for c, z, r in (((sx, -.35, .24), (.85, 1.9, .3), .08), ((sx + .06, -.79, .43), (.72, .86, .2), .09), ((sx + .06, .09, .43), (.72, .86, .2), .09), ((W0 + .16, -.35, .62), (.28, 1.9, .62), .12), ((sx, -1.36, .42), (.86, .24, .52), .1), ((sx, .66, .42), (.86, .24, .52), .1))]
        box('pil', (sx - .08, -1.02, .7), (.16, .42, .42), mat('pil', '#ff4f9a', .8, sheen=.5), .08, M=Ry(-.35) @ Rx(.2)); box('pil2', (sx - .08, .3, .7), (.16, .42, .42), mat('pil2', '#ffd21f', .8, sheen=.5), .08, M=Ry(-.35) @ Rx(-.15))
        w, g = s.wood, mat('gold', '#ffc23a', .22, metal=.9); X = W1 - .26; box('chest', (X, -.55, .42), (.5, 1.9, .72), w, .03); [box('drawer', (X - .255, y, .5), (.03, .56, .42), mat('wood2', '#a85e2a', .35, bump=(9, .1, .01), coat=.4), .02) for y in (-1.17, -.55, .07)]; [obj('knob', *ball(.024, (X - .285, y, .5)), g) for y in (-1.17, -.55, .07)]; [box('leg', (X, y, .04), (.4, .07, .08), w, .02) for y in (-1.4, .3)]
        box('tv', (X, -.6, 1.05), (.42, .78, .54), mat('tvb', '#d8432a', .35, coat=.6), .07, seg=5); sc = txt(400, 300, '#173a9a', [('С НОВЫМ', 58, '#ffffff', 200, 80), ('ГОДОМ!', 64, '#ffd21f', 200, 150), ('канал «ПЕРВЫЙ СНЕГ»', 24, '#bfe4ff', 200, 236)]); plane('scr', (X - .222, -.67, 1.06), .52, .4, -90, pic('scr', sc, .3, emit=1.3)); [obj('kn', *ball((.02, .034, .034), (X - .215, -.3, z)), g) for z in (1.14, 1.03)]
        [obj('ant', *cone_mesh((X, -.6, 1.3), (X, -.6 + q * .3, 1.75), .009), g) for q in (-1, 1)]; cal = txt(300, 400, '#ffffff', [('31', 190, '#e01828', 150, 215), ('ДЕКАБРЯ', 42, '#222222', 150, 335), ('ВЫХОДНОЙ*', 32, '#ffffff', 150, 44), ('*НЕ ДЛЯ КОТА', 24, '#777777', 150, 378)]); ImageDraw.Draw(cal).rectangle((0, 0, 300, 84), fill='#e01828'); ImageDraw.Draw(cal).text((150, 44), 'ВЫХОДНОЙ*', font=ImageFont.truetype(F1, 38), fill='#fff', anchor='mm'); plane('cal', (W1 - .012, .72, 1.6), .42, .56, -90, pic('cal', cal))
        box('fr1', (W1 - .02, -.6, 2.05), (.04, .72, .46), g, .012); po = txt(500, 310, '#2f7a3a', [('ДМБ-87', 104, '#ffd21f', 250, 105), ('ВАЛЕРА БЫЛ ТУТ', 42, '#ffffff', 250, 205), ('и там был', 26, '#cfe8c0', 250, 262)]); plane('dmb', (W1 - .045, -.6, 2.05), .64, .39, -90, pic('dmb', po))
        jar = [(.1, '#e23b3b'), (.35, '#ffb43a')]; [obj('mat', *merge([ball((.05, .05, .062), (X, y, .84)), ball(.036, (X, y, .915))])[:2], mat(f'm{i}', c, .25, coat=1)) for i, (y, c) in enumerate(jar)]
        # the front wall (behind the camera most of the time): a door, a light switch, an honorary certificate
        box('door', (-.9, Y0 + .02, 1.02), (.86, .05, 2.04), mat('door', '#f2e2c0', .45, coat=.3), .015); [box('dp', (-.9, Y0 + .05, z), (.6, .03, h), mat('door2', '#e2cc9c', .45), .02) for z, h in ((.55, .7), (1.45, .8))]; [box('dj', (-.9 + q * .48, Y0 + .03, 1.05), (.1, .08, 2.1), s.white, .02) for q in (-1, 1)]; box('djt', (-.9, Y0 + .03, 2.12), (1.06, .08, .1), s.white, .02); obj('dk', *ball((.035, .05, .035), (-.56, Y0 + .1, 1.0)), g)
        gr = txt(420, 560, '#fff6dc', [('ГРАМОТА', 66, '#c01020', 210, 100), ('награждается', 28, '#333', 210, 175), ('КОТ ДЕМБЕЛЬ', 44, '#1c3f8c', 210, 235), ('за 1-е место\nпо уронению\nёлок', 42, '#222', 210, 350), ('ЖЭК №13', 30, '#c01020', 210, 492)], ('#ffb400', 14)); box('fr2', (.45, Y0 + .02, 1.62), (.62, .04, .8), g, .012); plane('gram', (.45, Y0 + .045, 1.62), .54, .72, 180, pic('gram', gr))
        # stool with the salad and the champagne
        wd = mat('stool', '#ffcf6a', .45, coat=.3); x, y = -1.35, 1.0; box('st', (x, y, .47), (.42, .42, .05), wd, .02); [box('sl', (x + a * .15, y + b * .15, .22), (.05, .05, .46), wd, .012) for a in (-1, 1) for b in (-1, 1)]; pr = [(0, .001), (0, .05), (.02, .11), (.07, .15), (.1, .16), (.1, .15), (.06, .13)]; ph = np.linspace(0, 2 * pi, 33)
        V = np.concatenate([np.stack([x - .06 + r * np.cos(ph), y + r * np.sin(ph), 0 * ph + .497 + z], 1) for z, r in pr]); obj('bowl', V, grid_faces(len(pr), 33, False), mat('china', '#ffffff', .15, coat=1)); r = RND(1); obj('oliv', *merge([(*ball((.13, .13, .05), (x - .06, y, .585)), lin('#fff2c0'))] + [((lambda v: (v[0], v[1], lin(('#58c23a', '#ff8a2a', '#ffe9a8', '#ff9aa0')[i % 4])))(ball(.014, (x - .06 + .1 * q * math.cos(a), y + .1 * q * math.sin(a), .637 - .035 * q * q), 6, 8))) for i, (q, a) in enumerate(zip(r.uniform(0, 1, 60) ** .5, r.uniform(0, 6.3, 60)))])[:2], mat('oliv', 'Col', .5), col=None) if False else None
        parts = [(*ball((.13, .13, .05), (x - .06, y, .585)), lin('#fff2c0'))] + [(*ball(.015, (x - .06 + .1 * q * math.cos(a), y + .1 * q * math.sin(a), .632 - .03 * q * q), 6, 8), lin(('#58c23a', '#ff8a2a', '#ffe9a8', '#ff9aa0')[i % 4])) for i, (q, a) in enumerate(zip(r.uniform(0, 1, 60) ** .5, r.uniform(0, 6.3, 60)))]; V, F, c, _ = merge(parts); obj('oliv', V, F, mat('oliv', 'Col', .5), col=c)
        bp = [(0, .042), (.16, .042), (.2, .036), (.25, .016), (.3, .015), (.31, .019), (.34, .019), (.345, .004)]; V = np.concatenate([np.stack([x + .13 + r * np.cos(ph), y + .05 + r * np.sin(ph), 0 * ph + .497 + z], 1) for z, r in bp]); obj('bottle', V, grid_faces(len(bp), 33, False), mat('bottle', '#0d5c2a', .1, coat=1)); plane('lab', (x + .13, y + .006, .585), .07, .08, 0, pic('lab', txt(140, 160, '#fff8e0', [('СОВЕСТНОЕ', 21, '#c01020', 70, 60), ('шампанское', 17, '#222', 70, 90)])))

    def _tree(s):
        s.t = empty('tree'); s.t.location = s.T0 = (.95, 1.0, 0); r = RND(3); parts = [(*sweep([(0, 0, .25), (0, 0, 1.0), (0, 0, 1.95)], [.13, .1, .03], 12)[:2], lin('#5a3216'))]; G = [lin(c) for c in ('#0f7a34', '#17963f', '#0a5f2c', '#2cb04c')]; s.surf = []
        tiers = [(.42, .74, .5), (.74, .62, .44), (1.04, .5, .4), (1.32, .38, .35), (1.57, .26, .3), (1.76, .15, .22)]
        for ti, (z, R, L) in enumerate(tiers):
            for row in range(3):
                n = int(30 * (R / .74) ** .75) + 5
                for i in range(n):
                    a = 2 * pi * (i + .5 * row) / n + r.uniform(-.06, .06); d = np.array((math.cos(a), math.sin(a), 0)); rr = R * (.42 + .02 * row); p = d * rr * .55 + (0, 0, z + L * (.42 + .2 * row)); dr = d * (R - rr * .5) + (0, 0, -L * (.55 - .06 * row)); V, F = lock(p, dr, (0, 0, 1) + d * .4, np.linalg.norm(dr) * r.uniform(.9, 1.08) * (1 - .1 * row), .05 + .025 * R, .16, .5, n=8, m=7); q = np.linspace(0, 1, 8).repeat(9)[:len(V)]
                    parts.append((V, F, G[r.randint(4)] * (.55 + .75 * q[:, None])))
        V, F, c, _ = merge(parts); obj('t_leaf', V, F, mat('leaf', 'Col', .5, coat=.15, bump=(60, .25, .004)), s.t, col=c); g = mat('gold', '#ffc23a', .22, metal=.9); cols = ('#ff2030', '#ffc400', '#1e8cff', '#ff3fa0', '#ff7a00', '#9a3cff'); k = 0
        for ti, (z, R, L) in enumerate(tiers[:5]):
            n = (9, 8, 6, 5, 3)[ti]
            for i in range(n):
                a = 2 * pi * (i + .37 * ti) / n; rr = R * .97; q = .062 - .005 * ti; p = np.array((math.cos(a) * rr, math.sin(a) * rr, z - .04)); o = obj(f't_ball{k}', *ball(q, p), mat(f'ball{k % 6}', cols[k % 6], .12, coat=1, metal=.25), s.t); obj('t_cap', *ball((.018, .018, .02), p + (0, 0, q)), g, s.t); k += 1
        a = np.linspace(0, 11.5 * pi, 420); u = np.linspace(0, 1, 420); z = .5 + 1.4 * u; R = (.76 * (1 - u) + .1) * (.96 + .03 * np.sin(a * 6)); C = np.stack([np.cos(a) * R, np.sin(a) * R, z + .02 * np.sin(a * 6)], 1); V, F, _ = sweep(C, .013, 6); b = [ball(.02, c, 7, 9) for c in C[::3]]; V, F, _, _ = merge([(V, F)] + b); obj('t_tins', V, F, g, s.t)
        s.bulb = []; C2 = np.stack([np.cos(a + 2) * (R + .02), np.sin(a + 2) * (R + .02), z + .1], 1)
        for i in range(4): V, F, _, _ = merge([ball(.021, c, 8, 10) for c in C2[i * 3::12]]); m = mat(f'bulb{i}', ('#ff5030', '#ffe040', '#40ff70', '#50b8ff')[i], .4, emit=5); obj(f't_bulb{i}', V, F, m, s.t); s.bulb.append(m)
        a = np.linspace(0, 2 * pi, 11)[:-1]; rr = np.where(np.arange(10) % 2 == 0, .15, .068); f = np.stack([rr * np.sin(a), 0 * a, rr * np.cos(a)], 1); V = np.concatenate([[[0, -.05, 0], [0, .05, 0]], f]).astype('f4'); F = np.array([[0, 2 + i, 2 + (i + 1) % 10] for i in range(10)] + [[1, 2 + (i + 1) % 10, 2 + i] for i in range(10)], 'i4'); o = obj('t_star', V, F, mat('star', '#ffcf30', .25, metal=.5, emit=.7), s.t, smooth=False); o.matrix_local = T(0, 0, 2.08)
        ph = np.linspace(0, 2 * pi, 41); pr = [(0, .16), (.3, .2), (.31, .215), (.33, .215), (.33, .195), (.27, .19), (.27, 0)]; V = np.concatenate([np.stack([r * np.cos(ph), r * np.sin(ph), 0 * ph + z], 1) for z, r in pr]); obj('t_buck', V, grid_faces(len(pr), 41, False), mat('buck', '#e02020', .3, coat=.8), s.t); fi = txt(300, 110, '#e02020', [('ПОЖАРНОЕ', 48, '#ffffff', 150, 38), ('(взял на время)', 27, '#ffe0a0', 150, 84)]); o = plane('t_fire', (0, -.196, .16), .26, .1, 0, pic('fire', fi), s.t, 0); o.matrix_local = T(-.03, -.2, .17) @ Rx(-.12)
        # presents (they stay), a warning sign and the "border"
        cs = [((.35, .62, .11), (.26, .24, .22), '#ff3fa0', '#ffe040', .3), ((1.55, .55, .15), (.32, .3, .3), '#1e8cff', '#ffffff', -.25), ((1.42, .2, .08), (.24, .2, .16), '#ffd21f', '#e01828', .5)]
        for (x, y, z), (w, d, h), a, b, q in cs:
            M = Rz(q); box('gift', (x, y, z), (w, d, h), mat('g' + a, a, .35, coat=.5), .015, M=M); mb = mat('g' + b, b, .35, coat=.5); box('rb', (x, y, z), (w * .18, d + .008, h + .008), mb, .01, M=M); box('rb', (x, y, z), (w + .008, d * .18, h + .008), mb, .01, M=M)
            for e in (-1, 1): o = obj('bow', *ball((.055, .025, .035), (e * .05, 0, .02)), mb); o.matrix_local = T(x, y, z + h / 2) @ M @ Ry(-e * .5)
        sg = txt(560, 400, '#ffe14a', [('КОТУ', 92, '#e01020', 280, 78), ('НЕ ПОДХОДИТЬ', 58, '#111', 280, 170), ('ближе 2 метров', 46, '#111', 280, 246), ('Валера', 38, '#1c3f8c', 420, 332)], ('#e01020', 14)); s.sign = empty('sign'); s.sign.location = (-.12, .78, 0); box('sgp', (0, .02, .2), (.03, .03, .42), s.wood, .008, s.sign); box('sgb', (0, .0, .52), (.47, .025, .34), s.wood, .01, s.sign); box('sgf', (0, .02, .015), (.26, .16, .03), s.wood, .01, s.sign); plane('sgt', (0, -.015, .52), .45, .32, 0, pic('sg', sg), s.sign)

    def _garlands(s):
        for A, B, d in (((W0, Y1 - .06, 2.62), (W1, Y1 - .06, 2.62), .16), ((W1 - .06, Y1, 2.62), (W1 - .06, Y0, 2.62), .16), ((W0 + .06, Y1, 2.62), (W0 + .06, Y0, 2.62), .16), ((W0, Y0 + .06, 2.62), (W1, Y0 + .06, 2.62), .16)):
            t = np.linspace(0, 1, 121); C = np.array(A) + t[:, None] * (np.array(B) - A); C[:, 2] -= d * np.abs(np.sin(t * 4 * pi)); V, F, _ = sweep(C, .007, 6); obj('wire', V, F, mat('wire', '#1a5a2a', .5))
            for i in range(4): V, F, _, _ = merge([ball((.026, .026, .038), c - (0, 0, .04), 8, 10) for c in C[3 + i * 5::20]]); obj('wb', V, F, s.bulb[i])
        L = 'С НОВЫМ ГОДОМ!'; cols = ('#e01828', '#ff9a00', '#1e8cff', '#1fa040', '#c02ad0')
        for i, ch in enumerate(L):
            if ch == ' ': continue
            x = .26 + i * .16; z = 2.4 - .07 * math.sin(i / 13 * pi); plane('fl', (x, Y1 - .03, z), .145, .184, 0, pic(f'let{ch}{i % 5}', txt(120, 152, cols[i % 5], [(ch, 104, '#ffffff', 60, 74)]), .7), tilt=(-1) ** i * 4)

    def snow(s, t):
        wx, ww, z0, z1 = s.win
        for o, (a, b, c, d) in zip(s.flk, s.fp): o.location = (wx - 1 + 2 * a + .08 * math.sin(t * (1 + d) + 9 * c), Y1 + .1 + .3 * b, z1 + .15 - ((c + t * (.22 + .16 * d)) % 1) * 1.7); q = .7 + d * .8; o.scale = (q, q, q)

    def lights(s, t, k=1.0):
        for i, m in enumerate(s.bulb): b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value = k * (7.5 if int(t * 3.2 + i) % 4 in (0, 2) else 1.6)

    def light(s, k=1.0):
        L = [area((-.7, -1.7, 2.62), (0, .2, .5), 1.7, 92 * k, '#ffe2bc'), area((1.7, -1.9, 2.3), (.2, .2, .9), 1.0, 34 * k, '#ffb48a'), area((-1.05, 1.75, 1.9), (-.2, -.6, .4), 1.2, 34 * k, '#5a8cff', 1.2),
             point((.95, .15, 1.35), 6 * k, '#ffc060', .3), point((-1.9, 1.2, 1.9), 9 * k, '#ff70c0', .25), point((2.1, 1.3, 1.2), 8 * k, '#ff9a40', .2)]; s.lamps = [(o, o.data.energy) for o in L]

    def mood(s, k=0.0):
        """0 = the cosy room, 1 = doom: the ceiling light sinks, the window and a red glow stay"""
        for i, (o, e) in enumerate(s.lamps): o.data.energy = e * (1 - k * (.86, .8, -.3, .9, -1.2, .6)[i])
        s.lamps[4][0].data.color = lin('#ff70c0') * (1 - k) + lin('#ff1a10') * k; bpy.data.worlds['W'].node_tree.nodes['Background'].inputs[1].default_value = .42 * (1 - .75 * k)
