"""Cover «ПРОСПАЛИ?!» (k3d18) — code only: Valera on the sofa, hands up in panic, the untouched feast in front, the cat beside him.
  python3 cover.py  ->  cover.png, covers/cover_k3d18.png, cover_grid.png"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import w3cover
import k3d18 as E


def frame(t=0.6):
    E.KIT.mouth = lambda who, t_, k=1.7: 0.95 if who == 'valera' else 0.0
    VS = E.VS
    tg = (VS[0] - 0.02, 1.62, VS[2])
    cam = E.R.cine([E.KV(0.0, (VS[0] - 0.05, 1.2, VS[2] + 2.6), tg, 1.75)], 0.0)
    E.POST.prev = None
    P = dict(E.F.VPOSE['sit']); P['n'] = (8.6, 23.6); P['f'] = (-6.0, 24.4); P['bn'] = 1; P['bf'] = -1
    return E.shot(cam, t, [E.valera(t, VS, P, expr='panic'), E.cat(t, (0.8, E.S.SOFA_Y, -2.1))])


if __name__ == '__main__':
    w3cover.make(frame(), ['ПРОСПАЛИ', 'НОВЫЙ ГОД?!'], 'k3d18', pathlib.Path(__file__).resolve().parent)
