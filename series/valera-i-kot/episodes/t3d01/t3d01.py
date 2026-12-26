"""T3D-1 «Ты куда пошёл?» — the first episode in real 3D (Blender Cycles, engine/toy).
  python3 t3d01.py sheet [step|shot names…]    low-resolution contact sheet -> build/t3d01/sheet.png
  python3 t3d01.py frames [i n]                 all frames (worker i of n), resumable -> build/t3d01/f/NNNN.png
  python3 t3d01.py still <shot> <0..1> out.png  one full-quality frame"""
import json, math, os, pathlib, sys, time
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; sys.path[:0] = [str(ROOT / 'engine'), str(HERE)]
import subprocess
import numpy as np
import timeline as TL
import paths as P
from toy.core import *
from toy import cast as C, room as R

FPS = TL.FPS; sin, cos = math.sin, math.cos
TREE = np.array((.95, 1.0, 0)); BD = nrm((-.466, -.885, 0)); BALL = TREE + BD * .75 + (0, 0, .43)            # the ball the cat has its paw on
KC = (BALL + BD * .2)[:2]; VP = (-.42, -.28); FALL = nrm((-.9, -.43, 0)); G = np.array((-FALL[1], FALL[0], 0))     # where the tree falls; across it


def s01(a, b, x): k = min(max((x - a) / (b - a), 0), 1); return k * k * (3 - 2 * k)
def lerp(a, b, k): return tuple(np.asarray(a, 'f8') * (1 - k) + np.asarray(b, 'f8') * k)
def pop(a, b, x): k = min(max((x - a) / (b - a), 0), 1); return 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2 if k > 0 else 0       # overshoot
def yaw_to(a, b): return math.degrees(math.atan2(b[0] - a[0], -(b[1] - a[1])))
def loc(pos, yaw, w): d = np.asarray(w, 'f8') - (pos[0], pos[1], 0); a = -math.radians(yaw); return (d[0] * cos(a) - d[1] * sin(a), d[0] * sin(a) + d[1] * cos(a), d[2])

def front(pos, yaw, off, d, h, th, fov, roll=0, dx=0):
    """a camera d metres in front of a hero who looks to yaw, off degrees to the side"""
    a = math.radians(yaw + off); return ((pos[0] + d * sin(a), pos[1] - d * cos(a), h), (pos[0] + dx * cos(a), pos[1] + dx * sin(a), th), fov, roll)


# ------------------------------------------------------------ voice -> mouths
ENV = {}
for v in TL.VOICE:
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(P.series(TL.SLUG) / 'voice' / TL.VEP / f'{v[2]}.mp3'), '-ac', '1', '-ar', '12000', '-f', 'f32le', '-'], capture_output=True).stdout, 'f4'); e = np.array([np.sqrt((x[i:i + 500] ** 2).mean()) for i in range(0, max(len(x) - 500, 1), 500)]); ENV[v[0]] = e / (np.percentile(e, 95) + 1e-6)


def loud(who, t):
    for v in TL.VOICE:
        if v[6] == who and v[3] <= t < v[3] + v[5]: e = ENV[v[0]]; i = int((t - v[3]) * 24); return float(e[min(i, len(e) - 1)])
    return 0.0


def talk(who, t, rest):
    e = loud(who, t)
    if e < .12: return rest
    k = 2 if e < .42 else 3 if e < .8 else 4
    return k if who == 'cat' or k != 4 or e < 1.05 else 4


def blink(t, seed=0): p = (t * .43 + seed) % 1; return max(0, 1 - abs(p - .5) / .035)


# ------------------------------------------------------------ the props of this episode
def props():
    Q = {}; Q['ball'] = obj('the_ball', *merge([ball(.075), ball((.02, .02, .026), (0, 0, .076))])[:2], mat('theball', '#ff1030', .08, coat=1, metal=.3))
    im = R.txt(560, 96, '#ffd21f', [('УРОВЕНЬ', 54, '#111111', 120 + 20, 48), ('ГОСТ', 34, '#c01020', 480, 48)]); e = empty('lev'); R.box('lv', (0, 0, 0), (.5, .045, .085), mat('levy', '#ffd21f', .35, coat=.5), .012, e); R.plane('lvt', (0, -.0245, 0), .47, .07, 0, R.pic('lvi', im, .4), e)
    V, F = ball((.045, .022, .02), n=12, m=16); obj('lvg', V, F, mat('lvg', '#a8ff3c', .1, coat=1, emit=.5), e).location = (.06, -.02, .012); obj('lvb', *ball((.014, .008, .011), n=8, m=10), mat('white', '#ffffff', .6), e).location = (.06, -.042, .015); Q['lev'] = e
    r = np.random.RandomState(8); Q['bits'] = []; V, F = lock((0, 0, 0), (1, 0, 0), (0, 0, 1), .13, .028, .2, .5); g = mat('leaf2', '#1c9a42', .5)
    for i in range(46):
        o = obj(f'bit{i}', *(ball(.05, n=10, m=14) if i < 9 else (V, F)), mat(f'ball{i % 6}') if i < 9 else g); Q['bits'].append((o, r.uniform(-1, 1, 3), r.uniform(1.2, 3.4), r.uniform(0, 2.2), r.uniform(-9, 9, 3)))
    d = mat('dust', '#fff0d0', 1, emit=.12); Q['dust'] = [(obj(f'dust{i}', *merge([ball(1, n=10, m=14), ball(.7, (1, .2, -.2), n=8, m=12), ball(.6, (-.9, 0, .1), n=8, m=12), ball(.62, (.1, -.3, .8), n=8, m=12)])[:2], d), r.uniform(0, 6.28), r.uniform(.6, 1.25), r.uniform(.6, 1.2)) for i in range(26)]
    return Q


def lying():
    """Valera flat on his belly under the fallen tree: the head sticks out to the camera"""
    c = TREE + FALL * 1.2; feet = c - G * .46 + (0, 0, .27); M = np.eye(4); M[:3, 2] = G; M[:3, 1] = (0, 0, 1); M[:3, 0] = np.cross((0, 0, 1), G); M[:3, 3] = feet; return Matrix(M.tolist())


LY = lying(); LH = np.array(LY @ Vector((0, -.02, 1.12)))                                                      # where the head is then


# ------------------------------------------------------------ the shots: u = seconds in the shot, q = 0..1
def scene(name, u, n, t):
    """-> dict(v = Valera, c = cat, cam = (p, target, fov, roll), tree = fall angle, …)"""
    q = u / n; eV, eC = loud('valera', t), loud('cat', t); w = sin(t * 5.2); yv, yc = yaw_to(VP, KC), 8.; bl = blink
    v = dict(x=VP[0], y=VP[1], yaw=yv, head=(0, -3 + 6 * eV, 2 * w), lid=max(.36, bl(t)), mouth=talk('valera', t, 1), bob=.006 * sin(t * 6) - .01 * eV, hr=(-.33, -.16, .5), hl=(.33, -.16, .5))
    pb = loc(KC, yc, BALL + (.0, -.045, .03)); c = dict(x=KC[0], y=KC[1], yaw=yc, head=(0, 2 + 3 * eC, 2 * sin(t * 2.3)), lid=max(.42, bl(t, .4)), mouth=talk('cat', t, 1), pl=pb, tail=1.2 * sin(t * 3), tw=.8 * sin(t * 2.1), bob=.004 * sin(t * 4))
    free = dict(pl=(.13, -.12, .19)); o = dict(v=v, c=c, tree=0., mood=0., ball=tuple(BALL + (.004 * sin(t * 7), 0, 0)), dof=0.)
    if name == 'hook':                                   # over the cat's ears: Valera hugs his masterpiece
        k = s01(.1, .8, u); v.update(x=.0, y=.42, yaw=62 - 14 * k, lean=4, head=(-34 * k, 14 - 6 * k + 4 * eV, -6 + 3 * w), look=(-8, 0), hl=(.2, -.42, 1.02 + .02 * w), hr=(-.16, -.43, .9), hands=('open', 'open'), palm=((0, 1, -.2), (0, 1, -.2)), mouth=talk('valera', t, 6), brow=.7, lid=.3)
        c.update(x=.42, y=-1.12, yaw=180, z=-.62 + .5 * pop(.25, .75, u), head=(0, 6, 0), **free); o.update(cam=((.34 + .1 * q, -2.35 + .16 * q, .74), (.34, .5, 1.02 + .03 * q), 50, -1.5 + 3 * q))
    elif name == 'proud':
        v.update(x=.02, y=.38, yaw=30, lean=-7, head=(8, 6 + 6 * eV, 5), look=(4, 0), hl=(.33, -.3, .92), hr=(-.26, -.13, .55), palm=((1, 0, 0), (-1, .2, 0)), mouth=talk('valera', t, 6), brow=.9, lid=.42, wdir=((.5, .4, -.4), None)); c.update(x=9)
        o.update(cam=front((.02, .38), 30, -14 + 10 * q, 1.62 - .12 * q, 1.0, 1.1, 46, 3 - 3 * q, .1))
    elif name == 'sneak':                                # tiptoes past the warning sign
        st = u * 15; x = -.72 + .85 * q; c.update(x=x, y=.18, yaw=88, lean=10, bob=.03 * abs(sin(st)), feet=((-.07, -.03 + .1 * cos(st), .07 * max(0, sin(st))), (.07, -.03 - .1 * cos(st), .07 * max(0, -sin(st)))), pr=(-.1, -.24, .33 + .03 * sin(st)), pl=(.1, -.24, .33 - .03 * sin(st)), head=(-66, 4, 3 * sin(st)), look=(-10, 0), brow=.7, lid=.2, mouth=1, tail=1.6, tw=sin(st))
        v.update(x=-1.35, y=.55, yaw=20, head=(-10, 10, 0), lid=1.); o.update(cam=((x + .25, -1.85, .34), (x + .1, .2, .56), 46, -3))
    elif name == 'where':
        k = pop(.0, .2, u); v.update(yaw=70 - 130 * (1 - k), head=(-10 * (1 - k), 8 * eV, 4 * w), angry=.9, brow=(.9, -.1), lid=.24, wide=.4, hl=(.12 + .1 * k, -.2 - .3 * k, .6 + .32 * k), hands=('fist', 'point'), hr=(-.3, -.05, .62), mouth=talk('valera', t, 1), lean=8 * k); c.update(x=9)
        o.update(cam=front(VP, 58, -16, 1.75 - .25 * q, .95, 1.05, 45, 4, .17))
    elif name == 'nowhere':                              # frozen on one leg, only the eyes move
        k = s01(.22, .4, u); c.update(yaw=60, feet=((-.085, -.03, 0), (.07, -.13, .1)), pr=(-.12, -.23, .36), pl=(.12, -.23, .4), head=(-52, 0, -4), look=(26 - 60 * k, 4), lid=.18 + .25 * k, pupil=.8 - .3 * k, wide=.5 - .5 * k, mouth=talk('cat', t, 0), brow=(.9, .5), tail=.3, tw=0)
        v.update(x=9); o.update(cam=((.3 + .06 * q, -1.35 + .12 * q, .62), (.47, .1, .64), 45, -4 + 2 * q))
    elif name == 'lean':                                 # low, from behind the cat's head
        k = s01(0, .5, u); v.update(x=-.62, y=-.3, yaw=88, lean=16 * k, bob=-.03 * k, head=(-6 + 12 * sin(u * 4), -10 + 6 * eV, 9 * k), angry=.5, brow=(1., -.2), lid=(.2, .55), hr=(-.3, .04, .5), hl=(.3, .04, .5), wdir=((.4, .5, -.5), (-.4, .5, -.5)), look=(4 + 14 * sin(u * 5), -12)); c.update(x=.2, y=-.36, yaw=-88, head=(0, 14, 5 * sin(u * 3)), pl=(.12, .1, .2), mouth=0)
        o.update(cam=((1.12 - .1 * q, -.52 + .06 * q, 1.12), (-.5, -.3, .96), 47, 5 - 3 * q))
    elif name == 'gaze':                                 # a "poetic" profile against the lights
        c.update(yaw=58, head=(-4, 10 + 3 * eC, 3), look=(12, 8), lid=.3, pupil=.95, mouth=talk('cat', t, 0), brow=.8, pl=(.1, -.2, .27), pr=(-.05, -.18, .27), tail=.6); v.update(x=9)
        o.update(cam=((.72 - .1 * q, -1.18, .56), (.52, .16, .69), 44, -4 + 3 * q))
    elif name == 'through':
        k = s01(.35, .55, u); c.update(yaw=20, head=(-14 + 6 * k, 4 + 3 * eC, 5), look=(-28 * k + 14, 2), lid=.46, pupil=.5, mouth=talk('cat', t, 1), brow=(.2, .9)); v.update(x=9); o.update(cam=((.4 - .05 * q, -1.32 + .2 * q, .6), (.47, .1, .65), 42, 3))
    elif name == 'paw':                                  # the insert: a paw creeps onto the ball
        k = s01(.05, .42, u); kp = (.26, .1); a = np.array(loc(kp, 64, BALL + (-.05, -.07, .035))); c.update(x=kp[0], y=kp[1], yaw=64, pl=lerp(a + (.0, .02, -.17), a, k), pr=(-.13, -.12, .2), head=(-58, 6, 0), look=(-30, 0), mouth=1, lid=.5); v.update(x=9)
        o.update(cam=((.66 + .05 * q, -.98 + .08 * q, .5), (.545, .26, .47), 35, -5 + 4 * q), ball=tuple(BALL + (.01 * sin(u * 30) * k * math.exp(-max(0, u - .4) * 5), 0, 0)))
    elif name == 'outrage':
        k = pop(0, .14, u); v.update(yaw=74, lean=6 + 8 * k, head=(0, -4 + 10 * eV, 5 * w), angry=1., brow=.6, wide=1. * k, lid=.0, look=(0, -14), hl=(.18, -.46, .82), hands=('open', 'point'), hr=(-.34, -.3, .95), mouth=max(3, talk('valera', t, 3))); c.update(x=9)
        o.update(cam=front(VP, 74, -26, 1.55 - .16 * q, .86, 1.1, 48, -5 + 2 * q, .2))
    elif name == 'ball':                                 # an orbit around the most innocent face in the world
        a = -26 + 54 * s01(0, n, u); r = 1.75; v.update(x=-.62, y=-.1, angry=.8, brow=.2, lid=.25, lean=10, hr=(-.3, .03, .5), hl=(.3, .03, .5), wdir=((.4, .5, -.5), (-.4, .5, -.5)), head=(0, -9, 0), look=(0, -12)); c.update(head=(-36 + 26 * q, 4 + 3 * eC, 6 * sin(u * 3)), look=(-12, 6), lid=.5, brow=(.7, .3), pr=(-.16, -.2, .36 + .03 * eC), mouth=talk('cat', t, 1))
        o.update(cam=((KC[0] + r * sin(math.radians(a)), KC[1] - r * cos(math.radians(a)), .74 + .1 * q), (.36, .12, .62), 47, 2 - 3 * q))
    elif name == 'threat':
        v.update(yaw=72, lean=14 + 4 * q, head=(4, -4 + 7 * eV, -4), angry=1., brow=-.2, lid=.42, look=(4, -8), hr=(-.27, -.42, .74 + .06 * sin(u * 13)), hands=('point', 'fist'), wdir=((.1, -.35, 1), None), palm=((0, 1, 0), (0, 0, -1)), mouth=talk('valera', t, 1)); c.update(x=9)
        o.update(cam=front(VP, 72, -20, 1.6 - .2 * q, .74, 1.03, 47, -7 + 5 * q, .17))
    elif name == 'nose':                                 # nose to nose
        v.update(x=VP[0] + .1, y=VP[1] + .06, lean=27, bob=-.05, head=(-24, -14 + 5 * eV, 0), angry=1., brow=-.3, lid=.5, look=(0, -4), hr=(-.34, .08, .5), hl=(.34, .08, .5), mouth=talk('valera', t, 1)); c.update(yaw=yaw_to(KC, VP), pl=loc(KC, yaw_to(KC, VP), BALL), head=(20, 15, 0), look=(4, 8), lid=.5, mouth=0, brow=.1)
        a = math.radians(27 + 14 * q); m = np.array((.22, -.02)); o.update(cam=((m[0] + 2.1 * sin(a), m[1] - 2.1 * cos(a), .8), (m[0], m[1], .82), 46 - 3 * q, 3 - 5 * q))
    elif name == 'already':                              # the twist: the slow turn into the lens
        k = s01(.12, .55, u); c.update(yaw=6, head=(-46 + 44 * k, -4 + 8 * k + 2 * eC, 3 * k), look=(-10 + 10 * k, 0), lid=.52, low=.3, pupil=.45 + .3 * q, mouth=talk('cat', t, 0), brow=(-.1, -.1), angry=-.7, tail=0, tw=0, pr=(-.1, -.14, .17)); v.update(x=9)
        o.update(cam=((.46, -1.5 + .5 * s01(0, n, u), .62), (.47, .1, .64), 42, 0), mood=.25 * s01(.5, n, u))
    elif name == 'realise':                              # the face falls: dolly zoom
        k = s01(.05, .5, u); z = s01(0, n, u); v.update(yaw=62, lean=0, head=(3 * w * k, -4 * k, 0), angry=-.9 * k, brow=-.2 + 1.3 * k, lid=.36 - .3 * k, wide=.8 * k, low=0, look=(3 * sin(t * 17) * k, 0), mouth=talk('valera', t, 1), hr=(-.12, -.2, .47), hl=(.12, -.2, .47), wdir=((.6, -.5, -.4), (-.6, -.5, -.4)), bob=-.02 * k); c.update(x=9)
        d = .95 + 1.05 * z; d += .15; f = 2 * math.degrees(math.atan(.56 / d)); o.update(cam=front(VP, 62, -12, d, 1.04, 1.06, f, 0), mood=.25 + .15 * k)
    elif name == 'doom':                                 # a low hero angle, the lights go red
        k = s01(.05, .5, u); c.update(yaw=4, head=(0, -10 + 4 * eC + 6 * q, -4 + 4 * q), angry=1.2, brow=-.3, lid=.5 - .08 * k, pupil=.25, look=(0, -8), mouth=talk('cat', t, 0), pr=(-.16, -.1, .2), tail=1.9, tw=sin(t * 2), low=.25); v.update(x=9)
        o.update(cam=((.36, -1.18 + .24 * q, .2), (.47, .12, .66), 47, -6 + 4 * q), mood=.45 + .17 * k)
    elif name == 'push':
        k = s01(.12, .3, u); kp = (.26, .1); a = np.array(loc(kp, 64, BALL + (-.04, -.06, .02))); c.update(x=kp[0], y=kp[1], yaw=64, head=(-56, 4, 6), pl=tuple(a + (0, -.12 * k, 0)), pr=(-.12, -.14, .22), lean=12 * k, mouth=5, angry=.8, lid=.4); v.update(x=9); o.update(cam=((.75, -1.5 + .1 * q, .5), (.42, .15, .6), 44, 8), ball=tuple(BALL - BD * .1 * k), tree=-5 * k, mood=.3)
    elif name == 'leap':                                 # slow motion
        x = -.95 + 1.05 * q; z = .18 + .34 * sin(pi * (.12 + .6 * q)); v.update(x=x, y=-.3 + .3 * q, z=z, yaw=52, pitch=50, lean=6, head=(-8, 40, 8 * sin(u * 6)), look=(-6, 0), lid=0, wide=1, brow=1.1, angry=-.8, mouth=max(4, talk('valera', t, 4)), hr=(-.3, -.28, 1.12), hl=(.3, -.3, 1.05), hands=('open', 'open'), feet=((-.16, .22, .06, 0, 50), (.16, .05, .2, 0, 60)))
        c.update(x=.95, y=-.35, yaw=20, head=(-30, 0, 5), look=(-20, 4), mouth=1, pl=(.13, -.13, .2), lid=.5); o.update(cam=((.75 + .15 * q, -2.2, .5), (-.28 + .5 * q, -.1, .98), 54, 6 - 9 * q), tree=-4 + 6 * q, mood=.0)
    elif name == 'lean2':                                # from the floor: the tree is coming down on us
        v.update(x=-.5, y=-.1, yaw=yaw_to((-.5, -.1), TREE), lean=-10, head=(0, 30, 5 * sin(u * 20)), hr=(-.3, -.3, 1.02), hl=(.3, -.3, 1.02), hands=('open', 'open'), wdir=((0, -.3, 1), (0, -.3, 1)), palm=((0, 1, 0), (0, 1, 0)), brow=1, wide=1, lid=0, mouth=4); c.update(x=9)
        o.update(cam=((-1.35 - .05 * q, -1.75, .22), (.12, .3, 1.08 - .1 * q), 58, -8 + 10 * q), tree=2 + 26 * q ** 1.6)
    elif name == 'pov':                                  # the scream: the face from the side of the falling tree
        k = q ** 1.5; v.update(x=-.42, y=.0, yaw=yaw_to((-.42, 0), (.6, -.6)), lean=-6 - 8 * q, head=(3 * sin(u * 40), 16 + 6 * q, 4 * sin(u * 33)), neck=-.05 - .05 * q, look=(4, 16), lid=0, wide=1.3, low=0, brow=1.2, angry=-1, mouth=5 if loud('valera', t) > .2 else 3, hr=(-.32, -.2, 1.0), hl=(.32, -.2, 1.0), wdir=((0, -.3, 1), (0, -.3, 1)), palm=((0, -1, 0), (0, -1, 0))); c.update(x=9)
        o.update(cam=((.5 - .34 * k, -1.18 + .3 * k, 1.1 - .02 * q), (-.36, 0, 1.08), 50 + 8 * k, 4 * sin(u * 20)), tree=24 + 34 * k, star=True)
    else:                                                # after the fall
        b = max(0., 1 - (t - TL.CRASH) * 2.6); a = (58 + 32 * min(1, (t - TL.CRASH) / .1) - 5 * abs(sin((t - TL.CRASH) * 13)) * b * b) if t - TL.CRASH < .5 else 90
        ug = t - TL.CRASH; o.update(tree=a, flat=min(1, ug / .1), crash=ug); v.update(M=LY, lean=0, head=(8 * sin(t * 2), 80, 6), hr=(-.42, -.22, 1.12), hl=(.42, -.22, 1.1), hands=('open', 'open'), palm=((0, -1, 0), (0, -1, 0)), wdir=((.15, .1, 1), (-.15, .1, 1)), feet=((-.13, 0, 0, -30), (.13, 0, 0, 30)), brow=.2, angry=-.8, lid=(.55, .3), mouth=talk('valera', t, 1), look=(6, 0)); c.update(x=.86, y=-.5, yaw=-6, pl=(.13, -.12, .19)); o['ball'] = (.2, -1.0, .075)
        if name == 'crash': j = .07 * math.exp(-u * 6); c.update(x=1.0, y=-.42, head=(-24, 0, 0), look=(-20, 0), z=.12 * abs(sin(min(1, u * 4) * pi)), lid=.0, pupil=.8, mouth=0); v.update(mouth=5, lid=0, wide=1); o.update(cam=((.15 + j * sin(u * 80), -2.5, .95 + j * cos(u * 95)), (.22, .2, .5), 54, 5 * math.exp(-u * 5) * sin(u * 50)))
        elif name == 'under':
            h = LH; c.update(x=9); o['ball'] = (.75 - .5 * q, -.75 + .1 * q, .075); v.update(head=(4 * sin(t * 3), 80 + 7 * eV, 7), look=(12 * sin(u * 3), 4), brow=.1 + .5 * eV); o.update(cam=((h[0] + .34 - .3 * q, h[1] - 1.5 + .12 * q, .42), (h[0] + .02, h[1] + .06, h[2] + .1), 47 - 5 * q, 8 - 10 * q))
        else:
            k = pop(.02, .3, u); z = s01(.0, n, u); c.update(x=.74, y=-.62, yaw=-4, z=0, head=(3 - 3 * q, 5 + 3 * eC, 7 * s01(.3, .7, u)), look=(0, 0), lid=.44, mouth=talk('cat', t, 5 if u > 1.55 else 1), brow=(.8, .2), pr=(-.17, -.215, .33 + .02 * k), pl=(.17, -.215, .33 + .02 * k), tail=1.4 * sin(t * 3)); v.update(mouth=1, look=(20, 10), head=(24, 74, 4), lid=(.6, .45)); o['ball'] = (.02, -1.05, .075)
            o.update(cam=((.5 + .06 * z, -2.5 + .3 * z, .86), (.6 + .06 * z, .0, .7 + .12 * s01(1.25, 1.6, u)), 48, 3 - 3 * z), lev=True)
    return o


WHIP = {'where': 1, 'nowhere': -1, 'lean': 1, 'through': -1, 'outrage': 1, 'ball': -1, 'threat': 1, 'nose': -1, 'realise': 1, 'doom': -1, 'under': 1, 'level': -1}


class Film:
    def __init__(s): s.v, s.c, s.r = C.Valera(), C.Cat(), R.Room(); s.r.light(1.); s.q = props(); near = min((o for o in bpy.data.objects if o.name.startswith('t_ball')), key=lambda o: np.linalg.norm(np.array(o.data.vertices[0].co)[:2] + TREE[:2] - BALL[:2]) + (o.data.vertices[0].co.z - .43) ** 2); near.hide_render = True; s.fr = next(o for o in bpy.data.objects if o.name == 't_star')

    def at(s, i):
        t = i / FPS; sh = next(q for q in TL.SHOTS if q['f0'] <= i < q['f1']); u = (i - sh['f0']) / FPS; n = (sh['f1'] - sh['f0']) / FPS; o = scene(sh['name'], u, n, t); s.v.set(**o['v']); s.c.set(**o['c']); f = o.get('flat', 0)
        ax = np.cross((0, 0, 1), FALL); s.r.t.matrix_world = T(*(TREE + (0, 0, .4 * f))) @ Matrix.Rotation(o['tree'] * pi / 180, 4, Vector(ax)); s.q['ball'].matrix_world = T(*o['ball']) if not (sh['name'] in ('leap', 'lean2', 'pov', 'hook', 'proud')) else s.r.t.matrix_world @ T(*(BALL - TREE))
        s.r.snow(t); s.r.lights(t if not o['mood'] else t * 2.5, 1.0); s.r.mood(o['mood']); L = s.q['lev']
        if o.get('lev'): a, b = np.array(s.c.root.matrix_world @ Vector(o['c']['pr'])), np.array(s.c.root.matrix_world @ Vector(o['c']['pl'])); m = (a + b) / 2; L.matrix_world = T(m[0], m[1] - .075, m[2] + .01) @ Rz(o['c']['yaw'] * pi / 180) @ Ry(.06 * sin(u * 7) * math.exp(-u * 2))
        else: L.location = (0, 0, -5)
        g = o.get('crash')
        for k, (b, d, sp, z0, w) in enumerate(s.q['bits']):
            if g is None: b.location = (0, 0, -5); continue
            c = TREE + FALL * (.5 + 1.2 * abs(d[2])); p = np.array((c[0] + d[0] * sp * .5 * (1 - math.exp(-g * 2.6)), c[1] - .3 + d[1] * sp * .42 * (1 - math.exp(-g * 2.6)), 0)); r0 = .05 if k < 9 else .02; vz = 1.6 + z0; tt = min(g, vz / 4.9); p[2] = max(r0, .4 * (1 - min(1, g / .8)) + vz * tt - 4.9 * tt * tt); p[1] = max(p[1], -2.4); b.matrix_world = T(*p) @ Rz(w[0] * tt) @ Rx(w[1] * tt if tt < vz / 4.9 else 0)
        for (b, a, sp, z) in s.q['dust']:
            if g is None or g > .48: b.location = (0, 0, -5); continue
            e = 1 - math.exp(-g * 5); p = TREE + FALL * (1.0 + .9 * cos(a)) + G * (-.5 - .5 * e * sp * abs(sin(a))); b.matrix_world = T(p[0], p[1], .12 + .2 * e * z) @ Sc(.1 * z * (.5 + e) * max(0.01, 1 - g / .48))
        p, a, fov, roll = o['cam']; p = np.array(p) + (.006 * sin(t * 2.7), .004 * sin(t * 1.9), .006 * sin(t * 3.3 + 1)); a = np.array(a, 'f8'); wh = WHIP.get(sh['name'], 0) * .95 * math.exp(-u * 17) if u < .3 else 0
        nx = next((q for q in TL.SHOTS if q['f0'] == sh['f1']), None); e = (sh['f1'] - i) / FPS
        if nx and WHIP.get(nx['name']) and e <= 3 / FPS + 1e-6: wh -= WHIP[nx['name']] * (.05, .26, .7)[round(3 - e * FPS)]
        if wh: d = a - p; cs, sn = cos(wh), sin(wh); a = p + (d[0] * cs - d[1] * sn, d[0] * sn + d[1] * cs, d[2])
        camera(p, a, fov, roll=roll * pi / 180); return dict(whip=wh, fov=fov, shot=sh['name'])


def main(a):
    out = pathlib.Path(P.build('t3d01', 'x')).parent; os.makedirs(out / 'f', exist_ok=True)
    if a[0] == 'sheet':
        from PIL import Image, ImageDraw
        W, H = 270, 480; setup(W, H, 3); F = Film(); L = []
        for q in TL.SHOTS:
            if len(a) > 1 and not (a[1].replace('.', '').isdigit() or q['name'] in a[1:]): continue
            n = q['f1'] - q['f0']; L += [(q['name'], q['f0'] + int(n * k)) for k in ((.16, .5, .84) if len(a) > 1 and not a[1].isdigit() else (.5,) if n < 26 else (.3, .8))]
        cols = 9; sh = Image.new('RGB', (cols * W, -(-len(L) // cols) * (H + 16))); d = ImageDraw.Draw(sh)
        for k, (nm, i) in enumerate(L): F.at(i); render(out / 'tmp.png'); x, y = k % cols * W, k // cols * (H + 16); sh.paste(Image.open(out / 'tmp.png'), (x, y + 16)); d.text((x + 4, y + 2), f'{nm} {i} {i / FPS:.2f}', fill='white'); sh.save(out / 'sheet.png')
        return
    if a[0] == 'still': setup(720, 1280, 24); F = Film(); q = next(q for q in TL.SHOTS if q['name'] == a[1]); F.at(q['f0'] + int((q['f1'] - q['f0'] - 1) * float(a[2]))); render(a[3]); return
    i0, n = (int(a[1]), int(a[2])) if len(a) > 2 else (0, 1); setup(720, 1280, 5, 4 // n if n > 1 else 0); F = Film(); t0 = time.time(); k = 0; J = out / 'cam'; os.makedirs(J, exist_ok=True)
    for i in range(i0, TL.N, n):
        f = out / 'f' / f'{i:04d}.png'
        if f.exists(): continue
        m = F.at(i); render(out / 'f' / f'_{i0}.png'); os.replace(out / 'f' / f'_{i0}.png', f); json.dump(m, open(J / f'{i:04d}.json', 'w')); k += 1
        if k % 10 == 0: print(i, f'{(time.time() - t0) / k:.1f} s/frame', flush=True)


if __name__ == '__main__': main(sys.argv[1:])
