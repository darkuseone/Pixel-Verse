"""3D sketch cover «ГДЕ МОЯ МАШИНА?!» — code only: Valera waist-deep in the snow, shovel across, shouting, the buried cars behind; the enamel plank at the top of the 3:4 grid zone and the title under it.
  python3 cover.py   ->  cover.png, covers/cover_k3d07.png, cover_grid.png"""
import sys, pathlib, math; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image
import paths as P
import covergen2 as CG
import k3d07 as E

HERE = pathlib.Path(__file__).resolve().parent
TITLE = ['ГДЕ МОЯ', 'МАШИНА?!']
PLANK = 'ВАЛЕРА И КОТ\n3D'


def frame(t=0.9):
    F = E.F
    E.KIT.mouth = lambda who, t_, k=1.7: 0.9 if who == 'valera' else 0.0          # Valera mid-shout
    VP = E.VP
    sb = (VP[0] + 0.1, 1.75, VP[2])
    cam = E.R.cine([E.KV(0.0, (VP[0] + 0.45, 1.25, VP[2] + 2.4), sb, 2.6)], 0.0)
    drift = E.S.heightfield(E.R.Scene(), VP[0] - 1.1, VP[0] + 1.1, VP[2] - 0.3, VP[2] + 1.1,
                            lambda x, z: 0.95 * E.S._bump(x, z, VP[0], VP[2] + 0.45, 1.1, 0.65) ** 0.45 + E.S._noise(x, z, 9) * 0.5)
    P_ = dict(F.VPOSE['shrug']); P_['n'] = (6.4, 25.5); P_['f'] = (-4.8, 25.0)
    spr = [E.KIT.valera(t, VP, P_, flip=False, base=(0.6, 0.0), outfit='street', prop_n=E.shovel_pose(P_), expr='panic')]
    return E.shot(cam, t, spr, E.world(0.0) + [(drift, (0, 0, 0))], snow=True)


def cover(big):
    """plank + title drawn on the 540x960 cover grid, pasted 2x over the full-res code frame (scene keeps its own pixel)"""
    small = np.array(Image.fromarray(big).resize((CG.W, CG.H), Image.NEAREST))
    F = small.copy()
    yb = CG.enamel_plank(F, PLANK, 136, 24)
    CG.title(F, TITLE, yb + 22, 60, max_w=524, gap=8)
    m = np.any(F != small, axis=2)
    m2 = np.repeat(np.repeat(m, 2, 0), 2, 1)
    F2 = np.repeat(np.repeat(F, 2, 0), 2, 1)
    out = big.astype(np.float32)
    shade = np.zeros((out.shape[0], 1, 1), np.float32)                    # dark band under plank + title, fading down
    shade[:600] = 0.42
    shade[600:760, 0, 0] = np.linspace(0.42, 0.0, 160)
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
    for o in (HERE / 'cover.png', dst / 'cover_k3d07.png'): img.save(o)
    print(HERE / 'cover.png')
    grid()
