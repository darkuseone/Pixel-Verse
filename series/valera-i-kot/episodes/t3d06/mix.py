"""python3 mix.py noaudio.mp4 final.mp4"""
import sys, timeline as T
from toy.kit import mix
if __name__ == '__main__': mix(T, *sys.argv[1:3])
