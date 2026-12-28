"""The neighbour's world (film «Кто такой Арнольд?», 27.12.2026): Tamara, the stairwell, her kitchen and the props of a double life.
Tamara = Valera's rig with her own head, curlers and dressing gown (.set takes the same arguments).  Stairs().leaf(deg) opens her door; TKitchen() = a table for everybody."""
import math, pathlib
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont
from .core import *
from . import cast as C
from .cast import Valera, cached, D
from .flat import Set, txt, lathe, plane_top, Q4, UV4
from .more import Prop, GOLD
from .room import box, plane, pic, W0, W1, Y0, Y1, HH, F1, RND

PHOTO = pathlib.Path(__file__).resolve().parents[2] / 'library/toy/cat_photo.png'


def photo(w, h, bg, lines):
    """the cat's portrait with captions under it: lines = [(text, size, colour, y)]"""
    im = Image.new('RGB', (w, h), bg)
    if PHOTO.exists(): p = Image.open(PHOTO).convert('RGB'); k = int(w * .86); p = p.resize((k, k)); im.paste(p, ((w - k) // 2, int(w * .07)))
    d = ImageDraw.Draw(im)
    for t, z, c, y in lines:
        while ImageFont.truetype(F1, z).getlength(t) > w * .9: z -= 1
        d.text((w // 2, y), t, font=ImageFont.truetype(F1, z), fill=c, anchor='mm')
    return im


# ================================================================ Tamara
def t_base(Q):
    A = np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1); f = U(rbox(Q, (0, .01, .03), (.225, .21, .26), .17), ell(Q, (0, -.03, -.13), (.25, .23, .165)), .07); f = U(f, ell(Q, (0, -.13, -.262), (.1, .1, .055)), .05)
    f = U(f, ell(A, (.13, -.19, -.075), (.085, .06, .065)), .045); f = U(f, ell(A, (.25, .03, -.02), (.04, .035, .06)), .02); f = S(f, ell(A, (.098, -.262, .085), (.082, .07, .075)), .03)
    f = U(f, cone(Q, (0, .02, -.2), (0, .03, -.42), .12, .13), .05); return U(f, ell(Q, (0, -.262, -.02), (.05, .055, .042)), .016)


def t_col(V, m):
    O = np.ones_like(V); A = np.abs(V[:, 0]); X, Y, Z = V.T; c = O * lin('#f6bd98'); c = mix(c, O * lin('#ff6f7a'), np.exp(-(((A - .15) / .05) ** 2 + ((Z + .075) / .042) ** 2)) * .8 * (Y < 0)); c = mix(c, O * lin('#4a9cff'), np.exp(-(((A - .1) / .075) ** 2 + ((Z - .165) / .03) ** 2)) * .75 * (Y < 0))
    c = mix(c, O * lin('#f08a78'), ss(.06, .03, np.linalg.norm(V - np.array((0, -.3, -.02)), axis=1)) * .6); c = mix(c, O * lin('#e01040'), ss(.024, .015, m) * (Y < -.12)); return mix(c, O * lin('#5c1014'), ss(.004, -.002, m))


class Tamara(Valera):
    """a kind neighbour with curlers, a flowery gown and an apron"""
    NAME, HEAD, LID, IRIS = 'tamara', ('t_head1', t_base, C.v_mouth, t_col), ('t_lid', '#58a4ff'), ('#7ac07a', '#2a7a4a'); BROW = (.55, lin('#6a1030'))

    def _moustache(s): pass

    def _hat(s):
        def hair(Q): f = ell(Q, (0, .045, .08), (.262, .245, .255)); f = S(f, ell(Q, (0, -.27, -.03), (.225, .2, .235)), .03); return U(f, ell(Q, (0, .16, -.1), (.2, .13, .14)), .05)
        hm = mat('t_hair', '#a01c4c', .5, sheen=.4, bump=(60, .5, .006)); obj('t_hair', *cached('t_hair1', lambda: clay(hair, (-.3, -.24, -.3), (.3, .34, .36), .007)), hm, s.head); cl = [mat('curl' + c, c, .35, coat=.6) for c in ('#ff5aa8', '#58d060', '#ffd21f', '#4ab0ff')]; k = 0
        for phi in (38, 72, 106, 142):
            for x in (-.15, 0, .15):
                q = math.sqrt(1 - (x / .27) ** 2) + .1; p = np.array((x, .045 - .245 * q * math.cos(phi * D), .08 + .255 * q * math.sin(phi * D))); a = np.array((.062, 0, 0)); obj('t_cur', *sweep([p - a, p, p + a], .043, 14)[:2], cl[k % 4], s.head); obj('t_wrap', *sweep([p - a * .62, p, p + a * .62], .051, 14)[:2], hm, s.head); k += 1
        for q in (-1, 1): obj('t_ear', *ball((.022, .022, .03), (q * .285, .0, -.1)), GOLD(), s.head)

    def _body(s, skin):
        def robe(Q):
            f = U(ell(Q, (0, -.02, .2), (.262, .225, .23)), cone(Q, (0, .0, .06), (0, .01, -.24), .235, .285), .1); f = U(f, ell(Q, (0, .0, .385), (.225, .16, .115)), .08); A = np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1); f = U(f, ell(A, (.1, -.155, .3), (.115, .1, .1)), .05)
            f = U(f, cone(Q, (0, .01, .42), (0, .012, .5), .125, .12), .04); f = f + .007 * np.sin(np.arctan2(Q[:, 0], Q[:, 1]) * 13) * ss(.05, -.2, Q[:, 2]); return np.maximum(f, -(Q[:, 2] + .285))
        V, F = cached('t_robe1', lambda: clay(robe, (-.36, -.36, -.31), (.36, .34, .54), .008)); s.torso = empty('t_torso', s.root); O = np.ones_like(V); X, Y, Z = V.T; r = RND(5); P = V[r.permutation(len(V))[:2600]]; keep = []
        for p in P:
            if all(np.linalg.norm(p - q) > .085 for q in keep): keep.append(p)
        L = np.linalg.norm(V[:, None] - np.array(keep)[None], axis=2) if len(V) * len(keep) < 6e7 else np.stack([np.linalg.norm(V - q, axis=1) for q in keep], 1); d = L.min(1); c = np.where(((d < .03) & (d > .011))[:, None], lin('#ffffff'), O * lin('#2f9ad8')); c = np.where((d <= .011)[:, None], lin('#ffd21f'), c)
        ap_ = (Y < -.03) & (np.abs(X) < .155 + .03 * (Z < .1)) & (Z < .30) & (Z > -.235); hem = ap_ & ((Z < -.2) | (np.abs(X) > .135 + .03 * (Z < .1)) | (Z > .275)); c = np.where(ap_[:, None], lin('#fff4e8'), c); c = np.where(hem[:, None], lin('#ff4f8a'), c); c = np.where((np.abs(Z - .1) < .012)[:, None], lin('#ff4f8a'), c)
        m = mat('t_robe', 'Col', .8, sheen=.35, bump=(150, .25, .002)); obj('t_robe', V, F, m, s.torso, col=c); plane('t_ap', (0, -.262, .02), .2, .1, 0, pic('t_ap', txt(400, 200, '#fff4e8', [('КОРМЛЮ', 74, '#e01040', 200, 60), ('ВСЕХ', 92, '#e01040', 200, 142)]), .8), s.torso).matrix_local = T(0, -.292, .03) @ Rx(-.16)
        sm = mat('t_sleeve', '#2f9ad8', .8, sheen=.35, bump=(150, .25, .002)); s.sl = [obj(f't_sl{i}', None, None, sm, s.root) for i in (0, 1)]; s.pants = None; s.hands = []
        for i in (0, 1):
            d = {}
            for k in ('open', 'fist', 'point', 'grip'): V, F, c = C.hand(k); q = np.array((-1 if i else 1, 1, 1)); d[k] = obj(f't_hand{i}{k}', V * q * 1.12, F[:, ::-1] if i else F, skin, s.root, col=c)
            s.hands.append(d)
        s.feet = [obj(f't_foot{i}', *merge([ball((.07, .13, .05), (0, -.04, .04)), ball(.04, (0, -.15, .085))])[:2], mat('t_slip', '#ff5aa8', .8, sheen=.6, bump=(120, .4, .004)), s.root) for i in (0, 1)]


# ================================================================ the stairwell
class Stairs(Set):
    """the landing between № 13 (behind the camera) and № 14 (Tamara's, in the back wall).  .leaf(deg) opens her door into the flat"""
    NAME, WALL, WIN, CUR = 'stairs', ((.96, .95, .90), (.96, .95, .90), (.93, .92, .87), 'stripes'), (0., .47, .0, 2.05), (); AMB = .42; DARK = (.8, .8, .2, .8, .8); SKIRT = (((-1.52, Y1 - .015, .06), (1.95, .03, .12)), ((1.52, Y1 - .015, .06), (1.95, .03, .12)))

    def floor(s):
        n = 512; Y, X = np.mgrid[0:n, 0:n]; c = np.where((((X // 64) + (Y // 64)) % 2 == 0)[..., None], (.80, .50, .30), (.93, .86, .72)).astype('f4'); e = np.minimum(np.minimum(X % 64, 63 - X % 64), np.minimum(Y % 64, 63 - Y % 64)); c *= (.6 + .4 * ss(0, 3, e))[..., None]; return mat('floor_st', rough=.3, img=image('floor_st', c), scale=(2.6, 2.4), coat=.3)

    def _window(s, wx, ww, z0, z1):
        im = Image.new('RGB', (600, 600), '#ff9ac0'); d = ImageDraw.Draw(im)
        for i in range(0, 600, 50): d.rectangle((i, 0, i + 24, 600), fill='#ffb4d0')
        for x, y in ((90, 120), (420, 90)): d.rectangle((x, y, x + 110, y + 130), fill='#ffd21f'); d.rectangle((x + 10, y + 10, x + 100, y + 120), fill='#fff4e0')
        plane('t_hall', (0, Y1 + 1.5, 1.35), 3.2, 2.8, 0, pic('t_hall', im, .9, emit=.55)); obj('t_hfl', np.array([[-1.6, Y1, .0], [1.6, Y1, .0], [1.6, Y1 + 1.5, .0], [-1.6, Y1 + 1.5, .0]], 'f4'), Q4, mat('t_hfl', '#c8743a', .4, coat=.3)); [obj('t_hw', np.array([[q * 1.0, Y1 + .1, 0], [q * 1.0, Y1 + 1.5, 0], [q * 1.0, Y1 + 1.5, 2.75], [q * 1.0, Y1 + .1, 2.75]], 'f4'), Q4, mat('t_hw', '#ffb0cc', .9)) for q in (-1, 1)]
        m = mat('t_jamb', '#fff4e0', .5); [box('jamb', (q * (ww + .05), Y1 - .01, 1.05), (.11, .16, 2.12), m, .02) for q in (-1, 1)]; box('jambt', (0, Y1 - .01, 2.1), (1.18, .19, .13), m, .02); s.flk = []; s.win = (wx, ww, z0, z1)
        s.lf = empty('leaf14'); box('l14', (.47, 0, 1.015), (.93, .045, 2.02), mat('l14', '#ff7eb0', .35, coat=.5), .02, s.lf); [box('l14p', (.47, -.026, z), (.66, .02, h), mat('l14p', '#ff9cc4', .35, coat=.5), .02, s.lf) for z, h in ((.52, .7), (1.5, .62))]
        plane('n14', (.47, -.04, 1.55), .24, .18, 0, pic('n14', txt(240, 180, '#fff4e0', [('14', 132, '#e01040', 120, 92)], ('#e01040', 8)), .4), s.lf); obj('k14', *ball((.035, .05, .035), (.86, -.06, 1.0)), GOLD(), s.lf); a = np.linspace(0, 2 * pi, 33); obj('wr14', *sweep(np.stack([.17 * np.cos(a) + .47, 0 * a - .05, .17 * np.sin(a) + 1.12], 1), .035, 10, cap=False)[:2], mat('wr14', '#1f8a3a', .8, bump=(60, .8, .01)), s.lf); [obj('wrb', *ball(.026, (.47 + .17 * math.cos(q), -.085, 1.12 + .17 * math.sin(q))), mat('wrb', '#ffd21f', .3, coat=1), s.lf) for q in np.arange(8) * pi / 4]; s.leaf(0)

    def leaf(s, a=0): s.lf.matrix_world = T(-.47, Y1 - .02, 0) @ Rz(a * D)

    def build(s):
        gr = mat('stgr', '#2a8f86', .35, coat=.4); ln = mat('stln', '#c03a2a', .4)
        for (x, y), (w, dp) in (((-1.55, Y1 - .006), (1.9, .012)), ((1.55, Y1 - .006), (1.9, .012)), ((W0 + .006, -.4), (.012, 4.6)), ((W1 - .006, -.4), (.012, 4.6)), ((0, Y0 + .006), (5, .012))): box('stp', (x, y, .68), (w, dp, 1.3), gr, 0); box('stl', (x, y, 1.345), (w + .002, dp + .004, .03), ln, 0)
        sp = mat('step', '#b8b2a8', .7); [box('stair', (1.98, .75 + i * .23, .075 + i * .15), (1.0, .24, .15 + i * .3), sp, .012) for i in range(5)]; rl = mat('rail', '#8a4a20', .35, coat=.5); ir = mat('iron', '#33383f', .4, metal=.6); obj('rail', *sweep([(1.45, .55, .92), (1.45, 1.85, 1.75)], .032, 12)[:2], rl); obj('railb', *ball(.055, (1.45, .53, .92)), rl); [obj('bal', *sweep([(1.45, y, .1 + (y - .6) * .65), (1.45, y, .92 + (y - .55) * .64)], .011, 8)[:2], ir) for y in np.linspace(.6, 1.8, 7)]
        bx = mat('mailb', '#3a6ad0', .35, coat=.5, metal=.2); box('mail', (W0 + .09, .55, 1.45), (.16, 1.3, .62), bx, .015)
        for i in range(4):
            for j in range(2): y, z = .07 + i * .32, 1.6 - j * .3; box('mdoor', (W0 + .175, y, z), (.012, .29, .26), mat('mdoor', '#5a8af0', .3, coat=.6), .01); plane('mnum', (W0 + .183, y, z + .05), .16, .09, 90, pic(f'mn{i}{j}', txt(160, 90, '#ffffff', [(('СЧЕТА', 'ДОЛГИ', '13', 'СПАМ', '14', 'СЧЕТА', 'ЖЭК', 'СУД')[i + j * 4], 44, '#c01020', 80, 45)])))
        s.sign('mls', (W0 + .02, .55, 1.95), .9, .24, 90, txt(720, 190, '#fff', [('ПОЧТА (плохие новости)', 58, '#1c3f8c', 360, 95)], ('#1c3f8c', 8)))
        s.sign('lost', (-1.02, Y1 - .02, 1.62), .62, .86, 0, photo(460, 640, '#ffffff', [('ПРОПАЛ КОТ', 72, '#e01020', 470), ('приметы: наглый', 44, '#111', 532), ('звонить ВАЛЕРЕ, кв. 13', 36, '#1c3f8c', 588)]))
        s.sign('dogov', (-1.88, Y1 - .02, 1.75), .66, .5, 0, txt(560, 420, '#ffd21f', [('НЕ КУРИТЬ', 92, '#c01020', 280, 84), ('не орать', 60, '#111', 280, 176), ('не мяукать', 60, '#111', 280, 248), ('ЖЭК № 13', 48, '#1c3f8c', 280, 344)], ('#c01020', 12)))
        s.sign('sbor', (1.0, Y1 - .02, 1.74), .60, .56, 0, txt(560, 520, '#fff', [('СОБРАНИЕ', 82, '#1c3f8c', 280, 80), ('жильцов', 56, '#111', 280, 160), ('тема: КТО СЪЕЛ', 52, '#c01020', 280, 258), ('ПРЕДСЕДАТЕЛЯ', 56, '#c01020', 280, 324), ('чай свой', 44, '#111', 280, 430)], ('#1c3f8c', 10)))
        s.sign('etaj', (W1 - .02, -.6, 1.95), .8, .5, -90, txt(560, 350, '#2a8f86', [('ЭТАЖ 3', 130, '#fff', 280, 120), ('лифт сломан с 1987', 44, '#ffe11a', 280, 260)])); s.sign('n13b', (-1.3, Y0 + .06, 1.62), .24, .18, 180, txt(240, 180, '#ffd21f', [('13', 130, '#111', 120, 92)], ('#111', 8)))
        s.door(-1.3); box('mat14', (0, 1.42, .008), (.9, .56, .016), mat('mat14', '#ff5a90', .9, sheen=.4, bump=(140, .5, .004)), .006); plane_top(0, 1.42, .0168, .82, .48, pic('mat14t', txt(820, 480, '#ff5a90', [('ЗАХОДИ,', 130, '#fff', 410, 160), ('ГОЛОДНЫЙ', 150, '#fff', 410, 320)], ('#fff', 14)), .9))
        pt = mat('pot', '#c8562a', .7); lathe('pot', [(0, .001), (0, .11), (.2, .15), (.22, .15), (.19, .13), (.19, 0)], pt).location = (-.82, 1.62, 0); r = RND(7); obj('fikus', *merge([lock((-.82 + .05 * math.cos(a), 1.62 + .05 * math.sin(a), .2 + .05 * i), (math.cos(a) * .7, math.sin(a) * .5 - .2, .9), (0, 0, 1), .34 + .03 * i, .06, .3, .3) for i in range(9) for a in [i * 2.4]])[:2], mat('fikus', '#2fa04a', .35, coat=.6)); obj('lampst', *ball((.17, .17, .11), (0, -.1, HH - .08)), mat('lampg', '#fff2c0', .5, emit=2.5))

    def light(s, k=1.0): s._lamps(area((-.4, -1.7, 2.6), (0, .7, .6), 1.7, 82 * k, '#ffeccc'), area((1.7, -1.6, 2.2), (.1, .7, .7), 1.0, 34 * k, '#c0d8ff'), area((0, Y1 + 1.0, 2.5), (0, .6, .6), .9, 60 * k, '#ffa0c0'), point((-1.9, .6, 2.1), 7 * k, '#ffd080', .25), point((2.0, -.6, 2.0), 7 * k, '#60d0c8', .25))
    def snow(s, t, *a): pass


# ================================================================ Tamara's kitchen
class TKitchen(Set):
    """pink, warm, everything smells of cutlets; six bowls in a row, all for «Арнольд».  .leaf(deg) opens the door in the right wall into the kitchen"""
    NAME, WALL, WIN, CUR = 'tkit', ((1.0, .66, .78), (1.0, .95, .90), (.95, .30, .45), 'stars'), (-1.55, .5, 1.0, 2.15), ('#fff4e8', '#ff4f8a'); AMB = .5; DARK = (.8, .8, .2, .9, .8)

    def floor(s):
        n = 512; Y, X = np.mgrid[0:n, 0:n]; c = np.where((((X // 64) + (Y // 64)) % 2 == 0)[..., None], (1.0, .93, .84), (.92, .45, .42)).astype('f4'); e = np.minimum(np.minimum(X % 64, 63 - X % 64), np.minimum(Y % 64, 63 - Y % 64)); c *= (.65 + .35 * ss(0, 3, e))[..., None]; return mat('floor_tk', rough=.22, img=image('floor_tk', c), scale=(2.2, 2.0), coat=.5)

    def build(s):
        cr, w, st = mat('tcab', '#fff0d8', .35, coat=.5), s.wood, mat('steel', '#c8ced6', .25, metal=.9); rd = mat('tred', '#e83a5a', .3, coat=.6)
        box('stove', (.62, 1.58, .43), (.7, .6, .86), mat('stovew', '#ffffff', .2, coat=.9), .03); box('oven', (.62, 1.272, .4), (.54, .02, .42), mat('ovg', '#2a1a14', .1, coat=1), .02); box('ovh', (.62, 1.25, .66), (.5, .03, .03), st, .012); [obj('knb', *ball((.03, .022, .03), (.38 + i * .12, 1.268, .77)), rd) for i in range(5)]
        lathe('pan', [(0, .001), (0, .15), (.05, .18), (.055, .18), (.012, .145), (.012, 0)], mat('panm', '#26262c', .35, metal=.5)).location = (.5, 1.55, .865); pc = [ball((.055, .042, .022), n=30, m=48) for _ in range(4)]; pm = merge([(V + (.5 + .075 * math.cos(a), 1.55 + .075 * math.sin(a), .9), F, crust(V * 1.35, k)) for k, ((V, F), a) in enumerate(zip(pc, (0, 1.6, 3.1, 4.7)))]); obj('pancut', pm[0], pm[1], cut_mat(), col=pm[2])
        lathe('kast', [(0, .001), (0, .13), (.2, .135), (.21, .14), (.22, .12), (.25, .03), (.27, .025), (.285, .0)], rd).location = (.82, 1.62, .865)
        box('tcn', (1.62, 1.6, .42), (1.26, .56, .78), cr, .02); box('tct', (1.62, 1.58, .84), (1.3, .62, .05), mat('ttop', '#c8743a', .3, coat=.5), .015); [(box('tcd', (1.2 + i * .42, 1.315, .42), (.38, .03, .66), mat('tcab2', '#ffe0b8', .35, coat=.5), .02), obj('tck', *ball(.022, (1.2 + i * .42 + .12, 1.29, .62)), GOLD())) for i in range(3)]
        r = RND(9); [(lathe(f'tj{i}', [(0, .001), (0, .062), (.17, .062), (.2, .045)], mat('jar' + c, c, .12, coat=1)), lathe(f'tl{i}', [(0, .05), (.03, .05), (.03, 0)], GOLD())) and [setattr(bpy.data.objects[-1], 'name', bpy.data.objects[-1].name)] for i, c in enumerate(())]
        for i, c in enumerate(('#c01a2a', '#e0a020', '#3a8a2a', '#c01a2a', '#e07a1a', '#7a1020')): lathe(f'tj{i}', [(0, .001), (0, .062), (.17, .062), (.2, .045)], mat('jar' + c, c, .12, coat=1)).location = (1.12 + i * .15, 1.72, .865); lathe(f'tl{i}', [(0, .05), (.03, .05), (.03, 0)], GOLD()).location = (1.12 + i * .15, 1.72, 1.065)
        box('tshelf', (1.62, 1.76, 1.52), (1.3, .24, .04), w, .01); [lathe(f'tp{i}', [(0, .0), (.0, .05), (.012, .13), (.02, .135), (.02, 0)], mat('china' if i % 2 else 'chinap', '#ffffff' if i % 2 else '#ffb0cc', .15, coat=1)).__setattr__('matrix_local', T(1.12 + i * .25, 1.82, 1.68) @ Rx(-1.35 + pi)) for i in range(5)]
        s.sign('best', (.62, Y1 - .02, 1.72), .72, .94, 0, photo(520, 680, '#ffd21f', [('СОТРУДНИК МЕСЯЦА', 60, '#c01020', 500), ('АРНОЛЬД', 100, '#111', 590)]), GOLD()); s.sign('yavka', (1.62, Y1 - .02, 2.15), 1.0, .34, 0, txt(860, 290, '#e83a5a', [('СЫТЫЙ ГОЛОДНОГО', 82, '#fff', 430, 92), ('НАКОРМИТ', 96, '#ffe11a', 430, 200)], ('#fff', 10)))
        # six bowls, one name
        for i in range(6):
            x = -.95 + i * .235 - .28; y = 1.66 if i % 2 else 1.6; b = lathe(f'tb{i}', [(0, 0), (0, .095), (.05, .085), (.055, .078), (.02, .06), (.02, 0)], mat('tbowl%d' % (i % 3), ('#1e8cff', '#ff5aa8', '#58d060')[i % 3], .25, coat=1)); b.location = (x, 1.52, 0); obj('tbf', *ball((.07, .07, .02), (x, 1.52, .035)), mat('kibt', '#a86030', .7, bump=(90, .8, .006))); plane('tbt', (x, 1.41, .115), .22, .06, 0, pic('tbt', txt(440, 120, '#fff', [('АРНОЛЬД', 84, '#c01020', 220, 60)], ('#c01020', 6)), .6, emit=.2)).matrix_local = T(x, 1.415, .03) @ Rx(-.5)
        box('truda', (W0 + .05, -.45, 1.0), (.06, 1.5, 2.0), cr, .02) if False else None
        s.sign('men', (W0 + .02, .35, 1.55), .82, 1.06, 90, txt(600, 780, '#fff8ea', [('МЕНЮ', 110, '#c01020', 300, 90), ('ПН  котлеты', 54, '#111', 300, 220), ('ВТ  котлеты', 54, '#111', 300, 300), ('СР  пельмени', 54, '#111', 300, 380), ('ЧТ  котлеты', 54, '#111', 300, 460), ('ПТ  «ты похудел!»', 50, '#1c3f8c', 300, 540), ('СБ  добавка', 54, '#111', 300, 620), ('ВС  добавка', 54, '#111', 300, 700)], ('#ff4f8a', 14)), GOLD())
        s.sign('tkov', (W1 - .02, -.75, 1.65), 1.1, .72, -90, txt(760, 500, '#8e2b80', [('НЕ ЖЕНАТ?', 92, '#fff', 380, 130), ('СЕЙЧАС', 84, '#ffe11a', 380, 250), ('ОТКОРМИМ', 96, '#ffe11a', 380, 370)], ('#ffe11a', 12)), GOLD())
        s.lf = empty('leaft'); box('td', (0, -.45, 1.02), (.05, .9, 2.04), mat('door', '#f2e2c0', .45, coat=.3), .015, s.lf); [box('tdp', (q * .03, -.45, z), (.03, .62, h), mat('door2', '#e2cc9c', .45), .02, s.lf) for z, h in ((.55, .7), (1.45, .8)) for q in (-1, 1)]; [obj('tdk', *ball((.05, .035, .035), (q * .08, -.81, 1.0)), GOLD(), s.lf) for q in (-1, 1)]; s.leaf(0)
        im = Image.new('RGB', (430, 1000), '#cfc4a8'); d = ImageDraw.Draw(im); d.rectangle((0, 420, 430, 1000), fill='#1f6f68'); d.rectangle((0, 408, 430, 424), fill='#a03224'); d.polygon([(0, 1000), (0, 930), (430, 930), (430, 1000)], fill='#8a5230'); plane('tdh', (W1 - .003, .52, 1.0), .86, 2.0, -90, pic('tdh', im, .8, emit=.12))      # the landing behind the open door
        s.door(.9); s.clock((-.5, Y0 + .04, 2.0), 180, 1, 5, .2)
        s.sign('tform', (-1.55, Y0 + .02, 1.55), .8, 1.0, 180, photo(520, 650, '#8ad0ff', [('АРНОЛЬДИК', 78, '#fff', 500), ('1-е место: добавка', 46, '#111', 580)]), GOLD()); obj('tlamp', *ball((.24, .24, .16), (0, .5, HH - .25)), mat('tlamp', '#ffd0a0', .5, emit=2.2))
        plane_top(0, .35, .012, 2.6, 1.9, pic('trug', txt(1300, 950, '#ffe0ea', [('ПРИЯТНОГО', 150, '#ff4f8a', 650, 700), ('АППЕТИТА', 150, '#ff4f8a', 650, 850)], ('#ff4f8a', 30)), .9))

    def leaf(s, a=0): s.lf.matrix_world = T(W1 - .03, .97, 0) @ Rz(-a * D)

    def light(s, k=1.0): s._lamps(area((-.4, -1.7, 2.6), (0, .5, .6), 1.7, 88 * k, '#fff0dc'), area((1.7, -1.8, 2.2), (.1, .5, .7), 1.0, 40 * k, '#ffc0a0'), area((-1.55, 1.7, 1.9), (0, -.2, .5), 1.0, 32 * k, '#8ab0ff', 1.2), point((.6, 1.1, 1.6), 9 * k, '#ffc070', .25), point((0, .5, 2.2), 10 * k, '#ffb080', .25))


# ================================================================ props
class Stool(Prop):
    def build(s, h=.42, col='#ffcf6a'):
        m = mat('stool' + col, col, .45, coat=.3); lathe('sts', [(h - .05, .001), (h - .05, .19), (h, .2), (h, 0)], m, s.root); [obj('stl', *sweep([(a * .12, b * .12, h - .04), (a * .17, b * .17, .0)], .022, 10)[:2], m, s.root) for a in (-1, 1) for b in (-1, 1)]


class Table(Prop):
    """round, with a cloth; top at z = h"""
    def build(s, r=.52, h=.56, col=('#ffffff', '#e83a5a')):
        n = 256; Y, X = np.mgrid[0:n, 0:n]; c = np.where((((X // 32) + (Y // 32)) % 2 == 0)[..., None], lin(col[0]) ** .4545, lin(col[1]) ** .4545).astype('f4'); m = mat('tcl' + col[1], rough=.7, img=image('tcl' + col[1], c), scale=(2, 2), sheen=.3); t = np.linspace(0, 2 * pi, 121); rr = np.linspace(0, 1, 9)
        V = [np.stack([r * q * np.cos(t), r * q * np.sin(t), 0 * t + h], 1) for q in rr] + [np.stack([(r + .012 + q * (.02 + .018 * np.sin(t * 14))) * np.cos(t), (r + .012 + q * (.02 + .018 * np.sin(t * 14))) * np.sin(t), 0 * t + h - .01 - .17 * q], 1) for q in np.linspace(0, 1, 7)]; V = np.concatenate(V); uv = np.concatenate([np.stack([q * r * np.cos(t), q * r * np.sin(t)], 1) for q in list(rr) + [1 + .33 * k for k in np.linspace(0, 1, 7)]]) * .9 + .5
        obj('tblc', V, grid_faces(16, 121, False), m, s.root, uv=uv); lathe('tblg', [(0, .001), (0, .26), (.03, .24), (.08, .06), (h - .02, .05)], mat('wood', '#8a4a20', .35, bump=(9, .1, .01), coat=.4), s.root)


def cut_mat(): return mat('cutl', 'Col', .6, coat=.15, bump=(60, 1., .007))
def crust(V, seed=0):
    """fried crumbs: golden with dark specks, three grill stripes across"""
    n = noise(V, 160, seed) * .6 + noise(V, 420, seed + 3) * .4; c = mix(np.array(lin('#b8641c')), np.array(lin('#f0ac48')), ss(.3, .7, n)); st = np.max([ss(.0085, .0045, np.abs(V[:, 0] - x + (noise(V, 40, seed + 5) - .5) * .008)) for x in (-.034, 0, .034)], 0) * ss(.0, .012, V[:, 2]); return mix(c, np.array(lin('#5a2408')), .85 * st)


class Cutlets(Prop):
    """a plate with a heap on salad: .level(n) shows the first n of 20"""
    N = 20
    def build(s):
        lathe('cpl', [(0, .001), (0, .15), (.02, .26), (.03, .262), (.012, .15), (.012, 0)], mat('china', '#ffffff', .15, coat=1), s.root); m = cut_mat(); r = RND(12); s.c = []
        q, t = [x.ravel() for x in np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 2 * pi, 181), indexing='ij')]; R = .10 + (.128 + .012 * np.sin(t * 5 + 1)) * q; z = .022 + .022 * q + .016 * q * np.sin(t * 17) + .006 * q * np.sin(t * 31 + 2)
        obj('sld', np.stack([R * np.cos(t), R * np.sin(t), z], 1).astype('f4'), grid_faces(9, 181, False), mat('salad', 'Col', .5, coat=.3), s.root, col=mix(np.array(lin('#d8f08a')), np.array(lin('#3fa52c')), ss(.2, .9, q)))
        for z, n, R in ((.050, 9, .148), (.050, 1, 0), (.092, 6, .098), (.132, 3, .055), (.166, 1, 0)):
            for i in range(n): a = i * 2 * pi / n + z * 20; V, F = ball((.074, .052, .024), n=40, m=64); o = obj('cut', V, F, m, s.root, col=crust(V, len(s.c))); o.matrix_local = T(R * math.cos(a), R * math.sin(a), z) @ Rz(a + pi / 2 + r.uniform(-.5, .5)) @ Rx(r.uniform(-.2, .2)); s.c.append(o)
        s.n = s.N
    def level(s, n): s.n = n; [setattr(o, 'hide_render', not s.vis or i >= n) for i, o in enumerate(s.c)]
    def show(s, on=True): super().show(on); s.level(s.n); return s


class Fork(Prop):
    """along +y from the grip, a cutlet on the end: .bite(0 | 1 | 2) = whole, bitten, gone"""
    def build(s):
        m = mat('steel', '#c8ced6', .25, metal=.9); obj('fh', *sweep([(0, -.06, 0), (0, .06, .004), (0, .14, 0)], [.013, .009, .008], 10, flat=1.6)[:2], m, s.root); [obj('ft', *sweep([(x * .4, .135, 0), (x, .16, 0), (x, .23, 0)], .0042, 7)[:2], m, s.root) for x in (-.021, -.007, .007, .021)]; cm = cut_mat(); V0, F0 = ball((.075, .055, .03), n=40, m=64); V1, F1 = clay(lambda Q: S(ell(Q, (0, .235, 0), (.075, .055, .03)), np.minimum(ell(Q, (.045, .285, 0), (.032, .032, .05)), ell(Q, (-.005, .3, 0), (.032, .032, .05))), .004), (-.09, .16, -.04), (.09, .31, .04), .005)[:2]; s.k = [obj('fc0', V0 + (0, .235, 0), F0, cm, s.root, col=crust(V0, 1)), obj('fc1', V1, F1, cm, s.root, col=crust(V1 - np.array((0, .235, 0), 'f4'), 1))]; s.b = 0; s.bite(0)
    def bite(s, b): s.b = b; [setattr(o, 'hide_render', not s.vis or i != b) for i, o in enumerate(s.k)]
    def show(s, on=True): super().show(on); s.bite(s.b); return s


class Ladle(Prop):
    """along +y from the grip"""
    def build(s): m = mat('steel', '#c8ced6', .25, metal=.9); obj('lh', *sweep([(0, -.1, 0), (0, .12, .0), (0, .3, .02)], .013, 10, flat=1.5)[:2], m, s.root); o = lathe('lb', [(0, .001), (.01, .05), (.04, .075), (.06, .08), (.06, .072), (.03, .06), (.012, 0)], m, s.root); o.matrix_local = T(0, .36, -.03)


class Bow(Prop):
    def build(s, parent=None):
        s.root.parent = parent; m = mat('bowp', '#ff3f8f', .4, coat=.3, sheen=.4); obj('bw', *clay(lambda Q: U(np.minimum(cone(Q, (-.01, 0, 0), (-.085, 0, .012), .012, .05, ((0, 1, 0), .5)), cone(Q, (.01, 0, 0), (.085, 0, .012), .012, .05, ((0, 1, 0), .5))), ell(Q, (0, -.005, 0), (.026, .026, .026)), .012), (-.15, -.05, -.06), (.15, .05, .08), .004), m, s.root)


class Tag(Prop):
    """the plate «АРНОЛЬД» in front (-y)"""
    def build(s, parent=None, w=.15):
        s.root.parent = parent; h = w * .42; box('tg', (0, 0, 0), (w, .014, h), GOLD(), .012, s.root); plane('tgt', (0, -.0076, 0), w * .94, h * .86, 0, pic('tgt', txt(600, 230, '#ffd84a', [('АРНОЛЬД', 122, '#7a1010', 300, 118)], ('#c08010', 10)), .35, emit=.12), s.root)


class Collar(Prop):
    """the same collar for a big neck: sits on Valera's shirt; .show(False) until the promotion"""
    def build(s, v):
        s.root.parent = v.torso; f = lambda Q: np.minimum(ell(Q, (0, -.045, .2), (.265, .255, .235)), ell(Q, (0, .0, .375), (.235, .17, .125))); a = np.linspace(-pi, pi, 49); dr = np.stack([np.sin(a), -np.cos(a), 0 * a], 1).astype('f4'); z = np.minimum(.500 - .145 * np.cos(a), .525); r = np.full(49, .4)
        for _ in range(60): P_ = dr * r[:, None] + np.stack([0 * a, 0 * a, z], 1); r = np.maximum(r - np.clip(f(P_.astype("f4")) - .012, -.02, .02) * .7, .06)
        P_ = dr * r[:, None] + np.stack([0 * a, 0 * a, z], 1); obj('vcol', *sweep(P_, .017, 12, flat=1.3, cap=False)[:2], mat('collar', '#e0182c', .35, coat=.6), s.root); s.tag = Tag(s.root, .2); p = P_[24]; s.tag.root.matrix_local = T(p[0], p[1] - .058, p[2] - .055) @ Rx(-.62); s.tag.objs and None
    def show(s, on=True): super().show(on); s.tag.show(on); return s


class Scales(Prop):
    """floor scales; .kg(x) turns the needle"""
    def build(s):
        box('scb', (0, 0, .035), (.42, .36, .06), mat('scb', '#ff7a1a', .3, coat=.6), .025, s.root); box('scp', (0, .05, .07), (.36, .22, .014), mat('blk', '#15151a', .3), .006, s.root); s.dial = empty('dial', s.root); s.dial.matrix_local = T(0, -.2, .1) @ Rx(-.55); im = Image.new('RGB', (420, 420), '#fffdf2'); d = ImageDraw.Draw(im)
        for i in range(11): q = math.radians(-120 + i * 24); d.line([(210 + 150 * math.sin(q), 210 - 150 * math.cos(q)), (210 + 185 * math.sin(q), 210 - 185 * math.cos(q))], fill='#111', width=9); d.text((210 + 118 * math.sin(q), 210 - 118 * math.cos(q)), str(i), font=ImageFont.truetype(F1, 40), fill='#c01020' if i > 6 else '#111', anchor='mm')
        d.text((210, 330), 'КОТ, кг', font=ImageFont.truetype(F1, 38), fill='#1c3f8c', anchor='mm'); t = np.linspace(0, 2 * pi, 49); V = np.concatenate([[[0, 0, 0]], np.stack([.13 * np.sin(t), 0 * t, .13 * np.cos(t)], 1)]); F = np.array([[0, i + 1, i + 2] for i in range(48)], 'i4')[:, ::-1]; obj('dl', V, F, pic('dl', im, .3, .25), s.dial, uv=np.stack([.5 + V[:, 0] / .26, .5 + V[:, 2] / .26], 1), smooth=False); obj('dlr', *sweep(V[1:], .016, 10, cap=False)[:2], mat('steel', '#c8ced6', .25, metal=.9), s.dial); s.nd = empty('nd', s.dial); box('ndl', (0, -.006, .045), (.009, .006, .11), mat('rednd', '#e01020', .4), .002, s.nd)
    def kg(s, x): s.nd.rotation_euler = (0, (-120 + 24 * x) * D, 0)


class SpyBox(Prop):
    """a box as tall as a man, a slit for the eyes, no bottom; stands .16 above the floor on his legs"""
    W, DP, H, Z0, SZ = 1.14, .78, 1.42, .2, (1.12, 1.29)
    def build(s):
        W, DP, H, Z0, (a, b) = s.W, s.DP, s.H, s.Z0, s.SZ; m = mat('carton', '#d99a55', .85, bump=(60, .2, .002)); m2 = mat('carton2', '#c07f3c', .9); Z1 = Z0 + H
        for c, z in (((-W / 2, 0, Z0 + H / 2), (.014, DP, H)), ((W / 2, 0, Z0 + H / 2), (.014, DP, H)), ((0, DP / 2, Z0 + H / 2), (W, .014, H)), ((0, -DP / 2, (Z0 + a) / 2), (W, .014, a - Z0)), ((0, -DP / 2, (b + Z1) / 2), (W, .014, Z1 - b)), ((-W / 2 + .06, -DP / 2, (a + b) / 2), (.12, .014, b - a)), ((W / 2 - .06, -DP / 2, (a + b) / 2), (.12, .014, b - a)), ((0, 0, Z1), (W, DP, .014))): box('sb', c, z, m, .004, s.root)
        box('tape', (0, 0, Z1 + .008), (.09, DP + .01, .006), mat('tape', '#e8d8a0', .3, coat=.6), .001, s.root); plane('sbl', (0, -DP / 2 - .0085, .72), .62, .5, 0, pic('sbl', txt(744, 600, '#ffe9c0', [('КОРОБКА', 128, '#c01030', 372, 110), ('обычная', 84, '#111', 372, 235), ('ВНУТРИ НИКОГО', 78, '#1c3f8c', 372, 370), ('НЕТ', 120, '#1c3f8c', 372, 490)], ('#c01030', 12)), .8), s.root); s.lamp = point((0, 0, -5), 0, '#ffd0a0', .1)
