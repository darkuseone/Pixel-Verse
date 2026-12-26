"""python3 post.py out.mp4 | python3 post.py frame <i> out.png"""
import pathlib, sys
import timeline as T
from toy.post import Post
H = pathlib.Path(__file__).resolve().parent; TITLE = [('КУПИЛ РОБОТ-ПЫЛЕСОС.', '#ffffff', 62), ('КОТ В ВОСТОРГЕ', '#ffe11a', 80)]
if __name__ == '__main__': Post(T, TITLE, H).cli(sys.argv[1:])
