"""S03E04 cover «КТО УРОНИЛ ЁЛКУ?!» — code only: the living room, the fallen tree among shards, Valera furious, the cat in
tinsel in the armchair;
blue enamel plank at the top of the 3:4 grid zone and the frosty title under it (covergen2.enamel_plank / title).
  python3 cover.py [Z sy dx]   ->  cover.png, covers/cover_s03e04.png, cover_grid.png"""
import sys, pathlib, math; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image
import paths as P
import covergen2 as CG
import overlays as O
import s3e04 as E
import depth25 as D25
from props import folk as Fk, vikwinter as VW
from stage import view_at

HERE = pathlib.Path(__file__).resolve().parent
TITLE = ['КТО УРОНИЛ', 'ЁЛКУ?!']
PLANK = 'ВАЛЕРА И КОТ\nСЕЗОН 3'


def frame(t=0.4):
    E.K3.faces['valera'].track = [(0.0, 'angry')]
    cx, cy, Z = 650.0, 470.0, 1.0
    un = 19.0
    x, y = E.V.place(cx, cy, Z, 250, 335, un, flip=True)
    acts = [E.tree_act(t, rot=-1.45, broken=4), E.cat_top(t, True, 0.6), E.K3.valera(x, y, un, t, 'hips', flip=True, near=0.98, base=(-0.8, 0.3))]
    return E.K3.frame(acts, cx, cy, Z, t, par=(0, 0), dof_k=20, focus=0.98, bokeh=12,
                      extra=lambda b, v: E.VF.shards(b, v, E.TREE[0] - 160, E.TREE[1], n=24, r=160))


def cover(big):
    """plank + title drawn on the 540x960 cover grid, pasted 2x over the full-res code frame (scene keeps its own pixel)"""
    small = np.array(Image.fromarray(big).resize((CG.W, CG.H), Image.NEAREST))
    F = small.copy()
    yb = CG.enamel_plank(F, PLANK, 136, 24)
    CG.title(F, TITLE, yb + 22, 64, max_w=524, gap=10)
    m = np.any(F != small, axis=2)
    m2 = np.repeat(np.repeat(m, 2, 0), 2, 1)
    F2 = np.repeat(np.repeat(F, 2, 0), 2, 1)
    out = big.astype(np.float32)
    shade = np.zeros((out.shape[0], 1, 1), np.float32)                    # dark band under plank + title, fading down
    shade[:560] = 0.42
    shade[560:720, 0, 0] = np.linspace(0.42, 0.0, 160)
    out = (out * (1 - shade)).astype(np.uint8)
    out[m2] = F2[m2]
    return out


def grid():
    """TikTok / Reels profile tile preview: the 3:4 centre crop at 1/4 size"""
    im = Image.open(HERE / 'cover.png')
    w, h = im.size; h34 = int(w * 4 / 3); y0 = (h - h34) // 2
    im.crop((0, y0, w, y0 + h34)).resize((w // 4, h34 // 4), Image.LANCZOS).save(HERE / 'cover_grid.png')
    print(HERE / 'cover_grid.png')


if __name__ == '__main__':
    a = [float(s) for s in sys.argv[1:]]
    img = Image.fromarray(cover(frame(*a)))
    dst = P.series(E.TL.SLUG) / 'covers'; dst.mkdir(exist_ok=True)
    for o in (HERE / 'cover.png', dst / 'cover_s03e04.png'): img.save(o)
    print(HERE / 'cover.png')
    grid()
