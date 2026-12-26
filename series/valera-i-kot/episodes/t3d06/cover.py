"""python3 cover.py [draft]"""
import pathlib
H = pathlib.Path(__file__).resolve().parent
import t3d06 as E, timeline as T
from toy.cover import make
if __name__ == '__main__': make(E, T, H, ('hook', 0.95), ((-0.05, -2.55, 0.72), (-0.18, -0.2, 0.9), 57), [('ДОРОГУ,', '#ffffff', 176), ('ПЕХОТА!', '#ffe11a', 176)])
