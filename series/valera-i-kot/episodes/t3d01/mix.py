"""python3 mix.py noaudio.mp4 final.mp4"""
import functools, importlib.util, pathlib, subprocess, sys; H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine'), str(H)]
import timeline as T, paths as P
s = importlib.util.spec_from_file_location('engine_mix', H.parents[3] / 'engine/mix.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
m.loudnorm = functools.partial(m.loudnorm, tp=-2.0)                                                          # AAC adds ~0.6 dB to the peak
if __name__ == '__main__':
    v, o = sys.argv[1:3]; m.run(T.SLUG, T.EP, T); wav = pathlib.Path(P.build('t3d01', 'x')).parent.parent / f'{T.SLUG}-{T.EP}' / 'mix.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-i', str(wav), '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'apad', '-t', f'{T.DUR:.4f}', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', o], check=True)     # no -shortest: it cut the last 4 frames
