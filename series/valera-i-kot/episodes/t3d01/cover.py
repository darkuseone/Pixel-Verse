"""cover.png in the same 3D: Valera warns, the cat already holds the ball.  python3 cover.py [draft]"""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine'), str(H)]
import numpy as np, cv2
from PIL import Image
import t3d01 as E, post as Q
from toy.core import setup, render
DRAFT = 'draft' in sys.argv; RAW = str(Q.D / 'cover_raw.png')


def scene(name, u, n, t):
    cx, cy = .6, -.1; b = (-.25, -.27, .47)                                                                     # the cat shows the ball on its paw
    v = dict(x=.06, y=.5, yaw=14, lean=8, head=(-2, -4, -6), angry=1., brow=.1, lid=.2, wide=.3, look=(12, -12), mouth=4, hr=(-.3, -.36, .98), hl=(.36, -.12, .56), hands=('point', 'fist'), wdir=((.1, -.35, 1), None), palm=((0, 1, 0), (0, 0, -1)), bob=0)
    c = dict(x=cx, y=cy, yaw=-6, head=(-4, 4, 7), lid=.4, mouth=1, brow=(.9, .2), look=(-2, 0), pr=b, pl=(.16, -.16, .27), tail=1.2, tw=.6, bob=0)
    w = np.array((cx, cy, 0)) + (b[0] - .02, b[1] - .02, b[2] + .1)
    return dict(v=v, c=c, tree=0., mood=0., ball=tuple(w), dof=0., cam=((.34, -2.3, .84), (.35, .2, 1.04), 51, -2))


E.scene = scene; E.WHIP = {}
if __name__ == '__main__':
    setup(*((360, 640, 4) if DRAFT else (1080, 1920, 24))); F = E.Film(); F.at(300); render(RAW)
    a = cv2.resize(cv2.cvtColor(cv2.imread(RAW), cv2.COLOR_BGR2RGB), (Q.W, Q.HH), interpolation=cv2.INTER_LANCZOS4); f = Q.grade(a)
    Q.paste(f, Q.words([('НЕ РОНЯЙ', '#ffffff', 150)], 20), Q.W / 2, 318); Q.paste(f, Q.words([('ЁЛКУ!', '#ffe11a', 196)], 24), Q.W / 2, 505)
    im = Image.fromarray(np.clip(f, 0, 255).astype('u1')); im.save(Q.D / 'cover_draft.png' if DRAFT else H / 'cover.png')
    if not DRAFT: im.crop((0, 240, 1080, 1680)).resize((405, 540)).save(H / 'cover_grid.png')
