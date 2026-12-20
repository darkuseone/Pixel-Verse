"""3D sketch cover «СВЕТ ПОДОРОЖАЛ!» — code only: Valera furious with the tangled garland ball, the cat on the sofa behind; the enamel plank at the top of the 3:4 grid zone and the title under it.
  python3 cover.py   ->  cover.png, covers/cover_k3d12.png, cover_grid.png"""
import sys, pathlib, math; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
import numpy as np
from PIL import Image
import paths as P
import covergen2 as CG
import k3d12 as E

HERE = pathlib.Path(__file__).resolve().parent
TITLE = ['СВЕТ', 'ПОДОРОЖАЛ!']
PLANK = 'ВАЛЕРА И КОТ\n3D'


def frame(t=0.9):
    """Valera shouting, his face lit from below by the candle, the dark candlelit room behind"""
    E.KIT.mouth = lambda who, t_, k=1.7: 0.9 if who == 'valera' else 0.0
    g0, b0 = E.glow, E.bloom                                   # v2: a softer candle halo so the face (eyes!) is not blown out
    E.glow = lambda big, c2, pts, r=40.0, col=(255, 190, 110), a=0.55: g0(big, c2, pts, r=r * 0.8, col=col, a=a * 0.3)
    E.bloom = lambda big, thr=215, k=0.55, rad=22: b0(big, thr=max(thr, 238), k=k * 0.5, rad=rad)
    tg = (E.VP[0], 1.62, E.VP[2])
    cam = E.R.cine([E.KV(0.0, (0.3, 1.5, 0.95), tg, 2.75)], 0.0)
    hp = E.hand_cam(cam, E.VP, 0.22, 1.2, 0.3)
    return E.shot(cam, t, lambda c2: [E.valera(t, c2, E.VP, 'hold', cand=hp, expr='shout',
                                                lit=((0.74, 0.7, 0.74), (1, (0.25, 0.16, 0.05)))), E.cat(t)], hand=hp)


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
    for o in (HERE / 'cover.png', dst / 'cover_k3d12.png'): img.save(o)
    print(HERE / 'cover.png')
    grid()
