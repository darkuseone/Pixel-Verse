"""Set for «ВАЙ-ФАЙ ПОДОРОЖАЛ» (k3d17, week 3, three.js world). The k3d12 living room by DAY (the same «стенка», the niche «ТУТ БЫЛ
ТЕЛЕВИЗОР», the sofa, the wall rug over the hole into Gena's flat, the dead chandelier «НЕ ВКЛЮЧАТЬ!», the candles left over) + the
router in the niche with the note «WI-FI: VALERA_DOM / ПАРОЛЬ: ДВАДЦАТЬЛЕТВАРМИИ» (the twist's clue), the internet bill on the sofa,
and in Gena's flat (behind the rug) the whole entrance online: a laptop, a sign «WI-FI ТУТ», extension cords."""
import sys, pathlib, importlib.util
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE.parents[3] / 'engine'))
import numpy as np
import r3d as R
from props import set3d_lib as L
from w3kit import INK, RED, BLUE, PAPER, emit, prism, sign

_spec = importlib.util.spec_from_file_location('set12', HERE.parent / 'k3d12' / 'set.py')
S12 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(S12)

HT, SOFA_Y, CATP, GENA, RUG = S12.HT, S12.SOFA_Y, S12.CATP, S12.GENA, S12.RUG
ROUTER = (-0.88, 0.8, -2.36)                        # the router on the niche floor
NOTE = (-0.74, 1.73, -2.553)                        # the password note on the niche back
VS = (1.35, 0.07, -1.95)                            # Valera sitting on the sofa (feet on the floor)
ZG2, LG2 = (0.6, 0.0, -4.05), (1.6, 0.0, -4.15)     # Zina and Lyuba in Gena's flat, on their phones
N_BASE = 2                                          # points before Gena's flat lights


def _router(sc):
    x, y, z = ROUTER
    R.box(sc, x - 0.13, y, z - 0.09, x + 0.13, y + 0.05, z + 0.09, (36, 38, 44), cols={'T': (52, 54, 62)})
    for dx in (-0.1, 0.0, 0.1): prism(sc, (x + dx, y + 0.05, z - 0.07), (x + dx * 1.3, y + 0.3, z - 0.08), 0.012, (30, 30, 34))
    for k in range(5):
        R.box(sc, x - 0.1 + k * 0.045, y + 0.02, z + 0.09, x - 0.085 + k * 0.045, y + 0.035, z + 0.094, (90, 255, 120) if k != 3 else (255, 190, 60))
        emit(sc, 2.5)
    sign(sc, (x, y + 0.026, z + 0.093), (0, 0, 1), 0.1, 0.025, ['ТАРАКАН-NET'], bg=(36, 38, 44), colors=[(200, 200, 210)], border=None, k=4)
    nx, ny, nz = NOTE
    sign(sc, (nx, ny, nz), (0, 0, 1), 0.42, 0.2, ['WI-FI: VALERA_DOM', 'ПАРОЛЬ:', 'ДВАДЦАТЬЛЕТВАРМИИ'], bg=(250, 240, 150),
         colors=[INK, INK, RED], border=None, k=3, tilt=-3)
    # the yellow internet cable down to the socket
    R.box(sc, x + 0.12, 0.05, z - 0.05, x + 0.14, y, z - 0.03, (230, 200, 60))


def _sofa(sc):
    # the bill on the sofa cushion + a «ТАРИФ «ДЕД»» flyer on the wall by the switch
    R.decal(sc, (0.6, SOFA_Y + 0.004, -2.0), (0, 1, 0), 0.22, 0.3,
            L.plate(30, 40, ['СЧЁТ', 'ИНТЕРНЕТ', '1000', 'РУБ/МЕС'], bg=(250, 250, 244), colors=[INK, INK, RED, INK], pad=1), up=(0.2, 0, -1),
            off=0.003)
    sign(sc, (2.19, 1.45, 0.4), (-1, 0, 0), 0.34, 0.24, ['ИНТЕРНЕТ', '«ТАРАКАН-NET»', '+50% С 1.01'], bg=(250, 248, 240),
         colors=[BLUE, INK, RED], border=BLUE, k=3)


def _gena_wifi(sc):
    # Gena's flat: a table with a laptop, a sign «WI-FI ТУТ (БЕСПЛАТНО)», a power strip of chargers
    tx, tz = 2.55, -5.5
    R.box(sc, tx - 0.55, 0.0, tz - 0.3, tx + 0.55, 0.72, tz + 0.3, (150, 110, 70), cols={'T': (176, 130, 84)})
    R.box(sc, tx - 0.2, 0.72, tz - 0.12, tx + 0.2, 0.74, tz + 0.12, (60, 62, 70))
    R.box(sc, tx - 0.2, 0.74, tz - 0.14, tx + 0.2, 1.0, tz - 0.12, (60, 62, 70), cols={'F': (120, 200, 255)}); emit(sc, 1.5)
    sign(sc, (1.1, 2.25, -6.19), (0, 0, 1), 1.0, 0.3, ['WI-FI ТУТ', '(БЕСПЛАТНО)'], bg=(40, 44, 60), colors=[(120, 230, 255), (255, 220, 90)],
         border=(255, 220, 90), k=2.5)
    emit(sc, 1.6)


def build():
    sc = S12.build()
    _router(sc); _sofa(sc); _gena_wifi(sc)
    sc.sky = np.array((176, 206, 236), np.uint8)
    pts = [dict(pos=[1.7, 1.9, -1.1], color=[0.95, 0.96, 1.0], intensity=3.0, distance=6.0),      # 0 window daylight
           dict(pos=[-0.6, 2.2, 0.8], color=[1.0, 0.95, 0.88], intensity=1.6, distance=6.0)]      # 1 fill
    pts += [dict(pos=list(p), color=list(c), intensity=0.0, distance=d) for p, c, i, d in S12.GENA_PTS]
    sc.gl.update(auto_points=False, points=pts, key=dict(type='sun', color=[1.0, 0.95, 0.88], intensity=1.0, pos=[6, 5, -1],
                                                          target=[0, 0, -1.5], size=6),
                 hemi=[[0.9, 0.93, 1.0], [0.5, 0.42, 0.36], 0.7])
    return sc


def gena_lights(k):
    return [None] * N_BASE + [i * k for p, c, i, d in S12.GENA_PTS]


rug_dyn = S12.rug_dyn
