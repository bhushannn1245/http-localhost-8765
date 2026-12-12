"""Signature transitions for the mythology puppet style.
Each takes A (outgoing BGR frame), B (incoming BGR frame), p in 0..1, t (seconds) and returns a BGR frame.
All work at any resolution (1080x1920 in production)."""
import numpy as np, cv2, math

GOLD = (76, 176, 232); GOLD_L = (138, 217, 255); WOOD_D = (20, 50, 90); WOOD_L = (64, 122, 176)
_cache = {}

def _ease(x):
    x = min(1.0, max(0.0, x)); return x*x*(3-2*x)

def _noise(h, w, seed=3, scale=90):
    k = ('n', h, w, seed, scale)
    if k not in _cache:
        r = np.random.default_rng(seed)
        n = cv2.resize(r.random((h//scale+2, w//scale+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        n += 0.35*cv2.resize(r.random((h//20+2, w//20+2)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        n = (n-n.min())/(n.max()-n.min()); _cache[k] = n
    return _cache[k]

def _blend(A, B, m):
    m3 = m[..., None]
    return (A*(1-m3) + B*m3).astype(np.uint8)

# 1. Granth scroll wipe: a carved wooden rod rolls across, unrolling the next scene like a scroll
def scroll_wipe(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p)
    x = int(-60 + (w+120)*e)
    out = A.copy(); out[:, :max(0, x)] = B[:, :max(0, x)]
    # lemon paper curl just behind the rod
    cw = 90
    x0, x1 = max(0, x-cw), max(0, min(w, x))
    if x1 > x0:
        grad = np.linspace(0, 1, x1-x0, dtype=np.float32)[None, :, None]
        paper = np.array((184, 239, 248), np.float32)
        out[:, x0:x1] = (out[:, x0:x1]*(1-grad*0.85) + paper*grad*0.85).astype(np.uint8)
    rw = 58
    for i in range(rw):                                   # cylindrical rod shading
        xx = x+i-rw//2
        if 0 <= xx < w:
            s = math.sin(math.pi*i/rw)
            out[:, xx] = (np.array(WOOD_D)*(1-s) + np.array(WOOD_L)*s).astype(np.uint8)
    for yy in (60, h-60):                                 # gold knobs
        cv2.circle(out, (x, yy), 40, GOLD, -1, cv2.LINE_AA); cv2.circle(out, (x, yy), 40, (10, 20, 30), 3, cv2.LINE_AA); cv2.circle(out, (x-11, yy-11), 10, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.line(out, (x-rw//2, 0), (x-rw//2, h), (10, 20, 30), 2, cv2.LINE_AA); cv2.line(out, (x+rw//2, 0), (x+rw//2, h), (10, 20, 30), 2, cv2.LINE_AA)
    return out

# 2. Sudarshan chakra iris: a spinning gold chakra opens a circle onto the next scene
def chakra_iris(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p)
    R = int(e*math.hypot(w, h)*0.55)+1; cx, cy = w//2, h//2
    m = np.zeros((h, w), np.uint8); cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
    out = _blend(A.astype(np.float32), B.astype(np.float32), m.astype(np.float32)/255)
    if 0.01 < p < 0.99:
        th = max(10, int(R*0.06)); rot = t*9 + p*12
        cv2.circle(out, (cx, cy), R, GOLD, th, cv2.LINE_AA)
        for k in range(36):                               # serrated teeth
            a = rot + k*2*math.pi/36
            pts = np.array([[cx+math.cos(a-0.05)*R, cy+math.sin(a-0.05)*R], [cx+math.cos(a)*(R+th*1.6), cy+math.sin(a)*(R+th*1.6)],
                            [cx+math.cos(a+0.05)*R, cy+math.sin(a+0.05)*R]], np.int32)
            cv2.fillConvexPoly(out, pts, GOLD_L, cv2.LINE_AA)
        glow = np.zeros_like(out); cv2.circle(glow, (cx, cy), R, GOLD_L, th*3, cv2.LINE_AA)
        out = cv2.add(out, cv2.GaussianBlur(glow, (0, 0), th*1.5))
    return out

# 3. Paper burn: the old scene burns away like an old manuscript, glowing ember edge
def paper_burn(A, B, p, t=0):
    h, w = A.shape[:2]; n = _noise(h, w, 7, 70)
    e = _ease(p); thr = e*1.15-0.05
    m = np.clip((thr-n)/0.03, 0, 1).astype(np.float32)
    edge = np.clip(1-np.abs(n-thr)/0.035, 0, 1).astype(np.float32)
    out = _blend(A.astype(np.float32), B.astype(np.float32), m).astype(np.float32)
    char = np.clip(1-np.abs(n-(thr+0.04))/0.03, 0, 1)[..., None]*(1-m[..., None])
    out = out*(1-char*0.7)
    ember = np.array((40, 150, 255), np.float32)
    out = np.clip(out + edge[..., None]*ember*1.2, 0, 255).astype(np.uint8)
    out = cv2.add(out, cv2.GaussianBlur(np.clip(edge[..., None]*ember*0.8, 0, 255).astype(np.uint8), (0, 0), 12))
    return out

# 4. Granth page turn: the frame folds away diagonally like a turning palm-leaf page
def page_turn(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p)
    d = (w+h)*(1-e)                                       # fold line x + y = d (moves from bottom-right to top-left)
    yy, xx = np.mgrid[0:h, 0:w]
    s = (xx + yy*0.6).astype(np.float32)
    keep = s < d                                          # A still visible before the fold
    out = np.where(keep[..., None], A, B)
    band = np.clip(1-np.abs(s-d)/60, 0, 1).astype(np.float32)[..., None]
    back = np.array((184, 239, 248), np.float32)          # lemon page back
    flap = ((s > d) & (s < d+110)).astype(np.float32)[..., None]
    out = out.astype(np.float32)*(1-flap*0.9) + back*flap*0.9
    shade = np.clip(1-(s-d-110)/80, 0, 1)*(s > d+110)
    out = out*(1-shade[..., None]*0.35) - band*30
    return np.clip(out, 0, 255).astype(np.uint8)

# 5. Divine bloom: golden light swells, peaks white-gold, the new scene appears inside it
def divine_bloom(A, B, p, t=0):
    k = math.sin(min(1.0, p)*math.pi)
    base = A if p < 0.5 else B
    small = cv2.resize(base, None, fx=0.25, fy=0.25)
    bl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 6+30*k), (base.shape[1], base.shape[0]))
    gold = np.full_like(base, (120, 210, 255))
    out = cv2.addWeighted(base, 1-0.6*k, bl, 0.6*k, 0)
    return cv2.addWeighted(out, 1-0.65*k, gold, 0.65*k, 0)

# 6. Whip zoom: crash-zoom into the old frame with radial streaks, land on the new one
def whip_zoom(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p)
    src = A if p < 0.5 else B
    z = 1+2.2*(e if p < 0.5 else (1-e))
    acc = np.zeros_like(src, np.float32); n = 6
    for i in range(n):
        zi = 1+(z-1)*(0.75+0.25*i/(n-1))
        M = cv2.getRotationMatrix2D((w/2, h/2), 0, zi)
        acc += cv2.warpAffine(src, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    out = (acc/n).astype(np.uint8)
    flash = max(0.0, 1-abs(p-0.5)/0.12)*0.5
    return cv2.addWeighted(out, 1-flash, np.full_like(out, 255), flash, 0)

# 7. Lightning split: a bolt cracks the screen, the halves slide apart revealing the next scene
def lightning_split(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease((p-0.25)/0.75) if p > 0.25 else 0.0
    r = np.random.default_rng(4); xs = (w//2 + np.cumsum(r.normal(0, 18, h//40+2))).astype(int)
    xline = np.interp(np.arange(h), np.linspace(0, h, len(xs)), xs).astype(int)
    out = B.copy(); off = int(e*w*0.6)
    for y in range(0, h):
        xl = xline[y]
        if xl-off > 0: out[y, :max(0, xl-off)] = A[y, off:xl] if off < xl else out[y, :0]
        if xl+off < w: out[y, xl+off:] = A[y, xl:w-off]
    if p < 0.6:
        a = 1-abs(p-0.25)/0.35
        pts = np.stack([xline[::8]-0, np.arange(0, h, 8)], 1).astype(np.int32)
        glow = np.zeros_like(out); cv2.polylines(glow, [pts], False, (255, 230, 190), 18, cv2.LINE_AA)
        out = cv2.add(out, (cv2.GaussianBlur(glow, (0, 0), 14)*max(0, a)).astype(np.uint8))
        cv2.polylines(out, [pts], False, (255, 255, 255), 4, cv2.LINE_AA)
    return out

# 8. Petal shower: marigold petals sweep across and the scene changes behind them
def petal_shower(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p)
    out = (A if e < 0.5 else B).copy()
    r = np.random.default_rng(9); P = r.random((240, 4))
    front = e*1.6-0.3
    for px, py, sz, ph in P:
        x = int((px*0.5+front-0.25)*w*1.4-0.2*w); y = int((py*1.1-0.05)*h+math.sin(t*3+ph*9)*20)
        if -60 < x < w+60:
            col = (36, 160, 245) if ph > 0.5 else (60, 60, 225)
            cv2.ellipse(out, (x, y), (int(18+sz*22), int(10+sz*12)), int(ph*360+t*200) % 360, 0, 360, col, -1, cv2.LINE_AA)
    return out

TRANSITIONS = dict(scroll=scroll_wipe, chakra=chakra_iris, burn=paper_burn, page=page_turn, bloom=divine_bloom,
                   whip=whip_zoom, lightning=lightning_split, petals=petal_shower)
DURATION = dict(scroll=0.55, chakra=0.6, burn=0.7, page=0.6, bloom=0.5, whip=0.35, lightning=0.5, petals=0.7)
