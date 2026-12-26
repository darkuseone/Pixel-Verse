"""Cover «КЛЮЧИ ДОМА!» (k3d15) — code only: Valera in vest and slippers at the intercom in the snow, panicking.
  python3 cover.py  ->  cover.png, covers/cover_k3d15.png, cover_grid.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import w3cover
import k3d15 as E


def frame(t=0.55):
    E.KIT.mouth = lambda who, t_, k=1.7: 0.95 if who == 'valera' else 0.0
    VP = E.VP
    tg = (VP[0] - 0.1, 1.85, VP[2])
    cam = E.R.cine([E.KV(0.0, (VP[0] + 0.6, 1.25, VP[2] + 1.7), tg, 2.1)], 0.0)
    E.POST.prev = None
    return E.shot(cam, t, [E.valera(0.55, VP, 'shout', flip=True, expr='panic')])


if __name__ == '__main__':
    w3cover.make(frame(), ['КЛЮЧИ', 'ДОМА!'], 'k3d15', pathlib.Path(__file__).resolve().parent)
