"""python3 cover.py [draft]"""
import pathlib
H = pathlib.Path(__file__).resolve().parent
import t3d04 as E, timeline as T
from toy.cover import make
if __name__ == '__main__': make(E, T, H, ('end', 0.5), ((0.1, -1.7, 1.16), (0.02, 0.95, 1.1), 50), [('ДУЕТ.', '#ffffff', 190), ('ЗАКРОЙ!', '#ffe11a', 172)])
