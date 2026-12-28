"""The cast as vinyl toys (owner, 26.12.2026): Valera (retired praporshchik) and the cat Dembel. Real 3D, posed frame by frame.
  v = Valera(); v.set(x=0, y=0, yaw=0, hr=(…), look=(0, 0), brow=.2, talk=.5)      every argument is optional, angles in degrees
Local space: feet on z = 0, facing -y, 'l' / 'r' = x > 0 / x < 0 (as the viewer sees them from the front: r is on the left)."""
import math
import numpy as np
from mathutils import Matrix, Vector
from .core import *
import paths as P

D = math.pi / 180


def cached(name, fn):
    f = P.build('toy', f'{name}.npz')
    if os.path.exists(f): z = np.load(f); return [z[k] for k in z.files]
    r = fn(); np.savez(f, *r); return list(r)


def vnormals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], n)
    return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-9)


def fur(V, F, n, flow, L, w, col, seed=1, var=0.16, keep=None, curl=0.3, flat=0.6):
    """clay tufts all over a surface; flow(p, nrm) -> direction, col = base colour (linear)"""
    N = vnormals(V, F); r = np.random.RandomState(seed); idx = np.arange(len(V)) if keep is None else np.where(keep(V, N))[0]; idx = r.permutation(idx); pts = []
    mind = math.sqrt(0.5 * len(idx) / max(n, 1)) * 0.004
    for i in idx:
        if len(pts) >= n: break
        if pts and np.min(np.linalg.norm(V[pts] - V[i], axis=1)) < mind: continue
        pts.append(i)
    out = []
    for i in pts:
        d = nrm(np.asarray(flow(V[i], N[i])) + r.normal(size=3) * 0.18); d = nrm(d - N[i] * (d @ N[i]) * 0.8); k = r.uniform(0.75, 1.25)
        a, f = lock(V[i] - N[i] * w * 0.35, d, N[i], L * k, w * r.uniform(0.85, 1.2), curl, flat); out.append((a, f, np.asarray(col) * (1 + r.uniform(-var, var))))
    return out


def ik(a, b, l1, l2, pole):
    """elbow / knee point for a -> b"""
    a, b = np.asarray(a, 'f8'), np.asarray(b, 'f8'); d = b - a; L = min(np.linalg.norm(d), (l1 + l2) * 0.995); u = nrm(d); b = a + u * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(l1 * l1 - x * x, 0)); p = np.asarray(pole, 'f8'); p = nrm(p - u * (p @ u)); return a + u * x + p * h, b


# ---------------------------------------------------------------- eyes
class Eye:
    def __init__(s, name, head, c, r, iris, lid, slit=False, tilt=0.0, sc=(1, 1, 1)):
        n, m = 60, 64; V, F = ball(1.0, n=n, m=m); s.th = np.repeat(np.linspace(0, pi, n), m); s.ph = np.tile(np.linspace(0, 2 * pi, m, endpoint=False), n); s.iris = [lin(x) for x in iris]; s.slit = slit
        V = V[:, [0, 2, 1]] * (1, -1, 1); s.pup = None; s.base = empty(name, head); s.base.matrix_local = T(*c) @ Ry(tilt * D) @ Sc(r * sc[0], r * sc[1], r * sc[2])
        a = np.minimum(s.th, 1.08); s.o = obj(name + 'b', V, F, None, s.base, uv=np.stack([.5 + .45 * a * np.cos(s.ph), .5 + .45 * a * np.sin(s.ph)], 1)); s.pupil(0.42)
        hi = []      # glints lie flat on the ball, lower than the lids (radius < 1.07), so a half-shut lid covers them
        for d, r_ in (((-.3, -.93, .36), .15), ((.24, -.942, -.27), .063)):
            d = nrm(np.array(d)); a_ = nrm(np.cross(d, (0, 0, 1))); b_ = np.cross(a_, d); W, G = ball((r_, .05, r_), n=16, m=24); hi.append(((np.outer(W[:, 0], a_) - np.outer(W[:, 1], d) + np.outer(W[:, 2], b_) + d * .993).astype('f4'), G))
        s.hi = obj(name + 'h', *merge(hi)[:2], mat('hi', '#ffffff', emit=2.2), s.base)
        L = 1.07; ph = np.linspace(0, pi, 30); th = np.linspace(0, pi, 34); H, A = np.meshgrid(th, ph, indexing='ij'); S_ = np.stack([np.cos(H), -np.sin(H) * np.cos(A), np.sin(H) * np.sin(A)], -1).reshape(-1, 3) * L
        rim = np.stack([np.cos(th), -np.sin(th), th * 0], 1) * (L + 0.01); R_, Fr, _ = sweep(rim[1:-1], 0.075, 10, cap=True); VV, FF, _, _ = merge([(S_.astype('f4'), grid_faces(34, 30, False)[:, ::-1]), (R_, Fr)])
        s.up = obj(name + 'u', VV, FF, lid, s.base); s.lo = obj(name + 'd', VV * (1, 1, -1) * 0.995, [f[:, ::-1] for f in FF], lid, s.base)

    def pupil(s, p):
        """crisp iris: a texture in the azimuthal projection of the ball, one image per pupil size"""
        p = round(p * 20) / 20
        if p == s.pup: return
        s.pup = p; k = f'iris{s.iris[0][0]:.3f}_{s.slit}_{p}'; n = 512; Y, X = np.mgrid[0:n, 0:n]; X = (X + .5) / n - .5; Y = .5 - (Y + .5) / n; an = np.hypot(X, Y) / .45; q = an / .62
        if k not in bpy.data.materials:
            ct, sn = X / .45 / .62, Y / .45 / .62; w = np.sqrt((ct / max(p * .62, .1)) ** 2 + (sn / (.55 + .4 * p)) ** 2) if s.slit else q / p; A = np.ones((n, n, 1), 'f4'); srgb = lambda c: np.where(c < .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
            i0, i1 = srgb(s.iris[0]), srgb(s.iris[1]); ray = .5 + .5 * np.sin(np.arctan2(Y, X) * 26); c = mix(A * i0, A * i1, ss(.3, .95, q) * (.8 + .2 * ray)); c = mix(c, c * .3, ss(.84, .97, q)); c = mix(c, A * np.array((1, .985, .95)), ss(1.0, 1.03, q)); c = mix(c, A * .015, ss(1.02, .97, w))
            mat(k, rough=.1, coat=1.0, img=image(k, c))
        s.o.data.materials.clear(); s.o.data.materials.append(bpy.data.materials[k])

    def set(s, yaw, pitch, lid, low=0.0, lt=0.0, wide=0.0):
        """yaw / pitch of the gaze, lid 0 = open … 1 = shut, lt = lid tilt (deg, + = angry inner corner down on this side)"""
        s.o.matrix_local = Rz(yaw * D) @ Rx(-pitch * D)
        s.up.matrix_local = Ry(lt * D) @ Rx((-62 - 16 * wide + 100 * lid) * D); s.lo.matrix_local = Rx((56 + 10 * wide - 40 * low - 16 * lid) * D)


def head_meshes(name, base, mouth, colour, lo, hi, h, shapes):
    """one base field + a set of carved mouths -> replacement heads (like in stop motion)"""
    def go():
        L = np.asarray(lo, 'f4'); n = np.ceil((np.asarray(hi) - L) / h).astype(int) + 1; g = [L[i] + h * np.arange(n[i], dtype='f4') for i in range(3)]
        Q = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3); B = base(Q); out = []
        for sh in shapes:
            f = B.copy(); c = np.where((np.abs(Q[:, 0]) < .2) & (Q[:, 1] < -.02) & (Q[:, 2] < .02))[0]; f[c] = S(B[c], mouth(Q[c], *sh), 0.012); v, k, _, _ = marching_cubes(f.reshape(n), 0.0); V = (v * h + L).astype('f4')
            out += [V, k[:, ::-1].astype('i4'), colour(V, mouth(V, *sh)).astype('f4')]
        return out
    r = cached(name, go); return [r[i:i + 3] for i in range(0, len(r), 3)]


class Toy:
    TONGUE = -1
    def head_pose(s, M, yaw, pitch, roll): s.head.matrix_world = M @ Rz(yaw * D) @ Rx(pitch * D) @ Ry(roll * D)

    def mouth(s, k):
        s.face.data = s.faces[k]; o = k >= s.OPEN0
        for j, q in enumerate(s.inner): q.hide_render = not o or (s.OPEN0 + 2 > k and s.TONGUE == j)

    def show(s, on):
        for o in s.all: o.hide_render = not on


# ================================================================ Valera
SK, SKR = lin('#f0a878'), lin('#e0553c')
FURC, MOU = lin('#8a5a34'), lin('#3a1c0e')


def v_base(Q):
    f = U(rbox(Q, (0, .01, .03), (.235, .215, .27), .17), ell(Q, (0, -.03, -.14), (.262, .235, .17)), .07)       # skull + jowls: one even egg, no dents
    f = U(f, ell(Q, (0, -.13, -.265), (.13, .11, .06)), .05); A = Q * (1, 1, 1); A = np.abs(A * (1, 0, 0)) + A * (0, 1, 1)
    f = U(f, ell(A, (.12, -.2, -.055), (.075, .05, .055)), .045); e = ell(A, (.262, .03, -.01), (.05, .04, .075)); e = S(e, ell(A, (.295, -.01, -.005), (.03, .03, .045)), .012); f = U(f, e, .02)
    f = S(f, ell(A, (.098, -.262, .085), (.082, .07, .075)), .03); f = U(f, cone(Q, (0, .02, -.2), (0, .03, -.42), .13, .14), .05)
    return U(f, ell(Q, (0, -.275, -.005), (.092, .088, .082)), .018)


def v_mouth(Q, o, w, sm):
    x = Q[:, 0] / w; z = Q[:, 2] - sm * x * x * .05 + .188; return ell(np.stack([Q[:, 0], Q[:, 1], z], 1), (0, -.235, -.35 * o * .09), (w, .11, .006 + .09 * o * .62))


def v_col(V, m):
    A = np.abs(V[:, 0]); n = noise(V, 60, 3) * .5 + noise(V, 150, 5) * .5; c = np.ones_like(V) * SK; c = mix(c, c * 0.9, ss(.4, .8, noise(V, 14, 2)) * .5)
    c = mix(c, np.ones_like(V) * lin('#e87a58'), np.exp(-(((A - .15) / .06) ** 2 + ((V[:, 2] + .045) / .05) ** 2)) * .75 * (V[:, 1] < 0)); c = mix(c, np.ones_like(V) * lin('#e87a58'), ss(.262, .3, A) * .6)
    nose = ss(.105, .082, np.linalg.norm((V - (0, -.29, -.005)) * (1, .9, 1.05), axis=1)); c = mix(c, np.ones_like(V) * SKR, nose)
    st = ss(-.06, -.14, V[:, 2]) * ss(.10, .0, V[:, 1]) * (1 - nose) * ss(-.38, -.3, V[:, 2]); c = mix(c, np.ones_like(V) * lin('#7d6a62'), st * (.5 + .3 * n))
    return mix(c, np.ones_like(V) * lin('#5c1014'), ss(.004, -.002, m) if m is not None else np.zeros(len(V)))


V_SHAPES = [(0, .055, .5), (0, .07, -.9), (.25, .062, .1), (.5, .068, .2), (.8, .075, .1), (1.15, .085, -.2), (.45, .1, .9)]     # shut, sour, small, mid, open, scream, grin


def hand(kind):
    """right hand pointing along +y (fingers), palm down (-z), thumb to +x"""
    def f(Q):
        d = ell(Q, (0, .045, 0), (.052, .058, .034))
        for i, x in enumerate((-.036, -.012, .012, .036)):
            L = (.056, .068, .07, .06)[i]; a = np.array((x, .082, 0)); s = x * 3
            if kind == 'open': p = [a, a + (s * .25, L * .6, .004), a + (s * .4, L, -.004)]
            elif kind == 'grip': p = [a, a + (s * .08, L * .5, -.022), a + (0, L * .55, -.056)]
            elif kind == 'point' and i == 3: p = [a, a + (0, L * .7, .002), a + (0, L * 1.35, 0)]
            else: p = [a - (0, .008, 0), a + (0, .02, -.022), a + (0, -.012, -.044)]
            r = .0185; g = np.minimum(cone(Q, p[0], p[1], r, r), cone(Q, p[1], p[2], r, r * .92)); d = U(d, g, .008)
        t = [(.036, .02, -.004), (.07, .05, -.012), (.078, .085, -.014)] if kind == 'open' else [(.036, .02, -.006), (.062, .05, -.026), (.03, .075, -.046)] if kind != 'point' else [(.036, .02, -.004), (.066, .055, -.02), (.05, .085, -.034)]
        d = U(d, np.minimum(cone(Q, t[0], t[1], .021, .02), cone(Q, t[1], t[2], .02, .018)), .012); return U(d, cone(Q, (0, -.05, 0), (0, .02, 0), .036, .042), .02)
    def go(): V, F = clay(f, (-.1, -.09, -.1), (.12, .2, .07), .004); return V, F, mix(np.ones_like(V) * SK, np.ones_like(V) * lin('#e88a64'), ss(.1, .16, V[:, 1]) * .6)
    return cached('hand2_' + kind, go)


class Valera(Toy):
    OPEN0 = 2; NAME, HEAD, LID, IRIS, BROW = 'valera', None, ('v_lid', '#dc8a62'), ('#58b4f0', '#1c62b8'), (1.0, MOU)      # a subclass (Tamara) brings her own head and clothes; BROW = brows (thickness, colour)

    def __init__(s):
        import bpy; before = set(bpy.data.objects); s.root = empty(s.NAME); s.head = empty('v_head', s.root); skin = mat('skin', 'Col', .42, bump=(90, .12, .002), sss=.25, coat=.12)
        s.faces = []
        for i, (V, F, c) in enumerate(head_meshes(*(s.HEAD or ('v_head7', v_base, v_mouth, v_col)), (-.36, -.4, -.45), (.36, .3, .35), .006, V_SHAPES)): me = bpy.data.meshes.new(f'v_face{i}'); set_mesh(me, V, F, c); me.materials.append(skin); s.faces.append(me)
        s.face = bpy.data.objects.new('v_face', s.faces[0]); bpy.context.scene.collection.objects.link(s.face); s.face.parent = s.head
        tv, tf = clay(lambda Q: rbox(Q, (0, -.2, -.186), (.052, .022, .014), .01), (-.08, -.25, -.22), (.08, -.15, -.15), .004)
        s.inner = [obj('v_teeth', tv, tf, mat('teeth', '#fff6e0', .25, coat=.5), s.head), obj('v_tongue', *ball((.05, .05, .022), (0, -.17, -.245)), mat('tongue', '#e0485a', .3), s.head)]
        lid = mat(*s.LID, .45, sss=.2); s.eyes = [Eye(f'v_eye{i}', s.head, (x, -.19, .082), .077, s.IRIS, lid) for i, x in enumerate((-.098, .098))]
        s.brows = [obj(f'v_brow{i}', None, None, mat('v_hair', 'Col', .6, bump=(120, .3, .003)), s.head) for i in (0, 1)]; s._moustache(); s._hat(); s._body(skin); s.all = [o for o in bpy.data.objects if o not in before]

    def _moustache(s):
        parts = []; r = np.random.RandomState(4)
        for sx in (-1, 1):                              # stays well inside the cheeks: the outline of the head is not touched
            for k in range(9):
                a = k / 8; C = curve([(sx * .006, -.305 + a * .012, -.082 - a * .045), (sx * (.06 + .01 * a), -.312 + .008 * a, -.1 - a * .055), (sx * (.125 + .012 * (1 - a)), -.272, -.115 - a * .03), (sx * (.165 + .012 * (1 - a)), -.232, -.088 + .012 * (1 - a))], 14)
                t = np.linspace(0, 1, 14); parts.append((*sweep(C, .021 * (np.sin((t * .84 + .14) * pi) ** .6) + .002, 10, flat=.9)[:2], MOU * r.uniform(.75, 1.7)))
        V, F, c, _ = merge(parts); s.mou = obj('v_mou', V, F, mat('v_hair', 'Col', .6), s.head, col=c)

    def _hat(s):
        def crown(Q): f = rbox(Q, (0, .02, .3), (.235, .22, .13), .11); return U(f, ell(Q, (0, .02, .4), (.12, .11, .05)), .05)
        def furb(Q):
            A = np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1); f = rbox(Q @ np.array([[1, 0, 0], [0, .97, -.23], [0, .23, .97]], 'f4').T, (0, -.182, .305), (.175, .034, .085), .032)
            band = S(rbox(Q, (0, .02, .205), (.268, .252, .042), .04), rbox(Q, (0, .02, .2), (.21, .195, .2), .1), .01); f = U(f, band, .025)
            return U(f, rbox(np.where(Q[:, :1] < 0, A, A * 0 + 9), (.262, .04, .31), (.032, .12, .1), .03), .03)                       # the right flap is tied up …
        def flap(Q): q = (Q - np.array((.27, .03, .235), 'f4')) @ np.array(Ry(-22 * D).to_3x3(), 'f4'); return rbox(q, (.12, 0, 0), (.135, .085, .03), .03)     # … the left one sticks out sideways
        cr = cached('v_crown', lambda: clay(crown, (-.3, -.28, .14), (.3, .32, .5), .008)); obj('v_crown', *cr, mat('hat', '#4c7a34', .75, sheen=.4, bump=(160, .35, .003)), s.head); base = FURC
        fm = mat('fur', 'Col', .75, sheen=.35); sv, sf = cached('v_furb', lambda: clay(furb, (-.34, -.34, .1), (.34, .32, .46), .008)); up = lambda p, n: (p[0] * .5, -.25 if p[1] < -.1 else .1, .75)
        pv, pf = cached('v_flap', lambda: clay(flap, (.2, -.1, .1), (.6, .16, .46), .008)); parts = [(sv, sf, base * .8), (pv, pf, base * .8)]
        parts += fur(sv, sf, 330, up, .058, .017, base, 1, keep=lambda V, N: (N @ np.array((0, 0, 1)) > -.75) & (np.linalg.norm(V[:, :2] - (0, .02), axis=1) > .2))
        parts += fur(pv, pf, 120, lambda p, n: (1, 0, .35), .055, .017, base, 2); V, F, c, _ = merge(parts); obj('v_fur', V, F, fm, s.head, col=c)
        g = mat('gold', '#ffc23a', .22, metal=.9); M = T(0, -.262, .315) @ Rx(-13 * D); a = np.linspace(0, 2 * pi, 11)[:-1]
        vs = np.array([[0, -.03, 0]] + [[(.052 if i % 2 == 0 else .024) * math.sin(q), -.012, (.052 if i % 2 == 0 else .024) * math.cos(q)] for i, q in enumerate(a)] + [[(.052 if i % 2 == 0 else .024) * math.sin(q), .02, (.052 if i % 2 == 0 else .024) * math.cos(q)] for i, q in enumerate(a)], 'f4')
        fs = [[0, 1 + i, 1 + (i + 1) % 10] for i in range(10)]; fq = [[1 + i, 11 + i, 11 + (i + 1) % 10, 1 + (i + 1) % 10] for i in range(10)]; bv = ball((.062, .018, .062), n=14, m=24)
        o = obj('v_star', *merge([(vs * 1.02 - (0, .012, 0), [np.array(fs, 'i4'), np.array(fq, 'i4')])])[:2], mat('redenamel', '#e01820', .2, coat=1), s.head, smooth=False); o.matrix_local = M; o = obj('v_cock', *bv, g, s.head); o.matrix_local = M

    def _body(s, skin):
        def shirt(Q):
            f = U(ell(Q, (0, -.045, .2), (.265, .255, .235)), ell(Q, (0, .0, .375), (.235, .17, .125)), .1); f = U(f, cone(Q, (0, .01, .42), (0, .012, .5), .125, .12), .04)
            f = np.maximum(f, -(Q[:, 2] - (.115 + .03 * np.cos(Q[:, 0] * 9) * (Q[:, 1] < 0) + .008 * np.sin(Q[:, 0] * 40))))           # too short for the belly
            return S(f, np.maximum(ell(Q, (0, -.045, .2), (.25, .24, .22)), Q[:, 2] - .17), .008)
        def belly(Q): f = ell(Q, (0, -.05, .175), (.252, .245, .215)); return S(f, ell(Q, (0, -.288, .098), (.018, .03, .018)), .012)
        sv, sf = cached('v_shirt3', lambda: clay(shirt, (-.3, -.34, .05), (.3, .26, .54), .007)); uv = np.stack([np.arctan2(sv[:, 0], -sv[:, 1]) / (2 * pi), sv[:, 2]], 1); s.torso = empty('v_torso', s.root)
        h = 256; y = np.linspace(0, 1, h, endpoint=False)[:, None]; st = np.where(np.abs(y - .5) < .23, 1, 0); im = (1 - st)[..., None] * np.array((.97, .96, .93)) + st[..., None] * np.array((.05, .24, .72)); im = np.repeat(im, 8, 1)
        kn = 64; X, Y = np.meshgrid(np.arange(kn) / kn, np.arange(kn) / kn); H = .5 + .5 * np.abs(np.sin((X + np.abs(Y - .5) * .5) * 2 * pi)) * (.6 + .4 * np.sin(Y * 2 * pi) ** 2); s.kn = image('knit', H, True)
        m = mat('telnik', rough=.85, img=image('telnik', im), scale=(1, 14), sheen=.3); N, K = m.node_tree.nodes, m.node_tree.links; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (80, 60, 1); K.new(next(q for q in N if q.type == 'UVMAP').outputs[0], mp.inputs[0])
        t = N.new('ShaderNodeTexImage'); t.image = s.kn; K.new(mp.outputs[0], t.inputs[0]); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .004; K.new(t.outputs[0], b.inputs['Height']); K.new(b.outputs[0], next(q for q in N if q.type == 'BSDF_PRINCIPLED').inputs['Normal'])
        obj('v_shirt', sv, sf, m, s.torso, uv=uv); bv, bf = cached('v_belly2', lambda: clay(belly, (-.29, -.33, -.06), (.29, .22, .42), .007)); obj('v_belly', bv, bf, skin, s.torso, col=np.ones_like(bv) * SK)
        s.sl = [obj(f'v_sleeve{i}', None, None, m, s.root) for i in (0, 1)]; s.pants = obj('v_pants', None, None, mat('navy', '#1c3f8c', .7, sheen=.35, bump=(220, .2, .002)), s.root); s.strp = obj('v_strp', None, None, mat('white', '#ffffff', .6), s.root)
        s.hands = []
        for i in (0, 1):
            d = {}
            for k in ('open', 'fist', 'point', 'grip'): V, F, c = hand(k); q = np.array((-1 if i else 1, 1, 1)); d[k] = obj(f'v_hand{i}{k}', V * q * 1.25, F[:, ::-1] if i else F, skin, s.root, col=c)
            s.hands.append(d)
        def slip(Q): f = U(ell(Q, (0, -.06, .035), (.075, .135, .055)), ell(Q, (0, .05, .02), (.062, .09, .03)), .03); f = np.maximum(f, -Q[:, 2]); return f
        V, F = cached('v_slip', lambda: clay(slip, (-.1, -.22, -.01), (.1, .16, .11), .005)); ck = (np.floor(V[:, 0] * 45 + 50) + np.floor((V[:, 1] - V[:, 2]) * 45 + 50)) % 2; c = np.where(ck[:, None] > 0, lin('#b8322a'), lin('#5a1e18')); c = np.where(V[:, 2:] < .014, lin('#2a1a14'), c)
        s.feet = [obj(f'v_foot{i}', V, F, mat('slip', 'Col', .8, sheen=.5, bump=(150, .3, .003)), s.root, col=c) for i in (0, 1)]; g = mat('gold', '#ffc23a', .22, metal=.9)
        mv, mf = ball((.042, .012, .042), (.125, -.215, .3)); o = obj('v_medal', mv, mf, g, s.torso); rb = clay(lambda Q: rbox(Q, (.125, -.2, .355), (.028, .014, .024), .006), (.08, -.24, .32), (.17, -.16, .4), .004); obj('v_ribbon', *rb, mat('ribbon', '#ff4a1c', .5), s.torso)

    def set(s, x=0, y=0, z=0, yaw=0, pitch=0, roll=0, lean=0, side=0, turn=0, bob=0, hr=(-.36, -.12, .5), hl=(.36, -.12, .5), hands=('open', 'open'), palm=((0, 0, -1), (0, 0, -1)), feet=((-.13, 0, 0, -12), (.13, 0, 0, 12)),
            head=(0, 0, 0), look=(0, 0), lid=.36, low=.12, brow=0., angry=0., wide=0., mouth=0, M=None, elbow=((-1, .5, -.5), (1, .5, -.5)), wdir=(None, None), neck=0):
        s.root.matrix_world = M if M is not None else T(x, y, z) @ Rz(yaw * D) @ Rx(pitch * D) @ Ry(roll * D); W = s.root.matrix_world; Tm = T(0, 0, .4 + bob) @ Rx(lean * D) @ Ry(side * D) @ Rz(turn * D); s.torso.matrix_local = Tm
        s.head_pose(W @ Tm @ T(0, -.01 - neck, .72), head[0], -head[1], head[2])
        for i, e in enumerate(s.eyes): e.set(look[0], look[1], lid if not isinstance(lid, tuple) else lid[i], low, (angry * 16) * (1 if i == 0 else -1), wide)
        for i, q in enumerate((-1, 1)):
            b = brow if not isinstance(brow, tuple) else brow[i]; t = np.linspace(0, 1, 12); C = np.stack([q * (.028 + .15 * t), -.268 + .06 * t ** 2, .163 + b * .05 + (.018 * np.sin(t * pi)) + angry * (.05 * t - .038)], 1); prt = []
            for k in range(3): prt.append((*sweep(C + (0, -.004 * k, (k - 1) * .013), (.023 - .003 * k) * s.BROW[0] * np.sin((t * .8 + .16) * pi) ** .5, 9)[:2], s.BROW[1] * (1 + .35 * k)))
            V, F, c, _ = merge(prt); set_mesh(s.brows[i].data, V, F, c)
        s.mouth(int(mouth))
        for i, q in enumerate((-1, 1)):
            sh = ap(Tm, [(q * .205, .0, .385)])[0]; tg = (hr, hl)[i]; el, w = ik(sh, tg, .235, .215, elbow[i]); P0 = ap(Tm, [(q * .1, .0, .4)])[0]; C = curve([P0, sh, sh * .35 + el * .65 + (0, 0, .006), el, el * .4 + w * .6, w] if wdir[i] is None else [P0, sh, sh * .35 + el * .65 + (0, 0, .006), el, el * .5 + (w - nrm(wdir[i]) * .075) * .5, w - nrm(wdir[i]) * .075, w + nrm(wdir[i]) * .004], 34)
            t = np.linspace(0, 1, 34); R = np.interp(t, [0, .2, .55, .8, .93, 1], [.09, .098, .076, .068, .07, .06]); V, F, uv = sweep(C, R, 26, up=(0, 1, .2)); set_mesh(s.sl[i].data, V, F, uv=uv)
            d = nrm(w - el) if wdir[i] is None else nrm(wdir[i]); s.wr = getattr(s, 'wr', [0, 0]); H = frame(w - d * .012, d, -np.asarray(palm[i], 'f8')); s.wr[i] = W @ H
            for k, o in s.hands[i].items(): o.hide_render = k != hands[i]; o.matrix_local = H
        hp, ft = [], []
        for i, q in enumerate((-1, 1)):
            f = feet[i]; s.feet[i].matrix_local = T(*f[:3]) @ Rz(f[3] * D) @ Rx((f[4] if len(f) > 4 else 0) * D); a = np.array((f[0], f[1] + .035, f[2] + .075)); h = np.array((q * .105, .0, .4 + bob)); kn, _ = ik(h, a, .2, .2, (q * .35, -1, 0)); hp.append((h, kn, a))
        if s.pants is None: return
        def pants(Q):
            f = ell(Q, ap(Tm, [(0, -.02, .03)])[0], (.246, .215, .135))
            for h, k, a in hp: f = U(f, U(cone(Q, h, k, .125, .1), cone(Q, k, a, .1, .088), .03), .05); f = U(f, ell(Q, a + (0, -.012, .012), (.1, .1, .038)), .02)
            return f
        al = np.array([p for h in hp for p in h]); V, F = clay(pants, np.minimum(al.min(0) - .17, (-.28, -.27, .24)), np.maximum(al.max(0) + .17, (.28, .24, .6)), .013); set_mesh(s.pants.data, V, F); prt = []
        for i, q in enumerate((-1, 1)):
            h, k, a = hp[i]
            for j in (-1, 0, 1):
                Z = curve([h + (0, 0, .06), h * .5 + k * .5, k, k * .4 + a * .6, a + (0, 0, .02)], 22); r = np.interp(np.linspace(0, 1, 22), [0, .25, .5, .8, 1], [.137, .118, .103, .096, .101]); dr = nrm((q, .1 + j * .3, 0)); prt.append(sweep(Z + r[:, None] * dr, .0072, 6)[:2])
        V, F, _, _ = merge(prt); set_mesh(s.strp.data, V, F)


# ================================================================ the cat
OR, ORD, CR = lin('#ff8a1e'), lin('#b8440a'), lin('#fff1dc')


def c_base(Q):
    A = np.abs(Q * (1, 0, 0)) + Q * (0, 1, 1); f = U(ell(Q, (0, 0, 0), (.262, .215, .2)), ell(A, (.13, -.04, -.06), (.135, .15, .115)), .06)
    ear = cone(A, (.155, .015, .13), (.205, .02, .285), .085, .02, ((0, 1, 0), .5)); ear = S(ear, cone(A, (.158, -.052, .15), (.2, -.03, .255), .052, .012, ((0, 1, 0), .6)), .01); f = U(f, ear, .03)
    f = S(f, ell(A, (.095, -.232, .035), (.08, .06, .08)), .025); f = U(f, ell(A, (.046, -.2, -.075), (.062, .06, .05)), .02); f = U(f, ell(Q, (0, -.175, -.125), (.055, .05, .04)), .03)      # muzzle: two soft puffs and a chin
    return f                                            # no neck here: a stub on the head swung out over the collar when he looked up; the neck belongs to the body


def c_mouth(Q, o, w, sm):
    x = Q[:, 0] / w; z = Q[:, 2] - sm * np.abs(x) ** 1.6 * .022 + .114; return ell(np.stack([Q[:, 0], Q[:, 1], z], 1), (0, -.225, -.022 * o), (w, .075, .0045 + .034 * o))


def c_col(V, m):
    A = np.abs(V[:, 0]); O = np.ones_like(V); X, Y, Z = V.T; c = mix(O * OR, O * lin('#ffa53a'), ss(-.05, .15, Z) * .35)
    def stripe(d, w): return ss(w, w * .45, np.abs(d))
    top = ss(.105, .15, Z) * ss(.02, -.02, Y - .12); f = np.maximum.reduce([stripe(X, .017), stripe(A - .052 - (Z - .12) * .12, .014)]) * top * ss(.26, .2, Z)                    # the tabby M on the forehead
    for k in range(3): f = np.maximum(f, stripe(Z - (.045 - .055 * k) + (A - .2) * .35, .012) * ss(.185, .215, A) * ss(.2, .1, Y))
    for k in range(3): f = np.maximum(f, stripe(Y - (.06 + .06 * k), .014) * ss(.04, .1, Z))
    c = mix(c, O * ORD, f * .9); w = ss(.02, -.012, U(ell(V, (0, -.2, -.1), (.118, .12, .085)), ell(np.stack([A, Y, Z], 1), (.1, -.13, -.13), (.085, .1, .06)), .04)); c = mix(c, O * CR, w)
    ear = ss(.004, -.006, cone(np.stack([A, Y * 0, Z], 1), (.162, 0, .15), (.2, 0, .258), .046, .01)) * ss(.0, -.012, Y) * ss(.125, .15, Z); c = mix(c, O * lin('#ff8f8f'), ear)
    c = mix(c, O * lin('#ff9a8a'), np.exp(-(((A - .165) / .03) ** 2 + ((Z + .055) / .022) ** 2)) * .45 * (Y < 0)); return mix(c, O * lin('#7a1420'), ss(.003, -.002, m))


C_SHAPES = [(0, .05, 1.2), (0, .072, 2.1), (.3, .034, 1.), (.62, .042, 1.), (1., .05, 1.), (.55, .07, 1.7)]                       # shut, smirk, small, mid, open, grin


class Cat(Toy):
    OPEN0, TONGUE = 2, 0

    def __init__(s):
        import bpy; before = set(bpy.data.objects); s.root = empty('cat'); s.head = empty('c_head', s.root); m = mat('catfur', 'Col', .62, sheen=.5, bump=(70, .28, .004), sss=.08); s.faces = []
        for i, (V, F, c) in enumerate(head_meshes('c_head6', c_base, c_mouth, c_col, (-.32, -.3, -.3), (.32, .26, .34), .005, C_SHAPES)): me = bpy.data.meshes.new(f'c_face{i}'); set_mesh(me, V, F, c); me.materials.append(m); s.faces.append(me); s.base = V if i == 0 else s.base
        s.face = bpy.data.objects.new('c_face', s.faces[0]); bpy.context.scene.collection.objects.link(s.face); s.face.parent = s.head
        s.inner = [obj('c_tongue', *ball((.026, .03, .011), (0, -.178, -.155)), mat('tongue', '#e0485a', .3), s.head)]
        V, F, _, _ = merge([cone_mesh((x, -.232, -.108), (x * 1.02, -.236, -.132), .0075) for x in (-.022, .022)]); s.inner.append(obj('c_fang', V, F, mat('teeth', '#fff6e0', .25), s.head))
        lid = mat('c_lid', '#f07c18', .6, sheen=.4); s.eyes = [Eye(f'c_eye{i}', s.head, (x, -.155, .042), .088, ('#e6f23c', '#3fae2c'), lid, True, tilt=-6 * (1 if x > 0 else -1), sc=(.98, .9, 1.04)) for i, x in enumerate((-.1, .1))]
        nv, nf = clay(lambda Q: U(ell(Q, (0, -.262, -.03), (.026, .016, .013)), ell(Q, (0, -.262, -.042), (.012, .014, .014)), .012), (-.05, -.3, -.07), (.05, -.23, 0), .003); obj('c_nose', nv, nf, mat('cnose', '#ff6f86', .2, coat=.8), s.head)
        w = []
        for sx in (-1, 1):
            for k in range(3): w.append(sweep(curve([(sx * .075, -.235, -.066 - k * .016), (sx * .2, -.25, -.052 - k * .03), (sx * .33, -.2, -.05 - k * .052)], 12), np.linspace(.0034, .0008, 12), 6)[:2])
        V, F, _, _ = merge(w); obj('c_wh', V, F, mat('whisk', '#ffffff', .3), s.head); pr = []; r = np.random.RandomState(3)
        for sx in (-1, 1):                                                     # cheek ruffs and a quiff: sculpted, symmetrical
            for k in range(5): a = (-30 - k * 17) * D; pr.append((*lock((sx * (.2 + .02 * math.cos(a)), -.03 + .01 * k, -.045 - .026 * k), (sx * math.cos(a) * 1.1, .12, math.sin(a) * .8), (sx * .2, -.6, .5), .085 - (.006 if k < 3 else .011) * k, .026 if k < 3 else .021, .22, .6), OR * (1.05 - .05 * (k % 2)) if k < 3 else CR))
            for k in range(2): pr.append((*lock((sx * (.018 + k * .03), -.05, .178 - k * .006), (sx * (.35 + k * .5), -.55, .7), (0, -1, .3), .075 - k * .014, .02, .35, .7), ORD if k else OR))
        V, F, c, _ = merge(pr); obj('c_ruff', V, F, m, s.head, col=c); s.cloud = np.concatenate([V, s.base]); s.cloud = s.cloud[(s.cloud[:, 2] < -.05) & (s.cloud[:, 1] < .06)][::2]; s.brows = [obj(f'c_brow{i}', None, None, mat('c_brow', '#8c3206', .7), s.head) for i in (0, 1)]
        s.body = obj('c_body', None, None, m, s.root); s.tail = obj('c_tail', None, None, m, s.root); s.col = empty('c_col', s.root); a = np.linspace(0, 2 * pi, 40); V, F, _ = sweep(np.stack([np.cos(a) * .118, np.sin(a) * .11, a * 0], 1), .021, 12, flat=1.3, cap=False); obj('c_collar', V, F, mat('collar', '#e0182c', .35, coat=.6), s.col)
        s.medal = obj('c_medal', *ball((.04, .012, .04)), mat('gold', '#ffc23a', .22, metal=.9), s.col); s.all = [o for o in bpy.data.objects if o not in before]

    def collar(s, Tm, W):
        """the medal always hangs in front of the fur: the chin and the ruffs push it forward and down (owner, 27.12.2026: the fur cut through it when the head turned)"""
        s.col.matrix_local = Tm @ T(0, .003, .292) @ Rx(6 * D); C = ap((W @ s.col.matrix_local).inverted() @ s.head.matrix_world, s.cloud); y, z = -.146, -.058
        for _ in range(3):
            q = C[(np.abs(C[:, 0]) < .052) & (np.abs(C[:, 2] - z) < .052)]
            if not len(q) or q[:, 1].min() > y + .016: break
            y = max(min(y, q[:, 1].min() - .016), -.186); z -= .012
        s.medal.matrix_local = T(0, y, z) @ Rx((y + .146) * 160 * D)

    def on_brow(s, x, z):
        """a brow lies on the forehead and the lids (in profile it used to hang in the air): front surface y(x, z) of the head, .005 grid"""
        if not hasattr(s, 'front'):
            from scipy import ndimage as N
            V = s.base[s.base[:, 1] < .05]; i, j = np.round((V[:, 0] + .3) / .005).astype(int).clip(0, 120), np.round((V[:, 2] + .3) / .005).astype(int).clip(0, 130); G = np.full((121, 131), 9., 'f4'); np.minimum.at(G, (i, j), V[:, 1]); G = N.minimum_filter(G, 3); G[G > 8] = .05; s.front = N.gaussian_filter(G, 1.2)
        at = lambda x, z: s.front[np.round((x + .3) / .005).astype(int).clip(0, 120), np.round((z + .3) / .005).astype(int).clip(0, 130)]; z = np.array(z, 'f8')
        for _ in range(30): z = np.where(at(x, z) > -.10, z - .003, z)          # not over the top of the head
        e = 1 - ((np.abs(x) - .1) / .097) ** 2 - ((z - .042) / .104) ** 2; y = np.minimum(at(x, z), np.where(e > 0, -.155 - .09 * np.sqrt(e.clip(0)), 9)) - .003; t = np.linspace(-1, 1, len(x)); return np.stack([x, np.polyval(np.polyfit(t, y, 3), t), np.polyval(np.polyfit(t, z, 3), t)], 1)

    def set(s, x=0, y=0, z=0, yaw=0, pitch=0, roll=0, lean=0, side=0, bob=0, pr=(-.13, -.13, .2), pl=(.13, -.13, .2), feet=((-.085, -.03, 0), (.085, -.03, 0)), head=(0, 0, 0), look=(0, 0), lid=.42, low=.12, pupil=.45, brow=0., angry=0., wide=0., mouth=0,
            tail=0., tw=0., M=None, sc=1.0):
        s.root.matrix_world = (M if M is not None else T(x, y, z) @ Rz(yaw * D) @ Rx(pitch * D) @ Ry(roll * D)) @ Sc(sc); W = s.root.matrix_world; Tm = T(0, 0, .13 + bob) @ Rx(lean * D) @ Ry(side * D); s.head_pose(W @ Tm @ T(0, -.02, .5), head[0], -head[1], head[2]); s.collar(Tm, W)
        for i, e in enumerate(s.eyes): e.pupil(pupil); e.set(look[0], look[1], lid if not isinstance(lid, tuple) else lid[i], low, (5 + angry * 14) * (1 if i == 0 else -1), wide)
        for i, q in enumerate((-1, 1)): b = brow if not isinstance(brow, tuple) else brow[i]; t = np.linspace(0, 1, 9); V, F, _ = sweep(s.on_brow(q * (.05 + .09 * t), .138 + b * .035 + .014 * np.sin(t * pi) + angry * (.04 * t - .024)), .0125 * np.sin((t * .8 + .14) * pi) ** .5, 9, flat=.8); set_mesh(s.brows[i].data, V, F)
        s.mouth(int(mouth)); sh = [ap(Tm, [(q * .105, -.03, .25)])[0] for q in (-1, 1)]; ar = []
        for i, q in enumerate((-1, 1)): e, w = ik(sh[i], (pr, pl)[i], .135, .135, (q, .3, -.5)); ar.append((sh[i], e, w))
        hp = [ap(Tm, [(q * .085, .0, .03)])[0] for q in (-1, 1)]; Ti = np.array(Tm.inverted())
        def body(Q):
            q = Q @ Ti[:3, :3].T.astype('f4') + Ti[:3, 3].astype('f4'); f = U(ell(q, (0, -.005, .1), (.158, .145, .145)), ell(q, (0, 0, .24), (.118, .105, .11)), .08); f = U(f, cone(q, (0, 0, .28), (0, -.012, .44), .094, .086), .04)
            for i in (0, 1):
                a, e, w = ar[i]; g = U(cone(Q, a, e, .05, .044), cone(Q, e, w, .044, .043), .015); d = nrm(w - e); u = nrm(np.cross(d, (0, 0, 1)) + 1e-6)
                g = U(g, ell(Q, w, (.05, .05, .048)), .015)
                for k in (-1, 0, 1): g = U(g, ell(Q, w + d * .036 + u * k * .026, (.019, .019, .019)), .008)
                f = U(f, g, .025); h = hp[i]; ft = np.array(feet[i][:3]); k = (h + ft) / 2 + (0, -.03, .03); g = U(cone(Q, h, k, .075, .06), cone(Q, k, ft + (0, .02, .05), .058, .046), .03); g = U(g, ell(Q, ft + (0, -.03, .036), (.055, .08, .038)), .02)
                for j in (-1, 0, 1): g = U(g, ell(Q, ft + (j * .03, -.1, .026), (.02, .02, .02)), .008)
                f = U(f, g, .035)
            return f
        al = np.array([p for a in ar for p in a] + hp + [np.array(q[:3]) for q in feet] + [ap(Tm, [(0, 0, .38)])[0], ap(Tm, [(0, .02, 0)])[0]]); V, F = clay(body, al.min(0) - (.14, .17, .03), al.max(0) + (.14, .16, .07), .0085); V[:, 2] = np.maximum(V[:, 2], -.002) if M is None and not pitch else V[:, 2]
        q = V @ Ti[:3, :3].T + Ti[:3, 3]; O = np.ones_like(V); X, Y, Z = q.T; c = mix(O * OR, O * ORD, np.clip(ss(.55, .85, np.sin(Z * 62 + np.cos(X * 14) * 1.2)) * ss(.02, .07, Y + np.abs(X) * .55 - .02), 0, 1) * .85)
        c = mix(c, O * CR, ss(.012, -.012, ell(q, (0, -.13, .17), (.1, .09, .15))))
        for i in (0, 1):
            a, e, w = ar[i]; dw = np.linalg.norm(V - w, axis=1); L = np.linalg.norm(V - e, axis=1); c = mix(c, O * CR, ss(.078, .068, dw) * (np.linalg.norm(V - w, axis=1) < np.linalg.norm(V - ap(Tm, [(0, -.1, .15)])[0], axis=1))); f = np.array(feet[i][:3]); c = mix(c, O * CR, ss(.012, -.01, ell(V, f + (0, -.04, .03), (.085, .115, .055))))
        set_mesh(s.body.data, V, F, c); t = np.linspace(0, 1, 40); b0 = ap(Tm, [(0, .1, .06)])[0]
        a = tail * (t - .2); C = np.stack([b0[0] + .16 * np.sin(a * 1.4 + tw) * t + .12 * t * math.sin(tw), b0[1] + .13 * np.sin(t * 2.3) + .05 * t, b0[2] + (-.05 * np.sin(t * pi * 1.2) * (1 - t) + .42 * t ** 1.3)], 1); C[-9:, 1] += np.linspace(0, .05, 9); C[:, 2] = np.maximum(C[:, 2], .04 if M is None else -9)
        r = np.interp(t, [0, .1, .8, .95, 1], [.03, .036, .042, .034, .01]); V, F, uv = sweep(C, r, 18); k = np.repeat(t, 19); c = np.where((np.sin(k * 40) > .35)[:, None], ORD, OR); c = np.where((k > .84)[:, None], CR, c); set_mesh(s.tail.data, V, F, c)


def cone_mesh(a, b, r): V, F, _ = sweep(np.linspace(a, b, 6), np.linspace(r, .0006, 6), 10); return V, F
