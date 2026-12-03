"""S03E04 «Кто уронил ёлку?!» — the living room (carpet on the wall, сервант, crystal chandelier). Third morning the tree lies on the
floor among shards; the cat on the wardrobe wears tinsel: «Не я.» — «А мишура на тебе чья?!» — «Подарок.» Valera sets a post and a
camera (phone on a mug, a tripwire of tin cans, the tree tied to the chandelier), lies in ambush in a helmet: «Сегодня ты попадёшься.» —
«Так точно.» Morning: the tree is down again WITH the chandelier. TWIST — the phone recording, night vision, 03:12: Valera himself,
sleepwalking in the ushanka, eats olivier from the basin by hand, hugs the tree «Ёлочка… потанцуем…» and falls with it.
«Я же говорил. Не я.» — «Это были… ночные учения!» — «Ёлка. Ранена при учениях.» (bandaged tree) CUT.
  python3 s3e04.py test … | frames … | all [4] | shots <i>…      then  python3 mix.py <noaudio.mp4> final.mp4"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import math
import numpy as np
import stage as ST
from stage import Chars, Light
from scene import Layer, sm, lerp
import overlays as O
import paths as PATHS
from episode import Episode
from props import folk as F
from props import vikit as K
from props import decals as D
from props import rusigns as R
from props import mimic as M
from props import bytfx as B
from props import vikfest as VF
from props import vik3 as V
import timeline as TL

EPI = Episode(TL.EP, TL.VOICE, TL.DUR, TL.FPS, colors=K.COL, slug=TL.SLUG, promo='ru',
              endcard=dict(style='winter', lang='ru', promise='ЗАВТРА: КТО НА МОЕЙ ДАЧЕ?'))
T0 = TL.T0
BG = PATHS.series(TL.SLUG) / 'bg'
LR = ST.ai_world(BG / 'living_room.png')

INK, RED, BLUE, PAPER = (34, 30, 30), (186, 30, 34), (40, 60, 150), (244, 238, 220)
D.attach(LR, [
    (R.plate(66, 30, ['ДЕКАБРЬ', '25', 'ДО НГ: 6'], bg=(250, 246, 236), colors=[RED, INK, BLUE], weights=[0.5, 1, 0.45],
             border=(150, 130, 110), pad=2), 745, 250),
    (R.plate(50, 16, ['ПОСТ № 1'], bg=(70, 100, 60), colors=[(255, 236, 160)], border=INK, pad=1.3), 1120, 330),
    (R.plate(56, 14, ['ЁЛКУ НЕ ТРОГАТЬ!'], bg=(255, 236, 90), colors=[RED], border=INK, pad=1.2, tilt=-3), 860, 420),
    (R.plate(46, 12, ['С НОВЫМ ГОДОМ!'], bg=(200, 30, 50), colors=[(255, 226, 110)], border=(110, 20, 30), pad=1.0), 460, 150),
])

FACES = {'valera': [(0.0, 0, 'angry'), ('v_tinsel', 0, 'annoyed'), ('v_post', 0, 'command'), ('setup', 0, 'proud'), ('night', 0, 'whisper'),
                    ('morning', 0, 'shock'), ('morning', 1.4, 'command'), ('rec', 0, 'tender'), ('fall', 0, 'shock'),
                    ('cat_said', 0, 'stunned'), ('v_drill', 0, 'proud'), ('cat_end', 0, 'defeated')]}

NIGHT = [False]


def light(v):
    lx, ly = v.opt(345.0, 290.0); cx, cy = v.opt(640.0, 110.0)
    if NIGHT[0]:
        return Light(amb=(0.55, 0.6, 0.85), keys=[(v.opt(930, 260)[0], v.opt(930, 260)[1], 700, (150, 190, 255), 0.35)],
                     rim=(1, -0.5, (150, 200, 255), 0.4), grad=(1.0, 0.9))
    return Light(amb=(1.02, 0.97, 0.92), keys=[(lx, ly, 700, (255, 200, 130), 0.55), (cx, cy, 900, (255, 220, 160), 0.4)],
                 rim=(1, -0.4, (170, 200, 255), 0.35), grad=(1.04, 0.94))


K3 = V.Kit(EPI, T0, LR, BG / 'living_room.png', light, faces=FACES, snow=False)

TREE = (935.0, 660.0)
TU = 19.0                                    # tree units (h=20 → 380 px ≈ 1.6 m next to Valera 470 px)
VU = 18.8                                    # Valera in the room
CAT = (488.0, 456.0, 7.6)                    # the cat lies in the armchair


def tree_act(t, rot=0.0, broken=0, bandage=False, chandelier=False, tied=False, near=0.7):
    def fn(CH, v):
        L = Layer(v.wcam())
        VF.xmas_tree(L, TREE, h=20, w=10, k=TU, rot=rot, t=t, broken=broken, bandage=bandage)
        if tied:                                                                   # the rope from the treetop to the chandelier
            top = (TREE[0] + math.sin(rot) * 20 * TU, TREE[1] - math.cos(rot) * 20 * TU)
            F.cap(L, top, (650.0, 150.0), 1.2, 1.2, (210, 190, 150))
        if chandelier:                                                             # the chandelier came down too
            F.ell(L, (TREE[0] - 250, TREE[1] - 20), 70, 26, (230, 200, 120), 0, (255, 240, 180), (170, 140, 70))
            for j in range(9): F.dot(L, (TREE[0] - 310 + j * 15, TREE[1] - 4 - (j % 2) * 8), (230, 240, 255), 4)
        F.outline(L); CH.add(L)
    return V.Act(fn, TREE[0], TREE[1], near)


def cat_top(t, tinsel=True, base=0.6, lid=None):
    x, y, un = CAT

    def fn(CH, v):
        lid_, m = K3.cat_lid(t, base)
        F.cat(CH, v.cam(x, y, un), t=t, pose='loaf', mouth=m, lid=lid if lid is not None else lid_, look=(-0.4, 0.2))
        if tinsel:
            L = Layer(v.wcam())
            for i in range(14):
                a = i / 13
                px = x - 5.2 * un + a * 10.4 * un; py = y - 6.0 * un + 1.6 * un * math.sin(a * math.pi)
                F.cap(L, (px, py), (px + 0.7 * un, py + 0.2 * un), 0.45 * un, 0.45 * un, (210, 220, 236) if i % 2 else (255, 236, 120))
            F.outline(L, (90, 90, 110)); CH.add(L)
    return V.Act(fn, x, y, 0.62)


def phone_mug(L):
    F.poly(L, [(452, 430), (492, 430), (488, 470), (456, 470)], (220, 60, 60))                  # mug on the armchair arm
    F.poly(L, [(458, 396), (486, 396), (486, 432), (458, 432)], (30, 30, 36))                    # phone
    F.dot(L, (472, 402), (90, 160, 255), 3); F.dot(L, (481, 400), (255, 60, 60), 2)


def trap(L):
    for i in range(7):                                                              # tripwire with tin cans across the floor
        x = 600 + i * 50
        F.cap(L, (x, 648), (x + 50, 650), 0.8, 0.8, (230, 230, 230))
        if i % 2 == 0:
            F.poly(L, [(x + 18, 640), (x + 32, 640), (x + 32, 660), (x + 18, 660)], (180, 186, 196))


def setup_act():
    def fn(CH, v):
        L = Layer(v.wcam()); phone_mug(L); trap(L); F.outline(L); CH.add(L)
    return V.Act(fn, 700, 660, 0.75)


def night_grade(big):
    f = big.astype(np.float32) * np.array([0.55, 0.62, 0.95], np.float32)
    big[:] = np.clip(f, 0, 255).astype(np.uint8)


def nightvision(big, t, u):
    """the phone recording: green night vision, scanlines, REC ● 03:12, a phone frame"""
    f = big.astype(np.float32)
    y = f @ np.array([0.3, 0.59, 0.11], np.float32)
    y = np.clip((y - 20) * 1.35, 0, 255)
    big[..., 0] = (y * 0.35).astype(np.uint8); big[..., 1] = y.astype(np.uint8); big[..., 2] = (y * 0.4).astype(np.uint8)
    big[::4] = (big[::4] * 0.7).astype(np.uint8)
    rng = np.random.default_rng(int(t * 30))
    nz = rng.integers(0, 30, big.shape[:2], dtype=np.uint8)
    big[..., 1] = np.clip(big[..., 1].astype(np.int32) + nz - 15, 0, 255).astype(np.uint8)
    big[:36] = 0; big[-36:] = 0; big[:, :24] = 0; big[:, -24:] = 0
    s = int(12 + u * 30)
    tag = O.sticker(f'● REC  03:{12 + (s // 60):02d}:{s % 60:02d}', fg=(255, 80, 80), size=46)
    O.overlay(big, tag, 60, 180, 1.0)


# ================================================================ shots
def r_hook(t, u):
    """«Третью ночь! Кто роняет ёлку?!» — morning, close-up: Valera over the fallen tree and shards"""
    cx, cy, Z = 780, 470, 1.1
    un = 22.0
    x, y = V.place(cx, cy, Z, 230, 270, un, flip=True)
    acts = [tree_act(t, rot=-1.45, broken=4), K3.valera(x, y, un, t, 'hips', flip=True, near=0.98, base=(-0.6, 0.4))]
    return K3.frame(acts, cx, cy, Z, t, par=(-12 + 10 * u, 0), dof_k=34, focus=0.98, hits=[(0.05, 1.0)],
                    extra=lambda b, v: VF.shards(b, v, TREE[0] - 160, TREE[1], n=20, r=140))


def r_cat(t, u, tinsel=True, Z=2.6, base=0.6):
    return K3.frame([cat_top(t, tinsel, base)], CAT[0], CAT[1] - 30, Z, t, par=(-6 + 6 * u, 0), dof_k=36, focus=0.5)


def r_v_mid(t, u, pose='point', base=(0.8, -0.4), Z=1.25, hx=150, hy=280, un=20.0, acts_=(), extra=None, hits=()):
    cx, cy = 780, 470
    x, y = V.place(cx, cy, Z, 360 - hx, hy, un, flip=True)
    acts = list(acts_) + [K3.valera(x, y, un, t, pose, flip=True, near=0.98, base=(-base[0], base[1]))]
    return K3.frame(acts, cx, cy, Z, t, par=(8 - 10 * u, 0), dof_k=34, focus=0.98, extra=extra, hits=hits)


def r_v_tinsel(t, u):
    return r_v_mid(t, u, dict(F.VPOSE['point'], n=(10.0, 23.5)), base=(1.0, -0.8), acts_=[tree_act(t, rot=-1.45, broken=4)])


def r_v_post(t, u):
    return r_v_mid(t, u, 'proud', base=(0.8, 0.0), acts_=[tree_act(t, rot=0.0, broken=4, tied=True)])


def r_setup(t, u):
    """the defences: phone on a mug («КАМЕРА»), tin-can tripwire, the tree tied to the chandelier"""
    acts = [tree_act(t, rot=0.0, broken=4, tied=True), setup_act(), cat_top(t, True, 0.7)]
    return K3.frame(acts, 760, 400, 0.72, t, par=(-8 + 10 * u, 0), dof_k=0, hits=[(t - u + 0.45, 0.4)])


def r_night(t, u):
    """night: Valera in a helmet in ambush behind the armchair, whispering"""
    NIGHT[0] = True
    un = VU
    acts = [tree_act(t, rot=0.0, broken=4, tied=True), setup_act(),
            K3.valera(470.0, 560.0, un * 0.95, t, 'stand', flip=False, base=(1.0, -0.2), near=0.42)]

    def ex(big, v):
        L = Layer(v.wcam())                                                       # army helmet over the ushanka
        uh = un * 0.95
        F.ell(L, (470 + 1.0 * uh, 560 - 24.2 * uh), 4.0 * uh, 2.0 * uh, (70, 100, 60), 0, (100, 130, 80), (50, 70, 40))
        F.dot(L, (470 + 1.2 * uh, 560 - 25.0 * uh), (200, 40, 40), 0.5 * uh)
        F.outline(L); CH = Chars(); CH.add(L); CH.comp(big, light(v))
    big = K3.frame(acts, 560, 360, 1.05, t, par=(-6 + 6 * u, 0), dof_k=20, focus=0.45, extra=ex, bokeh=4, sat=1.15, warm=0.0)
    NIGHT[0] = False
    night_grade(big)
    return big


def r_night_cat(t, u):
    NIGHT[0] = True
    big = r_cat(t, u, True, 2.8, 0.5)
    NIGHT[0] = False
    night_grade(big)
    hx, hy = 0, 0
    return big


def r_morning(t, u):
    """morning again: the tree down WITH the chandelier; Valera spits tinsel, grabs the phone"""
    return r_v_mid(t, u, 'shrug', base=(0.6, 0.2), acts_=[tree_act(t, rot=-1.45, broken=8, chandelier=True)], hits=[(t - u + 0.05, 0.8)])


def rec_frame(t, u, phase):
    """the recording: phase 'walk' (with the basin, eating), 'dance' (hugging the tree, swaying), 'fall'"""
    NIGHT[0] = True
    un = VU
    if phase == 'walk':
        x = lerp(420, 760, u / 1.6)
        pose = F.vwalk(t, 4.0, 0.2)
        acts = [tree_act(t, rot=0.0, tied=True), setup_act(),
                K3.valera(x, 668.0, un, t, dict(pose, n=(5.6, 13.0), f=(4.8, 13.6)), flip=False, base=(0.4, 0.2),
                          hand_n=F.H(5.6, 13.0), prop_n=lambda L, h: B.basin(L, (h[0] + 1.0, h[1] + 0.6), fill=(240, 226, 160), scale=1.4))]
    else:
        k = 0.0 if phase == 'dance' else sm(u / 0.5)
        sway = 0.08 * math.sin(t * 3.0) if phase == 'dance' else 0.0
        rot = sway - 1.4 * k
        acts = [tree_act(t, rot=rot, tied=False),
                K3.valera(TREE[0] - 120 - 160 * k, 668.0 - 10 * k, un, t, dict(F.VPOSE['hold'], n=(8.0, 15.0), f=(7.0, 16.0)), flip=False,
                          base=(0.6, 0.0), lean=1.5)]
    big = K3.frame(acts, 760, 420, 0.95, t, par=(0, 0), dof_k=0, bokeh=0, sat=1.0, warm=0.0)
    NIGHT[0] = False
    nightvision(big, t, u + (0 if phase == 'walk' else 1.6 if phase == 'dance' else 4.7))
    return big


def r_cat_said(t, u): return r_cat(t, u, True, 2.6, 0.55)


def r_v_drill(t, u):
    return r_v_mid(t, u, 'hips', base=(0.8, 0.0), acts_=[tree_act(t, rot=-1.45, broken=8, chandelier=True)])


def r_cat_end(t, u):
    """«Ёлка. Ранена при учениях.» — the tree stands again, its trunk bandaged; the cat on the wardrobe"""
    acts = [tree_act(t, rot=0.0, broken=8, bandage=True), cat_top(t, True, 0.6)]
    k = sm(u / 1.2)
    return K3.frame(acts, lerp(560, 800, k), lerp(430, 420, k), lerp(2.2, 1.0, k), t, par=(0, 0), dof_k=20, focus=0.6)


SHOT = dict(hook=r_hook, cat_top=lambda t, u: r_cat(t, u, True, 2.6), v_tinsel=r_v_tinsel, cat_gift=lambda t, u: r_cat(t, u, True, 3.0, 0.4),
            v_post=r_v_post, setup=r_setup, night=r_night, night_cat=r_night_cat, morning=r_morning,
            rec=lambda t, u: rec_frame(t, u, 'walk'), rec2=lambda t, u: rec_frame(t, u, 'dance'), fall=lambda t, u: rec_frame(t, u, 'fall'),
            cat_said=r_cat_said, v_drill=r_v_drill, cat_end=r_cat_end, end=lambda t, u: r_cat_end(t, u + 2.5))


def shot_at(t):
    for s in TL.SHOTS:
        if s['t0'] <= t < s['t1']: return s
    return TL.SHOTS[-1]


SHOW = K.Show(EPI, 4, ['КТО УРОНИЛ ЁЛКУ?!'], hook_t=(0.06, 2.7), hook_y=150,
              stickers=[(O.sticker('КАМЕРА', fg=(120, 200, 255), size=60), T0['setup'] + 0.1, T0['night'], 300, 760),
                        (O.sticker('ТРЕТЬЯ НОЧЬ', fg=(255, 236, 120), size=56), 0.4, T0['cat_top'] + 0.6, 540, 420),
                        (O.sticker('ЭТО ТЫ', fg=(255, 120, 110), size=90), TL.TWIST + 1.0, T0['fall'] + 0.7, 540, 1200),
                        (O.sticker('РАНЕНА ПРИ УЧЕНИЯХ', fg=(255, 255, 255), size=52), T0['cat_end'] + 1.4, TL.DUR, 540, 420)],
              flashes=[TL.TWIST, T0['fall'] + 0.3], mosaics=[T0['night'], T0['cat_said']],
              cap_y={'hook': 1540, 'v_tinsel': 1540, 'v_post': 1540, 'morning': 1540, 'v_drill': 1540, 'rec2': 1560,
                     'cat_top': 1300, 'cat_gift': 1300, 'night_cat': 1300, 'cat_said': 1300, 'cat_end': 1560}, cap_default=1500)
SHOW.badge = O.make_badge('ВАЛЕРА И КОТ • СЕЗОН 3')


def render(t):
    s = shot_at(t)
    ST.T_NOW[0] = t
    big = SHOT[s['name']](t, t - s['t0'])
    SHOW.apply(big, t, s['name'])
    return big


if __name__ == '__main__':
    EPI.main(render, __file__)
