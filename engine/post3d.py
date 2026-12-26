"""post3d — post-production for the 3D sketches (owner 20.12.2026: «доработай с постпродакшеном, чище и динамичнее»).
Ideas taken from the usa-survive r3 engine (Remotion + three.js): camera motion blur on fast moves (its kit/dirblur.ts, after
@ricksclips3000), a fitted colour grade (kit/grade.ts: tone curve, saturation by zone, split tone, vignette), lens touches.
All numpy on the final 1080×1920 frame, deterministic (no per-pixel noise → no flicker between frames).

    import post3d as P
    P.motion_blur(big, zb, c2, c2_prev)      # true per-pixel camera blur: every pixel is re-projected into the previous camera
    P.streaks(big, thr=232, k=0.3)           # anamorphic flare: horizontal streaks off bright lights (welding, garlands, flames)
    P.grade(big, 'night' | 'day')            # tone curve + split tone + saturation by zone + vignette
    P.chroma(big, 1.2)                        # faint lateral chromatic aberration at the frame edges
"""
import numpy as np
from PIL import Image, ImageFilter


# ------------------------------------------------------------------ motion blur
def motion_blur(big, zb, cam, prev, shutter=0.5, taps=9, min_px=1.2, max_px=90.0, far=40.0):
    """per-pixel camera motion blur: each pixel's world point (from the depth buffer) is projected into the previous frame's
    camera; the pixel is smeared along that screen vector × shutter (0.5 = a 180° shutter). Near things on a truck blur more
    than the far wall, a pan blurs everything evenly — like a real lens. Heroes need r3d.SPRITE_Z (they write their depth)."""
    if prev is None: return big
    H, W = zb.shape
    z = np.where(zb > 0, 1.0 / np.maximum(zb, 1e-6), far).astype(np.float32)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    X = (xs + 0.5 - W / 2) * z / cam.f
    Y = -(ys + 0.5 - H / 2) * z / cam.f
    Rn = np.asarray(cam.R, np.float32); Rp = np.asarray(prev.R, np.float32)
    P = np.asarray(cam.pos, np.float32)[None, None] + X[..., None] * Rn[0] + Y[..., None] * Rn[1] + z[..., None] * Rn[2]
    V = (P - np.asarray(prev.pos, np.float32)[None, None]) @ Rp.T
    vz = np.maximum(V[..., 2], 1e-3)
    xp = W / 2 + prev.f * V[..., 0] / vz
    yp = H / 2 - prev.f * V[..., 1] / vz
    mx = (xs + 0.5 - xp) * shutter; my = (ys + 0.5 - yp) * shutter
    mag = np.sqrt(mx * mx + my * my)
    if float(np.percentile(mag, 90)) < min_px: return big
    k = np.clip(max_px / np.maximum(mag, 1e-6), 0, 1)
    mx *= k; my *= k
    src = big.copy()
    acc = np.zeros(big.shape, np.float32)
    for i in range(taps):
        s = i / (taps - 1) - 0.5
        xi = np.clip((xs + mx * s).astype(np.int32), 0, W - 1)
        yi = np.clip((ys + my * s).astype(np.int32), 0, H - 1)
        acc += src[yi, xi]
    big[:] = np.clip(acc / taps, 0, 255).astype(np.uint8)
    return big


# ------------------------------------------------------------------ anamorphic streaks
def streaks(big, thr=232, k=0.3, tint=(0.75, 0.85, 1.0), length=0.35):
    """horizontal lens streaks off the brightest points (cheap: 1/8 resolution, one wide horizontal blur)"""
    H, W = big.shape[:2]
    a = big.astype(np.float32)
    lum = a.max(axis=2)
    m = np.clip((lum - thr) / (255 - thr), 0, 1)
    if m.max() < 0.05: return big
    sm = Image.fromarray((m * 255).astype(np.uint8)).resize((W // 8, H // 8), Image.BILINEAR)
    arr = np.asarray(sm, np.float32) / 255.0
    r = max(2, int(W // 8 * length))
    ker = np.exp(-np.abs(np.arange(-r, r + 1)) / (r / 3.0)); ker /= ker.max()
    row = np.apply_along_axis(lambda v: np.convolve(v, ker, mode='same'), 1, arr)
    up = np.asarray(Image.fromarray(np.clip(row * 255 / max(1e-6, row.max()) , 0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR),
                    np.float32)[..., None] / 255.0 * min(1.0, row.max())
    big[:] = np.clip(a + up * k * 255 * np.array(tint, np.float32), 0, 255).astype(np.uint8)
    return big


# ------------------------------------------------------------------ colour grade
LOOKS = {
    # candle-lit night: crushed-but-not-black shadows pushed to blue-violet, warm amber highlights, rich mids
    'night': dict(curve=[(0, 10), (40, 34), (96, 92), (160, 168), (220, 230), (255, 252)], sat=(0.95, 1.12, 1.05),
                  tint_s=(-6, -2, 16), tint_m=(4, 0, -4), tint_h=(14, 5, -12), vig=(0.32, 0.42)),
    # Gena's blazing flat: punchy S-curve, saturated mids, slightly teal shadows, clean whites
    'day': dict(curve=[(0, 6), (40, 32), (96, 92), (160, 172), (220, 234), (255, 255)], sat=(1.0, 1.14, 1.0),
                tint_s=(-4, 4, 8), tint_m=(3, 1, -3), tint_h=(4, 2, -4), vig=(0.18, 0.5)),
}


def _lut(knots):
    x = np.array([k[0] for k in knots], np.float32); y = np.array([k[1] for k in knots], np.float32)
    xs = np.arange(256, dtype=np.float32)
    # monotone cubic (Fritsch–Carlson) through the knots
    h = np.diff(x); d = np.diff(y) / h
    m = np.zeros_like(y); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] <= 0: m[i] = 0
        else:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    out = np.empty(256, np.float32)
    for j, v in enumerate(xs):
        i = min(max(int(np.searchsorted(x, v, side='right')) - 1, 0), len(x) - 2)
        t = (v - x[i]) / h[i]; t2, t3 = t * t, t * t * t
        out[j] = ((2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h[i] * m[i] + (-2 * t3 + 3 * t2) * y[i + 1]
                  + (t3 - t2) * h[i] * m[i + 1])
    return np.clip(out, 0, 255)


_LUTS = {}


def grade(big, look='night', amount=1.0):
    """tone curve → saturation by zone (shadows / mids / highlights) → split tone → elliptical vignette"""
    L = LOOKS[look] if isinstance(look, str) else look
    key = id(L)
    if key not in _LUTS: _LUTS[key] = _lut(L['curve'])
    src = big.astype(np.float32)
    c = _LUTS[key][big]
    y = c @ np.array((0.2126, 0.7152, 0.0722), np.float32)
    wS = 1 - np.clip(y / 140.0, 0, 1) ** 2 * (3 - 2 * np.clip(y / 140.0, 0, 1))
    u = np.clip((y - 115) / 140.0, 0, 1); wH = u * u * (3 - 2 * u)
    wM = np.clip(1 - wS - wH, 0, 1)
    sS, sM, sH = L['sat']
    s = sM + (sS - sM) * wS + (sH - sM) * wH
    c = y[..., None] + s[..., None] * (c - y[..., None])
    c += wS[..., None] * np.array(L['tint_s'], np.float32) + wM[..., None] * np.array(L['tint_m'], np.float32) \
        + wH[..., None] * np.array(L['tint_h'], np.float32)
    H, W = y.shape
    vk, r0 = L['vig']
    yy, xx = np.ogrid[:H, :W]
    r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) * 0.7071
    t = np.clip((r - r0) / (1 - r0), 0, 1)
    c *= (1 - vk * t * t * (3 - 2 * t))[..., None]
    out = src + (c - src) * amount
    big[:] = np.clip(out, 0, 255).astype(np.uint8)
    return big


# ------------------------------------------------------------------ lens
def chroma(big, k=1.2):
    """lateral chromatic aberration: red scaled out, blue scaled in by k px at the frame corner (0 at the centre)"""
    H, W = big.shape[:2]
    out = big.copy()
    for ch, sgn in ((0, 1), (2, -1)):
        s = 1 + sgn * k / (0.5 * np.hypot(W, H))
        w2, h2 = int(round(W * s)), int(round(H * s))
        im = Image.fromarray(big[..., ch]).resize((w2, h2), Image.BILINEAR)
        if s > 1:
            x0, y0 = (w2 - W) // 2, (h2 - H) // 2
            out[..., ch] = np.asarray(im)[y0:y0 + H, x0:x0 + W]
        else:
            pad = np.asarray(Image.fromarray(big[..., ch]))
            x0, y0 = (W - w2) // 2, (H - h2) // 2
            pad = pad.copy(); pad[y0:y0 + h2, x0:x0 + w2] = np.asarray(im)
            out[..., ch] = pad
    big[:] = out
    return big
