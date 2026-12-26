"""Cover «3 ЧАСА НОЧИ!» (k3d14) — code only: Valera bolt upright in bed at night, fist up, shouting at the thumping ceiling.
  python3 cover.py  ->  cover.png, covers/cover_k3d14.png, cover_grid.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import w3cover
import k3d14 as E


def frame(t=0.55):
    E.KIT.mouth = lambda who, t_, k=1.7: 0.95 if who == 'valera' else 0.0
    tg = (E.VB[0] + 0.1, 1.95, E.VB[2])
    cam = E.R.cine([E.KV(0.0, (E.VB[0] + 0.7, 1.0, E.VB[2] + 1.7), tg, 2.1)], 0.0)
    E.POST.prev = None
    return E.shot(cam, t, [E.valera(0.55, E.VB, 'shout', expr='shout', base=(0.4, 0.3))], party=False)


if __name__ == '__main__':
    w3cover.make(frame(), ['3 ЧАСА', 'НОЧИ!'], 'k3d14', pathlib.Path(__file__).resolve().parent)
