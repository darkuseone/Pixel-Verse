"""python3 engine/toy/bounds.py <slug> <ep>/<take> [...]     where every line REALLY starts and ends in a live take -> <take>.bounds.json

The character times of the voice API run 0.1-0.7 s away from the sound (28.12.2026): lines cut by them lose the end of a word, and that end
opens the next line («Закро… | …ой»). Here a line ends in the longest true silence between its last word and the first word of the next line;
the words come from a local whisper (pip install faster-whisper), the silence from the sound itself."""
import difflib, json, pathlib, re, subprocess, sys
import numpy as np
SR, H = 44100, 220                                                      # 5 ms steps
QUIET = -50                                                             # dB: speech tails are louder, the pauses of a take are at -60 … -90


def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4').copy()
def level(x): return 20 * np.log10(np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')[::H] + 1e-12))


def runs(x, sec=.03, db=QUIET):
    q = np.concatenate([[0], (level(x) < db).astype(int), [0]]); d = np.diff(q); return [(a * H / SR, b * H / SR) for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if (b - a) * H / SR >= sec]


def words(f):
    c = pathlib.Path(__file__).resolve().parents[2] / 'build' / 'words' / f'{f.parent.name}_{f.stem}.json'; c.parent.mkdir(parents=True, exist_ok=True)
    if not c.exists() or c.stat().st_mtime < f.stat().st_mtime: json.dump(_words(f), open(c, 'w'), ensure_ascii=False)
    return json.load(open(c))


def _words(f):
    from faster_whisper import WhisperModel
    global M
    if 'M' not in globals(): M = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=2)
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True, check=True).stdout, 'f4')
    return [(w.word, w.start, w.end) for s in M.transcribe(x, language='ru', word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words]


def clean(s): return re.sub(r'[^а-яa-z0-9]', '', re.sub(r'\[[^\]]*\]', '', s).lower().replace('\u0301', '').replace('ё', 'е'))


def bounds(f):
    J = json.load(open(f.with_suffix('.json'))); x = load(f); R = runs(x); W = words(f); A, own = '', []
    for i, s in enumerate(J): c = clean(''.join(s['ch'])); A += c; own += [i] * len(c)
    B, tm = '', []
    for w, a, b in W: c = clean(w); B += c; tm += [(a + (b - a) * j / max(1, len(c)), a + (b - a) * (j + 1) / max(1, len(c))) for j in range(len(c))]
    at = {}
    for a, b, n in difflib.SequenceMatcher(None, A, B, False).get_matching_blocks(): at.update({a + j: tm[b + j] for j in range(n)})
    end, sta = {}, {}
    for a, t in at.items(): i = own[a]; end[i] = max(end.get(i, 0), t[1]); sta[i] = min(sta.get(i, 1e9), t[0])
    dur, out, T = len(x) / SR, [], [{None: (0, None, (0, 0))}]            # Viterbi over the silences: a long one, near the words, and the drift of the API times changes slowly
    for i in range(len(J) - 1):
        t = J[i]['t1']; C = [r for r in R if r[1] > t - .9 and r[0] < t + 1.0] or [(t, t)]; lo, hi = end.get(i, t) - .3, sta.get(i + 1, t + .5) + .4; D = {}
        for r in C:
            o = r[0] - t; c = .4 * abs(o) - 2.5 * min(r[1] - r[0], .3) + 1.5 * (max(0, lo - r[1]) + max(0, r[0] - hi)); best = min(((v[0] + (0 if k is None else 1.6 * abs(o - k)), k) for k, v in T[-1].items() if r[0] > v[2][1] + .15 or i == 0), key=lambda q: q[0], default=None)
            if best: D[o] = (c + best[0], best[1], r)
        T.append(D)
    k = min(T[-1], key=lambda q: T[-1][q][0]); cut = []
    for D in T[:0:-1]: cut.append(D[k][2]); k = D[k][1]
    cut = [(0, 0)] + cut[::-1]
    e = level(x); L = np.where(e > QUIET)[0][-1] * H / SR; cut.append((L, dur))
    for i, s in enumerate(J): out.append(dict(key=s['key'], t0=round(max(0, cut[i][1] - .02), 3), t1=round(min(dur, cut[i + 1][0] + .03), 3), gap=round(cut[i + 1][1] - cut[i + 1][0], 3), api=[s['t0'], s['t1']]))
    return out


if __name__ == '__main__':
    V = pathlib.Path(__file__).resolve().parents[2] / 'series' / sys.argv[1] / 'voice'
    for a in sys.argv[2:]:
        f = V / f'{a}.mp3'; o = bounds(f); json.dump(o, open(f.with_suffix('.bounds.json'), 'w'), indent=0); print(a, ' '.join(f"{q['key']}:{q['t0']:.2f}-{q['t1']:.2f}(gap {q['gap']:.2f}, api {q['t1'] - q['api'][1]:+.2f})" for q in o), flush=True)
