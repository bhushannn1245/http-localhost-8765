"""Story captions on a lemon-yellow paper scroll (user rule, 12 Dec 2026).

A textured lemon-yellow 'gatha' scroll with wooden rollers sits in the safe band.
English story text in ALL CAPS, 4-5 words a line, Cinzel Bold in dark brown (poster colour).
Colour follows the voice: upcoming words = faded brown, the word being spoken = deep red,
spoken words = dark brown, names of gods/places stay deep red once spoken.
The scroll unrolls at the start and rolls up at the very end.

Use:
    lines = build_lines(segments, names)
    ov = caption_layer(t, lines, W, H, total=TOTAL, safe='top')   # PIL RGBA or None
"""
import math
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from captions import build_lines, chunk, _font, _ease  # noqa: F401  (same timing + line splitting)

BROWN = (59, 31, 11)          # spoken
FADED = (120, 88, 42)        # upcoming
ACTIVE = (142, 27, 18)        # word being spoken
NAME = (154, 31, 20)          # gods / places
SAFE_Y = {'top': 0.112, 'low': 0.70, 'wide': 0.885}   # 'wide' = low-third band for 16:9 long videos
SCROLL_W = 0.90               # of frame width (body + rollers)
FADE = 0.16


@lru_cache(maxsize=4)
def _scroll(W, H):
    """Pre-rendered open scroll: returns (body RGBA, roller RGBA, geometry)."""
    sw = int(W * SCROLL_W); bh = int(H * 0.074 * _k(W, H)); rw = int(bh * 0.24); rh = int(bh * 1.16)
    bw = sw - 2 * rw
    r = np.random.default_rng(7)
    yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
    # lemon-yellow paper with vertical shading
    top = np.array([255, 247, 140], np.float32); bot = np.array([247, 230, 98], np.float32)
    v = (yy / bh)[..., None]
    img = top * (1 - v) + bot * v
    # paper grain + fibres
    g = r.normal(0, 1, (bh, bw)).astype(np.float32)
    g = np.asarray(Image.fromarray(((g * 18) + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) - 128
    blot = np.asarray(Image.fromarray((r.random((bh // 12 + 2, bw // 12 + 2)) * 255).astype(np.uint8)).resize((bw, bh), Image.BICUBIC), np.float32) / 255
    img = img + g[..., None] * 0.55 - (blot[..., None] - 0.5) * 26
    fib = Image.new('L', (bw, bh), 0); d = ImageDraw.Draw(fib)
    for _ in range(140):
        x0, y0 = r.random() * bw, r.random() * bh; L = 8 + r.random() * 30; a = r.normal(0, 0.25)
        d.line((x0, y0, x0 + L * math.cos(a), y0 + L * math.sin(a)), fill=int(40 + r.random() * 60), width=1)
    img -= np.asarray(fib, np.float32)[..., None] * np.array([0.25, 0.3, 0.45])
    # aged / burnt edges (top & bottom) and darker towards rollers
    ey = np.minimum(yy, bh - 1 - yy) / (bh * 0.22); ex = np.minimum(xx, bw - 1 - xx) / (bw * 0.06)
    edge = np.clip(np.minimum(ey, ex), 0, 1)[..., None]
    img = img * (0.82 + 0.18 * edge) + np.array([-4, -14, -26]) * (1 - edge)
    rgb = img.clip(0, 255).astype(np.uint8)
    # wavy torn-paper alpha for the top/bottom edges
    alpha = np.full((bh, bw), 255, np.uint8)
    wave_t = (3 + 2.2 * np.sin(np.arange(bw) / 23.0) + 1.4 * np.sin(np.arange(bw) / 7.3 + 1)).astype(int)
    wave_b = (3 + 2.2 * np.sin(np.arange(bw) / 19.0 + 2) + 1.4 * np.sin(np.arange(bw) / 6.1)).astype(int)
    for x in range(bw):
        alpha[:wave_t[x], x] = 0; alpha[bh - wave_b[x]:, x] = 0
    body = Image.fromarray(np.dstack([rgb, alpha]), 'RGBA')
    d = ImageDraw.Draw(body)
    m = int(bh * 0.13)                    # double brown ruled border
    d.rectangle((6, m, bw - 7, bh - m), outline=(122, 78, 30, 170), width=2)
    d.rectangle((12, m + 6, bw - 13, bh - m - 6), outline=(122, 78, 30, 110), width=1)
    for cx in (22, bw - 23):              # small corner motifs
        for cy in (m + 16, bh - m - 16):
            d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=(150, 40, 25, 200))
    # roller: cylinder + wooden knobs
    roll = Image.new('RGBA', (rw, rh + int(rw * 0.9)), (0, 0, 0, 0))
    ra = np.zeros((rh, rw, 3), np.float32)
    u = np.linspace(-1, 1, rw)[None, :, None]
    base = np.array([228, 196, 92], np.float32); hi = np.array([255, 246, 196], np.float32); lo = np.array([150, 108, 40], np.float32)
    k = 1 - np.abs(u + 0.35)
    ra[:] = np.where(u < -0.35, lo + (hi - lo) * (1 + (u + 0.35) / 0.65), base + (hi - base) * np.clip(k, 0, 1))
    ra = ra * (1 - 0.35 * np.abs(u)) + 0
    cyl = Image.fromarray(ra.clip(0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    kn = int(rw * 0.45)
    roll.alpha_composite(cyl, (0, kn))
    d = ImageDraw.Draw(roll)
    for y0 in (0, rh + kn - kn):
        d.rounded_rectangle((rw * 0.12, y0, rw * 0.88, y0 + kn * 1.2), radius=kn // 2, fill=(110, 58, 24, 255), outline=(52, 24, 8, 255), width=2)
        d.ellipse((rw * 0.38, y0 + kn * 0.25, rw * 0.62, y0 + kn * 0.6), fill=(232, 176, 76, 255))
    d.rectangle((0, kn, rw - 1, kn + rh - 1), outline=(70, 40, 14, 255), width=2)
    for yb in (kn + rh * 0.2, kn + rh * 0.8):
        d.line((1, yb, rw - 2, yb), fill=(176, 120, 40, 255), width=3)
    shadow = Image.new('RGBA', (sw + 40, rh + kn * 2 + 40), (0, 0, 0, 0))
    return body, roll, dict(sw=sw, bh=bh, rw=rw, rh=rh, kn=kn, bw=bw)


def _k(W, H):
    """size factor: 16:9 frames are short, so scroll + text are scaled up to stay readable (bh ~118 px, text ~50 px at 1080p)"""
    return 1.48 if W > H else 1.0


def _active_line(t, lines):
    cur = None
    for ln in lines:
        if ln['t0'] - FADE <= t <= ln['t1'] + FADE * 0.5:
            cur = ln
    return cur


def caption_layer(t, lines, W, H, total=None, safe='top'):
    body, roll, g = _scroll(W, H)
    t_open = (lines[0]['t0'] - 0.45) if lines else 0
    t_end = total if total else (lines[-1]['t1'] + 0.6)
    u = _ease((t - t_open) / 0.45) * (1 - _ease((t - (t_end - 0.55)) / 0.45))
    if u <= 0.005:
        return None
    sw, bh, rw, kn, bw = g['sw'], g['bh'], g['rw'], g['kn'], g['bw']
    yc = int(H * SAFE_Y.get(safe, SAFE_Y['top']) + 2.5 * math.sin(t * 1.7))
    open_w = max(2, int(bw * u))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x0 = W // 2 - open_w // 2
    piece = body.crop((bw // 2 - open_w // 2, 0, bw // 2 - open_w // 2 + open_w, bh))
    # soft drop shadow under the scroll
    sh = Image.new('RGBA', (open_w + 2 * rw + 40, bh + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, open_w + 2 * rw + 20, bh + 34), radius=12, fill=(20, 8, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    layer.alpha_composite(sh, (x0 - rw - 20, yc - bh // 2 - 20))
    layer.alpha_composite(piece, (x0, yc - bh // 2))
    # text
    cur = _active_line(t, lines)
    if cur is not None and u > 0.85:
        a_in = _ease((t - (cur['t0'] - FADE)) / FADE)
        a_out = 1 - _ease((t - cur['t1']) / (FADE * 0.5)) if t > cur['t1'] else 1.0
        alpha = min(a_in, a_out) * _ease((u - 0.85) / 0.15)
        size = int(H * 0.0305 * _k(W, H))
        font = _font(size)
        words = [w.upper() for w in cur['words']]
        space = font.getlength(' ')
        widths = [font.getlength(w) for w in words]
        tw = sum(widths) + space * (len(words) - 1)
        maxw = bw * 0.90
        if tw > maxw:
            size = int(size * maxw / tw); font = _font(size); space = font.getlength(' ')
            widths = [font.getlength(w) for w in words]; tw = sum(widths) + space * (len(words) - 1)
        dur = max(0.2, cur['t1'] - cur['t0']); n = len(words)
        tl = Image.new('RGBA', (int(tw) + 8, size * 2), (0, 0, 0, 0)); dt = ImageDraw.Draw(tl)
        x = 4
        for i, (w, wd, hot) in enumerate(zip(words, widths, cur['hot'])):
            ws = cur['t0'] + dur * 0.9 * i / n; we = cur['t0'] + dur * 0.9 * (i + 1) / n
            lit = max(0.0, min(1.0, (t - ws) / 0.12))
            act = lit * (1 - max(0.0, min(1.0, (t - we) / 0.18)))       # 1 while being spoken
            done = BROWN if not hot else NAME
            col = tuple(int(FADED[k] + (done[k] - FADED[k]) * lit) for k in range(3))
            col = tuple(int(col[k] + (ACTIVE[k] - col[k]) * act) for k in range(3))
            a = 0.72 + 0.28 * lit
            dt.text((x, size + 1), w, font=font, fill=(255, 250, 210, int(120 * a)), anchor='lm')   # light emboss
            dt.text((x, size), w, font=font, fill=col + (int(255 * a),), anchor='lm')
            x += wd + space
        if alpha < 1:
            tl.putalpha(tl.split()[3].point(lambda v: int(v * alpha)))
        layer.alpha_composite(tl, (int(W / 2 - tw / 2) - 4, yc - size + 2))
    # rollers at both ends
    for side in (-1, 1):
        rx = W // 2 + side * (open_w // 2) - (rw if side < 0 else 0)
        layer.alpha_composite(roll, (rx, yc - g['rh'] // 2 - kn))
    return layer
