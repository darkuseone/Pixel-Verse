"""python3 post.py out.mp4 | python3 post.py frame <i> out.png      16:9: captions at the bottom, two title cards, the end card for the last 3 s"""
import math, pathlib, sys
import numpy as np, cv2
import timeline as T
from toy import post as Q
Q.size(1920, 1080); H = pathlib.Path(__file__).resolve().parent
CARDS = {'title': [('КТО ТАКОЙ', '#ffffff', 130, 400), ('АРНОЛЬД?', '#ffe11a', 250, 600)], 'e_title': [('ТРИ ДНЯ СПУСТЯ', '#ffe11a', 150, 560)]}; PROMO = (T.F0['k_est'] + 6, T.F0['k_est'] + 16); END = 2.9


class Film(Q.Post):
    def __init__(s): super().__init__(T, [], H, cap_y=968); s.cards = {k: [(Q.words([(t, c, z)], 20), y) for t, c, z, y in v] for k, v in CARDS.items()}; s.e1, s.e2 = Q.words([('ПОДПИШИСЬ,', '#ffe11a', 150)], 18), Q.words([('АРНОЛЬД!', '#ffffff', 150)], 18); s.CARD = None

    def compose(s, i):
        k = lambda x: .4 + .6 * (1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2); q = next(q for q in T.SHOTS if q['f0'] <= i < q['f1']); t = i / T.FPS; u = t - q['f0'] / T.FPS; pr = Q.promo.draw; Q.promo.draw = (lambda f, t_, d: pr(f, t_, d)) if PROMO[0] <= t < PROMO[1] else (lambda *a: None); s.CARD = np.zeros((2, 2, 4), 'f4'); f = super().compose(i).astype('f4'); Q.promo.draw = pr
        if q['name'] in s.cards:
            m = min(1, u / .25) if q['name'] == 'title' else 1; b = cv2.GaussianBlur(f, (0, 0), 9) * .42; f = f * (1 - m) + b * m
            for j, (r, y) in enumerate(s.cards[q['name']]):
                x = min(1, max(0, (u - .12 - .22 * j) / .16))
                if x > 0: Q.paste(f, r, Q.W / 2, y, k(x) * (1 + .02 * u))
        e = t - (T.DUR - END)
        if e > 0: x = min(1, e / .18); w = .02 * math.sin(t * 9); Q.paste(f, s.e1, 520, 150, k(x) + w); Q.paste(f, s.e2, 1420, 150, k(min(1, max(.01, e - .15) / .18)) - w)
        return np.clip(f, 0, 255).astype('u1')


if __name__ == '__main__': Film().cli(sys.argv[1:])
