"""Rendered frames -> the finished picture of a toy-3D episode: temporal filter (no shimmer), 1080x1920, whip blur, glow, grade, title, captions, end card.
  <ep>/post.py:  from toy.post import Post; Post(T, TITLE, H).cli(sys.argv[1:])     out.mp4 | frame <i> out.png"""
import json, math, pathlib, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import paths as P, promo
W, HH = 1080, 1920; FT = str(pathlib.Path(__file__).resolve().parents[1] / 'fonts/Montserrat-Black.ttf'); _F = {}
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


Y, X = np.mgrid[0:HH, 0:W].astype('f4'); VIG = (1 - .20 * np.clip(((X / W - .5) ** 2 * 1.6 + (Y / HH - .5) ** 2 * 1.5) * 1.9, 0, 1))[..., None]


def size(w, h):
    """another frame size (1920x1080 for a long film); call before Post(…)"""
    global W, HH, Y, X, VIG
    W, HH = w, h; Y, X = np.mgrid[0:HH, 0:W].astype('f4'); VIG = (1 - .20 * np.clip(((X / W - .5) ** 2 * 1.6 + (Y / HH - .5) ** 2 * 1.5) * 1.9, 0, 1))[..., None]


def grade(a):
    a = a.astype('f4') / 255; s = cv2.resize(a, (W // 4, HH // 4), interpolation=cv2.INTER_AREA); hi = np.clip(s - .78, 0, 1) * 1.6; g = cv2.GaussianBlur(hi, (0, 0), 9) + .6 * cv2.GaussianBlur(hi, (0, 0), 26); a = 1 - (1 - a) * (1 - np.clip(cv2.resize(g, (W, HH)), 0, 1) * .6)
    a = np.clip(a, 0, 1) ** .86; a = a * 1.06 + .22 * (a - a * a) * (a - .42); l = (a @ np.array((.3, .59, .11), 'f4'))[..., None]; a = l + (a - l) * 1.2; return np.clip(a * VIG * np.array((1.02, 1.0, .985), 'f4'), 0, 1) * 255


def steady(read, i, lo, hi, sig=9.0):
    """frame i averaged with its neighbours inside [lo, hi) along the optical flow; pixels that differ keep their own value -> the denoiser's shimmer is gone, motion stays sharp"""
    a = read(i); g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY); h, w = g.shape; acc = a.astype('f4'); ws = np.ones((h, w), 'f4'); s = cv2.resize(g, (w // 2, h // 2), interpolation=cv2.INTER_AREA); yy, xx = np.mgrid[0:h, 0:w].astype('f4')
    for j in (i - 2, i - 1, i + 1, i + 2):
        if not lo <= j < hi: continue
        b = read(j); fl = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST).calc(s, cv2.resize(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), (w // 2, h // 2), interpolation=cv2.INTER_AREA), None); fl = cv2.resize(fl, (w, h)) * 2
        q = cv2.remap(b, xx + fl[..., 0], yy + fl[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype('f4'); d = cv2.GaussianBlur(np.abs(q - a).max(2), (0, 0), 1.2); k = np.exp(-(d / sig) ** 2); acc += q * k[..., None]; ws += k
    return np.clip(acc / ws[..., None] + .5, 0, 255).astype('u1')


class Post:
    def __init__(s, T, title, H, card='ПОДПИШИСЬ!', cap_y=1405, t0=0.0):
        """title = [(text, colour, size), …]; t0 = when the title pops in (end of the hook shot if the title would cover a face)"""
        s.T, s.H, s.D, s.cap_y, s.t0 = T, pathlib.Path(H), pathlib.Path(P.build(T.EP, 'x')).parent, cap_y, t0; s.TT = [words([(t, c, z)], 10) for t, c, z in title]; s.CARD = words([(card, '#ffe11a', 118)], 15); s.CH = s.chunks()

    def chunks(s):
        """captions: 1-3 words, timed by the share of letters; the CAPS word is yellow"""
        out = []
        for v in s.T.VOICE:
            ws = v[7].split(); g, cur = [], []
            for w in ws:
                cur.append(w)
                if len(cur) == 3 or sum(map(len, cur)) > 13 or w[-1] in '.!?…,': g.append(cur); cur = []
            if cur: g.append(cur)
            L = [sum(len(w) + 1 for w in c) for c in g]; t = v[3]; tot_l = sum(L)
            for c, l in zip(g, L):
                d = v[5] * l / tot_l; row = [(w, '#ffe11a' if sum(ch.isupper() for ch in w) > 1 else '#ffffff', 84) for w in c]; tot = sum(font(84).getlength(w) for w, *_ in row) + 20 * len(row); z = int(84 * min(1, 940 / tot)); out.append((t, t + d, words([(w, col, z) for w, col, _ in row], 11, int(z * .26)))); t += d
        return out

    def read(s, i): return cv2.imread(str(s.D / 'f' / f'{i:04d}.png'))

    def compose(s, i):
        T = s.T; q = next(q for q in T.SHOTS if q['f0'] <= i < q['f1']); m = json.load(open(s.D / 'cam' / f'{i:04d}.json')); wh = abs(m['whip']); a = s.read(i) if wh > .03 else steady(s.read, i, q['f0'], q['f1']); a = cv2.cvtColor(a, cv2.COLOR_BGR2RGB); a = cv2.resize(a, (W, HH), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(a, (0, 0), 1.4); a = cv2.addWeighted(a, 1.45, b, -.45, 0); t = i / T.FPS
        if wh > .03: n = int(min(260, wh * 330)) | 1; a = cv2.blur(cv2.blur(a, (n, 1)), (max(3, n // 2) | 1, 1))
        f = grade(a); y = 236
        for r in s.TT * (t >= s.t0): k = min(1, (t - s.t0) / .14) if s.t0 else 1; paste(f, r, W / 2, y, .6 + .4 * k); y += 86
        for t0, t1, r in s.CH:
            if t0 <= t < t1: k = min(1, (t - t0) / .11); paste(f, r, W / 2, s.cap_y, .72 + .28 * (1 + 1.9 * (k - 1) ** 3 + .9 * (k - 1) ** 2))
        if t >= T.DUR - 1.0: k = min(1, (t - T.DUR + 1) / .16); paste(f, s.CARD, W / 2, 500, .4 + .6 * (1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2) + .02 * math.sin(t * 16))
        f = np.clip(f, 0, 255).astype(np.uint8).copy(); promo.draw(f, t, T.DUR); return f

    def video(s, out, crf=17, maxrate='8800k'):
        T = s.T; cov = s.H / 'cover.png'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(T.FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-maxrate', maxrate, '-bufsize', '16M', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], stdin=subprocess.PIPE)
        from concurrent.futures import ThreadPoolExecutor; cv2.setNumThreads(1); C = np.array(Image.open(cov).convert('RGB').resize((W, HH))) if cov.exists() else None
        with ThreadPoolExecutor(4) as ex:
            for b in range(0, T.N, 16):
                for i, f in zip(range(b, min(b + 16, T.N)), ex.map(s.compose, range(b, min(b + 16, T.N)))): p.stdin.write((C if C is not None and i < 2 else f).tobytes())
        p.stdin.close(); p.wait()

    def cli(s, a): Image.fromarray(s.compose(int(a[1]))).save(a[2]) if a[0] == 'frame' else s.video(a[0])
