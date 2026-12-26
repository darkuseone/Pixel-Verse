"""python3 post.py out.mp4 | python3 post.py frame <i> out.png"""
import pathlib, sys
import timeline as T
from toy.post import Post
H = pathlib.Path(__file__).resolve().parent; TITLE = [('КОГДА МИСКА ПОЛНАЯ,', '#ffffff', 62), ('НО ВИДНО ДНО', '#ffe11a', 80)]
if __name__ == '__main__': Post(T, TITLE, H, t0=T.SHOTS[0]['f1'] / T.FPS).cli(sys.argv[1:])
