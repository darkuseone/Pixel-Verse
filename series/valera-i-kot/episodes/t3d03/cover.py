"""python3 cover.py [draft]"""
import pathlib
H = pathlib.Path(__file__).resolve().parent
import t3d03 as E, timeline as T
from toy.cover import make
if __name__ == '__main__': make(E, T, H, ('zina', 0.8), ((-1.5, -1.95, 1.22), (-1.57, 0.0, 1.17), 47), [('ЗИНА', '#ffffff', 190), ('СО МНОЙ!', '#ffe11a', 160)], tweak=lambda F: F.v.set(x=9))
