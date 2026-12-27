"""Cover «ИНТЕРНЕТ 1000?!» (k3d17) — code only: Valera on the sofa shaking the internet bill, shouting; the cat beside him.
  python3 cover.py  ->  cover.png, covers/cover_k3d17.png, cover_grid.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import w3cover
import k3d17 as E


def frame(t=0.6):
    E.KIT.mouth = lambda who, t_, k=1.7: 0.95 if who == 'valera' else 0.0
    VS = E.VS
    tg = (VS[0] + 0.08, 1.85, VS[2])
    cam = E.R.cine([E.KV(0.0, (VS[0] - 0.1, 1.2, VS[2] + 2.0), tg, 1.75)], 0.0)
    E.POST.prev = None
    return E.shot(cam, t, [E.vsit(t, 'bill', expr='shout'), E.cat(t)])


if __name__ == '__main__':
    w3cover.make(frame(), ['ИНТЕРНЕТ', '1000?!'], 'k3d17', pathlib.Path(__file__).resolve().parent)
