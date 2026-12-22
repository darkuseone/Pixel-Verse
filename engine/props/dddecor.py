"""«DAD vs DECEMBER» set dressing (rule 10.10.2026: dense local atmosphere): suburban New Jersey Christmas — fridge notes, HOA and
utility lawn signs, a Mattress Kingdom party banner, a parody big-box store, the Santa-photo price board — laid over the xAI worlds as
hi-res decals (props/decals.py, every text fitted inside its plate), plus ambience (lamp moths are winter-dead: snowflakes drift at
windows; string-light twinkle on porches). dress(name, world) is called once by ddkit.world().
Parody brands: Mattress Kingdom, Jersey Electric & Gas (JE&G), Pinsterest, Amazin' + HAPPI, PAYL8R, Gloomie, PEBBL, BIG BUY BOX,
Maple Glen Mall, DoorDosh."""
import math
import numpy as np
from props import decals as D

RED, GREEN, CREAM, NAVY = (200, 34, 48), (30, 110, 64), (250, 244, 232), (24, 30, 56)
YEL, WH, BLK, BLUE, GOLD = (255, 214, 60), (248, 246, 240), (24, 20, 30), (40, 90, 200), (240, 190, 70)


def lawn_sign(w, h, lines, stake_h, bg, fg, border, colors=None):
    """a yard sign on a thin wire stake"""
    pl = D.plate(w, h, lines, bg=bg, fg=fg, border=border, colors=colors)
    ws = D.WS
    H_ = pl.shape[0] + int(stake_h * ws)
    img = np.zeros((H_, pl.shape[1], 4), np.uint8)
    img[:pl.shape[0]] = pl
    for c0 in (pl.shape[1] // 4, 3 * pl.shape[1] // 4):
        img[pl.shape[0]:, c0:c0 + ws // 2 + 1, :3] = (90, 96, 110); img[pl.shape[0]:, c0:c0 + ws // 2 + 1, 3] = 255
    return img


def twinkle(points, seed=1):
    """string-light twinkle: some bulbs at the given world points blink between bright and dim"""
    r = np.random.default_rng(seed)
    P_ = [(x, y, r.random() * 6.28, (255, 80, 80) if i % 4 == 0 else (90, 230, 120) if i % 4 == 1 else (255, 214, 90) if i % 4 == 2
           else (110, 190, 255)) for i, (x, y) in enumerate(points)]
    def f(big, v, t):
        q = max(3, int(round(v.Z * 3 * 1.2)))
        for x, y, ph, c in P_:
            if math.sin(t * 3.1 + ph) < 0.2: continue
            ox, oy = v.opt(x, y)
            ox, oy = int(ox), int(oy)
            if 0 <= ox < big.shape[1] - q and 0 <= oy < big.shape[0] - q:
                big[oy:oy + q, ox:ox + q] = c
    return f


def quad_plate(quad, w, h, lines, **kw):
    """a plate warped onto a slanted board of the background; quad = TL, TR, BR, BL in world px. Returns (img, x, y) for D.attach"""
    from PIL import Image
    src = Image.fromarray(D.plate(w, h, lines, **kw)); ws = D.WS
    x0, y0 = min(p[0] for p in quad), min(p[1] for p in quad)
    x1, y1 = max(p[0] for p in quad), max(p[1] for p in quad)
    dst = [((x - x0) * ws, (y - y0) * ws) for x, y in quad]
    s_ = [(0, 0), (src.width, 0), (src.width, src.height), (0, src.height)]
    A_, b = [], []
    for (X, Y), (u, v) in zip(dst, s_):
        A_ += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]; b += [u, v]
    co = np.linalg.solve(np.array(A_, float), np.array(b, float))
    im = src.transform((int((x1 - x0) * ws), int((y1 - y0) * ws)), Image.PERSPECTIVE, tuple(co), Image.NEAREST)
    return np.array(im), x0, y0


def dress(name, W):
    if name == 'living':
        D.attach(W, [
            (D.plate(56, 34, ['LIVE', 'LAUGH', 'RETURN'], bg=(236, 222, 196), fg=(110, 70, 40), border=(120, 80, 50), round_=3), 815, 112),
            (D.plate(40, 22, ['SANTA', 'STOP HERE'], bg=RED, fg=WH, border=WH), 440, 470),
            (D.plate(36, 16, ['NICE LIST'], bg=CREAM, fg=GREEN, border=GREEN), 760, 256),
            (D.plate(34, 22, ['KNOCK', 'FIRST'], bg=WH, fg=RED, border=RED), 1062, 70),
        ])
    elif name == 'kitchen':
        D.attach(W, [
            (D.plate(50, 56, ['ELF IDEAS:', '1. ???', '2. ???', '3. GOOGLE'], bg=(250, 246, 220), fg=BLK, border=(200, 180, 120),
                     colors=[RED, BLK, BLK, BLUE], align='l'), 80, 208),
            (D.plate(46, 52, ['XMAS', 'BUDGET', '$500', 'LOL'], bg=(190, 220, 250), fg=NAVY, border=(110, 150, 200),
                     colors=[NAVY, NAVY, RED, (120, 120, 140)]), 116, 370),
            (D.plate(34, 22, ['WORLD', "OK'EST DAD"], bg=WH, fg=BLK, border=BLK), 784, 352),
            (D.plate(64, 20, ['HOA: LIGHTS OFF 11PM'], bg=YEL, fg=BLK, border=BLK), 160, 160),
        ])
    elif name == 'yard':
        D.attach(W, [
            (D.plate(30, 12, ['PICKETT'], bg=NAVY, fg=WH, border=WH), 384, 508),
            (lawn_sign(64, 30, ['HUSTLE', 'HOUSE'], 18, bg=(20, 20, 30), fg=GOLD, border=GOLD), 880, 470),
            (lawn_sign(58, 30, ['JE&G SMART', 'METER INSIDE'], 18, bg=WH, fg=BLUE, border=BLUE), 120, 478),
            (D.plate(120, 18, ['BRANDT FAMILY XMAS • 39,000 LIGHTS'], bg=RED, fg=WH, border=GOLD), 760, 296),
            (lawn_sign(56, 26, ['HOA: NO', 'INFLATABLES'], 16, bg=YEL, fg=BLK, border=BLK), 560, 500),
        ])
        D.anim(W, twinkle([(x, 322 + (x % 3) * 2) for x in range(640, 1140, 26)] + [(x, 330) for x in range(30, 460, 30)], seed=3))
    elif name == 'porch':
        D.attach(W, [
            (D.plate(60, 30, ['NO SOLICITORS', 'NO PIRATES'], bg=WH, fg=RED, border=RED), 330, 210),
            (D.plate(26, 18, ['SMILE', "YOU'RE ON"], bg=BLK, fg=(120, 230, 255), border=(120, 230, 255)), 300, 345),
            (D.plate(70, 18, ['WIPE YOUR PAWS'], bg=(170, 120, 70), fg=(80, 50, 30), border=(100, 70, 40)), 150, 588),
            (D.plate(40, 22, ['PICKETT', '#47'], bg=NAVY, fg=WH, border=GOLD), 160, 76),
        ])
        D.anim(W, twinkle([(x, 420 + 20 * math.sin(x / 60)) for x in range(350, 740, 24)], seed=5))
    elif name == 'office':
        D.attach(W, [
            (D.plate(300, 46, ['MATTRESS KINGDOM', 'HOLIDAY PARTY!'], bg=(240, 226, 200), fg=RED, border=GREEN, colors=[RED, GREEN]), 750, 150),
            (D.plate(80, 28, ['WHITE ELEPHANT', '$25 LIMIT'], bg=WH, fg=GREEN, border=RED, colors=[GREEN, RED]), 960, 470),
            (D.plate(70, 30, ['BLACK FRIDAY', 'EVERY DAY'], bg=YEL, fg=BLK, border=BLK), 300, 440),
            (D.plate(58, 30, ['EMPLOYEE OF', 'MONTH: ???'], bg=CREAM, fg=NAVY, border=GOLD), 560, 236),
            (D.plate(56, 22, ['SLEEP IS', 'A SCAM'], bg=NAVY, fg=WH, border=WH), 20, 400),
        ])
    elif name == 'lot':
        D.attach(W, [
            (D.plate(180, 42, ['BIG BUY BOX', 'OPEN 5AM'], bg=(255, 236, 190), fg=RED, border=(160, 30, 40), colors=[RED, BLUE]), 643, 252),
            (D.plate(52, 22, ['RETURN', 'CARTS HERE'], bg=BLUE, fg=WH, border=WH), 300, 400),
            (D.plate(46, 26, ['NO', 'RESELLING'], bg=WH, fg=RED, border=RED), 1100, 340),
            (D.plate(40, 22, ['TOY AISLE', '→ EMPTY'], bg=YEL, fg=BLK, border=BLK), 470, 300),
        ])
    elif name == 'mall':
        D.attach(W, [
            (D.plate(130, 34, ['PHOTO W/ SANTA', '$79.99'], bg=CREAM, fg=RED, border=GOLD, colors=[GREEN, RED]), 1104, 296),
            (D.plate(90, 18, ['MAPLE GLEN MALL'], bg=(250, 236, 200), fg=RED, border=GOLD), 410, 152),
            (D.plate(90, 18, ['PRETZEL PALACE'], bg=(250, 236, 200), fg=(160, 90, 30), border=GOLD), 590, 152),
            (D.plate(90, 18, ['SOCK EMPORIUM'], bg=(250, 236, 200), fg=BLUE, border=GOLD), 758, 152),
            (D.plate(56, 22, ['SANTA BREAK', '2-3 PM'], bg=WH, fg=RED, border=RED), 470, 420),
            (D.plate(76, 20, ['PRINTS EXTRA'], bg=YEL, fg=BLK, border=BLK), 1110, 440),
            (D.plate(40, 22, ['BACK IN', '5 MIN'], bg=WH, fg=RED, border=RED), 545, 392),
        ])
    elif name == 'returns':
        D.attach(W, [
            quad_plate([(322, 64), (547, 107), (547, 176), (320, 147)], 226, 78, ['RETURNS', '& REGRETS'], bg=(244, 226, 190), fg=RED,
                       border=(244, 226, 190), colors=[RED, GREEN], weights=[1.0, 0.7]),
            (D.plate(84, 40, ['DAYS SINCE LAST', 'VACUUM: 0'], bg=YEL, fg=BLK, border=BLK, colors=[BLK, RED]), 590, 126),
            (D.plate(54, 30, ['NO RECEIPT', 'NO MERCY'], bg=WH, fg=RED, border=RED), 712, 214),
            quad_plate([(420, 474), (550, 458), (550, 508), (420, 532)], 130, 54, ['TEARS ARE NOT', 'A RECEIPT'], bg=(150, 30, 40), fg=CREAM,
                       border=(150, 30, 40)),
            (D.plate(74, 26, ['SEE YOU', 'DEC 27'], bg=GREEN, fg=WH, border=GOLD), 912, 262),
            (D.plate(56, 24, ['AIR FRYERS', '← 214'], bg=CREAM, fg=NAVY, border=NAVY), 210, 300),
            (D.plate(66, 26, ['XMAS -90%', 'NO RETURNS'], bg=RED, fg=WH, border=GOLD), 1160, 430),
        ])
        D.anim(W, twinkle([(690 + i * 24, 108 + 34 * math.sin(i / 2.2)) for i in range(22)], seed=9))
