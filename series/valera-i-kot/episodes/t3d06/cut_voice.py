"""take A -> voice/t3d06_t/<key>.mp3"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
from toy.kit import cut_voice
MOUSE = 'asetrate=44100*1.28,aresample=44100,atempo=0.86'; ROBOT = 'highpass=f=260,lowpass=f=4300,aecho=0.8:0.7:9:0.55,tremolo=f=48:d=0.45,volume=1.25'
cut_voice('valera-i-kot', 't3d06', 'A', keep={'c5': .3}, tempo=1.15, gap0=.07, fx={'r1': ROBOT, 'r2': ROBOT, 'r3': ROBOT})
