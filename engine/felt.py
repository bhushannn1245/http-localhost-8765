"""Style C 'Felt embroidery' layer (learned 2026-12-15 from the Ahiravan reference).

Use on top of any chibi/cutout episode:
    import felt; felt.patch(scenes_module)           # fills get felt edges + cream running stitches
    img = felt.finish(img, zoom, anchor, t, layer)   # camera move + depth bokeh + felt grain + grade
    felt.dip(A, B, p)                                 # dip-through-dark transition
Camera numbers follow the measured reference: slow push 4-15 %/s anchored on the subject's head,
punch-in +25-60 % in < 1 s, pull-back reveal, dark dip 0.45-0.55 s.
"""
import math, cv2, numpy as np
import cairocffi as cairo

STITCH = (0.98, 0.94, 0.84, 0.88)     # cream thread
MIN_STITCH = 26                       # shapes smaller than this (720-layout px) get no stitch


def _darker(col, k=0.72):
    return (col[0]*k, col[1]*k, col[2]*k, col[3] if len(col) > 3 else 1.0)


def felt_fs(c, fill, lw=3.2, out=None):
    """fill the current path like a piece of felt: soft darker rim + inset dashed running stitch"""
    path = c.copy_path()
    x0, y0, x1, y1 = c.fill_extents()
    w, h = x1-x0, y1-y0
    c.set_source_rgba(*fill); c.fill_preserve()
    a = fill[3] if len(fill) > 3 else 1.0
    if w < MIN_STITCH or h < MIN_STITCH:
        # small parts (eyes, gems, fingers): keep a fine thread outline so they stay readable
        c.set_source_rgba(*(out if out is not None else _darker(fill, 0.5)))
        c.set_line_width(max(1.2, lw*0.55)); c.stroke(); return
    c.set_source_rgba(*_darker(fill, 0.7)[:3], 0.55*a); c.set_line_width(max(1.4, lw*0.6)); c.stroke()
    inset = min(6.0, 0.12*min(w, h))
    cx, cy = (x0+x1)/2, (y0+y1)/2
    c.save()
    c.new_path(); c.append_path(path); c.clip()
    c.save(); c.translate(cx, cy); c.scale(max(0.2, 1-2*inset/w), max(0.2, 1-2*inset/h)); c.translate(-cx, -cy)
    c.new_path(); c.append_path(path); c.restore()
    c.set_source_rgba(STITCH[0], STITCH[1], STITCH[2], STITCH[3]*a)
    c.set_line_width(1.5); c.set_dash([5.5, 4.5]); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.stroke(); c.set_dash([])
    c.restore()
    c.new_path()


def patch(*modules):
    for m in modules:
        if hasattr(m, 'fs'): m.fs = felt_fs


_TEX = {}
def texture(h, w):
    """fine wool-fibre grain, ~±7 % brightness, fixed per frame size"""
    if (h, w) in _TEX: return _TEX[(h, w)]
    rng = np.random.default_rng(11)
    n = rng.standard_normal((h, w)).astype(np.float32)
    a = cv2.GaussianBlur(n, (0, 0), sigmaX=2.2, sigmaY=0.6)
    b = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=0.6, sigmaY=2.2)
    f = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.7)
    t = a*0.9 + b*0.9 + f*0.5
    t = t/(t.std()+1e-6)
    tex = np.clip(1.0 + 0.065*t, 0.8, 1.2)
    lut = (np.clip(tex*128, 0, 255)).astype(np.uint8)
    _TEX[(h, w)] = cv2.merge([lut, lut, lut])
    return _TEX[(h, w)]


_GRADE = None
def grade_lut():
    global _GRADE
    if _GRADE is None:
        x = np.arange(256, dtype=np.float32)/255
        y = x*0.94
        y = y + 0.10*(y-0.5)*(1-np.abs(2*y-1))      # gentle contrast
        y = np.clip(y, 0, 1)
        b = np.clip(y*0.94, 0, 1); g = np.clip(y*0.99, 0, 1); r = np.clip(y*1.03+0.01, 0, 1)   # warm
        _GRADE = [(v*255).astype(np.uint8) for v in (b, g, r)]
    return _GRADE


def depth_layer(h, w, seed=0, warm=(70, 150, 255)):
    """foreground depth: dark out-of-focus corners + a few warm diya bokeh (BGR float32 add/mul layers)"""
    rng = np.random.default_rng(seed)
    q = 4; hs, ws = h//q, w//q
    dark = np.zeros((hs, ws), np.float32)
    for (cx, cy, r) in ((-0.05, 1.02, 0.34), (1.05, 1.0, 0.30), (rng.uniform(-0.1, 0.0), rng.uniform(0.05, 0.2), 0.16)):
        cv2.circle(dark, (int(cx*ws), int(cy*hs)), int(r*ws), 1.0, -1)
    dark = cv2.GaussianBlur(dark, (0, 0), ws*0.06)
    add = np.zeros((hs, ws, 3), np.float32)
    for k in range(5):
        x = rng.choice([rng.uniform(0.02, 0.2), rng.uniform(0.8, 0.98)]); y = rng.uniform(0.78, 0.97)
        r = rng.uniform(0.035, 0.07)*ws
        cv2.circle(add, (int(x*ws), int(y*hs)), int(r), [v/255*rng.uniform(0.16, 0.3) for v in warm], -1)
    add = cv2.GaussianBlur(add, (0, 0), ws*0.012)
    dark = cv2.resize(dark, (w, h)); add = cv2.resize(add, (w, h))
    return (1-0.55*dark)[..., None], add


def camera(img, zoom, anchor, drift=(0, 0)):
    """zoom around anchor (x, y in px) keeping it on the same screen spot, plus a small drift"""
    if abs(zoom-1) < 1e-4 and drift == (0, 0): return img
    ax, ay = anchor
    M = np.float32([[zoom, 0, ax*(1-zoom)+drift[0]], [0, zoom, ay*(1-zoom)+drift[1]]])
    return cv2.warpAffine(img, M, (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def finish(img, zoom=1.0, anchor=None, layer=None, drift=(0, 0)):
    h, w = img.shape[:2]
    anchor = anchor or (w/2, h*0.42)
    img = camera(img, zoom, anchor, drift)
    img = cv2.GaussianBlur(img, (0, 0), 0.65)                   # soft fuzzy felt edges
    if layer is not None:
        mul, add = layer
        pz = 1+1.7*(zoom-1)                                         # foreground moves faster (parallax)
        if abs(pz-1) > 1e-3:
            mul = camera(mul, pz, anchor)[..., None] if mul.ndim == 3 and mul.shape[2] == 1 else camera(mul, pz, anchor)
            if mul.ndim == 2: mul = mul[..., None]
            add = camera(add, pz, anchor)
        f = img.astype(np.float32)*mul + add*255
        img = np.clip(f, 0, 255).astype(np.uint8)
    img = cv2.multiply(img, texture(h, w), scale=1/128)
    lb, lg, lr = grade_lut()
    b, g, r = cv2.split(img)
    return cv2.merge([cv2.LUT(b, lb), cv2.LUT(g, lg), cv2.LUT(r, lr)])


DARK = np.array([22, 10, 16], np.uint8)      # near-black dark purple (BGR)
def dip(A, B, p, t=0):
    """dip through dark: out ~40 %, hold ~10 %, in ~50 % of the transition"""
    if p < 0.4:
        k = (p/0.4)**1.2; return cv2.addWeighted(A, 1-k, np.broadcast_to(DARK, A.shape).copy(), k, 0)
    if p < 0.5: return np.broadcast_to(DARK, A.shape).copy()
    k = (p-0.5)/0.5; k = k*k*(3-2*k)
    return cv2.addWeighted(np.broadcast_to(DARK, B.shape).copy(), 1-k, B, k, 0)


def ease(x): x = min(1, max(0, x)); return x*x*(3-2*x)


def move(kind, lt, D):
    """camera zoom for one scene: push / pull / punch / open (match pull-back) / hold"""
    u = lt/max(D, 1e-3)
    if kind == 'push':  return 1.0 + 0.11*ease(u)
    if kind == 'slow':  return 1.0 + 0.06*ease(u)
    if kind == 'pull':  return 1.16 - 0.16*ease(u)
    if kind == 'punch':                       # slow push, then fast punch-in over the last 0.7 s
        z = 1.0 + 0.06*ease(min(1, lt/max(D-0.7, 0.1)))
        if lt > D-0.7: z += 0.34*ease((lt-(D-0.7))/0.7)
        return z
    if kind == 'open':                        # start on an extreme close-up, pull back fast, then drift in
        if lt < 0.6: return 1.9 - 0.85*ease(lt/0.6)
        return 1.05 + 0.05*ease((lt-0.6)/max(D-0.6, 0.1))
    return 1.0
