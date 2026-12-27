"""Cover «ТАРИФ +40%?!» (k3d16) — code only: Valera up on his chair at the yard meeting, fist raised, the grannies below.
  python3 cover.py  ->  cover.png, covers/cover_k3d16.png, cover_grid.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import w3cover
import k3d16 as E


def frame(t=5.5):
    E.KIT.mouth = lambda who, t_, k=1.7: 0.95 if who == 'valera' else 0.0
    VCH = E.VCH
    tg = (VCH[0], 1.95, VCH[2])
    cam = E.R.cine([E.KV(0.0, (VCH[0] + 1.0, 1.1, VCH[2] - 1.9), tg, 2.2)], 0.0)
    E.POST.prev = None
    return E.shot(cam, t, [E.valera(t, VCH, 'fist', expr='shout')] + E.crowd(t, angry=False))


if __name__ == '__main__':
    w3cover.make(frame(), ['ТАРИФ', '+40%?!'], 'k3d16', pathlib.Path(__file__).resolve().parent)
