"""python3 mix.py [noaudio.mp4 final.mp4]"""
import sys, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine'), str(H)]
import importlib.util, timeline as T
s = importlib.util.spec_from_file_location('engine_mix', H.parents[3] / 'engine/mix.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
if __name__ == '__main__': m.run(T.SLUG, T.EP, T, *sys.argv[1:3])
