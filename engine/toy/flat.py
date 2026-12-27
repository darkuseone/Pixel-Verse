"""More rooms of Valera's flat (toy 3D), each stands in the same place (x -2.5..2.5, y -2.7..1.9, z up): keep one visible.
b = Bedroom(); k = Kitchen(); b.show(True); k.show(False); every set: .show(on) .mood(k) .lights(t) .snow(t) + its own props.
Bedroom: bed along y, pillow at y = 1.1, mattress top z = .5; b.cover('lie' | 'sit' | 'cat') lays the blanket over whoever is there.
Kitchen: free floor in the middle; Bowl() = the cat's bowl with a hole in the food (.heap(hole))."""
import math
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont
from .core import *
from .cast import cone_mesh
from .room import Room, box, plane, pic, parquet, carpet, W0, W1, Y0, Y1, HH, F1, RND

Q4 = np.array([[0, 1, 2, 3]], 'i4'); UV4 = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], 'f4')


def txt(w, h, bg, items, border=None):
    """like room.txt, but every line shrinks until it fits inside the sign"""
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); pad = (border[1] * 2 if border else 0) + w * .035
    if border: d.rounded_rectangle((border[1], border[1], w - border[1], h - border[1]), 12, outline=border[0], width=border[1])
    for t, z, c, x, y in items:
        room = 2 * (min(x, w - x) - pad)
        while ImageFont.truetype(F1, z).getlength(t) > room: z -= 1
        d.text((x, y), t, font=ImageFont.truetype(F1, z), fill=c, anchor='mm')
    return im


def lathe(name, prof, m, parent=None, n=40):
    ph = np.linspace(0, 2 * pi, n + 1); V = np.concatenate([np.stack([r * np.cos(ph), r * np.sin(ph), 0 * ph + z], 1) for z, r in prof]); return obj(name, V, grid_faces(len(prof), n + 1, False), m, parent)


def wallpaper(a, b, c, kind):
    """a = ground, b = pattern, c = stripe (sRGB 0..1)"""
    n = 512; Y, X = np.mgrid[0:n, 0:n] / n; w = np.ones((n, n, 3), 'f4') * a; h = np.zeros((n, n), 'f4')
    if kind == 'stars':
        u, v = (X * 4 + .5 * (np.floor(Y * 4) % 2)) % 1 - .5, (Y * 4) % 1 - .5; r = np.hypot(u, v); an = np.arctan2(u, v); pt = r < .13 + .07 * np.cos(an * 5); w[pt] = b; h[pt] = 1; q = np.hypot((u + .5) % 1 - .5, v) < .035; w[q] = c
    else:
        k = np.abs((X * 8) % 1 - .5); w[k < .25] = b; w[np.abs(k - .25) < .02] = c
    return w, h


class Set(Room):
    NAME, FLOOR, WALL = 'set', None, None; SKIRT = (((0, Y1 - .015, .06), (5, .03, .12)),)

    def __init__(s):
        old = set(bpy.data.objects); s.pq = parquet(); s.white = mat('white', '#ffffff', .6); s.wood = mat('wood', '#8a4a20', .35, bump=(9, .1, .01), coat=.4); s.gold = mat('gold', '#ffc23a', .22, metal=.9); s._shell(); s.build(); s._bulbs(); s.light(); s.objs = [o for o in bpy.data.objects if o not in old]; s.vis = True

    def show(s, on):
        if on != s.vis:
            s.vis = on
            for o in s.objs: o.hide_render = not on

    def _shell(s):
        nm = s.NAME; w, h = wallpaper(*s.WALL); wall = mat('wall_' + nm, rough=.8, img=image('wall_' + nm, w), himg=image('wallh_' + nm, h, True), scale=(5, 3), hstr=.3, hdist=.003); fl = s.floor()
        obj('floor', np.array([[W0, Y0, 0], [W1, Y0, 0], [W1, Y1, 0], [W0, Y1, 0]], 'f4'), Q4, fl, uv=UV4); obj('ceil', np.array([[W0, Y0, HH], [W0, Y1, HH], [W1, Y1, HH], [W1, Y0, HH]], 'f4'), Q4, mat('ceil', '#fff2dc', .9))
        wx, ww, z0, z1 = s.WIN; f = lambda x, z: ((x - W0) / 5, z / 3)
        for a, b, c, d in ((W0, wx - ww, 0, HH), (wx + ww, W1, 0, HH), (wx - ww, wx + ww, 0, z0), (wx - ww, wx + ww, z1, HH)): obj('back', np.array([[a, Y1, c], [b, Y1, c], [b, Y1, d], [a, Y1, d]], 'f4'), Q4, wall, uv=np.array([f(a, c), f(b, c), f(b, d), f(a, d)], 'f4'))
        for x in (W0, W1): obj('side', np.array([[x, Y0, 0], [x, Y1, 0], [x, Y1, HH], [x, Y0, HH]], 'f4'), Q4, wall, uv=np.array([[0, 0], [.92, 0], [.92, .92], [0, .92]], 'f4'))
        obj('front', np.array([[W0, Y0, 0], [W1, Y0, 0], [W1, Y0, HH], [W0, Y0, HH]], 'f4'), Q4, wall, uv=np.array([[0, 0], [1, 0], [1, .92], [0, .92]], 'f4'))
        for c, z in (*s.SKIRT, ((W0 + .015, -.4, .06), (.03, 4.6, .12)), ((W1 - .015, -.4, .06), (.03, 4.6, .12)), ((0, Y0 + .015, .06), (5, .03, .12))): box('skirt', c, z, s.white, .008)
        s._window(wx, ww, z0, z1, *s.CUR)

    def floor(s): return mat('floor_' + s.NAME, rough=.3, img=image('floor', s.pq[0]), himg=image('floorh', s.pq[1], True), scale=(2.6, 2.4), coat=.35, hstr=.5, hdist=.004)

    def _bulbs(s, z=2.62, runs=None):
        s.bulb = [mat(f'bulb_{s.NAME}{i}', ('#ff5030', '#ffe040', '#40ff70', '#50b8ff')[i], .4, emit=5) for i in range(4)]
        for A, B, d in runs or (((W0, Y1 - .06, z), (W1, Y1 - .06, z), .16), ((W0, Y0 + .06, z), (W1, Y0 + .06, z), .16), ((W1 - .06, Y1, z), (W1 - .06, Y0, z), .16), ((W0 + .06, Y1, z), (W0 + .06, Y0, z), .16)):
            t = np.linspace(0, 1, 121); C = np.array(A) + t[:, None] * (np.array(B) - A); C[:, 2] -= d * np.abs(np.sin(t * 4 * pi)); V, F, _ = sweep(C, .007, 6); obj('wire', V, F, mat('wire', '#1a5a2a', .5))
            for i in range(4): V, F, _, _ = merge([ball((.026, .026, .038), c - (0, 0, .04), 8, 10) for c in C[3 + i * 5::20]]); obj('wb', V, F, s.bulb[i])

    def door(s, x):
        box('door', (x, Y0 + .02, 1.02), (.86, .05, 2.04), mat('door', '#f2e2c0', .45, coat=.3), .015); [box('dp', (x, Y0 + .05, z), (.6, .03, h), mat('door2', '#e2cc9c', .45), .02) for z, h in ((.55, .7), (1.45, .8))]; [box('dj', (x + q * .48, Y0 + .03, 1.05), (.1, .08, 2.1), s.white, .02) for q in (-1, 1)]; box('djt', (x, Y0 + .03, 2.12), (1.06, .08, .1), s.white, .02); obj('dk', *ball((.035, .05, .035), (x + .34, Y0 + .1, 1.0)), s.gold)

    def sign(s, name, c, w, h, face, im, frame=None, emit=0, tilt=0):
        """a picture on a wall; frame = a material of the frame"""
        a = math.radians(face); nx = np.array((math.sin(a), -math.cos(a), 0))
        if frame: o = box(name + 'f', c, (w + .06, .03, h + .06), frame, .01); o.matrix_local = T(*c) @ Rz(a) @ Ry(math.radians(tilt))
        plane(name, np.array(c) + nx * .019, w, h, face, pic(name, im, .55, emit), tilt=tilt)

    def clock(s, c, face, h, m, r=.2):
        """a round wall clock that shows h:m"""
        im = Image.new('RGB', (420, 420), '#fffdf2'); d = ImageDraw.Draw(im)
        for i in range(60): a = i * pi / 30; q = 176 if i % 5 else 162; d.line([(210 + q * math.sin(a), 210 - q * math.cos(a)), (210 + 190 * math.sin(a), 210 - 190 * math.cos(a))], fill='#111', width=3 if i % 5 else 8)
        for i in range(1, 13): a = i * pi / 6; d.text((210 + 132 * math.sin(a), 210 - 132 * math.cos(a)), str(i), font=ImageFont.truetype(F1, 42), fill='#111', anchor='mm')
        for a, L, w, col in (((h % 12 + m / 60) * pi / 6, 88, 17, '#111'), (m * pi / 30, 138, 11, '#111'), (.4, 150, 4, '#e01020')): d.line([(210 - 22 * math.sin(a), 210 + 22 * math.cos(a)), (210 + L * math.sin(a), 210 - L * math.cos(a))], fill=col, width=w)
        d.ellipse((196, 196, 224, 224), fill='#e01020'); a = math.radians(face); nm = f'clock{h}_{m}'
        t = np.linspace(0, 2 * pi, 49); V = np.concatenate([[[0, 0, 0]], np.stack([r * np.sin(t), 0 * t, r * np.cos(t)], 1)]); F = np.array([[0, i + 1, i + 2] for i in range(48)], 'i4')[:, ::-1]; uv = np.stack([.5 + V[:, 0] / r * .5, .5 + V[:, 2] / r * .5], 1); M = T(*c) @ Rz(a)
        o = obj(nm, V, F, pic(nm, im, .3, .25), uv=uv, smooth=False); o.matrix_local = M; V, F, _ = sweep(np.stack([r * 1.04 * np.sin(t), 0 * t, r * 1.04 * np.cos(t)], 1), r * .13, 12, cap=False); o = obj(nm + 'r', V, F, mat('clockr', '#e0182c', .25, coat=1)); o.matrix_local = M; return o

    def mood(s, k=0.0): [setattr(o.data, 'energy', e * (1 - k * w)) for (o, e), w in zip(s.lamps, s.DARK)]; bpy.data.worlds['W'].node_tree.nodes['Background'].inputs[1].default_value = s.AMB * (1 - .72 * k)
    def _lamps(s, *L): s.lamps = [(o, o.data.energy) for o in L]


# ================================================================ the bedroom, 5 o'clock in the morning
class Bedroom(Set):
    NAME, WALL, WIN, CUR = 'bed', ((.36, .44, .86), (1.0, .86, .35), (.75, .82, 1.0), 'stars'), (-1.55, .5, .95, 2.15), ('#ff5a8a', '#ffd21f'); AMB = .5; DARK = (.93, .95, -.5, 1, .8, .97)

    def build(s):
        w = s.wood; mt = mat('mattr', rough=.85, img=image('mattr', np.where((np.indices((64, 64))[1] // 8 % 2 == 0)[..., None], (1., 1., 1.), (.45, .68, .95)).astype('f4')), scale=(6, 6)); bx = 0.0
        box('bedb', (bx, .53, .22), (1.5, 2.14, .2), w, .03); box('mat', (bx, .53, .39), (1.42, 2.06, .22), mt, .07, seg=5); box('head', (bx, 1.66, .55), (1.56, .09, 1.0), w, .05, seg=5); box('foot', (bx, -.56, .36), (1.56, .08, .62), w, .05, seg=5); [obj('bk', *ball(.055, (bx + q * .75, y, z)), s.gold) for q in (-1, 1) for y, z in ((1.66, 1.1), (-.56, .72))]
        V, F, _, _ = merge([ball(.011, (bx + x, 1.608, .75 + z)) for x in np.linspace(-.6, .6, 9) for z in (0, .22)]); obj('studs', V, F, s.gold)
        V, F = clay(lambda Q: rbox(Q * (1, 1, 1 + .5 * np.abs(Q[:, :1]).repeat(1, 1)[:, 0].mean()) , (0, 0, 0), (.42, .25, .1), .1), (-.46, -.3, -.14), (.46, .3, .14), .012); V = V.copy(); V[:, 2] -= .055 * np.exp(-((V[:, 0] / .2) ** 2 + (V[:, 1] / .17) ** 2)) * (V[:, 2] > 0); s.pil = obj('pillow', V, F, mat('pillow', '#ffffff', .85, sheen=.4, bump=(30, .1, .004))); s.pil.location = (bx, 1.3, .59)
        s._blankets()
        # above the bed: the wall rug; right: night table, lamp; left: window
        plane('wrug', (.35, Y1 - .02, 1.83), 1.7, 1.05, 0, mat('rug2', rough=.9, img=image('rug2', np.rot90(carpet()).copy()), sheen=.4)); x, y = 1.12, 1.45
        box('ntab', (x, y, .28), (.46, .42, .5), mat('wood2', '#a85e2a', .35, bump=(9, .1, .01), coat=.4), .03); box('ndr', (x, y - .215, .36), (.38, .02, .2), w, .01); obj('nk', *ball(.02, (x, y - .235, .36)), s.gold)
        lathe('lb', [(0, .0), (0, .09), (.02, .09), (.04, .03), (.16, .025), (.2, .05), (.24, .02), (.3, .015)], s.gold).location = (x + .08, y + .05, .53); s.shade = mat('shade', '#ffb43a', .8, emit=1.6); lathe('ls', [(.24, .17), (.42, .1)], s.shade).location = (x + .08, y + .05, .53); s.lpos = (x + .08, y + .05, .84)
        o = lathe('glass', [(0, .001), (0, .032), (.1, .036), (.1, .03), (.012, .027), (.012, 0)], mat('glass', '#bfe8ff', .05, coat=1)); o.location = (x - .13, y - .1, .53)
        box('bmat', (1.45, .1, .01), (.95, 1.5, .02), mat('bmat', '#ff7a1a', .9, sheen=.4, bump=(140, .5, .004)), .008); box('ward', (2.2, .1, 1.05), (.56, 1.3, 2.1), w, .03); [box('wd', (1.91, y, 1.08), (.03, .6, 1.9), mat('wood2'), .02) for y in (-.22, .42)]; [obj('wk', *ball(.025, (1.88, y, 1.05)), s.gold) for y in (.05, .15)]
        s.sign('wsg', (1.893, .42, 1.55), .42, .3, -90, txt(420, 300, '#fff6dc', [('ШКАФ', 66, '#c01020', 210, 62), ('тут парадка', 40, '#111', 210, 140), ('и колбаса', 40, '#111', 210, 196), ('КОТУ НЕ ЧИТАТЬ', 32, '#c01020', 210, 256)], ('#c01020', 8)))
        # the front wall — the background of the cat on the chest
        s.door(1.35); s.clock((.02, Y0 + .04, 2.08), 180, 5, 0, .23); og = mat('orfr', '#ff7a1a', .4, coat=.4)
        s.sign('rasp', (-.95, Y0 + .02, 1.55), .86, 1.1, 180, txt(620, 790, '#fffbe8', [('РАСПОРЯДОК ДНЯ', 58, '#c01020', 310, 70), ('05:00  ПОДЪЁМ (кот)', 42, '#111', 310, 180), ('05:01  ПОДЪЁМ (Валера)', 42, '#111', 310, 260), ('05:05  КОРМЁЖКА', 42, '#111', 310, 340), ('05:06  СОН (кот)', 42, '#111', 310, 420), ('05:07  СТРАДАНИЯ', 42, '#111', 310, 500), ('(Валера)', 42, '#111', 310, 556), ('утверждаю:', 30, '#555', 170, 680), ('КОТ ДЕМБЕЛЬ', 44, '#1c3f8c', 400, 690)], ('#c01020', 12)), og)
        s.sign('kal', (.62, Y0 + .02, 1.28), .36, .48, 180, txt(300, 400, '#ffffff', [('1', 220, '#e01828', 150, 212), ('ЯНВАРЯ', 48, '#222', 150, 340), ('СПАТЬ!', 46, '#ffffff', 150, 44)], ('#e01828', 8)), s.gold)
        # the left wall: a portrait and a bookshelf with jars
        s.sign('port', (W0 + .02, .0, 1.75), .66, .84, 90, txt(400, 510, '#2f7a3a', [('ДМБ-87', 86, '#ffd21f', 200, 80), ('★', 210, '#e01828', 200, 235), ('ВАЛЕРА', 60, '#fff', 200, 390), ('ещё с волосами', 32, '#cfe8c0', 200, 450)]), s.gold); box('shelf', (W0 + .15, -1.35, 1.35), (.28, 1.0, .04), w, .01)
        for i, (c, h) in enumerate((('#7a1020', .2), ('#3a8a2a', .24), ('#e0a020', .18), ('#c02a1a', .22))): lathe(f'jar{i}', [(0, .001), (0, .07), (h - .03, .07), (h, .05), (h + .012, .05)], mat('jar' + c, c, .12, coat=1)).location = (W0 + .15, -1.7 + i * .23, 1.37); lathe(f'jl{i}', [(0, .055), (.025, .055), (.025, 0)], s.gold).location = (W0 + .15, -1.7 + i * .23, 1.37 + h)
        s.sign('jsg', (W0 + .3, -1.35, 1.3), .5, .09, 90, txt(500, 90, '#ffd21f', [('НЗ. НЕ ТРОГАТЬ', 48, '#111', 250, 45)]))
        # boots by the bed
        bm = mat('boot', '#15151a', .15, coat=1); [obj('boot', *clay(lambda Q: U(cone(Q, (0, 0, .07), (0, .01, .36), .066, .08), ell(Q, (0, -.09, .05), (.066, .13, .052)), .04), (-.12, -.26, -.02), (.12, .12, .46), .012), bm).__setattr__('location', (bx - 1.05 - q * .2, .35, .02)) for q in (0, 1)]

    def _blankets(s):
        im = np.ones((256, 256, 3), 'f4') * (.93, .16, .22); Y, X = np.mgrid[0:256, 0:256]; a, b = X % 64, Y % 64; im[(a < 22)] = (.10, .30, .74); im[(b < 22)] = im[(b < 22)] * .5 + np.array((.10, .30, .74)) * .5; im[((a - 40) % 64 < 5) | ((b - 40) % 64 < 5)] = (1, .86, .3); m = mat('plaid', rough=.9, img=image('plaid', im), scale=(3.2, 4.4), sheen=.4, bump=(170, .4, .003)); fold = mat('fold', '#fff7ea', .85, sheen=.3); s.cov = {}
        for k, top in (('lie', .62), ('sit', .3), ('cat', .96)):
            nx, ny = 73, 81; u = np.linspace(-1, 1, nx); v = np.linspace(-.5, top, ny); X, Y = np.meshgrid(u, v); x = X * .80; over = np.clip(np.abs(x) - .70, 0, 1); q = (Y + .5) / (top + .5); g = lambda w, p=2: np.exp(-(np.abs(x) / w) ** p)
            z = .515 + .012 * np.sin(x * 21 + 3 * Y) * np.sin(Y * 17) + .008 * np.sin(Y * 31 + x * 9)
            if k == 'lie': z += np.interp(Y, [-.5, -.3, -.12, .05, .2, .42, .62], [0, .04, .27, .33, .46, .56, .52]) * np.where(Y < .1, np.maximum(g(.27, 3), 0), g(.33, 3))
            elif k == 'sit': z += np.interp(Y, [-.5, -.38, -.2, -.05, .15, .3], [0, .1, .25, .26, .28, .27]) * np.maximum(np.exp(-((np.abs(x) - .14) / .13) ** 2), .75 * g(.2, 4))
            else: z += np.interp(Y, [-.5, .0, .15, .3, .5, .65, .8, .96], [0, .0, .08, .17, .28, .34, .37, .35]) * g(.27, 3)
            dn = np.clip((np.abs(X) - .86) / .14, 0, 1); x = np.sign(X) * np.minimum(np.abs(x), .70 + .055 * np.sin(np.clip(dn, 0, 1) * pi / 2)); z = z - dn ** 1.3 * .30; x = x + np.sign(X) * dn * .02 * np.sin(Y * 23)
            V = np.stack([x, Y, z], -1).reshape(-1, 3); uv = np.stack([X * .5 + .5, (Y + .5) / 1.2], -1).reshape(-1, 2); a = obj('cov_' + k, V, grid_faces(ny, nx, False), m, uv=uv); md = a.modifiers.new('t', 'SOLIDIFY'); md.thickness = .03; md.offset = 1
            j = ny - 1; C = np.stack([x[j], Y[j], z[j] + .026], 1); f = obj('fold_' + k, *sweep(C, .036, 12, flat=.8)[:2], fold); s.cov[k] = (a, f)

    def cover(s, k):
        for n, L in s.cov.items():
            for o in L: o.hide_render = n != k or not s.vis

    def light(s, k=1.0):
        k *= 1.3; s._lamps(area((-.5, -1.5, 2.6), (0, .4, .6), 1.7, 96 * k, '#efe8ff'), area((1.6, -1.6, 2.2), (.1, .5, .8), 1.0, 46 * k, '#ffc89a'), area((-1.55, 1.7, 1.9), (-.1, .0, .5), 1.0, 46 * k, '#5a8cff', 1.2), point(s.lpos, 10 * k, '#ffa040', .12), point((-1.9, -1.2, 1.9), 9 * k, '#8a70ff', .25), point((.2, 1.2, 2.3), 16 * k, '#ffd0a0', .3))

    def lamp(s, on): next(n for n in s.shade.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = 1.6 if on else .02


# ================================================================ the kitchen
class Kitchen(Set):
    NAME, WALL, WIN, CUR = 'kit', ((1.0, .80, .30), (1.0, .88, .50), (.98, .55, .20), 'stripes'), (-1.35, .62, 1.0, 2.15), ('#e0302a', '#ffffff'); AMB = .45; DARK = (.8, .8, .2, .9, .8, .6)

    def floor(s):
        n = 512; Y, X = np.mgrid[0:n, 0:n]; c = np.where((((X // 128) + (Y // 128)) % 2 == 0)[..., None], (.98, .95, .86), (.10, .55, .56)).astype('f4'); e = np.minimum(np.minimum(X % 128, 127 - X % 128), np.minimum(Y % 128, 127 - Y % 128)); c = c * (.55 + .45 * ss(0, 4, e))[..., None]; return mat('floor_kit', rough=.22, img=image('floor_kit', c), scale=(3.4, 3.1), coat=.5)

    def build(s):
        tq, w = mat('cab', '#12a5a0', .35, coat=.5), s.wood; dr = mat('cab2', '#25c4b8', .35, coat=.5); top = mat('top', '#f4e6c8', .3, coat=.4); st = mat('steel', '#c8ced6', .25, metal=.9); x0, x1 = -.45, 1.25
        # tiles, counter, wall cupboards
        n = 512; Y, X = np.mgrid[0:n, 0:n]; e = np.minimum(np.minimum(X % 64, 63 - X % 64), np.minimum(Y % 64, 63 - Y % 64)); t = np.where((((X // 64) * 3 + (Y // 64) * 5) % 7 == 0)[..., None], (.98, .52, .22), (.96, .98, 1.)) * (.7 + .3 * ss(0, 4, e))[..., None]; plane('tiles', (.6, Y1 - .012, 1.2), 2.6, .66, 0, mat('tiles', rough=.12, img=image('tiles', t), scale=(3.0, .76), coat=1))
        box('counter', ((x0 + x1) / 2, 1.6, .42), (x1 - x0, .56, .78), tq, .02); box('ctop', ((x0 + x1) / 2, 1.58, .84), (x1 - x0 + .04, .62, .05), top, .015); [(box('cd', (x0 + .285 + i * .565, 1.315, .42), (.52, .03, .66), dr, .02), box('ch', (x0 + .285 + i * .565, 1.29, .68), (.2, .03, .03), s.gold, .012)) for i in range(3)]
        for i in range(3): box('up', (x0 + .285 + i * .565, 1.73, 1.88), (.55, .32, .62), tq, .02); box('ud', (x0 + .285 + i * .565, 1.56, 1.88), (.5, .03, .56), dr, .02); box('uh', (x0 + .285 + i * .565, 1.54, 1.66), (.18, .03, .03), s.gold, .012)
        s.sign('sahar', (x0 + .285, 1.53, 1.92), .4, .2, 0, txt(400, 200, '#ffffff', [('САХАР', 70, '#1c3f8c', 200, 60), ('(тут соль)', 46, '#c01020', 200, 142)])); s.sign('sgush', (x0 + .285 + 1.13, 1.53, 1.92), .4, .26, 0, txt(400, 260, '#ffd21f', [('СГУЩЁНКА', 58, '#111', 200, 60), ('под охраной', 42, '#111', 200, 130), ('КОТА', 66, '#c01020', 200, 202)]))
        # a kettle, a sink of dishes, jars
        kt = mat('kettle', '#e0182c', .15, coat=1); lathe('kettle', [(0, .001), (0, .12), (.03, .135), (.1, .13), (.17, .08), (.19, .03), (.215, .02), (.23, .0)], kt).location = (.05, 1.55, .865); V, F, _ = sweep(curve([(-.11, 0, .1), (-.18, 0, .13), (-.22, 0, .2)], 10), np.linspace(.028, .016, 10), 10); obj('spout', V, F, kt).location = (.05, 1.55, .865); V, F, _ = sweep(curve([(-.09, 0, .17), (-.05, 0, .28), (.05, 0, .28), (.09, 0, .17)], 14), .012, 8); obj('khan', V, F, mat('blk', '#15151a', .3)).location = (.05, 1.55, .865)
        r = RND(4)
        for i in range(6): lathe(f'plate{i}', [(0, .001), (0, .07), (.018, .13), (.024, .13), (.008, .07), (.008, 0)], mat('china', '#ffffff', .15, coat=1)).matrix_local = T(.62 + r.uniform(-.015, .015), 1.55, .868 + i * .024) @ Rx(r.uniform(-.05, .05)) @ Ry(r.uniform(-.05, .05))
        for i, c in enumerate(('#7a1020', '#3a8a2a', '#e0a020')): h = .2; lathe(f'kj{i}', [(0, .001), (0, .065), (h - .03, .065), (h, .045)], mat('jar' + c, c, .12, coat=1)).location = (.92 + i * .14, 1.68, .865); lathe(f'kl{i}', [(0, .05), (.025, .05), (.025, 0)], s.gold).location = (.92 + i * .14, 1.68, .865 + h)
        # the fridge with magnets and orders
        fx, fy = 1.83, 1.45; fr = mat('fridge', '#fff8ee', .2, coat=.9); box('fr', (fx, fy, .95), (.82, .76, 1.86), fr, .09, seg=6); box('frs', (fx, fy - .375, 1.32), (.8, .02, .02), mat('blk'), .004); [box('frh', (fx - .32, fy - .41, z), (.04, .05, h), st, .015) for z, h in ((1.55, .3), (1.0, .5))]
        fc = lambda nm, x, z, w_, h_, im, tl=0: s.sign(nm, (fx + x, fy - .376, z), w_, h_, 0, im, tilt=tl)
        fc('nar', .05, .92, .46, .5, txt(460, 500, '#fffbe8', [('НАРЯД', 72, '#c01020', 230, 60), ('по кухне:', 40, '#111', 230, 122), ('ПН  Валера', 42, '#111', 230, 196), ('ВТ  Валера', 42, '#111', 230, 254), ('СР  Валера', 42, '#111', 230, 312), ('КОТ  контроль', 42, '#1c3f8c', 230, 384), ('подпись: лапа', 30, '#555', 230, 448)], ('#1c3f8c', 8)), -3); fc('mag1', -.1, 1.58, .2, .15, txt(200, 150, '#1e8cff', [('АНАПА', 46, '#fff', 100, 52), ('без кота', 32, '#ffe11a', 100, 104)]), 6); fc('mag2', .2, 1.56, .22, .15, txt(220, 150, '#ff3fa0', [('ХУДЕЕМ', 42, '#fff', 110, 50), ('с марта', 36, '#fff', 110, 102)]), -5)
        # the table with what is left of the New Year
        tx, ty = -1.72, .25; im = np.ones((256, 256, 3), 'f4') * (.98, .98, .95); Y, X = np.mgrid[0:256, 0:256]; im[(X // 32 + Y // 32) % 2 == 0] = (.90, .20, .22); box('tab', (tx, ty, .72), (1.0, 1.4, .05), mat('cloth', rough=.35, img=image('cloth', im), scale=(3, 4), coat=.4) if False else mat('clothr', '#e23a34', .4, coat=.4), .02); plane_top(tx, ty, .7465, .98, 1.38, mat('cloth', rough=.35, img=image('cloth', im), scale=(3, 4), coat=.4)); [box('tl', (tx + a * .42, ty + b * .6, .35), (.06, .06, .7), w, .015) for a in (-1, 1) for b in (-1, 1)]
        for i, (a, b) in enumerate(((.25, -.35), (.36, -.22), (.18, -.2))): obj(f'mand{i}', *ball((.05, .05, .044), (tx + a, ty + b, .79)), mat('mand', '#ff8a14', .4, bump=(120, .2, .002)))
        bp = [(0, .0), (0, .042), (.16, .042), (.2, .036), (.25, .016), (.3, .015), (.31, .019), (.34, .019), (.345, .0)]; lathe('btl', bp, mat('bottle', '#0d5c2a', .1, coat=1)).location = (tx + .1, ty + .2, .747); o = lathe('btl2', bp, mat('bottle')); o.matrix_local = T(tx + .32, ty + .5, .79) @ Rz(.6) @ Rx(-pi / 2); pp = lathe('bowl2', [(0, .05), (.02, .11), (.07, .15), (.1, .16), (.1, .15), (.03, .1), (.03, 0)], mat('china')); pp.location = (tx - .1, ty - .15, .747)
        # the front wall and the side walls: the canteen signs
        s.door(-1.2); og = mat('orfr', '#ff7a1a', .4, coat=.4)
        s.sign('stol', (.75, Y0 + .02, 1.75), 1.3, .62, 180, txt(780, 370, '#1c3f8c', [('СТОЛОВАЯ № 1', 88, '#ffd21f', 390, 82), ('кот — вне очереди', 52, '#fff', 390, 186), ('Валера — в порядке очереди', 40, '#fff', 390, 254), ('за котом', 40, '#fff', 390, 312)]), og)
        s.clock((-.12, Y0 + .04, 2.15), 180, 5, 2, .19); s.sign('norm', (W0 + .02, -1.2, 1.55), .9, .62, 90, txt(640, 440, '#fffbe8', [('НОРМА КОТУ', 78, '#c01020', 320, 70), ('по уставу: 2 раза', 48, '#111', 320, 180), ('по факту: 14 раз', 48, '#111', 320, 254), ('по мнению кота: 0', 48, '#1c3f8c', 320, 340)], ('#c01020', 10)), s.gold)
        s.sign('mol', (W1 - .02, -.35, 1.65), .8, .56, -90, txt(560, 390, '#e01828', [('КТО НЕ ЕСТ —', 62, '#fff', 280, 110), ('ТОТ НЕ КОТ', 76, '#ffe11a', 280, 220), ('ГОСТ 13-13', 34, '#fff', 280, 320)]), s.gold)
        # the bag of food
        bg = mat('bagm', '#8e2bd0', .4, coat=.3); V, F = clay(lambda Q: rbox(Q * np.stack([1 + 0 * Q[:, 0], 1 + .9 * np.clip(Q[:, 2] - .3, 0, 1), 1 + 0 * Q[:, 0]], 1), (0, 0, .33), (.24, .13, .33), .05) - .012 * np.sin(Q[:, 2] * 26 + Q[:, 0] * 11), (-.3, -.2, -.02), (.3, .2, .72), .014); s.bag = obj('bag', V, F, bg); s.bag.matrix_local = T(1.42, .72, 0) @ Rz(-.25); plane('bagl', (0, -.153, .36), .4, .46, 0, pic('bagl', txt(400, 460, '#ffd21f', [('КОТОПАЁК', 66, '#c01020', 200, 70), ('со вкусом', 40, '#111', 200, 150), ('ДЕФИЦИТА', 60, '#1c3f8c', 200, 210), ('25 кг', 80, '#111', 200, 310), ('хватит до обеда', 38, '#c01020', 200, 400)], ('#c01020', 12))), s.bag)
        box('mat2', (.34, -.42, .006), (1.05, .72, .012), mat('mat2', '#c01828', .85, sheen=.4, bump=(140, .5, .004)), .005); plane_top(.34, -.42, .0125, .95, .62, pic('matt', txt(950, 620, '#c01828', [('ПУНКТ ПРИЁМА', 92, '#ffd21f', 475, 445), ('ПИЩИ', 120, '#ffd21f', 475, 550)], ('#ffd21f', 14))))

    def light(s, k=1.0):
        s._lamps(area((-.4, -1.6, 2.6), (.2, .1, .4), 1.7, 84 * k, '#ffe9cc'), area((1.8, -1.9, 2.2), (.3, .0, .6), 1.0, 34 * k, '#ffb890'), area((-1.35, 1.7, 1.9), (0, -.4, .3), 1.0, 30 * k, '#5a8cff', 1.2), point((.4, 1.15, 1.5), 8 * k, '#ffd080', .2), point((-1.9, -.9, 1.9), 8 * k, '#ff9a60', .25), point((2.1, -1.0, 1.3), 7 * k, '#40e0d0', .2))


def plane_top(x, y, z, w, h, m, parent=None): return obj('ptop', np.array([[x - w / 2, y - h / 2, z], [x + w / 2, y - h / 2, z], [x + w / 2, y + h / 2, z], [x - w / 2, y + h / 2, z]], 'f4'), Q4, m, parent, uv=UV4, smooth=False)


# ================================================================ the cat's bowl
class Bowl:
    """.root moves it; .heap(True) = a mountain of food with a tiny hole down to the word ДНО, .heap(False) = shaken level; .fly(t) pellets jump, t in s"""
    R = .23; HOLE = (-.045, -.085)

    def __init__(s, name='ДЕМБЕЛЬ'):
        old = set(bpy.data.objects); s.root = empty('bowl'); R = s.R; stl = mat('steel', '#c8ced6', .25, metal=.9); lathe('bw', [(0, 0), (0, R + .035), (.02, R + .04), (.105, R + .005), (.115, R - .005), (.105, R - .02), (.03, R - .035), (.012, R - .05), (.012, 0)], mat('bowlm', '#1e8cff', .2, coat=1), s.root, 56)
        im = txt(1400, 110, '#1e8cff', [(name + '   ★   ' + name + '   ★   ', 84, '#ffffff', 700, 55)]); t = np.linspace(0, 2 * pi, 57); V = np.concatenate([np.stack([(r + .0025) * np.sin(t), -(r + .0025) * np.cos(t), 0 * t + z], 1) for z, r in ((.024, R + .0385), (.1, R + .0075))]); uv = np.concatenate([np.stack([t / 2 / pi * 2, 0 * t + k], 1) for k in (0, 1)]); obj('bwt', V, grid_faces(2, 57, False), pic('bwt', im, .25), s.root, uv=uv)
        dn = plane_top(s.HOLE[0], s.HOLE[1], .0135, .15, .098, pic('dno', txt(230, 150, '#ffffff', [('ДНО', 88, '#e01020', 115, 75)]), .3, emit=.35), s.root); s.h = []; fm = mat('kib', 'Col', .6, bump=(90, .3, .004)); rg = RND(6); cs = [lin(c) for c in ('#b0622a', '#c97a34', '#8a4518', '#e0a04a')]
        for hole in (True, False):
            g = lambda x, y: .085 + (.105 if hole else .03) * np.clip(1 - (np.hypot(x, y) / (R * .98)) ** 2, 0, 1)
            n = 60; a = np.linspace(-R, R, n); X, Y = np.meshgrid(a, a); d = np.hypot(X - s.HOLE[0], Y - s.HOLE[1]); Z = g(X, Y) - .012
            if hole: Z = np.where(d < .092, .013, Z)
            ok = (np.hypot(X, Y) < R * .97).ravel(); F = grid_faces(n, n, False); F = F[ok[F].all(1)]; F = F[~((d.ravel()[F] < .095).any(1))] if hole else F; prt = [(np.stack([X, Y, Z], -1).reshape(-1, 3).astype('f4'), F, lin('#6a3412'))]
            if hole: ph = np.linspace(0, 2 * pi, 33); V = np.concatenate([np.stack([s.HOLE[0] + r * np.cos(ph), s.HOLE[1] + r * np.sin(ph), np.minimum(z, g(s.HOLE[0] + r * np.cos(ph), s.HOLE[1] + r * np.sin(ph)) - .008)], 1) for z, r in ((.0128, .084), (.05, .088), (.2, .1))]); prt.append((V.astype('f4'), grid_faces(3, 33, False), lin('#7a3e16')))
            P0 = []; k = 0
            while len(P0) < (330 if hole else 300) and k < 9000:
                k += 1; x, y = rg.uniform(-R, R, 2)
                if np.hypot(x, y) > R * .93 or (hole and np.hypot(x - s.HOLE[0], y - s.HOLE[1]) < .1) or any((x - p[0]) ** 2 + (y - p[1]) ** 2 < .021 ** 2 for p in P0): continue
                P0.append((x, y, float(g(x, y))))
            if hole: P0 += [(s.HOLE[0] + .092 * math.cos(q), s.HOLE[1] + .092 * math.sin(q), z) for z in (.075, .1, .125) for q in np.linspace(0, 6.28, 18)[:-1] + z * 40]
            for i, p in enumerate(P0): prt.append(s.pel(p, rg, cs[i % 4]))
            V, F, c, _ = merge(prt); s.h.append(obj('kib%d' % hole, V, F, fm, s.root, col=c))
        s.free = [(obj(f'pel{i}', *s.pel((0, 0, 0), rg, cs[i % 4])[:2], mat('pel%d' % (i % 4), ('#b0622a', '#c97a34', '#8a4518', '#e0a04a')[i % 4], .6)), rg.uniform(-1, 1, 3), rg.uniform(.6, 1.0)) for i in range(16)]; s.objs = [o for o in bpy.data.objects if o not in old]; s.on = True; s.full = True; s.heap(True)

    @staticmethod
    def pel(p, r, c):
        """a tiny fish-shaped pillow"""
        V, F = ball((.019, .013, .009), n=7, m=10); M = np.array((Rz(r.uniform(0, 6.3)) @ Rx(r.uniform(-.5, .5)) @ Ry(r.uniform(-.5, .5))).to_3x3()); return (V @ M.T + np.array(p)).astype('f4'), F, c

    def heap(s, hole): s.full = hole; s._v()
    def show(s, on): s.on = on; s._v()

    def _v(s):
        for o in s.objs: o.hide_render = not s.on
        s.h[0].hide_render, s.h[1].hide_render = not (s.on and s.full), not (s.on and not s.full)

    def fly(s, t):
        """pellets jump out of the bowl; None = none"""
        W = s.root.matrix_world
        for i, (o, d, v) in enumerate(s.free):
            if t is None: o.location = (0, 0, -5); continue
            q = (t * (1.5 + .3 * d[2]) + i * .137) % 1; o.matrix_world = W @ T(d[0] * .16 * (1 + .5 * q), d[1] * .16 * (1 + .5 * q), .14 + .85 * v * q * (1 - q)) @ Rz(d[2] * 9 * q) @ Rx(d[0] * 12 * q)
