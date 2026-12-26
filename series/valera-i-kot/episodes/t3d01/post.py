"""Blender frames -> the finished picture: 1080x1920, whip blur, glow, grade, title, captions, end card.
  python3 post.py out.mp4 | python3 post.py frame <i> out.png"""
import json, math, pathlib, subprocess, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H.parents[3] / 'engine'), str(H)]
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import timeline as T, paths as P, promo
W, HH = 1080, 1920; FT = str(H.parents[3] / 'engine/fonts/Montserrat-Black.ttf'); D = pathlib.Path(P.build('t3d01', 'x')).parent
TITLE = [('КОГДА ПОСТАВИЛ ЁЛКУ,', '#ffffff', 60), ('А ДОМА КОТ', '#ffe11a', 84)]
_F = {}
def font(z): return _F.setdefault(z, ImageFont.truetype(FT, z))


def words(parts, st, spread=14):
    """[(text, colour, size)] in one row -> RGBA with a fat outline and a soft shadow"""
    w = sum(font(z).getlength(t) for t, _, z in parts) + spread * (len(parts) - 1); h = max(z for *_, z in parts); im = Image.new('RGBA', (int(w) + 60, int(h * 1.35) + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 30
    for t, c, z in parts: d.text((x, 25 + h), t, font=font(z), fill=c, anchor='ls', stroke_width=st, stroke_fill='#0c0c14'); x += font(z).getlength(t) + spread
    a = np.asarray(im).astype('f4'); sh = cv2.GaussianBlur(np.roll(a[..., 3], 8, 0), (0, 0), 6) * .55; al = a[..., 3:] / 255; out = np.zeros_like(a); out[..., :3] = a[..., :3] * al + (1 - al) * 8; out[..., 3] = np.maximum(a[..., 3], sh); return out


def paste(fr, s, cx, cy, k=1.0, al=1.0):
    if k != 1: s = cv2.resize(s, None, fx=k, fy=k, interpolation=cv2.INTER_LINEAR)
    h, w = s.shape[:2]; x, y = int(cx - w / 2), int(cy - h / 2); x0, y0 = max(0, -x), max(0, -y); x1, y1 = min(w, W - x), min(h, HH - y)
    if x1 <= x0 or y1 <= y0: return
    r = fr[y + y0:y + y1, x + x0:x + x1]; q = s[y0:y1, x0:x1]; a = q[..., 3:] / 255 * al; r[:] = r * (1 - a) + q[..., :3] * a


def chunks():
    """captions: 1-3 words, timed by the share of letters; the CAPS word is yellow"""
    out = []
    for v in T.VOICE:
        ws = v[7].split(); g, cur = [], []
        for w in ws:
            cur.append(w)
            if len(cur) == 3 or sum(map(len, cur)) > 13 or w[-1] in '.!?…,': g.append(cur); cur = []
        if cur: g.append(cur)
        L = [sum(len(w) + 1 for w in c) for c in g]; t = v[3]; s = sum(L)
        for c, l in zip(g, L):
            d = v[5] * l / s; row = [(w, '#ffe11a' if sum(ch.isupper() for ch in w) > 1 else '#ffffff', 84) for w in c]; tot = sum(font(84).getlength(w) for w, *_ in row) + 20 * len(row); z = int(84 * min(1, 940 / tot)); out.append((t, t + d, words([(w, col, z) for w, col, _ in row], 11, int(z * .26)))); t += d
    return out


CH = chunks(); TT = [words([(t, c, z)], 10) for t, c, z in TITLE]; CARD = words([('ПОДПИШИСЬ!', '#ffe11a', 118)], 15); Y, X = np.mgrid[0:HH, 0:W].astype('f4'); VIG = (1 - .20 * np.clip(((X / W - .5) ** 2 * 1.6 + (Y / HH - .5) ** 2 * 1.5) * 1.9, 0, 1))[..., None]


def grade(a):
    a = a.astype('f4') / 255; s = cv2.resize(a, (W // 4, HH // 4), interpolation=cv2.INTER_AREA); hi = np.clip(s - .78, 0, 1) * 1.6; g = cv2.GaussianBlur(hi, (0, 0), 9) + .6 * cv2.GaussianBlur(hi, (0, 0), 26); a = 1 - (1 - a) * (1 - np.clip(cv2.resize(g, (W, HH)), 0, 1) * .6)
    a = np.clip(a, 0, 1) ** .86; a = a * 1.06 + .22 * (a - a * a) * (a - .42); l = (a @ np.array((.3, .59, .11), 'f4'))[..., None]; a = l + (a - l) * 1.2; return np.clip(a * VIG * np.array((1.02, 1.0, .985), 'f4'), 0, 1) * 255


def compose(i):
    a = cv2.cvtColor(cv2.imread(str(D / 'f' / f'{i:04d}.png')), cv2.COLOR_BGR2RGB); a = cv2.resize(a, (W, HH), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(a, (0, 0), 1.4); a = cv2.addWeighted(a, 1.45, b, -.45, 0); t = i / T.FPS
    m = json.load(open(D / 'cam' / f'{i:04d}.json')); wh = abs(m['whip'])
    if wh > .03: n = int(min(260, wh * 330)) | 1; a = cv2.blur(cv2.blur(a, (n, 1)), (max(3, n // 2) | 1, 1))
    f = grade(a)
    for s, y in zip(TT, (236, 322)): paste(f, s, W / 2, y)
    for t0, t1, s in CH:
        if t0 <= t < t1: k = min(1, (t - t0) / .11); paste(f, s, W / 2, 1405, .72 + .28 * (1 + 1.9 * (k - 1) ** 3 + 0.9 * (k - 1) ** 2))
    if t >= T.DUR - 1.0: k = min(1, (t - T.DUR + 1) / .16); paste(f, CARD, W / 2, 500, .4 + .6 * (1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2) + .02 * math.sin(t * 16))
    f = np.clip(f, 0, 255).astype(np.uint8).copy(); promo.draw(f, t, T.DUR); return f


def main(out):
    cov = H / 'cover.png'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(T.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '8800k', '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1); C = np.array(Image.open(cov).convert('RGB').resize((W, HH))) if cov.exists() else None
    with ThreadPoolExecutor(4) as ex:
        for b in range(0, T.N, 16):
            for i, f in zip(range(b, min(b + 16, T.N)), ex.map(compose, range(b, min(b + 16, T.N)))): p.stdin.write((C if C is not None and i < 2 else f).tobytes())
    p.stdin.close(); p.wait()


if __name__ == '__main__': Image.fromarray(compose(int(sys.argv[2]))).save(sys.argv[3]) if sys.argv[1] == 'frame' else main(sys.argv[1])
