"""Cover «КАПАЕТ!» (k3d13) — code only: Valera in the basin under the brown leak, shouting up at the ceiling, wet; the drop falling.
  python3 cover.py  ->  cover.png, covers/cover_k3d13.png, cover_grid.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import w3cover
import k3d13 as E


def frame(t=0.55):
    E.KIT.mouth = lambda who, t_, k=1.7: 0.95 if who == 'valera' else 0.0
    tg = (E.VB[0], 1.85, E.VB[2])
    cam = E.R.cine([E.KV(0.0, (0.95, 1.2, 1.25), tg, 2.7)], 0.0)
    E.POST.prev = None
    sp = E.valera(0.55, E.VB, 'point', expr='shout', wet=1.0); sp['eps'] = 0.05
    return E.shot(cam, t, [sp], glow_k=0.4)


if __name__ == '__main__':
    w3cover.make(frame(), ['КАПАЕТ!'], 'k3d13', pathlib.Path(__file__).resolve().parent)
