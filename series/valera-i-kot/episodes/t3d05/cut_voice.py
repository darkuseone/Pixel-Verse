"""take A -> voice/t3d05_t/<key>.mp3"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / 'engine'))
from toy.kit import cut_voice
MOUSE = 'asetrate=44100*1.28,aresample=44100,atempo=0.86'; ROBOT = 'highpass=f=260,lowpass=f=4300,aecho=0.8:0.7:9:0.55,tremolo=f=48:d=0.45,volume=1.25'
cut_voice('valera-i-kot', 't3d05', 'A', keep={'c6': .4, 'v1': .12, 'v5': .22, 'c5': .25}, tempo=1.12, gap0=.07, tail=18)
