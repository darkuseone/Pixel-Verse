"""More of the toy world (27.12.2026): Hall (a front door on a hinge, a blizzard behind it), Mouse Zina, and props:
PetBed, Carton, Receipt, Robot (vacuum), Carrier, Pilotka (the cat's cap), Frost / Fluff (on Valera), Flakes, Puff, Phone, Sausage, Mustard.
Every prop has .root (move it with .put(M)) and .show(on)."""
import math
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont
from .core import *
from .cast import Eye, Toy, cached, head_meshes, ik, fur, cone_mesh, D
from .flat import Set, txt, lathe, plane_top, Q4, UV4
from .room import box, plane, pic, W0, W1, Y0, Y1, HH, F1, RND

GOLD = lambda: mat('gold', '#ffc23a', .22, metal=.9)


class Prop:
    def __init__(s, *a):
        old = set(bpy.data.objects); s.root = empty(type(s).__name__); s.vis = True; s.build(*a); s.objs = [o for o in bpy.data.objects if o not in old]
    def show(s, on=True):
        if on != s.vis:
            s.vis = on
            for o in s.objs: o.hide_render = not on
        return s
    def put(s, M): s.root.matrix_world = M; return s


# ================================================================ the hall
class Hall(Set):
    """door leaf: .leaf(deg) on the hinge (0 = shut, 100 = wide open into the room) or .leaf(M=matrix) torn off; doorway x -.5..+.5 in the back wall y = 1.9; outside = +y"""
    NAME, WALL, WIN, CUR = 'hall', ((.40, .70, .30), (.52, .80, .36), (1., .93, .55), 'stripes'), (0., .5, .0, 2.05), (); AMB = .45; DARK = (.8, .8, .2, .8, .8, .8); SKIRT = (((-1.54, Y1 - .015, .06), (1.92, .03, .12)), ((1.54, Y1 - .015, .06), (1.92, .03, .12)))

    def _window(s, wx, ww, z0, z1):
        n = (900, 560); im = Image.new('RGB', n, '#16245e'); d = ImageDraw.Draw(im); r = RND(8)
        for y in range(560): d.line((0, y, 900, y), fill=(int(18 + y * .10), int(32 + y * .13), int(96 + y * .16)))
        for x, w, h in ((-20, 210, 330), (200, 170, 250), (600, 160, 270), (740, 200, 360)):
            d.rectangle((x, 470 - h, x + w, 480), fill=('#2b3a78', '#34468a', '#24306a')[x % 3]); d.rectangle((x - 6, 460 - h, x + w + 6, 474 - h), fill='#eef4ff')
            for i in range(x + 16, x + w - 24, 40):
                for j in range(470 - h + 22, 440, 46): d.rectangle((i, j, i + 22, j + 28), fill=('#ffd35a', '#ffb03a', '#1b2658', '#ffe9a0')[r.randint(4)])
        d.rectangle((446, 150, 454, 500), fill='#222a44'); d.ellipse((405, 105, 495, 195), fill='#ffe7a0'); d.ellipse((425, 125, 475, 175), fill='#fffbe8')
        for x in range(-40, 900, 90): d.ellipse((x, 440 + r.randint(30), x + 170, 640), fill='#dfeaff')
        plane('yard', (0, Y1 + 4.2, 1.35), 9, 5.6, 0, pic('yard', im, 1, emit=1.0)); sn = mat('snowg', '#f2f7ff', .8, bump=(14, .3, .02)); obj('ground', np.array([[-4.5, Y1 + .06, -.03], [4.5, Y1 + .06, -.03], [4.5, Y1 + 4.2, -.03], [-4.5, Y1 + 4.2, -.03]], 'f4'), Q4, sn)
        [obj('drift', *ball((.8 + .3 * (i % 2), .5, .3 + .1 * (i % 3)), (x, y, -.05)), sn) for i, (x, y) in enumerate(((-1.5, Y1 + .9), (1.6, Y1 + .8), (-.9, Y1 + 2.2), (1.1, Y1 + 2.4)))]
        m = s.white; [box('jamb', (q * (ww + .05), Y1 - .01, 1.05), (.11, .16, 2.12), m, .02) for q in (-1, 1)]; box('jambt', (0, Y1 - .01, 2.1), (1.2, .154, .11), m, .02); box('sill', (0, Y1 + .02, .012), (1.0, .14, .03), s.wood, .01)
        V, F = ball(.013, n=6, m=8); s.flk = [obj(f'hf{i}', V, F, mat('snowf', '#ffffff', emit=1.2)) for i in range(90)]; s.fp = r.uniform(0, 1, (90, 5)); s.win = (wx, ww, z0, z1)
        # the leaf: quilted leatherette with gold studs, like in every stairwell
        s.lf = empty('leaf'); lm = mat('derm', '#a3202e', .35, coat=.4); qs = lambda Q: rbox(Q, (.5, 0, 1.015), (.49, .02, 1.01), .012); uu, vv = np.meshgrid(np.linspace(0, 1, 97), np.linspace(0, 1, 193)); X, Z = .02 + .96 * uu, .02 + 1.99 * vv; a, b = X / .24, Z / .24; pf = .5 + .25 * (np.cos(2 * pi * (a + b) * .5) + np.cos(2 * pi * (a - b) * .5)); k = np.minimum.reduce([X / .06, (1 - X) / .06, Z / .06, (2.03 - Z) / .06, X * 0 + 1]).clip(0, 1); st = [(i * .24 + (.12 if j % 2 else 0), j * .12) for j in range(1, 17) for i in range(0, 5) if .05 < i * .24 + (.12 if j % 2 else 0) < .97]
        for q in (-1, 1): V = np.stack([X, q * (.018 + .03 * pf * k), Z], -1).reshape(-1, 3); F = grid_faces(193, 97, False); obj('leafq', V, F if q > 0 else F[:, ::-1], lm, s.lf); o = obj('studs', *merge([ball(.012, (x, q * .026, z), 7, 9) for x, z in st])[:2], GOLD(), s.lf)
        box('leafe', (.5, 0, 1.015), (.985, .035, 2.02), s.wood, .006, s.lf)
        for q in (-1, 1): obj('hnd', *sweep(curve([(.90, q * .03, 1.0), (.90, q * .085, 1.0), (.80, q * .09, 1.0)], 10), .016, 10)[:2], GOLD(), s.lf); obj('hndp', *ball((.035, .012, .08), (.90, q * .045, .99)), GOLD(), s.lf)
        o = plane('num', (.5, .056, 1.62), .2, .14, 180, pic('num13', txt(200, 140, '#ffd21f', [('13', 104, '#111', 100, 70)], ('#111', 5)), .3), s.lf); o = plane('uhod', (.5, -.056, 1.60), .52, .24, 0, pic('uhod', txt(520, 240, '#ffffff', [('УХОДЯ —', 74, '#c01020', 260, 74), ('УХОДИ', 92, '#1c3f8c', 260, 166)], ('#c01020', 8)), .5), s.lf); s.leaf(0)

    def leaf(s, a=0, M=None): s.lf.matrix_world = M if M is not None else T(-.5, Y1 - .035, 0) @ Rz(-a * D)

    def build(s):
        w, g = s.wood, GOLD(); og = mat('orfr', '#ff7a1a', .4, coat=.4)
        # right of the door: hooks with the coat, a sled, felt boots; left: a mirror and the rules
        box('rack', (1.32, Y1 - .03, 1.78), (1.25, .04, .16), w, .015); [obj('hook', *sweep(curve([(x, Y1 - .05, 1.78), (x, Y1 - .13, 1.74), (x, Y1 - .15, 1.80)], 9), .012, 8)[:2], g) for x in (.85, 1.15, 1.48, 1.80)]
        def coat(Q): f = U(cone(Q, (0, 0, .95), (0, 0, .1), .13, .24, ((0, 1, 0), .5)), cone(np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1), (.13, 0, .92), (.25, 0, .35), .075, .065), .03); return f + .008 * np.sin(np.arctan2(Q[:, 0], Q[:, 1]) * 9) * (Q[:, 2] < .6)
        V, F = cached('hall_coat', lambda: clay(coat, (-.4, -.25, -.12), (.4, .25, 1.15), .014)); obj('coat', V, F, mat('shinel', '#6d6a52', .9, sheen=.4, bump=(160, .3, .003))).location = (1.62, Y1 - .16, .70); [obj('btn', *ball(.018, (1.62 + q * .05, Y1 - .31 - .03 * (1 - k), .95 + k * .5)), g) for q in (-1, 1) for k in (0, .33, .66, 1)]
        V, F = cached('hall_coat2', lambda: clay(lambda Q: coat(Q * (1.1, 1, 1.35)), (-.36, -.22, -.1), (.36, .22, .86), .014)); obj('coat2', V, F, mat('puhov', '#ff4f2a', .45, coat=.3, sheen=.2)).location = (1.02, Y1 - .15, .98)
        bm = mat('valen', '#8f8a86', .95, sheen=.5); vk = clay(lambda Q: U(cone(Q, (0, 0, .07), (0, .01, .36), .066, .08), ell(Q, (0, -.09, .05), (.066, .13, .052)), .04), (-.12, -.26, -.02), (.12, .12, .46), .012); [obj('valen', *vk, bm).__setattr__('location', (1.25 + q * .2, Y1 - .3, .0)) for q in (0, 1)]
        box('mirf', (-1.35, Y1 - .025, 1.45), (.7, .04, 1.0), g, .02); plane('mir', (-1.35, Y1 - .05, 1.45), .6, .9, 0, mat('mirror', '#dfeeff', .04, metal=1.)); box('mirs', (-1.35, Y1 - .14, .84), (.8, .24, .04), w, .01)
        for i, c in enumerate(('#e0182c', '#1e8cff')): obj(f'hat{i}', *ball((.12, .13, .08), (-1.58 + i * .34, Y1 - .15, .92)), mat('h' + c, c, .9, sheen=.5, bump=(90, .4, .004))); obj(f'pom{i}', *ball(.04, (-1.58 + i * .34, Y1 - .15, 1.02)), s.white)
        s.sign('prop', (2.13, Y1 - .02, 1.55), .5, .62, 0, txt(500, 620, '#fffbe8', [('КПП № 1', 92, '#c01020', 250, 80), ('КОТ —', 52, '#111', 250, 190), ('без пропуска', 48, '#111', 250, 250), ('ВАЛЕРА —', 52, '#111', 250, 350), ('по записи', 48, '#111', 250, 410), ('дежурный: КОТ', 44, '#1c3f8c', 250, 530)], ('#c01020', 10)), og)
        s.sign('dver', (W0 + .02, .55, 1.6), .8, .62, 90, txt(640, 490, '#ffd21f', [('ДВЕРЬ', 110, '#c01020', 320, 90), ('ОТКРЫТА — ОРИ', 62, '#111', 320, 220), ('ЗАКРЫТА — ОРИ', 62, '#111', 320, 310), ('(кот)', 44, '#1c3f8c', 320, 410)], ('#c01020', 10)), s.white)
        s.sign('evak', (W1 - .02, .3, 1.6), .95, .62, -90, txt(700, 460, '#1f7a3a', [('ПЛАН ЭВАКУАЦИИ', 68, '#fff', 350, 80), ('1. КОТ', 66, '#ffe11a', 350, 190), ('2. ЕДА КОТА', 66, '#ffe11a', 350, 280), ('3. Валера (если влезет)', 46, '#fff', 350, 380)]), s.white)
        box('bench', (-1.95, .55, .24), (.42, 1.1, .06), w, .02); [box('bl', (-1.95 + a * .15, .55 + b * .45, .11), (.05, .05, .22), w, .01) for a in (-1, 1) for b in (-1, 1)]; [obj('sboot', *ball((.07, .13, .06), (-1.95, .2 + i * .26, .05)), mat('sb%d' % i, ('#1e8cff', '#ff4f9a', '#ffd21f')[i], .5)) for i in range(3)]
        box('shoe', (2.2, .6, .3), (.5, 1.0, .6), mat('wood2', '#a85e2a', .35, bump=(9, .1, .01), coat=.4), .03); box('metr', (2.25, .5, .74), (.3, .3, .24), mat('krob', '#1e8cff', .3, coat=.6), .03); obj('lampsh', *ball((.2, .2, .12), (0, -.2, HH - .1)), mat('lampg', '#fff2c0', .5, emit=2.5))
        box('hrug', (0, .95, .008), (1.25, 1.0, .016), mat('hrug', '#c0401a', .9, sheen=.4, bump=(140, .5, .004)), .006); plane_top(0, .95, .0168, 1.12, .88, pic('hrugt', txt(1120, 880, '#c0401a', [('СТОЙ!', 210, '#ffd21f', 560, 330), ('ВЫТРИ ЛАПЫ', 140, '#ffd21f', 560, 590)], ('#ffd21f', 18)), .9)); s.door(-1.3); s.clock((.2, Y0 + .04, 2.0), 180, 11, 40, .19)

    def light(s, k=1.0):
        s._lamps(area((-.3, -1.7, 2.6), (0, .6, .6), 1.7, 88 * k, '#ffe9cc'), area((1.7, -1.7, 2.2), (.1, .7, .7), 1.0, 40 * k, '#ffc09a'), area((0, Y1 + 1.6, 2.4), (0, .4, .4), 1.1, 60 * k, '#6a9cff'), point((-1.9, .6, 2.0), 8 * k, '#ffd080', .25), point((2.0, .9, 2.0), 8 * k, '#ff9a60', .25), point((0, 3.6, 2.2), 26 * k, '#ffd890', .3))

    def snow(s, t, blow=0.0, eye=None):
        """blow 0..1 = how much of it comes in through the open door; eye = the camera: flakes next to it get small (no white balls on the lens)"""
        for i, (o, (a, b, c, d, e)) in enumerate(zip(s.flk, s.fp)):
            q = (c + t * (.35 + .3 * d)) % 1
            if i % 2 and blow > 0: p = (c + t * (.8 + .5 * d)) % 1; o.location = ((a - .5) * (.8 + 2.0 * p) + .12 * math.sin(t * 6 + 9 * e), Y1 + .3 - 2.6 * p * blow, .15 + 1.8 * b - .5 * p + .1 * math.sin(t * 7 + 20 * a)); z = (1.5 + d) * (1 - .7 * max(0, p - .7) / .3)
            else: o.location = (-1.6 + 3.2 * a + .1 * math.sin(t * (1 + d) + 9 * e), Y1 + .25 + 2.4 * b, 2.7 * (1 - q)); z = 1.2 + d
            z *= .75 * (1 if eye is None else min(1, max(.12, (math.dist(o.location, eye) - .25) / 1.3))); o.scale = (z, z, z)


# ================================================================ Zina
GR, GRL, PK = lin('#9a93a6'), lin('#e6dfe6'), lin('#ff9fb0')


def m_base(Q):
    f = U(ell(Q, (0, 0, 0), (.175, .165, .165)), cone(Q, (0, -.08, -.045), (0, -.255, -.055), .115, .048), .05); A = np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1); f = U(f, ell(A, (.075, -.13, -.085), (.075, .07, .06)), .03); return S(f, ell(A, (.074, -.178, .05), (.055, .045, .055)), .02)
def m_mouth(Q, o, w): x = Q[:, 0] / w; z = Q[:, 2] + .108 - .012 * np.abs(x) ** 1.6; return ell(np.stack([Q[:, 0], Q[:, 1], z], 1), (0, -.2, -.02 * o), (w, .08, .004 + .032 * o))
def m_col(V, m): O = np.ones_like(V); c = mix(O * GR, O * GR * 1.15, noise(V, 30, 2)); c = mix(c, O * GRL, ss(.02, -.02, ell(V, (0, -.2, -.1), (.13, .12, .07)))); return mix(c, O * lin('#7a1420'), ss(.003, -.002, m))
M_SHAPES = [(0, .04), (.35, .03), (.7, .036), (1.1, .045)]


class Mouse(Toy):
    """.42 m of a storekeeper's wife: a scarf, glasses, an apron. mouth 0..3"""
    OPEN0, TONGUE = 1, 0

    def __init__(s):
        old = set(bpy.data.objects); s.root = empty('mouse'); s.head = empty('m_head', s.root); m = mat('mfur', 'Col', .7, sheen=.5, bump=(80, .3, .004)); s.faces = []
        for i, (V, F, c) in enumerate(head_meshes('m_head1', m_base, m_mouth, m_col, (-.24, -.36, -.24), (.24, .22, .22), .005, M_SHAPES)): me = bpy.data.meshes.new(f'm_face{i}'); set_mesh(me, V, F, c); me.materials.append(m); s.faces.append(me)
        s.face = bpy.data.objects.new('m_face', s.faces[0]); bpy.context.scene.collection.objects.link(s.face); s.face.parent = s.head; s.inner = [obj('m_tongue', *ball((.02, .03, .01), (0, -.18, -.14)), mat('tongue', '#e0485a', .3), s.head)]
        pk = mat('mpink', '#ff9fb0', .5, sss=.2)
        for q in (-1, 1): o = obj('m_ear', *ball((.125, .028, .125)), mat('mear', '#9a93a6', .7, sheen=.5), s.head); o.matrix_local = T(q * .185, .02, .165) @ Rz(q * .3); o = obj('m_eari', *ball((.09, .02, .09)), pk, s.head); o.matrix_local = T(q * .18, -.004, .165) @ Rz(q * .3)
        obj('m_nose', *ball((.032, .026, .026), (0, -.305, -.045)), mat('cnose', '#ff6f86', .2, coat=.8), s.head); obj('m_teeth', *merge([clay(lambda Q: rbox(Q, (q * .0115, -.268, -.112), (.0105, .006, .022), .004), (-.03, -.29, -.15), (.03, -.25, -.08), .003) for q in (-1, 1)])[:2], mat('teeth', '#fff6e0', .25), s.head)
        s.eyes = [Eye(f'm_eye{i}', s.head, (x, -.142, .052), .054, ('#8a5a2a', '#4a2a10'), mat('mlid', '#857e92', .6)) for i, x in enumerate((-.074, .074))]; a = np.linspace(0, 2 * pi, 33)
        for q in (-1, 1): obj('m_gl', *sweep(np.stack([q * .076 + .066 * np.cos(a), 0 * a - .212 + .02 * np.abs(np.cos(a)), .045 + .062 * np.sin(a)], 1), .0075, 8, cap=False)[:2], GOLD(), s.head); obj('m_gla', *sweep([(q * .14, -.2, .06), (q * .18, -.06, .07)], .006, 6)[:2], GOLD(), s.head)
        obj('m_glb', *sweep(curve([(-.014, -.208, .05), (0, -.216, .058), (.014, -.208, .05)], 6), .007, 6)[:2], GOLD(), s.head)
        w = [sweep(curve([(q * .03, -.27, -.07 - k * .012), (q * .13, -.29, -.05 - k * .03), (q * .2, -.25, -.05 - k * .05)], 9), np.linspace(.0028, .0008, 9), 6)[:2] for q in (-1, 1) for k in range(3)]; obj('m_wh', *merge(w)[:2], mat('whisk', '#ffffff', .3), s.head)
        def scarf(Q): f = S(ell(Q, (0, .015, .005), (.195, .19, .185)), ell(Q, (0, -.2, -.03), (.15, .16, .155)), .015); f = S(f, ell(Q, (0, 0, 0), (.176, .17, .168)), .004); f = U(f, ell(Q, (0, -.07, -.19), (.04, .035, .03)), .02); return U(f, np.minimum(cone(Q, (0, -.08, -.19), (-.09, -.13, -.235), .024, .034, ((0, 1, 0), .5)), cone(Q, (0, -.08, -.19), (.09, -.13, -.235), .024, .034, ((0, 1, 0), .5))), .015)
        V, F = cached('m_scarf', lambda: clay(scarf, (-.24, -.24, -.3), (.24, .24, .24), .005)); r = RND(3); dt = r.normal(size=(70, 3)); dt /= np.linalg.norm(dt, axis=1)[:, None]; u = V / np.linalg.norm(V, axis=1)[:, None]; c = np.where(((u @ dt.T).max(1) > .994)[:, None], lin('#ffffff'), lin('#e0182c')); obj('m_scarf', V, F, mat('mscarf', 'Col', .8, sheen=.4), s.head, col=c)
        def body(Q): return U(ell(Q, (0, 0, .13), (.15, .135, .15)), cone(Q, (0, 0, .2), (0, 0, .32), .1, .06), .05)
        V, F = clay(body, (-.2, -.2, -.04), (.2, .2, .4), .008); ap_ = (V[:, 1] < -.02) & (np.abs(V[:, 0]) < .095) & (V[:, 2] < .25); fl = (np.sin(V[:, 0] * 70) * np.sin(V[:, 2] * 70 + 1) * np.sin(V[:, 1] * 70)) > .28; c = np.where(ap_[:, None], lin('#ffffff'), np.where(fl[:, None], lin('#ffd21f'), lin('#2f66d8'))); obj('m_body', V, F, mat('mdress', 'Col', .8, sheen=.3), s.root, col=c)
        s.arms = obj('m_arms', None, None, m, s.root); s.tail = obj('m_tail', None, None, pk, s.root); [obj('m_foot', *ball((.04, .08, .025), (q * .07, -.12, .025)), pk, s.root) for q in (-1, 1)]; s.all = [o for o in bpy.data.objects if o not in old]; s.vis = True

    def set(s, x=0, y=0, z=0, yaw=0, sc=.62, lean=0, bob=0, head=(0, 0, 0), look=(0, 0), lid=.25, low=.1, mouth=0, hr=(-.13, -.17, .2), hl=(.13, -.17, .2), tail=0):
        s.root.matrix_world = T(x, y, z) @ Rz(yaw * D) @ Rx(lean * D) @ Sc(sc); s.head_pose(s.root.matrix_world @ T(0, -.01, .44 + bob), head[0], -head[1], head[2]); [e.set(look[0], look[1], lid, low) for e in s.eyes]; s.mouth(int(mouth)); prt = []
        for q, w in ((-1, hr), (1, hl)): sh = (q * .085, -.01, .27); e, h = ik(sh, w, .13, .13, (q, .3, -.6)); V, F, _ = sweep(curve([sh, e, h], 12), .03, 10); prt += [(V, F, np.where((np.linalg.norm(V - np.array(sh), axis=1) < .1)[:, None], lin('#2f66d8'), GR)), (*ball(.036, h, 10, 12), PK)]
        V, F, c, _ = merge(prt); set_mesh(s.arms.data, V, F, c); t = np.linspace(0, 1, 26); V, F, _ = sweep(np.stack([.26 * t * np.cos(2.2 * t) + .02 * np.sin(tail * 3 + 6 * t), .1 + .34 * np.sin(t * 2.2), .03 + .10 * t ** 3], 1), np.linspace(.02, .004, 26), 9); set_mesh(s.tail.data, V, F)

    def show(s, on):
        if on != s.vis: s.vis = on; [setattr(o, 'hide_render', not on) for o in s.all]


# ================================================================ food
class Sausage(Prop):
    """a plate with the «doctor's» sausage; .slice = a slice on its own empty"""
    def build(s):
        ch = mat('china', '#ffffff', .15, coat=1); pn = mat('kolb', '#ff8f9a', .5, sss=.2); sk = mat('kolbs', '#d8433a', .35, coat=.5); lathe('spl', [(0, .001), (0, .12), (.02, .19), (.028, .19), (.012, .12), (.012, 0)], ch, s.root)
        o = lathe('loaf', [(0, .001), (0, .075), (.02, .082), (.22, .082), (.25, .06), (.262, .001)], sk, s.root); o.matrix_local = T(.0, .03, .095) @ Ry(pi / 2) @ T(0, 0, -.06); o = lathe('cut', [(0, .001), (0, .076), (.003, .076), (.003, .001)], pn, s.root); o.matrix_local = T(.0, .03, .095) @ Ry(pi / 2) @ T(0, 0, -.064)
        for i in range(3): o = lathe(f'sl{i}', [(0, .001), (0, .078), (.012, .078), (.012, .001)], pn, s.root); o.matrix_local = T(-.10 - .02 * i, -.03 - .04 * i, .022 + .012 * i) @ Rx(.15 * i)
        s.slice = empty('slice'); lathe('sla', [(-.006, .001), (-.006, .062), (.006, .062), (.006, .001)], pn, s.slice); lathe('slb', [(-.007, .061), (-.007, .066), (.007, .066), (.007, .061)], sk, s.slice)


class Mustard(Prop):
    def build(s, name, col='#e0a010', lab='#e01828'):
        lathe('mj', [(0, .001), (0, .058), (.1, .062), (.13, .05), (.135, .05)], mat('must' + col, col, .15, coat=1), s.root); lathe('ml', [(.13, .055), (.165, .055), (.165, 0)], mat('mlid' + lab, lab, .3, coat=.6), s.root)
        t = np.linspace(-1.25, 1.25, 21); V = np.concatenate([np.stack([.0635 * np.sin(t), -.0635 * np.cos(t), 0 * t + z], 1) for z in (.02, .105)]); uv = np.concatenate([np.stack([(t + 1.25) / 2.5, 0 * t + k], 1) for k in (0, 1)]); obj('mlb', V, grid_faces(2, 21, False), pic('mlb' + name, txt(320, 172, '#ffffff', [('ГОРЧИЦА', 50, '#111', 160, 48), (name, 62, lab, 160, 118)], (lab, 6)), .4), s.root, uv=uv)


# ================================================================ the bed, its box, the receipt
class PetBed(Prop):
    def build(s):
        a = np.linspace(0, 2 * pi, 65); C = np.stack([.34 * np.cos(a), .30 * np.sin(a), .10 + 0 * a], 1); R = .105 + .008 * np.abs(np.sin(a * 6)); V, F, _ = sweep(C, R, 20, cap=False); obj('bd', V, F, mat('velv', '#c01030', .8, sheen=1., bump=(120, .3, .003)), s.root); obj('bc', *ball((.31, .27, .07), (0, 0, .07)), mat('bcush', '#ffd8a0', .9, sheen=.6), s.root); lathe('bb', [(0, 0), (0, .40), (.03, .42), (.06, .40)], GOLD(), s.root).matrix_local = Sc(1, .9, 1)
        def crown(Q):
            d = rbox(Q, (0, .37, .34), (.30, .03, .07), .02)
            for i in range(5): x = (i - 2) * .135; d = np.minimum(d, cone(Q, (x, .37, .34), (x * 1.12, .37, .56 - .03 * abs(i - 2)), .05, .012, ((0, 1, 0), .6)))
            return U(d, rbox(Q, (0, .36, .2), (.2, .03, .12), .02), .02)
        V, F = cached('pb_crown', lambda: clay(crown, (-.42, .3, .02), (.42, .44, .64), .008)); obj('bcr', V, F, GOLD(), s.root); [obj('bg', *ball(.03, ((i - 2) * .151, .37, .575 - .03 * abs(i - 2))), mat('gem%d' % (i % 3), ('#e01828', '#1e8cff', '#20c040')[i % 3], .1, coat=1), s.root) for i in range(5)]
        plane('bl', (0, .328, .335), .44, .11, 0, pic('bl', txt(440, 110, '#c01030', [('ЦАРЬ', 92, '#ffd21f', 220, 56)]), .5), s.root)


class Carton(Prop):
    W, DP, H = .66, .54, .40
    def build(s):
        W, DP, H = s.W, s.DP, s.H; m = mat('carton', '#d99a55', .85, bump=(60, .2, .002)); m2 = mat('carton2', '#c07f3c', .9)
        for c, z in (((0, 0, .008), (W, DP, .014)), ((-W / 2, 0, H / 2), (.014, DP, H)), ((W / 2, 0, H / 2), (.014, DP, H)), ((0, -DP / 2, H / 2), (W, .014, H)), ((0, DP / 2, H / 2), (W, .014, H))): box('cw', c, z, m, .004, s.root)
        for (x, y), a, w in (((0, -DP / 2), 0, W), ((0, DP / 2), 180, W), ((-W / 2, 0), -90, DP), ((W / 2, 0), 90, DP)): o = box('cf', (0, 0, 0), (w - .02, .2, .012), m2, .004, s.root); o.matrix_local = T(x, y, H) @ Rz(a * D) @ Rx((34 if abs(x) < .01 else 22) * D) @ T(0, -.1, 0)
        plane('cl', (0, -DP / 2 - .009, .195), .56, .33, 0, pic('cl', txt(840, 495, '#ffe9c0', [('ЛЕЖАНКА', 120, '#c01030', 420, 90), ('ЦАРСКАЯ', 120, '#c01030', 420, 215), ('с подогревом и памятью', 52, '#111', 420, 322), ('5000 ₽', 100, '#1c3f8c', 420, 420)], ('#c01030', 12)), .8), s.root)


class Receipt(Prop):
    """a strip on the floor: from under the cat (y = 0) towards -y, the end curls up"""
    def build(s):
        im = txt(300, 1100, '#ffffff', [('ЧЕК', 120, '#111', 150, 90), ('ЗООМАГАЗИН', 40, '#111', 150, 180), ('«ЛАПА И КОПЫТА»', 32, '#111', 150, 225), ('- - - - - - - - -', 34, '#111', 150, 270), ('ЛЕЖАНКА', 52, '#111', 150, 330), ('ЦАРСКАЯ', 52, '#111', 150, 390), ('5000 ₽', 84, '#c01020', 150, 480), ('- - - - - - - - -', 34, '#111', 150, 550), ('ВОЗВРАТ', 56, '#111', 150, 620), ('14 ДНЕЙ', 72, '#c01020', 150, 700), ('- - - - - - - - -', 34, '#111', 150, 770), ('коробка —', 44, '#111', 150, 840), ('бесплатно', 44, '#111', 150, 895), ('СПАСИБО!', 50, '#111', 150, 1000)])
        n = 50; t = np.linspace(0, 1, n); y = -t * 1.0 + .0 * t; z = .022 + .012 * np.abs(np.sin(t * 9)); k = t > .82; q = (t[k] - .82) / .18; y[k] = -.82 - .10 * np.sin(q * 3.6); z[k] = .03 + .10 * (1 - np.cos(q * 3.6)) / 1.4; V = np.concatenate([np.stack([0 * t + x, y, z], 1) for x in (-.14, .14)]); uv = np.concatenate([np.stack([0 * t + u, t], 1) for u in (0, 1)]); uv[:, 1] = 1 - uv[:, 1]; V = V.reshape(2, n, 3).transpose(1, 0, 2).reshape(-1, 3); uv = uv.reshape(2, n, 2).transpose(1, 0, 2).reshape(-1, 2)
        o = obj('chk', V, grid_faces(n, 2, False), pic('chk', im, .8, .12), s.root, uv=uv); md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .002


# ================================================================ the robot
class Robot(Prop):
    """r .30, h .115, front = -y; .face('ok' | 'bad' | 'off')"""
    R = .30
    def build(s):
        R = s.R; lathe('rb', [(.012, 0), (.012, R - .02), (.03, R), (.08, R), (.10, R - .03), (.112, R - .12), (.115, 0)], mat('rbody', '#ffffff', .18, coat=1), s.root, 64); lathe('rr', [(.028, R + .002), (.036, R + .008), (.05, R + .008), (.056, R + .002)], mat('rring', '#ff7a1a', .3, coat=.6), s.root, 64); lathe('rt', [(.1155, .0), (.1175, .10), (.1155, .115)][::-1], mat('rtop', '#1e8cff', .2, coat=1), s.root)
        s.f = {}; t = np.linspace(-.62, .62, 25)
        for k, col, eyes, emit in (('ok', '#30e8ff', '^  ^', 1.6), ('bad', '#ff2a20', '>  <', 2.2)):
            im = Image.new('RGB', (620, 130), '#0a0a14'); d = ImageDraw.Draw(im)
            for q in (-1, 1):
                x = 310 + q * 105
                if k == 'ok': d.rounded_rectangle((x - 38, 22, x + 38, 108), 26, fill=col)
                else: d.polygon([(x - q * 52, 60), (x + q * 52, 18), (x + q * 44, 104), (x - q * 40, 104)], fill=col)
            d.rectangle((285, 82, 335, 96), fill=col); V = np.concatenate([np.stack([(R + .003) * np.sin(t), -(R + .003) * np.cos(t), 0 * t + z], 1) for z in (.0575, .098)]) ; V[25:, :2] *= (R - .012) / R; uv = np.concatenate([np.stack([(t + .62) / 1.24, 0 * t + v], 1) for v in (0, 1)]); s.f[k] = obj('rf' + k, V, grid_faces(2, 25, False), pic('rf' + k, im, .2, emit), s.root, uv=uv)
        s.br = empty('rbr', s.root); s.br.location = (.2, -.2, .012); [obj('rbs', *sweep([(0, 0, 0), (.1 * math.cos(a), .1 * math.sin(a), -.004)], .006, 6)[:2], mat('blk', '#15151a', .3), s.br) for a in (0, 2.1, 4.2)]; s.k = 'ok'
    def face(s, k): s.k = k; [setattr(o, 'hide_render', not (s.vis and n == k)) for n, o in s.f.items()]
    def spin(s, t): s.br.rotation_euler = (0, 0, t * 25)


class Pilotka(Prop):
    """the cat's forage cap"""
    def build(s, parent):
        s.root.parent = parent; s.root.matrix_local = T(.0, -.02, .165) @ Ry(.16)
        V, F = cached('pilotka', lambda: clay(lambda Q: S(U(cone(Q, (0, -.13, .03), (0, .12, .03), .065, .065, ((1, 0, 0), .95)), cone(Q, (0, -.15, .11), (0, .14, .10), .022, .022), .07), cone(Q, (0, -.2, -.05), (0, .2, -.05), .07, .07), .01), (-.12, -.24, -.06), (.12, .22, .16), .006)); obj('pil', V, F, mat('hat', '#4c7a34', .75, sheen=.4, bump=(160, .35, .003)), s.root)
        a = np.linspace(0, 2 * pi, 11)[:-1]; r = np.where(np.arange(10) % 2 == 0, .034, .015); V = np.array([[0, -.012, 0], *np.stack([r * np.sin(a), 0 * a, r * np.cos(a)], 1)], 'f4'); o = obj('pst', V, np.array([[0, 1 + i, 1 + (i + 1) % 10] for i in range(10)], 'i4'), mat('redenamel', '#e01820', .2, coat=1), s.root, smooth=False); o.matrix_local = T(0, -.200, .055) @ Rx(-.2)


# ================================================================ the carrier
class Carrier(Prop):
    """opening on -y (x -.36..+.36, z .08..+.72), depth 1.0 to +y; .gate(deg): 0 shut"""
    def build(s):
        A = lambda Q: Q
        def shell(Q):
            f = rbox(Q, (0, .5, .40), (.45, .50, .40), .12); f = S(f, rbox(Q, (0, .47, .41), (.405, .50, .355), .10), .01); f = S(f, rbox(Q, (0, -.05, .41), (.36, .16, .315), .08), .01)
            for i in range(4): f = S(f, rbox(np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1), (.45, .30 + i * .14, .52), (.09, .035, .12), .03), .008)
            return U(f, np.maximum(rbox(Q, (0, .5, .40), (.475, .525, .035), .02), -rbox(Q, (0, .45, .40), (.41, .53, .2), .02)), .008)
        V, F = cached('carrier', lambda: clay(shell, (-.5, -.06, -.02), (.5, 1.06, .84), .0105)); c = np.where((V[:, 2] > .40)[:, None], lin('#ff7a1a'), lin('#fff4e0')); obj('cb', V, F, mat('carr', 'Col', .3, coat=.6), s.root, col=c)
        obj('ch', *sweep(curve([(0, .28, .79), (0, .32, .90), (0, .5, .93), (0, .68, .90), (0, .72, .79)], 20), .028, 12)[:2], mat('carh', '#1e8cff', .3, coat=.6), s.root); plane('cl', (0, -.0, .0), .01, .01, 0, mat('carh'), s.root)
        s.g = empty('gate', s.root); st = mat('steel', '#c8ced6', .25, metal=.9); b = [sweep([(x, 0, .09), (x, 0, .73)], .011, 8)[:2] for x in np.linspace(.03, .69, 7)] + [sweep([(.0, .0, z), (.72, 0, z)], .013, 8)[:2] for z in (.1, .41, .72)]; obj('cg', *merge(b)[:2], st, s.g); obj('ck', *ball((.04, .02, .055), (.66, -.02, .41)), mat('carl', '#e01828', .3, coat=.6), s.g); s.gate(0)
        s.lab = plane('cs', (0, -.024, .775), .40, .055, 0, pic('cs', txt(400, 55, '#ffd21f', [('ДЛЯ ОЧЕНЬ БОЛЬШИХ КОТОВ', 26, '#111', 200, 28)]), .5), s.root)
    def gate(s, a): s.g.matrix_local = T(-.36, -.012, 0) @ Rz(-a * D)


class Phone(Prop):
    def build(s): box('ph', (0, 0, 0), (.075, .02, .15), mat('phn', '#ff3fa0', .2, coat=1), .012, s.root); plane('phs', (0, -.0108, .005), .062, .12, 0, mat('phsc', '#bfe8ff', .1, emit=1.2), s.root)


class Scissors(Prop):
    """points along -y; .cut(a) opens by a degrees"""
    def build(s):
        st = mat('blade', '#eef3fa', .25, coat=.6, emit=.12); rd = mat('lid', '#e0182c', .18, coat=1); s.b = []; a = np.linspace(0, 2 * pi, 21)
        for q in (-1, 1): e = empty('sc', s.root); V = np.array([[-.012, .0, 0], [.012, 0, 0], [.002 * q, -.17, 0]], 'f4'); V = np.concatenate([V - (0, 0, .004), V + (0, 0, .004)]); obj('sb', V, [np.array([[2, 1, 0], [3, 4, 5]], 'i4'), np.array([[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5]], 'i4')], st, e, smooth=False); obj('sh', *sweep(np.stack([-q * .032 + .03 * np.cos(a), .10 + .042 * np.sin(a), 0 * a], 1), .009, 8, cap=False)[:2], rd, e); obj('sk', *sweep([(0, 0, 0), (-q * .02, .065, 0)], .010, 8)[:2], rd, e); s.b.append(e)
    def cut(s, a): [setattr(e, 'rotation_euler', (0, 0, q * a * D)) for q, e in zip((-1, 1), s.b)]


# ================================================================ what happens to Valera
class Frost(Prop):
    """.level(0 | 1 icicles | 2 a snowman)"""
    def build(s, v):
        ice = mat('ice', '#d8f0ff', .08, coat=1, emit=.12); sn = mat('snowc', '#ffffff', .8, sheen=.4, bump=(40, .4, .006)); r = RND(5)
        s.a = [obj('ici', *cone_mesh((x, -.30 + .28 * abs(x), -.125 - .02 * (1 - abs(x) * 4)), (x, -.305 + .28 * abs(x), -.20 - r.uniform(.02, .09)), .014), ice, v.head) for x in np.linspace(-.17, .17, 10)] + [obj('icn', *cone_mesh((0, -.35, -.07), (0, -.352, -.155), .012), ice, v.head)]
        s.b = [obj('sc', *clay(lambda Q: U(ell(Q, (0, .02, .455), (.20, .19, .07)), ell(Q, (.07, -.02, .50), (.10, .1, .05)), .04) + .006 * np.sin(Q[:, 0] * 60) * np.sin(Q[:, 1] * 55), (-.26, -.24, .34), (.26, .26, .6), .01), sn, v.head), obj('sc2', *ball((.12, .08, .035), (.40, .03, .30)), sn, v.head)] + [obj('sh', *ball((.10, .11, .045), (q * .22, .0, .475)), sn, v.torso) for q in (-1, 1)] + [obj('sbr', *ball((.055, .025, .018), (q * .10, -.27, .21)), sn, v.head) for q in (-1, 1)] + [obj('smo', *ball((.05, .02, .016), (q * .09, -.32, -.085)), sn, v.head) for q in (-1, 1)]
    def level(s, k): [setattr(o, 'hide_render', k < 1) for o in s.a]; [setattr(o, 'hide_render', k < 2) for o in s.b]


class Fluff(Prop):
    """a year of cat hair on Valera"""
    def build(s, v):
        m = mat('fluff', 'Col', .95, sheen=.8); g = lin('#8d8791'); L = cached('v_head7', None); V, F = L[0], L[1]; no = lambda V, N: (np.hypot(np.abs(V[:, 0]) - .098, V[:, 2] - .082) > .088) & (V[:, 2] > -.36) & (np.hypot(V[:, 0], V[:, 2] + .205) > .055)
        p = fur(V, F, 300, lambda p, n: (p[0] * 1.5, -.3, .4), .10, .030, g, 7, .35, no, .5, .8); A, B, c, _ = merge(p); obj('flh', A, B, m, v.head, col=c); L = cached('v_shirt3', None); p = fur(L[0], L[1], 200, lambda p, n: (p[0], -.2, -.5), .10, .034, g, 9, .35, None, .5, .8); A, B, c, _ = merge(p); obj('flt', A, B, m, v.torso, col=c)
        V, F = clay(lambda Q: ell(Q, (0, .02, .42), (.25, .24, .13)) + .016 * np.sin(Q[:, 0] * 30) * np.sin(Q[:, 1] * 32 + 1) * np.sin(Q[:, 2] * 30), (-.32, -.3, .24), (.32, .32, .62), .012); obj('flc', V, F, m, v.head, col=np.ones_like(V) * g)


class Puff(Prop):
    """.at(t, src, dir): the container goes off at t = 0"""
    def build(s):
        m = mat('fluff', 'Col', .95, sheen=.8); r = RND(11); s.p = []
        for i in range(80): V, F = merge([ball(r.uniform(.022, .036), r.normal(size=3) * .021, 9, 12) for _ in range(6)])[:2]; s.p.append((obj(f'pf{i}', V, F, m, None, col=np.ones_like(V) * lin('#8d8791') * r.uniform(.7, 1.3)), r.normal(size=3), r.uniform(.4, 1.2), r.uniform(.6, 1.7)))
    def at(s, t, src, d):
        for o, n, v, z in s.p:
            if t < 0 or t > 2.5: o.location = (0, 0, -6); continue
            k = 1 - math.exp(-t * 5); p = np.array(src) + (np.array(d) * .8 + n * .42) * v * k * 1.1; p[2] = max(.03, p[2] - .35 * t * t * v); q = z * min(1, t * 9) * (1.35 - .35 * min(1, t)); o.matrix_world = T(*p) @ Rz(n[0] * 6 * t) @ Rx(n[1] * 5 * t) @ Sc(q)
