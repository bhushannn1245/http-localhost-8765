import cairocffi as cairo, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

import os
# PO_WIDE=1 -> 16:9 long video layout (1280x720 rendered at 1920x1080); default 9:16 reels
W, H = (1280, 720) if os.environ.get('PO_WIDE') else (720, 1280)
SS = 1.5          # supersample: render the WxH layout at 1.5x (1080x1920 or 1920x1080)
PI = math.pi

def hx(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255, a)

OUT = hx('#1C1024'); CREAM = hx('#F4E7C6'); GOLD = hx('#E8B04C'); GOLD_D = hx('#B07A2A')
GOLD_L = hx('#FFD98A'); RED = hx('#C8202E'); WHITE = hx('#FFFFFF'); BLACK = hx('#0B0610')
WOOD = (hx('#C98A4B'), hx('#A96B33'), hx('#E6AE70'))       # base, shade, highlight
BLUE = (hx('#3C68D2'), hx('#2A4EA8'), hx('#6C93EA'))
REDF = (hx('#D2443A'), hx('#A82E28'), hx('#EE7A66'))

CLOCK = [0.0]   # renderer sets CLOCK[0] = current time (s) every frame

def blink_amount(t, seed):
    """eyelid closure 0..1. Each character blinks every 3.2-5.0 s on its own phase;
    lid drops in 60 ms, holds 40 ms, lifts in 90 ms; every 3rd blink is a double blink."""
    period = 3.2 + (seed % 7)*0.3
    t0 = t + (seed % 97)*0.137
    cyc = int(t0 // period); ph = t0 - cyc*period
    def one(p):
        if p < 0: return 0.0
        if p < 0.06: return eout(p/0.06)
        if p < 0.10: return 1.0
        if p < 0.19: return 1-ease((p-0.10)/0.09)
        return 0.0
    v = one(ph)
    if cyc % 3 == 0: v = max(v, one(ph-0.26))
    return v

def ease(x):
    x = max(0.0, min(1.0, x)); return x*x*(3-2*x)
def eout(x):
    x = max(0.0, min(1.0, x)); return 1-(1-x)**3
def back(x):  # overshoot pop
    x = max(0.0, min(1.0, x)); s = 1.9
    return 1 + (s+1)*(x-1)**3 + s*(x-1)**2
def lerp(a, b, x): return a+(b-a)*x
def clamp(x, a=0, b=1): return max(a, min(b, x))

# ---------------------------------------------------------------- frame
class Frame:
    def __init__(self):
        self.surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W*SS), int(H*SS))
        self.gsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W*SS)//4, int(H*SS)//4)
        self.c = cairo.Context(self.surf); self.g = cairo.Context(self.gsurf)
    def reset(self):
        for ctx in (self.c, self.g):
            ctx.identity_matrix(); ctx.set_operator(cairo.OPERATOR_SOURCE)
            ctx.set_source_rgba(0, 0, 0, 1 if ctx is self.c else 0); ctx.paint()
            ctx.set_operator(cairo.OPERATOR_OVER)
        self.c.scale(SS, SS); self.g.scale(0.25*SS, 0.25*SS)
    def cam(self, zoom=1.0, cx=W/2, cy=H/2, rot=0.0, shake=(0, 0)):
        for ctx in (self.c, self.g):
            ctx.save()
            ctx.translate(W/2+shake[0], H/2+shake[1]); ctx.rotate(rot); ctx.scale(zoom, zoom); ctx.translate(-cx, -cy)
    def uncam(self):
        self.c.restore(); self.g.restore()
    def glow(self, x, y, r, col, a=1.0):
        g = self.g
        pat = cairo.RadialGradient(x, y, 0, x, y, r)
        pat.add_color_stop_rgba(0, col[0], col[1], col[2], a)
        pat.add_color_stop_rgba(0.35, col[0], col[1], col[2], a*0.45)
        pat.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
        g.set_source(pat); g.arc(x, y, r, 0, 2*PI); g.fill()
    def to_bgr(self, vign, flash=0.0, flash_col=(255, 255, 255)):
        self.surf.flush(); self.gsurf.flush()
        w, h = int(W*SS), int(H*SS)
        a = np.ndarray((h, w, 4), np.uint8, self.surf.get_data()).copy()[:, :, :3]
        gq = np.ndarray((h//4, w//4, 4), np.uint8, self.gsurf.get_data())[:, :, :3].copy()
        gq = cv2.GaussianBlur(gq, (0, 0), 6*SS)
        gl = cv2.resize(gq, (w, h), interpolation=cv2.INTER_LINEAR)
        a = cv2.addWeighted(a, 1.0, gl, 0.72, 0)
        a = cv2.multiply(a, vign, scale=1/255)
        if flash > 0:
            fl = np.full_like(a, 0); fl[:] = flash_col[::-1]
            a = cv2.addWeighted(a, 1-flash, fl, flash, 0)
        return a

def make_vignette():
    h, w = int(H*SS), int(W*SS)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x-w/2)/(w*0.62))**2 + ((y-h/2)/(h*0.58))**2)
    v = np.clip(1.08-0.55*d**2.2, 0.35, 1.0)
    return (np.dstack([v, v, v])*255).astype(np.uint8)

# ---------------------------------------------------------------- text (PIL shaped -> cairo)
_tcache = {}
FONT = '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
def text_surf(s, size, fill=GOLD_L, stroke=hx('#3A1A08'), sw=6, grad=True):
    key = (s, size, fill, stroke, sw, grad)
    if key in _tcache: return _tcache[key]
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM)
    bb = f.getbbox(s, stroke_width=sw)
    w, h = bb[2]-bb[0]+20, bb[3]-bb[1]+20
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    st = tuple(int(v*255) for v in stroke[:3])+(255,)
    d.text((10-bb[0], 10-bb[1]), s, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=st)
    arr = np.array(im).astype(np.float32)
    # gold vertical gradient on the white (fill) pixels
    top = np.array(GOLD_L[:3])*255 if grad else np.array(fill[:3])*255
    bot = np.array(hx('#D88A1E')[:3])*255 if grad else np.array(fill[:3])*255
    if not grad: top = bot = np.array(fill[:3])*255
    yy = np.linspace(0, 1, h)[:, None, None]
    col = top*(1-yy)+bot*yy
    isfill = (arr[:, :, 0] > 200) & (arr[:, :, 1] > 200) & (arr[:, :, 2] > 200)
    rgb = np.where(isfill[:, :, None], col, arr[:, :, :3])
    al = arr[:, :, 3:4]/255
    pre = (rgb*al).astype(np.uint8)
    bgra = np.dstack([pre[:, :, 2], pre[:, :, 1], pre[:, :, 0], (al[:, :, 0]*255).astype(np.uint8)])
    bgra = np.ascontiguousarray(bgra)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    stride = surf.get_stride()
    buf = np.ndarray((h, stride//4, 4), np.uint8, surf.get_data()); buf[:, :w] = bgra; surf.mark_dirty()
    _tcache[key] = (surf, w, h); return _tcache[key]

def draw_text(c, s, x, y, size, alpha=1.0, scale=1.0, shine_t=None, **kw):
    if not s or scale < 0.02 or alpha <= 0.004: return (0, 0)
    if 'sw' in kw: kw['sw'] = max(1, int(round(kw['sw']*SS)))
    else: kw['sw'] = int(6*SS)
    surf, w, h = text_surf(s, int(size*SS), **kw)
    c.save(); c.translate(x, y); c.scale(scale/SS, scale/SS)
    c.set_source_surface(surf, -w/2, -h/2); c.paint_with_alpha(alpha)
    if shine_t is not None and 0 < shine_t < 1:
        sx = -w/2+(w+160)*shine_t-80
        g = cairo.LinearGradient(sx-50, 0, sx+50, 0)
        g.add_color_stop_rgba(0, 1, 1, 0.9, 0); g.add_color_stop_rgba(0.5, 1, 1, 0.92, 0.85*alpha); g.add_color_stop_rgba(1, 1, 1, 0.9, 0)
        c.set_source(g); c.mask_surface(surf, -w/2, -h/2)
    c.restore()
    return w/SS, h/SS

# ---------------------------------------------------------------- primitives
def rrect(c, x, y, w, h, r):
    r = min(r, w/2, h/2)
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -PI/2, 0); c.arc(x+w-r, y+h-r, r, 0, PI/2)
    c.arc(x+r, y+h-r, r, PI/2, PI); c.arc(x+r, y+r, r, PI, 1.5*PI); c.close_path()

def fill_stroke(c, fill, lw=4, out=OUT):
    c.set_source_rgba(*fill); c.fill_preserve(); c.set_source_rgba(*out); c.set_line_width(lw); c.stroke()

class P:
    """two-pass part drawer: mode 'border' (cream sticker), 'fill', 'silb'(rim), 'sil'(black)"""
    def __init__(self, c, mode, rim=GOLD, sil=BLACK, rimw=7):
        self.c = c; self.mode = mode; self.rim = rim; self.silc = sil; self.rimw = rimw
    def part(self, pathfn, fill, deco=None, lw=4, border=True):
        c = self.c; c.new_path(); pathfn(c)
        m = self.mode
        if m == 'border':
            if border:
                c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*CREAM); c.set_line_width(lw+13); c.stroke()
            else: c.new_path()
        elif m == 'silb':
            if border:
                c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*self.rim); c.set_line_width(lw+self.rimw); c.stroke()
            else: c.new_path()
        elif m == 'sil':
            c.set_source_rgba(*self.silc); c.fill()
        else:
            c.set_source_rgba(*fill); c.fill_preserve()
            if deco:
                c.save(); c.clip(); deco(c); c.restore()
                c.new_path(); pathfn(c)
            c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(*OUT); c.set_line_width(lw); c.stroke()
    @property
    def full(self): return self.mode == 'fill'

def tube(L, r0, r1):
    def f(c):
        c.arc(0, 0, r0, PI, 2*PI); c.line_to(r1, L); c.arc(0, L, r1, 0, PI); c.close_path()
    return f

def shade_deco(base, shade, hi, w):
    def d(c):
        c.set_source_rgba(*shade); c.rectangle(w*0.28, -500, 400, 1200); c.fill()
        c.set_source_rgba(*hi); c.rectangle(-w*0.62, -500, w*0.28, 1200); c.fill()
    return d

def band(p, y, r, col=GOLD):
    p.part(lambda c: rrect(c, -r-3, y-6, 2*r+6, 12, 5), col, lw=3)

def circ(x, y, r):
    return lambda c: c.arc(x, y, r, 0, 2*PI)

# ---------------------------------------------------------------- hands
def hand(p, kind, skin):
    base, sh, hi = skin
    if kind == 'palm':   # fingers up along +y in local; drawn as open palm
        def pth(c): rrect(c, -16, -4, 32, 46, 12)
        def deco(c):
            c.set_source_rgba(*sh); c.rectangle(6, -10, 20, 70); c.fill()
            c.set_source_rgba(*OUT); c.set_line_width(2.5)
            for x in (-7, 1, 9):
                c.move_to(x-1, 22); c.line_to(x-1, 42); c.stroke()
        p.part(pth, base, deco, lw=3.5)
        p.part(lambda c: (c.save(), c.translate(-16, 8), c.rotate(0.7), rrect(c, -6, 0, 12, 24, 6), c.restore()), base, lw=3)
    else:  # fist / grip
        def pth(c): rrect(c, -17, -2, 34, 32, 10)
        def deco(c):
            c.set_source_rgba(*sh); c.rectangle(7, -10, 20, 60); c.fill()
            c.set_source_rgba(*OUT); c.set_line_width(2.5)
            for y in (10, 19):
                c.move_to(-12, y); c.line_to(10, y); c.stroke()
        p.part(pth, base, deco, lw=3.5)

# ---------------------------------------------------------------- face
def eyes(c, kind='open', look=(0, 0), skin=WOOD, glowcol=None, F=None, wx=None, lid=0.0):
    if kind in ('calm', 'half'): kind = 'open'                 # user rule: eyes fully open, never half-lidded
    if kind == 'sad': kind = 'open'; look = (look[0], max(look[1], 0.8))
    if kind in ('open', 'wide') and lid >= 0.97: kind = 'closed'
    for s in (-1, 1):
        ex, ey = s*22, -4
        R = 18 if kind == 'wide' else 17
        if kind == 'closed':
            c.set_source_rgba(*OUT); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.arc(ex, ey+2, 13, 0.15*PI, 0.85*PI); c.stroke()
            c.set_line_width(2.5)                                 # lashes
            for a in (0.25*PI, 0.5*PI, 0.75*PI):
                x0, y0 = ex+math.cos(a)*13, ey+2+math.sin(a)*13
                c.move_to(x0, y0); c.line_to(x0+math.cos(a)*5, y0+math.sin(a)*5); c.stroke()
            continue
        edge = ey-R + 2*R*lid
        c.arc(ex, ey, R, 0, 2*PI); c.set_source_rgba(*WHITE); c.fill()
        if kind == 'glow':
            c.arc(ex, ey, R, 0, 2*PI); c.set_source_rgba(*OUT); c.set_line_width(3.5); c.stroke()
            c.arc(ex, ey, 14, 0, 2*PI); c.set_source_rgba(*GOLD_L); c.fill()
            c.arc(ex, ey, 7, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
            continue
        ix, iy = ex+look[0]*6, ey+look[1]*5
        c.save(); c.arc(ex, ey, R-1, 0, 2*PI); c.clip()
        c.arc(ix, iy, 11, 0, 2*PI); c.set_source_rgba(*hx('#B4641E')); c.fill()
        c.arc(ix, iy, 11, 0, 2*PI); c.set_source_rgba(*hx('#6A3410')); c.set_line_width(2.5); c.stroke()
        c.arc(ix, iy, 5.5, 0, 2*PI); c.set_source_rgba(*BLACK); c.fill()
        c.arc(ix-4, iy-4, 3, 0, 2*PI); c.set_source_rgba(*WHITE); c.fill()
        c.restore()
        if lid > 0.01:                                            # upper eyelid sweeping down (covers outline too)
            c.save(); c.new_path(); c.arc(ex, ey, R+2.5, 0, 2*PI); c.clip(); c.new_path()
            c.move_to(ex-R-3, ey-R-3); c.line_to(ex+R+3, ey-R-3); c.line_to(ex+R+3, edge-3)
            c.curve_to(ex+R*0.4, edge+4, ex-R*0.4, edge+4, ex-R-3, edge-3); c.close_path()
            c.set_source_rgba(*skin[0]); c.fill(); c.restore()
        c.save(); c.rectangle(ex-R-5, edge+1 if lid > 0.01 else ey-R-5, 2*R+10, 2*R+10); c.clip()
        c.arc(ex, ey, R, 0, 2*PI); c.set_source_rgba(*OUT); c.set_line_width(3.5); c.stroke(); c.restore()
        if lid > 0.01:
            hw = math.sqrt(max(0.0, R*R-(edge-ey)**2))
            c.move_to(ex-hw, edge-1); c.curve_to(ex-hw*0.4, edge+3, ex+hw*0.4, edge+3, ex+hw, edge-1)
            c.set_source_rgba(*OUT); c.set_line_width(3); c.stroke()

def mouth(c, kind='smile', y=34):
    c.set_source_rgba(*OUT); c.set_line_width(3.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if kind == 'smile':
        c.arc(0, y-10, 12, 0.2*PI, 0.8*PI); c.stroke()
    elif kind == 'flat':
        c.move_to(-9, y); c.line_to(9, y); c.stroke()
    elif kind == 'sad':
        c.arc(0, y+8, 10, 1.2*PI, 1.8*PI); c.stroke()
    elif kind == 'O':
        c.save(); c.translate(0, y); c.scale(1, 1.3); c.arc(0, 0, 7, 0, 2*PI); c.restore()
        c.set_source_rgba(*hx('#5A1A1A')); c.fill_preserve(); c.set_source_rgba(*OUT); c.stroke()
    elif kind == 'open':
        c.arc(0, y-6, 11, 0.1*PI, 0.9*PI); c.close_path()
        c.set_source_rgba(*hx('#5A1A1A')); c.fill_preserve(); c.set_source_rgba(*OUT); c.stroke()

def nose(c):
    c.set_source_rgba(*OUT); c.set_line_width(3); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-2, 8); c.curve_to(-6, 18, 0, 20, 5, 18); c.stroke()

def tilak(c, kind):
    if kind == 'U':
        c.set_source_rgba(*WHITE); c.set_line_width(4); c.move_to(-7, -50); c.line_to(-5, -30); c.curve_to(-4, -24, 4, -24, 5, -30); c.line_to(7, -50); c.stroke()
        c.set_source_rgba(*RED); c.set_line_width(3); c.move_to(0, -48); c.line_to(0, -30); c.stroke()
    elif kind == 'dot':
        c.arc(0, -34, 4.5, 0, 2*PI); c.set_source_rgba(*RED); c.fill()
    elif kind == 'lines':
        c.set_source_rgba(*WHITE); c.set_line_width(3)
        for y in (-44, -37, -30):
            c.move_to(-16, y); c.line_to(16, y); c.stroke()
        c.arc(0, -37, 3.5, 0, 2*PI); c.set_source_rgba(*RED); c.fill()

# ---------------------------------------------------------------- puppet
DEFAULT_POSE = dict(aL=0.25, eL=0.15, aR=0.25, eR=0.15, lL=0.08, kL=0, lR=0.08, kR=0,
                    handL='fist', handR='fist', eyes='open', look=(0, 0), mouth='smile', tilt=0.0,
                    bob=0.0, seated=False, holdL=None, holdR=None, wL=0.0, wR=0.0)

class Char:
    skin = WOOD; head_r = (54, 60); tilak = 'dot'
    def hair_back(self, p): pass
    def crown(self, p): pass
    def face_extra(self, p): pass
    def torso_deco(self, c): pass
    def torso_fill(self): return self.skin[0]
    def lower(self, p, pose): pass          # dhoti / shorts drawn over thighs
    def back_items(self, p, pose): pass     # quiver, tail, halo etc
    def front_items(self, p, pose): pass

    def draw(self, c, x, y, s=1.0, pose=None, mode='full', alpha=1.0, rim=GOLD, rimw=30):
        po = dict(DEFAULT_POSE); po.update(pose or {})
        if 'lid' not in po:
            po['lid'] = 0.0 if po.get('eyes') in ('closed', 'glow') else blink_amount(CLOCK[0], self.blink_seed(x, y))
        c.save(); c.translate(x, y); c.scale(s, s)
        if alpha < 1: c.push_group()
        modes = {'full': ['border', 'fill'], 'stroke': ['silb']}.get(mode, ['silb', 'sil'])
        for m in modes:
            p = P(c, m, rim=rim, rimw=(rimw if mode == 'stroke' else 7)); self._draw(p, po)
        if alpha < 1: c.pop_group_to_source(); c.paint_with_alpha(alpha)
        c.restore()

    def _draw(self, p, po):
        c = p.c; sk = self.skin
        c.save(); c.translate(0, po['bob'])
        self.back_items(p, po)
        # legs
        for side, a1, a2 in ((-1, po['lL'], po['kL']), (1, po['lR'], po['kR'])):
            c.save(); c.translate(side*26, -165)
            if po['seated']:
                c.translate(side*14, 0); a1, a2 = side*0, 0
            c.rotate(-side*a1)
            Lt = 34 if po['seated'] else 82
            p.part(tube(Lt, 21, 17), sk[0], shade_deco(*sk, 36))
            c.translate(0, Lt); band(p, 0, 16)
            c.rotate(-side*a2)
            p.part(tube(72, 15, 13), sk[0], shade_deco(*sk, 28)); band(p, 70, 13)
            p.part(lambda cc: rrect(cc, -20+side*8, 74, 40, 18, 8), sk[1], lw=3.5)
            c.restore()
        self.lower(p, po)
        # neck
        p.part(lambda cc: rrect(cc, -15, -322, 30, 34, 8), sk[0], shade_deco(*sk, 30))
        # torso
        def tp(cc):
            cc.move_to(-62, -296); cc.curve_to(-62, -306, -55, -308, -45, -308); cc.line_to(45, -308)
            cc.curve_to(55, -308, 62, -306, 62, -296); cc.line_to(50, -168); cc.curve_to(49, -160, 44, -158, 38, -158)
            cc.line_to(-38, -158); cc.curve_to(-44, -158, -49, -160, -50, -168); cc.close_path()
        def tdeco(cc):
            shade_deco(*sk, 110)(cc) if self.torso_fill() == sk[0] else None
            self.torso_deco(cc)
        p.part(tp, self.torso_fill(), tdeco)
        # arms
        for side, a1, a2, hk, hold, wr in ((-1, po['aL'], po['eL'], po['handL'], po['holdL'], po['wL']),
                                       (1, po['aR'], po['eR'], po['handR'], po['holdR'], po['wR'])):
            c.save(); c.translate(side*56, -292); c.rotate(-side*a1)
            p.part(tube(70, 18, 15), sk[0], shade_deco(*sk, 34))
            c.translate(0, 70); band(p, 0, 15)
            c.rotate(-side*a2)
            p.part(tube(60, 14, 12), sk[0], shade_deco(*sk, 26)); band(p, 58, 12)
            c.translate(0, 64); c.rotate(-side*wr)
            if hold and hk == 'grip': hold(p, side)
            hand(p, hk, sk)
            c.restore()
            # shoulder plate
            c.save(); c.translate(side*56, -292); c.rotate(-side*a1*0.5)
            p.part(lambda cc: rrect(cc, -20, -18, 40, 34, 7), GOLD, self._gem_deco, lw=3.5)
            if p.full:
                c.arc(0, -1, 6, 0, 2*PI); fill_stroke(c, RED, 2.5)
            c.restore()
        # head
        c.save(); c.translate(0, -362); c.rotate(po['tilt'])
        self.hair_back(p)
        rx, ry = self.head_r
        def hp(cc): cc.save(); cc.scale(rx/60, ry/60); cc.arc(0, 0, 60, 0, 2*PI); cc.restore()
        def hdeco(cc):
            cc.set_source_rgba(*sk[1]); cc.arc(rx*1.15, 10, rx*0.75, 0, 2*PI); cc.fill()
        p.part(hp, sk[0], hdeco)
        if p.full:
            for s in (-1, 1):  # earrings
                c.arc(s*(rx+2), 20, 9, 0, 2*PI); c.set_source_rgba(*GOLD); c.set_line_width(4); c.stroke()
            self.face(c, po)
        self.face_extra(p)
        self.crown(p)
        c.restore()
        self.front_items(p, po)
        c.restore()

    def blink_seed(self, x, y):
        return (sum(map(ord, type(self).__name__)) * 31 + int(x) // 7) & 0xffff

    def _gem_deco(self, c):
        c.set_source_rgba(*GOLD_D); c.rectangle(8, -40, 40, 80); c.fill()

    def face(self, c, po):
        tilak(c, self.tilak)
        eyes(c, po['eyes'], po['look'], self.skin, lid=po.get('lid', 0.0))
        nose(c); mouth(c, po['mouth'])

# ---------- character designs
def crown_cone(p, h=95, w=104, y0=-44):
    c = p.c
    def cone(cc):
        cc.move_to(-w*0.42, y0-14); cc.line_to(0, y0-14-h); cc.line_to(w*0.42, y0-14); cc.close_path()
    def cdeco(cc):
        cc.set_source_rgba(*GOLD_D); cc.move_to(0, y0-14-h); cc.line_to(w*0.42, y0-14); cc.line_to(4, y0-14); cc.close_path(); cc.fill()
        cc.set_source_rgba(*GOLD_L); cc.set_line_width(3)
        for k in range(1, 4):
            yy = y0-14-k*h/4.2; ww = w*0.42*(1-k/4.2)
            cc.move_to(-ww, yy); cc.line_to(ww, yy); cc.stroke()
    p.part(cone, GOLD, cdeco)
    p.part(lambda cc: rrect(cc, -w/2, y0-18, w, 20, 6), GOLD, lambda cc: (cc.set_source_rgba(*GOLD_D), cc.rectangle(10, y0-30, 80, 40), cc.fill()))
    if p.full:
        for k in range(-4, 5):
            c.arc(k*10.5, y0-8, 2.6, 0, 2*PI); c.set_source_rgba(*CREAM); c.fill()
        c.save(); c.translate(0, y0-48); c.scale(0.8, 1.15); c.arc(0, 0, 9, 0, 2*PI); c.restore(); fill_stroke(c, RED, 3)
        c.arc(-3, y0-52, 3, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.8); c.fill()

class Krishna(Char):
    skin = BLUE; tilak = 'U'
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -66, -44, 132, 100, 40), hx('#1A1030'))
    def crown(self, p):
        c = p.c
        def cr(cc):
            cc.move_to(-50, -44); cc.line_to(-48, -78); cc.line_to(-26, -66); cc.line_to(0, -100)
            cc.line_to(26, -66); cc.line_to(48, -78); cc.line_to(50, -44); cc.close_path()
        p.part(cr, GOLD, lambda cc: (cc.set_source_rgba(*GOLD_D), cc.rectangle(6, -120, 60, 90), cc.fill()))
        p.part(lambda cc: rrect(cc, -54, -54, 108, 18, 6), GOLD)
        if p.full:
            c.arc(0, -70, 8, 0, 2*PI); fill_stroke(c, RED, 3)
            for k in range(-4, 5):
                c.arc(k*11, -45, 2.6, 0, 2*PI); c.set_source_rgba(*CREAM); c.fill()
        # peacock feather
        c.save(); c.translate(30, -80); c.rotate(0.45)
        def fe(cc): cc.move_to(0, 0); cc.curve_to(-22, -30, -14, -70, 0, -84); cc.curve_to(14, -70, 22, -30, 0, 0); cc.close_path()
        p.part(fe, hx('#2FA05A'))
        if p.full:
            c.save(); c.translate(0, -58); c.scale(1, 1.3)
            c.arc(0, 0, 11, 0, 2*PI); c.set_source_rgba(*hx('#E8C24A')); c.fill()
            c.arc(0, 0, 7, 0, 2*PI); c.set_source_rgba(*hx('#1F66C9')); c.fill()
            c.arc(0, 0, 3.5, 0, 2*PI); c.set_source_rgba(*hx('#0D1E55')); c.fill(); c.restore()
        c.restore()
    def torso_deco(self, c):
        # gold necklace + multicolour bead mala
        c.set_source_rgba(*GOLD); c.set_line_width(7); c.arc(0, -330, 50, 0.25*PI, 0.75*PI); c.stroke()
        cols = [RED, GOLD, hx('#2FA05A'), WHITE, hx('#E87A2A')]
        for k in range(15):
            a = 0.12*PI+k*(0.76*PI/14)
            c.arc(math.cos(a)*62, -312+math.sin(a)*112, 5.5, 0, 2*PI); c.set_source_rgba(*cols[k % 5]); c.fill()
    def lower(self, p, po):
        def dh(c): c.move_to(-50, -178); c.line_to(50, -178); c.line_to(62, -88); c.curve_to(20, -80, -20, -80, -62, -88); c.close_path()
        p.part(dh, hx('#F4C220'), lambda c: (c.set_source_rgba(*hx('#D9A10E')), c.rectangle(12, -200, 80, 140), c.fill(),
                                             c.set_source_rgba(*hx('#E8732A')), c.rectangle(-60, -182, 120, 16), c.fill()))

class Arjun(Char):
    skin = WOOD; tilak = 'dot'
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -68, -44, 136, 100, 38), hx('#1A1020'))
    def crown(self, p): crown_cone(p)
    def torso_fill(self): return GOLD
    def torso_deco(self, c):
        c.set_source_rgba(*GOLD_D); c.rectangle(18, -320, 60, 170); c.fill()
        c.set_source_rgba(*GOLD_L); c.rectangle(-48, -320, 14, 170); c.fill()
        c.set_source_rgba(*OUT); c.set_line_width(2.5)
        c.move_to(-50, -205); c.line_to(50, -205); c.stroke()
        for k in range(13):
            a = 0.15*PI+k*(0.7*PI/12)
            c.arc(math.cos(a)*44, -330+math.sin(a)*58, 4, 0, 2*PI); c.set_source_rgba(*CREAM); c.fill()
        c.arc(0, -238, 15, 0, 2*PI); c.set_source_rgba(*RED); c.fill_preserve(); c.set_source_rgba(*GOLD_D); c.set_line_width(4); c.stroke()
    def lower(self, p, po):
        def dh(c): c.move_to(-50, -178); c.line_to(50, -178); c.line_to(64, -70); c.curve_to(20, -62, -20, -62, -64, -70); c.close_path()
        p.part(dh, hx('#F3ECDD'), lambda c: (c.set_source_rgba(*hx('#D8CDB8')), c.rectangle(14, -200, 80, 160), c.fill(),
                                             c.set_source_rgba(*GOLD), c.rectangle(-60, -182, 120, 15), c.fill()))
    def back_items(self, p, po):
        c = p.c; c.save(); c.translate(40, -300); c.rotate(-0.35)
        p.part(lambda cc: rrect(cc, -14, -70, 28, 110, 8), hx('#7A3B1A'))
        for k, col in enumerate((hx('#2FA05A'), hx('#1F66C9'), hx('#2FA05A'))):
            p.part(lambda cc, k=k: (cc.move_to(-10+k*10, -70), cc.line_to(-16+k*10, -100), cc.line_to(-4+k*10, -100), cc.close_path()), col, lw=2.5)
        c.restore()

class Sage(Char):
    """Sanjay (young, bun) / Vyas (white beard)"""
    def __init__(self, beard=False, cloth='#F0E6D2', sash='#E8732A', hair='#1A1020', skin=WOOD):
        self.beard = beard; self.cloth = hx(cloth); self.sash = hx(sash); self.hairc = hx(hair); self.skin = skin
        self.tilak = 'lines' if beard else 'dot'
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -60, -40, 120, 70, 30), self.hairc)
    def crown(self, p):
        p.part(lambda c: (c.save(), c.translate(0, -66), c.scale(1, 0.9), c.arc(0, 0, 26, 0, 2*PI), c.restore()), self.hairc)
        p.part(lambda c: rrect(c, -22, -50, 44, 10, 4), GOLD, lw=3)
    def face_extra(self, p):
        if self.beard:
            def bd(c):
                c.move_to(-50, 10); c.curve_to(-52, 70, -30, 110, 0, 118); c.curve_to(30, 110, 52, 70, 50, 10)
                c.curve_to(30, 40, -30, 40, -50, 10); c.close_path()
            p.part(bd, hx('#F2F2F0'), lambda c: (c.set_source_rgba(*hx('#D6D6D6')), c.rectangle(15, 0, 60, 140), c.fill()))
            if p.full:
                c = p.c; c.set_source_rgba(*OUT); c.set_line_width(3)
                c.arc(0, 36, 12, 0.15*PI, 0.85*PI); c.stroke()
    def torso_deco(self, c):
        c.set_source_rgba(*self.sash); c.move_to(-62, -312); c.line_to(-36, -312); c.line_to(55, -170); c.line_to(28, -160); c.close_path(); c.fill()
        c.set_source_rgba(*hx('#6B2A12'));
        for k in range(12):
            a = 0.12*PI+k*(0.76*PI/11)
            c.arc(math.cos(a)*40, -330+math.sin(a)*60, 4, 0, 2*PI); c.fill()
    def lower(self, p, po):
        def dh(c): c.move_to(-50, -178); c.line_to(50, -178); c.line_to(62, -72); c.curve_to(20, -64, -20, -64, -62, -72); c.close_path()
        p.part(dh, self.cloth, lambda c: (c.set_source_rgba(*(v*0.85 for v in self.cloth[:3]), 1), c.rectangle(14, -200, 80, 160), c.fill()))

class King(Char):
    """Dhritarashtra: blind king, white beard, tall tiered crown, maroon robe"""
    skin = (hx('#C99A6A'), hx('#A87A4E'), hx('#E3B888')); tilak = 'lines'
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -62, -30, 124, 110, 34), hx('#DADADA'))
    def crown(self, p):
        c = p.c
        for k, (w, y) in enumerate(((104, -60), (84, -84), (64, -106), (44, -126))):
            p.part(lambda cc, w=w, y=y: rrect(cc, -w/2, y, w, 26, 8), GOLD,
                   lambda cc, w=w, y=y: (cc.set_source_rgba(*GOLD_D), cc.rectangle(w*0.15, y-5, w, 40), cc.fill()))
        p.part(lambda cc: (cc.move_to(-8, -124), cc.line_to(0, -158), cc.line_to(8, -124), cc.close_path()), GOLD)
        if p.full:
            c.arc(0, -47, 8, 0, 2*PI); fill_stroke(c, RED, 3)
    def face_extra(self, p):
        def bd(c):
            c.move_to(-50, 14); c.curve_to(-50, 60, -28, 96, 0, 102); c.curve_to(28, 96, 50, 60, 50, 14)
            c.curve_to(30, 42, -30, 42, -50, 14); c.close_path()
        p.part(bd, hx('#EDEDED'), lambda c: (c.set_source_rgba(*hx('#CFCFCF')), c.rectangle(15, 0, 60, 120), c.fill()))
        if p.full:
            c = p.c; c.set_source_rgba(*OUT); c.set_line_width(3); c.move_to(-8, 38); c.line_to(8, 38); c.stroke()
    def torso_fill(self): return hx('#7A1E3A')
    def torso_deco(self, c):
        c.set_source_rgba(*hx('#5A1228')); c.rectangle(18, -320, 60, 170); c.fill()
        c.set_source_rgba(*GOLD); c.rectangle(-8, -310, 16, 150); c.fill()
        for k in range(13):
            a = 0.15*PI+k*(0.7*PI/12)
            c.arc(math.cos(a)*44, -330+math.sin(a)*58, 4, 0, 2*PI); c.set_source_rgba(*GOLD_L); c.fill()
    def lower(self, p, po):
        def dh(c): c.move_to(-52, -178); c.line_to(52, -178); c.line_to(68, -60); c.curve_to(20, -52, -20, -52, -68, -60); c.close_path()
        p.part(dh, hx('#7A1E3A'), lambda c: (c.set_source_rgba(*hx('#5A1228')), c.rectangle(16, -200, 80, 160), c.fill(),
                                             c.set_source_rgba(*GOLD), c.rectangle(-60, -182, 120, 15), c.fill()))

class Hanuman(Char):
    skin = WOOD; head_r = (52, 56); tilak = 'U'
    def hair_back(self, p):
        def mane(c):
            c.move_to(0, 92); c.curve_to(-60, 60, -92, 10, -82, -30); c.curve_to(-74, -66, -30, -74, 0, -48)
            c.curve_to(30, -74, 74, -66, 82, -30); c.curve_to(92, 10, 60, 60, 0, 92); c.close_path()
        p.part(mane, hx('#F7F1E6'), lambda c: (c.set_source_rgba(*hx('#DCD2C0')), c.rectangle(30, -90, 80, 200), c.fill()))
    def face(self, c, po):
        # red face mask + muzzle
        c.save(); c.scale(1, 1.05); c.arc(0, -2, 48, 0, 2*PI); c.restore()
        fill_stroke(c, hx('#D63A2E'), 3)
        c.save(); c.translate(0, 26); c.scale(1.25, 0.85); c.arc(0, 0, 24, 0, 2*PI); c.restore()
        fill_stroke(c, hx('#F0B08A'), 3)
        tilak(c, 'U')
        eyes(c, po['eyes'], po['look'], (hx('#D63A2E'),)*3, lid=po.get('lid', 0.0))
        c.set_source_rgba(*OUT); c.arc(-5, 16, 3, 0, 2*PI); c.fill(); c.arc(5, 16, 3, 0, 2*PI); c.fill()
        mouth(c, po['mouth'], y=38)
    def crown(self, p): crown_cone(p, h=80, w=92, y0=-40)
    def torso_deco(self, c):
        shade_deco(*self.skin, 110)(c)
        c.set_source_rgba(*OUT); c.set_line_width(2.5)
        c.arc(-20, -262, 20, 0.1*PI, 0.9*PI); c.stroke(); c.arc(20, -262, 20, 0.1*PI, 0.9*PI); c.stroke()
        for y in (-222, -200, -180):
            c.move_to(-14, y); c.line_to(-4, y); c.stroke(); c.move_to(4, y); c.line_to(14, y); c.stroke()
        c.move_to(0, -235); c.line_to(0, -168); c.stroke()
        c.set_source_rgba(*CREAM); c.set_line_width(3); c.move_to(-46, -300); c.line_to(40, -166); c.stroke()
    def lower(self, p, po):
        def sh(c): c.move_to(-52, -180); c.line_to(52, -180); c.line_to(60, -112); c.line_to(6, -108); c.line_to(0, -126); c.line_to(-6, -108); c.line_to(-60, -112); c.close_path()
        p.part(sh, hx('#F08A24'), lambda c: (c.set_source_rgba(*hx('#D46C10')), c.rectangle(14, -200, 80, 120), c.fill(),
                                             c.set_source_rgba(*RED), c.rectangle(-60, -184, 120, 16), c.fill()))
    def back_items(self, p, po):
        def tail(c):
            c.set_line_width(14); c.move_to(40, -160); c.curve_to(120, -150, 130, -260, 90, -290); c.curve_to(70, -305, 60, -285, 72, -276)
        c = p.c
        if p.mode == 'border':
            c.new_path(); tail(c); c.set_source_rgba(*CREAM); c.set_line_width(26); c.stroke()
        elif p.mode == 'silb':
            c.new_path(); tail(c); c.set_source_rgba(*p.rim); c.set_line_width(22); c.stroke()
        else:
            c.new_path(); tail(c); c.set_source_rgba(*OUT); c.set_line_width(18); c.stroke_preserve()
            c.set_source_rgba(*(BLACK if p.mode == 'sil' else WOOD[0])); c.set_line_width(11); c.stroke()

# ---------------------------------------------------------------- props
def bow(p, side):
    c = p.c; c.save(); c.translate(0, 12)
    def b(cc): cc.arc(0, -105, 125, 0.2*PI, 0.8*PI)
    m = p.mode
    if m in ('border', 'silb'):
        c.new_path(); b(c); c.set_source_rgba(*(CREAM if m == 'border' else p.rim)); c.set_line_width(22); c.stroke()
    else:
        c.set_source_rgba(*CREAM); c.set_line_width(2); c.move_to(101, -32); c.line_to(-101, -32); c.stroke()
        c.new_path(); b(c); c.set_source_rgba(*OUT); c.set_line_width(14); c.stroke_preserve()
        c.set_source_rgba(*(BLACK if m == 'sil' else GOLD)); c.set_line_width(8); c.stroke()
        if m != 'sil':
            for a in (0.2*PI, 0.8*PI):
                c.arc(125*math.cos(a), -105+125*math.sin(a), 7, 0, 2*PI); fill_stroke(c, GOLD_L, 2.5)
    c.restore()

def gada(p, side):
    c = p.c
    p.part(lambda cc: rrect(cc, -5, -150, 10, 190, 4), GOLD_D, lw=3)
    p.part(lambda cc: cc.arc(0, -160, 30, 0, 2*PI), GOLD, lambda cc: (cc.set_source_rgba(*GOLD_D), cc.rectangle(8, -200, 40, 80), cc.fill()))
    if p.full:
        c.set_source_rgba(*GOLD_D); c.set_line_width(3)
        for k in (-1, 0, 1):
            c.save(); c.translate(0, -160); c.scale(0.35+0.3*abs(k) if k else 0.05, 1); c.arc(0, 0, 30, 0, 2*PI); c.restore(); c.stroke()

def chakra(c, F, x, y, r, t, glow=True):
    c.save(); c.translate(x, y); c.rotate(t*6)
    c.arc(0, 0, r, 0, 2*PI); fill_stroke(c, GOLD, 4)
    n = 48
    c.set_source_rgba(*GOLD_D)
    for k in range(n):
        a = 2*PI*k/n
        c.move_to(math.cos(a)*r, math.sin(a)*r); c.line_to(math.cos(a+PI/n)*(r+9), math.sin(a+PI/n)*(r+9)); c.line_to(math.cos(a+2*PI/n)*r, math.sin(a+2*PI/n)*r)
    c.fill()
    c.arc(0, 0, r*0.78, 0, 2*PI); c.set_source_rgba(*GOLD_D); c.set_line_width(3); c.stroke()
    for k in range(8):
        a = 2*PI*k/8; c.move_to(math.cos(a)*r*0.2, math.sin(a)*r*0.2); c.line_to(math.cos(a)*r*0.75, math.sin(a)*r*0.75)
    c.set_line_width(5); c.stroke()
    c.arc(0, 0, r*0.2, 0, 2*PI); fill_stroke(c, GOLD_L, 3)
    c.arc(0, 0, r*0.09, 0, 2*PI); c.set_source_rgba(*hx('#1F66C9')); c.fill()
    c.restore()
    if glow: F.glow(x, y, r*2.4, GOLD_L, 0.9)

def conch(p, side):
    p.part(lambda cc: (cc.move_to(0, -10), cc.curve_to(-30, -20, -26, -70, 0, -78), cc.curve_to(26, -70, 30, -20, 0, -10), cc.close_path()), WHITE,
           lambda cc: (cc.set_source_rgba(*hx('#E8D8C8')), cc.rectangle(6, -90, 40, 90), cc.fill()))

def lotus(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k, (a, col) in enumerate(((-0.9, '#E98BB0'), (0.9, '#E98BB0'), (-0.45, '#F2A7C3'), (0.45, '#F2A7C3'), (0, '#F7C2D6'))):
        c.save(); c.rotate(a)
        c.move_to(0, 0); c.curve_to(-22, -20, -16, -60, 0, -72); c.curve_to(16, -60, 22, -20, 0, 0); c.close_path()
        fill_stroke(c, hx(col), 3); c.restore()
    c.restore()

def book(c, x, y, s=1.0, open_=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -230, -150, 460, 300, 14); fill_stroke(c, hx('#7A1E2A'), 4)
    for sd in (-1, 1):
        c.save(); c.scale(sd, 1)
        c.move_to(4, -136); c.curve_to(80, -150, 160, -140, 214, -130); c.line_to(214, 136); c.curve_to(160, 126, 80, 128, 4, 140); c.close_path()
        fill_stroke(c, hx('#F3E3BE'), 3)
        c.set_source_rgba(*hx('#B8925A')); c.set_line_width(4)
        for k in range(9):
            yy = -100+k*26; c.move_to(30, yy); c.line_to(190, yy-4); c.stroke()
        c.restore()
    c.set_source_rgba(*hx('#9B7A48')); c.set_line_width(3); c.move_to(0, -136); c.line_to(0, 140); c.stroke()
    c.restore()

def diya(c, F, x, y, t, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-30, 0); c.curve_to(-26, 26, 26, 26, 30, 0); c.close_path(); fill_stroke(c, hx('#B5532A'), 3)
    fl = 1+0.12*math.sin(t*17+x)
    c.save(); c.translate(0, -2); c.scale(1, fl)
    c.move_to(0, 0); c.curve_to(-11, -10, -4, -26, 0, -36); c.curve_to(4, -26, 11, -10, 0, 0); c.close_path()
    c.set_source_rgba(*hx('#FFC23A')); c.fill(); c.restore()
    c.restore()
    F.glow(x, y-18*s, 70*s, hx('#FFB040'), 0.9)

def ring(c, x, y, r, w, col, a):
    c.arc(x, y, r, 0, 2*PI); c.set_source_rgba(col[0], col[1], col[2], a); c.set_line_width(w); c.stroke()

def rays(c, x, y, n, r0, r1, t, col, a, width=0.09):
    return
    c.save(); c.translate(x, y); c.rotate(t)
    for k in range(n):
        a0 = 2*PI*k/n
        c.move_to(math.cos(a0-width)*r0, math.sin(a0-width)*r0); c.line_to(math.cos(a0-width)*r1, math.sin(a0-width)*r1)
        c.line_to(math.cos(a0+width)*r1, math.sin(a0+width)*r1); c.line_to(math.cos(a0+width)*r0, math.sin(a0+width)*r0); c.close_path()
    pat = cairo.RadialGradient(0, 0, r0, 0, 0, r1)
    pat.add_color_stop_rgba(0, col[0], col[1], col[2], a); pat.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
    c.set_source(pat); c.fill(); c.restore()

def qmark(c, x, y, s, a):
    draw_text(c, '?', x, y, int(60*s), alpha=a, fill=WHITE, grad=False, stroke=hx('#2A1840'), sw=4)

# ---------------------------------------------------------------- backgrounds
def sky(c, top, bot, y0=0, y1=H):
    pat = cairo.LinearGradient(0, y0, 0, y1)
    pat.add_color_stop_rgba(0, *top); pat.add_color_stop_rgba(1, *bot)
    c.set_source(pat); c.rectangle(-400, -400, W+800, H+800); c.fill()

_rng = np.random.default_rng(7)
STARS = _rng.random((140, 3))
def stars(c, t, a=1.0, ymax=0.7):
    for sx, sy, ph in STARS:
        tw = 0.5+0.5*math.sin(t*2.5+ph*20)
        c.arc(sx*W*1.3-W*0.15, sy*H*ymax*1.2-100, 1.2+ph*1.6, 0, 2*PI); c.set_source_rgba(1, 0.95, 0.85, a*(0.35+0.65*tw)); c.fill()

def moon(c, F, x, y, r, col=hx('#F4E6C0')):
    F.glow(x, y, r*2.4, hx('#F4E0B0'), 0.35)
    c.arc(x, y, r, 0, 2*PI); c.set_source_rgba(*col); c.fill()
    for dx, dy, rr in ((-0.3, -0.2, 0.16), (0.25, 0.1, 0.12), (-0.05, 0.35, 0.09), (0.35, -0.35, 0.07), (-0.4, 0.25, 0.06)):
        c.arc(x+dx*r, y+dy*r, rr*r, 0, 2*PI); c.set_source_rgba(0.82, 0.74, 0.56, 0.6); c.fill()

def sun(c, F, x, y, r, t, g=0.45):
    rays(c, x, y, 18, r*0.9, r*3.2, t*0.15, hx('#FFD27A'), 0.35, 0.07)
    F.glow(x, y, r*2.6, hx('#FFB347'), g)
    pat = cairo.RadialGradient(x-r*0.3, y-r*0.3, 0, x, y, r)
    pat.add_color_stop_rgba(0, *hx('#FFF2B0')); pat.add_color_stop_rgba(1, *hx('#FFA62B'))
    c.arc(x, y, r, 0, 2*PI); c.set_source(pat); c.fill()

def cloud(c, x, y, s, col, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.push_group()
    for cx, cy, r in ((-70, 10, 42), (-25, -18, 55), (35, -8, 48), (80, 14, 36), (0, 22, 46)):
        c.arc(cx, cy, r, 0, 2*PI)
    c.set_source_rgba(*col); c.fill()
    c.rectangle(-110, 28, 220, 40); c.set_operator(cairo.OPERATOR_CLEAR); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    # spiral curls
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for cx, cy, r in ((-30, -10, 22), (40, 0, 18)):
        c.arc(cx, cy, r, PI, 1.9*PI); c.stroke(); c.arc(cx+r*0.35, cy-2, r*0.6, 1.1*PI, 2.1*PI); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def soldier_row(c, y, n, s, col, spread=W+300, seed=0, flags=True):
    r = np.random.default_rng(seed)
    c.set_source_rgba(*col)
    for k in range(n):
        x = -150+k*spread/n+r.random()*10; hh = s*(0.9+r.random()*0.2)
        c.arc(x, y-hh*0.86, hh*0.13, 0, 2*PI); c.fill()
        rrect(c, x-hh*0.14, y-hh*0.74, hh*0.28, hh*0.74, hh*0.06); c.fill()
        c.set_line_width(max(1.5, hh*0.035)); c.move_to(x+hh*0.2, y); c.line_to(x+hh*0.2, y-hh*1.25); c.stroke()
        if flags and k % 7 == 3:
            c.move_to(x+hh*0.2, y-hh*1.5); c.line_to(x+hh*0.2, y-hh*0.9); c.stroke()
            c.move_to(x+hh*0.2, y-hh*1.5); c.line_to(x+hh*0.6, y-hh*1.38); c.line_to(x+hh*0.2, y-hh*1.26); c.close_path(); c.fill()

def meander(c, x0, y, w, h, col=GOLD):
    c.set_source_rgba(*col); c.rectangle(x0, y, w, 4); c.fill(); c.rectangle(x0, y+h-4, w, 4); c.fill()
    c.set_line_width(3)
    u = h-12; x = x0
    while x < x0+w:
        yy = y+6
        c.move_to(x, yy+u); c.line_to(x, yy); c.line_to(x+u, yy); c.line_to(x+u, yy+u*0.66); c.line_to(x+u*0.33, yy+u*0.66); c.line_to(x+u*0.33, yy+u*0.33)
        c.stroke(); x += u+6

def onion_dome(c, x, y, w, h, col=GOLD):
    c.move_to(x-w/2, y); c.curve_to(x-w*0.7, y-h*0.5, x-w*0.1, y-h*0.7, x, y-h); c.curve_to(x+w*0.1, y-h*0.7, x+w*0.7, y-h*0.5, x+w/2, y); c.close_path()
    c.set_source_rgba(*col); c.fill()
    c.move_to(x, y-h); c.curve_to(x+w*0.1, y-h*0.7, x+w*0.7, y-h*0.5, x+w/2, y); c.line_to(x+w*0.12, y); c.close_path()
    c.set_source_rgba(*GOLD_D); c.fill()
    c.set_source_rgba(*GOLD); c.set_line_width(3); c.move_to(x, y-h); c.line_to(x, y-h-18); c.stroke()

def arch_window(c, F, x, y, w, h, lit=1.0):
    c.move_to(x-w/2, y+h); c.line_to(x-w/2, y); c.arc(x, y, w/2, PI, 2*PI); c.line_to(x+w/2, y+h); c.close_path()
    pat = cairo.LinearGradient(0, y-w/2, 0, y+h)
    pat.add_color_stop_rgba(0, *hx('#FFD27A')); pat.add_color_stop_rgba(1, *hx('#F08A24'))
    c.set_source(pat); c.fill_preserve(); c.set_source_rgba(*GOLD_D); c.set_line_width(4); c.stroke()
    F.glow(x, y+h*0.3, w*1.3, hx('#FF9A3A'), 0.45*lit)

def chariot(p, F, t, flag=True):
    """drawn at origin: floor at y=0, ~ 360 wide. returns flag top position"""
    c = p.c
    # flag pole
    if flag:
        p.part(lambda cc: rrect(cc, 128, -620, 12, 620, 4), GOLD_D, lw=3)
        def fl(cc):
            wv = math.sin(t*4)*10
            cc.move_to(140, -610); cc.curve_to(190, -620+wv, 230, -590-wv, 270, -600+wv); cc.line_to(250, -560); cc.line_to(272, -520+wv)
            cc.curve_to(230, -512-wv, 190, -540+wv, 140, -530); cc.close_path()
        p.part(fl, hx('#F08A24'), lambda cc: (cc.set_source_rgba(*hx('#D46C10')), cc.rectangle(140, -560, 160, 60), cc.fill()))
    # body
    def body(cc):
        cc.move_to(-190, -170); cc.line_to(190, -170); cc.line_to(170, 0); cc.line_to(-170, 0); cc.close_path()
    def bdeco(cc):
        cc.set_source_rgba(*hx('#8E1E2A')); cc.rectangle(-200, -120, 400, 90); cc.fill()
        meander(cc, -200, -165, 400, 34, GOLD_L)
        cc.set_source_rgba(*GOLD_D); cc.rectangle(80, -200, 140, 220); cc.fill()
    p.part(body, GOLD, bdeco)
    # front curved panel
    def front(cc):
        cc.move_to(-190, -170); cc.curve_to(-250, -200, -260, -300, -220, -330); cc.curve_to(-200, -280, -190, -230, -150, -200); cc.close_path()
    p.part(front, GOLD, lambda cc: (cc.set_source_rgba(*GOLD_D), cc.rectangle(-210, -340, 80, 200), cc.fill()))
    # wheel
    c.save(); c.translate(-60, 10)
    p.part(lambda cc: cc.arc(0, 0, 118, 0, 2*PI), hx('#6B3415'))
    if p.full:
        c.arc(0, 0, 100, 0, 2*PI); c.set_source_rgba(*GOLD); c.set_line_width(10); c.stroke()
        c.save(); c.rotate(-t*0.6)
        for k in range(12):
            a = 2*PI*k/12; c.move_to(0, 0); c.line_to(math.cos(a)*96, math.sin(a)*96)
        c.set_source_rgba(*GOLD); c.set_line_width(7); c.stroke(); c.restore()
        c.arc(0, 0, 24, 0, 2*PI); fill_stroke(c, GOLD_L, 4)
        c.arc(0, 0, 9, 0, 2*PI); c.set_source_rgba(*RED); c.fill()
    c.restore()

def galaxy(c, x, y, r, t, col=hx('#FF8FD0')):
    c.save(); c.translate(x, y); c.rotate(t*0.2); c.scale(1, 0.55)
    for k in range(70):
        a = k*0.35; rr = r*k/70
        for arm in (0, PI):
            c.arc(math.cos(a+arm)*rr, math.sin(a+arm)*rr, 2.2*(1-k/90), 0, 2*PI)
    c.set_source_rgba(col[0], col[1], col[2], 0.8); c.fill()
    c.restore()

def particles(c, F, t, n=40, col=hx('#FFD98A'), seed=1, a=0.8, region=(0, 0, W, H)):
    r = np.random.default_rng(seed); P_ = r.random((n, 4))
    x0, y0, w, h = region
    for px, py, sp, ph in P_:
        y = y0+((py*h - t*(20+sp*40)) % h); x = x0+px*w+math.sin(t*0.8+ph*9)*14
        rr = 1.5+sp*2.5; tw = 0.5+0.5*math.sin(t*3+ph*30)
        c.arc(x, y, rr, 0, 2*PI); c.set_source_rgba(col[0], col[1], col[2], a*tw); c.fill()
        if sp > 0.7: F.glow(x, y, 14, col, 0.5*tw)

def medallion(c, F, x, y, r, num, inner=None, a=1.0, sc=1.0):
    """gold medallion; its caption is a mini granth scroll (no red ribbon)"""
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.push_group()
    c.arc(0, 0, r, 0, 2*PI); fill_stroke(c, GOLD, 5)
    c.arc(0, 0, r*0.84, 0, 2*PI); fill_stroke(c, hx('#2A1645'), 3)
    if inner:
        c.save(); c.arc(0, 0, r*0.82, 0, 2*PI); c.clip(); inner(c); c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    if num: scroll_tag(c, None, num, 0, r*1.05, max(18, int(r*0.3)), k=1.0, unroll=1.0, glow=False)
    c.restore()
    F.glow(x, y, r*1.8*sc, GOLD, 0.35*a)

# ================================================================ Ramayana cast
SHYAM = (hx('#3E5FB8'), hx('#2C4790'), hx('#6F8FDF'))   # Ram's dark-blue (shyam) skin

class Prince(Char):
    """Ram / Lakshman / Bharat / Shatrughna"""
    def __init__(self, skin=WOOD, dhoti='#F4C220', crown_h=95):
        self.skin = skin; self.dh = hx(dhoti); self.tilak = 'U'; self.ch = crown_h
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -68, -44, 136, 100, 38), hx('#1A1020'))
    def crown(self, p): crown_cone(p, h=self.ch)
    def torso_deco(self, c):
        shade_deco(*self.skin, 110)(c)
        c.set_source_rgba(*GOLD); c.set_line_width(7); c.arc(0, -330, 50, 0.25*PI, 0.75*PI); c.stroke()
        for k in range(13):
            a = 0.15*PI+k*(0.7*PI/12)
            c.arc(math.cos(a)*46, -330+math.sin(a)*60, 4.5, 0, 2*PI); c.set_source_rgba(*CREAM); c.fill()
        c.set_source_rgba(*CREAM); c.set_line_width(3); c.move_to(-46, -300); c.line_to(40, -166); c.stroke()
    def lower(self, p, po):
        dh = self.dh
        def d(c): c.move_to(-50, -178); c.line_to(50, -178); c.line_to(64, -70); c.curve_to(20, -62, -20, -62, -64, -70); c.close_path()
        p.part(d, dh, lambda c: (c.set_source_rgba(*(v*0.85 for v in dh[:3]), 1), c.rectangle(14, -200, 80, 160), c.fill(),
                                 c.set_source_rgba(*RED), c.rectangle(-60, -182, 120, 15), c.fill()))
    def back_items(self, p, po):
        c = p.c; c.save(); c.translate(40, -300); c.rotate(-0.35)
        p.part(lambda cc: rrect(cc, -14, -70, 28, 110, 8), hx('#7A3B1A'))
        for k, col in enumerate((hx('#2FA05A'), hx('#1F66C9'), hx('#2FA05A'))):
            p.part(lambda cc, k=k: (cc.move_to(-10+k*10, -70), cc.line_to(-16+k*10, -100), cc.line_to(-4+k*10, -100), cc.close_path()), col, lw=2.5)
        c.restore()

class Princess(Char):
    """Sita / Urmila / Mandavi / Shrutakirti: saree to the feet, braid, tiara, nath"""
    head_r = (52, 58)
    def __init__(self, saree='#C8202E', border='#E8B04C', skin=None):
        self.sr = hx(saree); self.bd = hx(border); self.tilak = 'dot'
        self.skin = skin or (hx('#D9A066'), hx('#B98048'), hx('#EEC08A'))
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -64, -46, 128, 96, 40), hx('#1A1020'))
    def back_items(self, p, po):
        p.part(lambda c: rrect(c, -70, -410, 140, 200, 50), hx('#1A1020'))
    def crown(self, p):
        c = p.c
        def tia(cc):
            cc.move_to(-46, -46); cc.line_to(-34, -64); cc.line_to(-18, -54); cc.line_to(0, -78); cc.line_to(18, -54); cc.line_to(34, -64); cc.line_to(46, -46)
            cc.curve_to(20, -54, -20, -54, -46, -46); cc.close_path()
        p.part(tia, GOLD, lw=3)
        if p.full:
            c.arc(0, -60, 6, 0, 2*PI); fill_stroke(c, RED, 2.5)
            # maang tikka
            c.set_source_rgba(*GOLD); c.set_line_width(2.5); c.move_to(0, -52); c.line_to(0, -40); c.stroke()
            c.arc(0, -36, 5, 0, 2*PI); fill_stroke(c, RED, 2)
    def face(self, c, po):
        tilak(c, 'dot')
        eyes(c, po['eyes'], po['look'], self.skin, lid=po.get('lid', 0.0))
        # lashes
        c.set_source_rgba(*OUT); c.set_line_width(3)
        for s in (-1, 1):
            c.move_to(s*36, -14); c.line_to(s*42, -20); c.stroke()
        nose(c)
        c.arc(6, 16, 6, -0.5*PI, 1.2*PI); c.set_source_rgba(*GOLD); c.set_line_width(2.5); c.stroke()   # nath
        mouth(c, po['mouth'])
        c.set_source_rgba(1, 0.45, 0.5, 0.35); c.arc(-34, 22, 9, 0, 2*PI); c.fill(); c.arc(34, 22, 9, 0, 2*PI); c.fill()
    def torso_fill(self): return self.sr
    def torso_deco(self, c):
        c.set_source_rgba(*(v*0.8 for v in self.sr[:3]), 1); c.rectangle(18, -320, 60, 170); c.fill()
        # pallu across shoulder
        c.set_source_rgba(*(min(1, v*1.15) for v in self.sr[:3]), 1)
        c.move_to(-62, -312); c.line_to(-30, -312); c.line_to(60, -200); c.line_to(60, -160); c.line_to(30, -160); c.close_path(); c.fill()
        c.set_source_rgba(*self.bd); c.set_line_width(6); c.move_to(-30, -312); c.line_to(60, -200); c.stroke()
        for k in range(13):
            a = 0.15*PI+k*(0.7*PI/12)
            c.arc(math.cos(a)*40, -332+math.sin(a)*54, 4, 0, 2*PI); c.set_source_rgba(*GOLD_L); c.fill()
    def lower(self, p, po):
        sr, bd = self.sr, self.bd
        def sk(c): c.move_to(-50, -180); c.line_to(50, -180); c.line_to(78, 8); c.curve_to(30, 16, -30, 16, -78, 8); c.close_path()
        def deco(c):
            c.set_source_rgba(*(v*0.8 for v in sr[:3]), 1); c.rectangle(14, -200, 90, 230); c.fill()
            c.set_source_rgba(*bd); c.rectangle(-90, -8, 180, 18); c.fill()
            c.set_source_rgba(*(min(1, v*1.2) for v in sr[:3]), 1); c.set_line_width(3)
            for x in (-24, 0, 24): c.move_to(x*0.6, -150); c.line_to(x*1.4, 0); c.stroke()
        p.part(sk, sr, deco)

class Janak(King):
    skin = WOOD; tilak = 'lines'
    def hair_back(self, p):
        p.part(lambda c: rrect(c, -62, -30, 124, 100, 34), hx('#3A2A20'))
    def face_extra(self, p):
        def bd(c):
            c.move_to(-50, 14); c.curve_to(-50, 60, -28, 92, 0, 98); c.curve_to(28, 92, 50, 60, 50, 14)
            c.curve_to(30, 42, -30, 42, -50, 14); c.close_path()
        p.part(bd, hx('#4A3628'), lambda c: (c.set_source_rgba(*hx('#3A2A20')), c.rectangle(15, 0, 60, 120), c.fill()))
        if p.full:
            c = p.c; c.set_source_rgba(*CREAM); c.set_line_width(3); c.move_to(-8, 38); c.line_to(8, 38); c.stroke()
    def torso_fill(self): return hx('#E8732A')
    def torso_deco(self, c):
        c.set_source_rgba(*hx('#C85A18')); c.rectangle(18, -320, 60, 170); c.fill()
        c.set_source_rgba(*GOLD); c.rectangle(-8, -310, 16, 150); c.fill()
        for k in range(13):
            a = 0.15*PI+k*(0.7*PI/12)
            c.arc(math.cos(a)*44, -330+math.sin(a)*58, 4, 0, 2*PI); c.set_source_rgba(*GOLD_L); c.fill()
    def lower(self, p, po):
        def dh(c): c.move_to(-52, -178); c.line_to(52, -178); c.line_to(68, -60); c.curve_to(20, -52, -20, -52, -68, -60); c.close_path()
        p.part(dh, hx('#F3ECDD'), lambda c: (c.set_source_rgba(*hx('#D8CDB8')), c.rectangle(16, -200, 80, 160), c.fill(),
                                             c.set_source_rgba(*GOLD), c.rectangle(-60, -182, 120, 15), c.fill()))

class Rakshas(Char):
    skin = (hx('#4E9A5A'), hx('#357040'), hx('#78C080')); tilak = None
    def hair_back(self, p):
        def sp(c):
            c.move_to(-70, 10)
            for k in range(9):
                a = PI+k*PI/8
                c.line_to(math.cos(a-0.1)*70, math.sin(a-0.1)*70-10); c.line_to(math.cos(a)*118, math.sin(a)*118-10)
            c.line_to(70, 10); c.close_path()
        p.part(sp, hx('#141018'))
    def face(self, c, po):
        for s in (-1, 1):
            c.arc(s*22, -4, 15, 0, 2*PI); c.set_source_rgba(*hx('#FF3B2E')); c.fill()
        c.set_source_rgba(*OUT); c.set_line_width(3.5); c.arc(0, 30, 14, 0.1*PI, 0.9*PI); c.stroke()
        for s in (-1, 1):
            c.move_to(s*10, 38); c.line_to(s*14, 50); c.line_to(s*6, 40); c.set_source_rgba(1, 1, 1, 1); c.fill()
    def crown(self, p):
        p.part(lambda c: rrect(c, -50, -50, 100, 16, 6), GOLD, lw=3)
    def torso_fill(self): return hx('#6A4A8A')
    def torso_deco(self, c):
        c.set_source_rgba(*hx('#4E3470')); c.rectangle(18, -320, 60, 170); c.fill()
    def lower(self, p, po):
        def dh(c): c.move_to(-50, -178); c.line_to(50, -178); c.line_to(60, -100); c.line_to(-60, -100); c.close_path()
        p.part(dh, hx('#8E1E2A'))

def shiv_dhanush(p, length=900, glow=True):
    """giant bow drawn horizontally centred at origin, bulge downward (+y)"""
    c = p.c; R = length*0.62
    def b(cc): cc.arc(0, -R+70, R, PI/2-math.asin((length/2)/R), PI/2+math.asin((length/2)/R))
    m = p.mode
    if m in ('border', 'silb'):
        c.new_path(); b(c); c.set_source_rgba(*(CREAM if m == 'border' else p.rim)); c.set_line_width(46); c.stroke(); return
    c.new_path(); b(c); c.set_source_rgba(*OUT); c.set_line_width(36); c.stroke_preserve()
    c.set_source_rgba(*(BLACK if m == 'sil' else hx('#6B3415'))); c.set_line_width(28); c.stroke_preserve()
    if m != 'sil':
        c.set_source_rgba(*GOLD); c.set_line_width(8); c.set_dash([30, 22]); c.stroke(); c.set_dash([])
        a0 = math.asin((length/2)/R)
        for s in (-1, 1):
            x = s*length/2; y = -R+70+R*math.cos(a0)
            c.arc(x, y, 18, 0, 2*PI); fill_stroke(c, GOLD_L, 3)
        # grip
        rrect(c, -34, 52, 68, 40, 10); fill_stroke(c, RED, 3)

# ================================================================ granth scroll (replaces red ribbon tags)
_paper = None
def paper_texture():
    """soft lemon handmade-paper texture, cached as a cairo pattern source"""
    global _paper
    if _paper is not None: return _paper
    w, h = 512, 256
    r = np.random.default_rng(11)
    base = np.zeros((h, w, 3), np.float32); base[:] = (0xF8, 0xEF, 0xB8)   # soft lemon (RGB)
    n = cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.0)*11
    n += cv2.GaussianBlur(r.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 8)*16
    img = base + n[:, :, None]
    for _ in range(260):   # paper fibres
        x, y = r.integers(0, w), r.integers(0, h); L = r.integers(6, 26); a = r.random()*PI
        cv2.line(img, (int(x), int(y)), (int(x+math.cos(a)*L), int(y+math.sin(a)*L)), (190, 170, 105), 1, cv2.LINE_AA)
    for _ in range(25):    # faint age spots
        cv2.circle(img, (int(r.integers(0, w)), int(r.integers(0, h))), int(r.integers(4, 14)), (230, 214, 150), -1, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (0, 0), 0.6)
    img = np.clip(img, 0, 255).astype(np.uint8)
    bgra = np.dstack([img[:, :, 2], img[:, :, 1], img[:, :, 0], np.full((h, w), 255, np.uint8)])
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    buf = np.ndarray((h, surf.get_stride()//4, 4), np.uint8, surf.get_data()); buf[:, :w] = bgra; surf.mark_dirty()
    pat = cairo.SurfacePattern(surf); pat.set_extend(cairo.EXTEND_REPEAT)
    _paper = (surf, pat); return _paper

INK = hx('#4A2A12')
def text_w(s, size, **kw):
    kw.setdefault('sw', 6); kw['sw'] = max(1, int(round(kw['sw']*SS)))
    return text_surf(s, int(size*SS), **kw)[1]/SS

def scroll_tag(c, F, s, x, y, size=34, k=1.0, unroll=1.0, glow=True):
    if F is None: glow = False
    """Granth scroll label: wooden rods at both ends, soft-lemon textured paper, dark ink text.
    k = pop scale, unroll = 0..1 paper opening from the centre outward."""
    if k <= 0.01: return
    tw = text_w(s, size, fill=INK, grad=False, stroke=hx('#F8EFB8'), sw=1)
    pw = (tw+56)*ease(unroll); ph = size*1.75; rodw = size*0.42
    c.save(); c.translate(x, y); c.scale(k, k)
    if glow: F.glow(x, y, (pw/2+rodw)*1.1*k, GOLD_L, 0.25*k)
    # soft shadow
    rrect(c, -pw/2-rodw+4, -ph/2+8, pw+2*rodw, ph, 6); c.set_source_rgba(0, 0, 0, 0.28); c.fill()
    if pw > 2:
        # paper with slight wave on top/bottom edge
        def paper(cc):
            cc.move_to(-pw/2, -ph/2); cc.curve_to(-pw/6, -ph/2-4, pw/6, -ph/2+4, pw/2, -ph/2)
            cc.line_to(pw/2, ph/2); cc.curve_to(pw/6, ph/2+4, -pw/6, ph/2-4, -pw/2, ph/2); cc.close_path()
        paper(c); c.save(); c.clip()
        surf, pat = paper_texture(); c.save(); c.scale(0.5, 0.5); c.set_source(pat); c.paint(); c.restore()
        # roll shading near the rods
        for sgn in (-1, 1):
            g = cairo.LinearGradient(sgn*pw/2, 0, sgn*(pw/2-26), 0)
            g.add_color_stop_rgba(0, 0.55, 0.42, 0.18, 0.45); g.add_color_stop_rgba(1, 0.55, 0.42, 0.18, 0)
            c.set_source(g); c.rectangle(-pw/2, -ph, pw, 2*ph); c.fill()
        # thin red-gold border lines like a granth page
        c.set_source_rgba(*hx('#B5532A', 0.7)); c.set_line_width(1.6)
        c.move_to(-pw/2+10, -ph/2+7); c.line_to(pw/2-10, -ph/2+7); c.move_to(-pw/2+10, ph/2-7); c.line_to(pw/2-10, ph/2-7); c.stroke()
        c.restore()
        paper(c); c.set_source_rgba(*hx('#8A6A30', 0.8)); c.set_line_width(1.5); c.stroke()
    # wooden rods with turned knobs
    for sgn in (-1, 1):
        rx = sgn*(pw/2+rodw*0.35)
        g = cairo.LinearGradient(rx-rodw/2, 0, rx+rodw/2, 0)
        g.add_color_stop_rgba(0, *hx('#5A3214')); g.add_color_stop_rgba(0.35, *hx('#B07A40')); g.add_color_stop_rgba(0.6, *hx('#8A5426')); g.add_color_stop_rgba(1, *hx('#4A2810'))
        rrect(c, rx-rodw/2, -ph/2-rodw*0.5, rodw, ph+rodw, rodw*0.45); c.set_source(g); c.fill_preserve()
        c.set_source_rgba(*OUT); c.set_line_width(2); c.stroke()
        for ky in (-1, 1):
            cy = ky*(ph/2+rodw*0.75)
            c.save(); c.translate(rx, cy); c.scale(1, 0.8); c.arc(0, 0, rodw*0.5, 0, 2*PI); c.restore()
            c.set_source_rgba(*GOLD); c.fill_preserve(); c.set_source_rgba(*OUT); c.set_line_width(2); c.stroke()
            c.arc(rx-rodw*0.15, cy-rodw*0.12, rodw*0.14, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.6); c.fill()
        c.set_source_rgba(1, 0.9, 0.7, 0.35); c.rectangle(rx-rodw*0.25, -ph/2, rodw*0.12, ph); c.fill()
    c.restore()
    if unroll > 0.35:
        c.save(); c.rectangle(x-pw/2*k, y-ph*k, pw*k, 2*ph*k); c.clip()
        draw_text(c, s, x, y+1, size, scale=k, alpha=clamp((unroll-0.35)/0.4), fill=INK, grad=False, stroke=hx('#F8EFB8'), sw=1)
        c.restore()

def shine(c, x, y, w, h, t, a=0.6):
    """one-shot light sweep across a title/crown (t 0..1)"""
    if t <= 0 or t >= 1: return
    sx = x-w/2+(w+80)*t-40
    c.save(); c.rectangle(x-w/2, y-h/2, w, h); c.clip()
    g = cairo.LinearGradient(sx-30, 0, sx+30, 0)
    g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 0.9, a); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.rectangle(sx-30, y-h/2, 60, h); c.fill(); c.restore()

def blink_kind(gt, seed=0, base='open'):
    """natural blink every ~3-5 s, 120 ms closed"""
    period = 3.2+(seed % 5)*0.45; ph = (gt+seed*0.77) % period
    return 'closed' if ph < 0.12 else base

def incense(c, x, y, t, s=1.0, a=0.5):
    """soft rising smoke wisps"""
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(3):
        c.move_to(0, 0)
        for j in range(1, 12):
            yy = -j*18; xx = math.sin(t*1.3+j*0.55+k*2.1)*(6+j*2.2)
            c.line_to(xx, yy)
        c.set_source_rgba(1, 1, 1, a*(0.6-k*0.15)); c.set_line_width(3+k*2); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
