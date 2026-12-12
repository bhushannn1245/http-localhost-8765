"""Story captions (user rule, Dec 2026) - learned from the user's Jagannath reference.

One centred line of 4-5 English words in a safe band, Cinzel small caps,
words light up one by one as the voice reaches them (spoken = bright cream,
upcoming = dim), names of gods/places in soft teal, soft glow, 0.18 s
crossfade between lines. No other titles or text in the video.

Use:
    lines = build_lines(segments, names)      # segments: [(t0, t1, english_text), ...]
    overlay = caption_layer(t, lines, W, H, safe='top')   # PIL RGBA, or None
"""
import math
import re
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import os
FONT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fonts', 'Cinzel.ttf')
CREAM = (243, 236, 222)
TEAL = (153, 217, 196)
DIM_ALPHA = 0.5          # upcoming words
FADE = 0.18               # line in/out crossfade (s)
RISE = 8                  # px the line rises while fading in
# Safe bands as fraction of height (centre of the text line).
# top: above heads/crowns and below the phone status bar / app top bar.
# low: above the platform's bottom UI (caption, buttons) when the top is busy.
SAFE_Y = {'top': 0.118, 'low': 0.705, 'wide': 0.872}   # 'wide' = low-third band for 16:9 long videos
MAX_W = 0.86              # of frame width

STOP_END = {'the', 'a', 'an', 'of', 'to', 'and', 'in', 'on', 'with', 'his', 'her', 'their', 'by', 'for', 'at', 'from', 'as', 'that', 'who'}


@lru_cache(maxsize=8)
def _font(size):
    f = ImageFont.truetype(FONT_PATH, size)
    try:
        f.set_variation_by_name('Bold')
    except Exception:
        pass
    return f


MAX_CHARS = 26   # keeps the line big enough to read; long lines get fewer words

def chunk(text, lo=4, hi=5):
    lines = _chunk(text, lo, hi)
    out = []
    def L(ws): return len(' '.join(ws))
    def split(ln):
        if L(ln) <= MAX_CHARS or len(ln) < 4: return [ln]
        best = min(range(2, len(ln)-1), key=lambda k: max(L(ln[:k]), L(ln[k:])))
        return split(ln[:best]) + split(ln[best:])
    for ln in lines: out += split(ln)
    return out

def _chunk(text, lo=4, hi=5):
    """Split English text into lines of 4-5 words (3 or 6 only when unavoidable).
    Prefers to break after punctuation and never ends a line on a weak word
    like 'the', 'of', 'and'."""
    words = text.split()
    out, i = [], 0
    while i < len(words):
        left = len(words) - i
        if left <= hi:
            n = left
            if left < 3 and out:            # tiny tail: merge into previous line if it stays <= 6
                if len(out[-1]) + left <= 6:
                    out[-1] += words[i:]
                    break
        else:
            n = hi
            for k in (hi, lo):               # break after punctuation if possible
                if re.search(r'[,.!?;:]$', words[i + k - 1]):
                    n = k
                    break
            else:
                n = lo if words[i + hi - 1].lower().strip(',.') in STOP_END else hi
                if words[i + n - 1].lower().strip(',.') in STOP_END:
                    n = n - 1 if n - 1 >= 3 else n
            if left - n in (1, 2):           # don't leave 1-2 orphan words
                n = left - 3 if left - 3 >= 3 else n
        out.append(words[i:i + n])
        i += n
    return out


def build_lines(segments, names=()):
    """segments: [(t0, t1, english_text)] - one per spoken phrase (from the aligner).
    Returns [{'t0','t1','words','hot'}] with time split by word count inside each phrase."""
    names_l = [n.lower() for n in names]
    lines = []
    for t0, t1, text in segments:
        parts = chunk(text)
        total = sum(len(p) for p in parts) or 1
        t = t0
        for p in parts:
            d = (t1 - t0) * len(p) / total
            hot = []
            for w in p:
                bare = re.sub(r"[^\w'-]", '', w).lower()
                hot.append(any(bare == n or bare.startswith(n) for n in names_l))
            # multi-word names (e.g. 'brahma padartha')
            low = [re.sub(r"[^\w'-]", '', w).lower() for w in p]
            for n in names_l:
                nw = n.split()
                if len(nw) > 1:
                    for j in range(len(low) - len(nw) + 1):
                        if low[j:j + len(nw)] == nw:
                            for k in range(len(nw)):
                                hot[j + k] = True
            lines.append({'t0': t, 't1': t + d, 'words': p, 'hot': hot})
            t += d
    return lines


def _ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def caption_layer(t, lines, W, H, safe='top', size_frac=0.0325):
    """RGBA overlay for time t (None if no line is showing)."""
    cur = None
    for ln in lines:
        if ln['t0'] - FADE <= t <= ln['t1'] + FADE * 0.5:
            cur = ln
    if cur is None:
        return None
    a_in = _ease((t - (cur['t0'] - FADE)) / FADE)
    a_out = 1 - _ease((t - cur['t1']) / (FADE * 0.5)) if t > cur['t1'] else 1.0
    alpha = min(a_in, a_out)
    if alpha <= 0.01:
        return None
    size = int(H * size_frac)                   # 62 px at 1920 (9:16); 16:9 uses ~0.05 (54 px at 1080)
    font = _font(size)
    words = [w.upper() for w in cur['words']]   # ALL CAPITALS (user rule)
    space = font.getlength(' ')
    widths = [font.getlength(w) for w in words]
    tw = sum(widths) + space * (len(words) - 1)
    if tw > W * MAX_W:                           # shrink long lines to fit
        size = int(size * W * MAX_W / tw)
        font = _font(size)
        space = font.getlength(' ')
        widths = [font.getlength(w) for w in words]
        tw = sum(widths) + space * (len(words) - 1)
    yc = H * SAFE_Y.get(safe, SAFE_Y['top']) + RISE * (1 - a_in)
    # word reveal: word i lights when the voice is ~i/n through the line
    dur = max(0.2, cur['t1'] - cur['t0'])
    lit = [max(0.0, min(1.0, (t - (cur['t0'] + dur * 0.9 * i / len(words))) / 0.12)) for i in range(len(words))]

    pad = int(size * 1.2)
    box = (int(W / 2 - tw / 2) - pad, int(yc - size) - pad, int(W / 2 + tw / 2) + pad, int(yc + size) + pad)
    bw, bh = box[2] - box[0], box[3] - box[1]
    txt = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    glow = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    dt, dg = ImageDraw.Draw(txt), ImageDraw.Draw(glow)
    x = pad
    for w, wd, hot, l in zip(words, widths, cur['hot'], lit):
        col = TEAL if hot else CREAM
        a = DIM_ALPHA + (1 - DIM_ALPHA) * l
        rgb = tuple(int(c * (0.55 + 0.45 * l)) for c in col)
        dt.text((x, bh / 2), w, font=font, fill=rgb + (int(255 * a),), anchor='lm')
        if l > 0:
            dg.text((x, bh / 2), w, font=font, fill=col + (int(150 * l),), anchor='lm')
        x += wd + space
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.28))
    # soft dark halo (no box) keeps the line readable over bright windows / sky
    full = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(full).text((pad, bh / 2), ' '.join(words), font=font, fill=255, anchor='lm')
    halo = full.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(size * 0.45)).point(lambda v: int(min(255, v * 1.3) * 0.16))
    shadow = txt.split()[3].point(lambda v: int(v * 0.22)).filter(ImageFilter.GaussianBlur(size * 0.06))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    hl = Image.new('RGBA', (bw, bh), (10, 5, 18, 0))
    hl.putalpha(halo)
    layer.alpha_composite(hl, (box[0], box[1]))
    sh = Image.new('RGBA', (bw, bh), (8, 4, 14, 0))
    sh.putalpha(shadow)
    layer.alpha_composite(sh, (box[0], box[1] + max(2, size // 18)))
    layer.alpha_composite(glow, (box[0], box[1]))
    layer.alpha_composite(txt, (box[0], box[1]))
    if alpha < 1:
        layer.putalpha(layer.split()[3].point(lambda v: int(v * alpha)))
    return layer


def busy_top(frame_rgb_np, H, W):
    """Rough check for a face/crown/bright subject in the top caption band.
    Returns True if the band holds strong detail -> use safe='low' for that scene."""
    import numpy as np
    y0, y1 = int(H * 0.08), int(H * 0.16)
    band = frame_rgb_np[y0:y1, int(W * 0.07):int(W * 0.93)].astype('float32')
    g = band.mean(2)
    edges = abs(np.diff(g, axis=1)).mean() + abs(np.diff(g, axis=0)).mean()
    return edges > 9.0
