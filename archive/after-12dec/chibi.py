"""2D Chibi Indian mythological cutout style (PuranOjas, from 15 Dec 2026).
Characters 2-2.5 heads tall, big round head, detailed almond eyes (layered, blinking),
thin brows, warm dark-brown outline, flat colours + one soft cel shadow, lots of gold.
All coordinates in the 720x1280 layout (Frame renders at 1.5x)."""
from lib import *

OL = hx('#4A2A16')            # warm dark-brown outline
SKIN_PEACH = (hx('#F6C9A0'), hx('#E3A77C'), hx('#FFE2C6'))
SKIN_SUN = (hx('#FBC98A'), hx('#E6A468'), hx('#FFE2BE'))      # Surya: warm golden skin
GOLDC = hx('#F3BE3A'); GOLDC_D = hx('#C98A1E'); GOLDC_L = hx('#FFE48A')
BLUSH = hx('#FF8FA0', 0.45)

def fs(c, fill, lw=3.2, out=OL):
    c.set_source_rgba(*fill); c.fill_preserve(); c.set_source_rgba(*out); c.set_line_width(lw); c.stroke()

def shade_clip(c, path_fn, col, rect):
    """draw one cel-shadow tone inside a path (rect = x,y,w,h of shadow area)"""
    c.save(); path_fn(c); c.clip(); c.set_source_rgba(*col); c.rectangle(*rect); c.fill(); c.restore()

def ellipse(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2*PI); c.restore()

# ------------------------------------------------------------------ eyes (rule 00.2)
def chibi_eyes(c, look=(0, 0), lid=0.0, expr='open', skin=SKIN_PEACH, lashes=False, iris=hx('#7A4A22'), glow=None):
    """almond eyes ~1/4 face width, white sclera, brown iris with rim and lighter lower half,
    pupil, two shines, thick upper lid with outer flick + crease, short outer lower line.
    Each eye is drawn in a local frame; the left eye is mirrored so both outer corners lift."""
    closed = expr in ('closed', 'happy', 'calm_closed') or lid >= 0.97
    wide = 1.12 if expr in ('surprised', 'shock') else 1.0
    rx, ry = 17*wide, 13.5*wide
    def almond(cc):
        cc.move_to(-rx, 1)
        cc.curve_to(-rx*0.7, -ry*1.25, rx*0.55, -ry*1.35, rx, -ry*0.35)
        cc.curve_to(rx*0.95, ry*0.9, -rx*0.6, ry*1.2, -rx, 1)
        cc.close_path()
    for s in (-1, 1):
        c.save(); c.translate(s*30, 10); c.scale(s, 1)
        lx = look[0]*s
        if closed:
            c.set_source_rgba(*OL); c.set_line_width(4.2); c.set_line_cap(cairo.LINE_CAP_ROUND)
            if expr == 'happy':
                c.arc(0, 6, 13, 1.12*PI, 1.88*PI); c.stroke()
            else:
                c.arc(0, -6, 14, 0.18*PI, 0.82*PI); c.stroke()
                c.set_line_width(2.4)
                for a in (0.62*PI, 0.85*PI):
                    x0, y0 = math.cos(a)*14, -6+math.sin(a)*14
                    c.move_to(x0, y0); c.line_to(x0+math.cos(a)*5, y0+math.sin(a)*5); c.stroke()
            c.restore(); continue
        almond(c); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.save(); almond(c); c.clip()
        c.set_source_rgba(*hx('#DCE4F2')); c.rectangle(-rx, -ry*1.5, 2*rx, ry*0.7); c.fill()
        ir = 8.0 if expr == 'shock' else 10.5
        ix, iy = lx*6, 1+look[1]*4
        pat = cairo.LinearGradient(0, iy-ir, 0, iy+ir)
        pat.add_color_stop_rgba(0, iris[0]*0.7, iris[1]*0.7, iris[2]*0.7, 1)
        pat.add_color_stop_rgba(1, min(1, iris[0]*1.5), min(1, iris[1]*1.5), min(1, iris[2]*1.45), 1)
        c.arc(ix, iy, ir, 0, 2*PI); c.set_source(pat); c.fill()
        c.arc(ix, iy, ir, 0, 2*PI); c.set_source_rgba(iris[0]*0.42, iris[1]*0.42, iris[2]*0.42, 1); c.set_line_width(2.2); c.stroke()
        c.arc(ix, iy, ir*0.42, 0, 2*PI); c.set_source_rgba(*hx('#120806')); c.fill()
        hx0 = -3.6 if s > 0 else 3.6            # shine stays top-left in world space
        c.arc(ix+hx0, iy-3.8, 3.3, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.arc(ix-hx0, iy+3.6, 1.5, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.95); c.fill()
        if glow: c.arc(ix, iy, ir, 0, 2*PI); c.set_source_rgba(glow[0], glow[1], glow[2], 0.35); c.fill()
        ly = None
        if lid > 0.02:
            ly = -ry*1.4 + 2.5*ry*lid
            c.set_source_rgba(*skin[0]); c.rectangle(-rx-4, -ry*1.6, 2*rx+8, ly+ry*1.6); c.fill()
        c.restore()
        c.set_source_rgba(*OL); c.set_line_cap(cairo.LINE_CAP_ROUND)
        if ly is None:
            c.set_line_width(4.6)
            c.move_to(-rx-1, 1); c.curve_to(-rx*0.7, -ry*1.25, rx*0.55, -ry*1.35, rx, -ry*0.35)
            c.line_to(rx+6, -ry*0.75); c.stroke()
            c.set_line_width(1.8); c.move_to(-rx*0.55, -ry*1.5); c.curve_to(-rx*0.1, -ry*1.85, rx*0.5, -ry*1.7, rx*0.85, -ry*1.05); c.stroke()
            if lashes:
                c.set_line_width(2.6)
                for dx, dy in ((rx*0.55, -ry*1.05), (rx*0.85, -ry*0.65)):
                    c.move_to(dx, dy); c.line_to(dx+6, dy-6); c.stroke()
        else:
            c.set_line_width(4.2); c.move_to(-rx-2, ly); c.curve_to(-rx*0.3, ly+4, rx*0.3, ly+4, rx+3, ly-2); c.stroke()
        c.set_line_width(2.0); c.move_to(rx*0.1, ry*0.95); c.curve_to(rx*0.5, ry*0.85, rx*0.85, ry*0.4, rx*0.98, -ry*0.1); c.stroke()
        c.restore()

def chibi_brows(c, expr='open', col=hx('#3A2010')):
    c.set_source_rgba(*col); c.set_line_width(4.2); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for s in (-1, 1):
        bx, by = s*31, -18
        if expr in ('angry', 'fierce', 'determined'):
            c.move_to(bx-s*14, by-4); c.line_to(bx+s*12, by+5)
        elif expr in ('sad', 'worried', 'tired'):
            c.move_to(bx-s*13, by+2); c.curve_to(bx-s*4, by-6, bx+s*6, by-4, bx+s*13, by+1)
        elif expr in ('surprised', 'shock'):
            c.move_to(bx-s*12, by-6); c.curve_to(bx-s*4, by-14, bx+s*6, by-13, bx+s*13, by-7)
        elif expr == 'think':
            yy = by-8 if s > 0 else by
            c.move_to(bx-s*12, yy); c.curve_to(bx-s*4, yy-6, bx+s*6, yy-5, bx+s*12, yy-1)
        else:
            c.move_to(bx-s*12, by); c.curve_to(bx-s*4, by-6, bx+s*6, by-5, bx+s*13, by-1)
        c.stroke()

def chibi_mouth(c, kind='smile', talk=0.0):
    y = 44
    c.set_source_rgba(*OL); c.set_line_width(3.4); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if talk > 0.15 and kind in ('smile', 'flat', 'calm'):
        kind = 'talk'
    if kind == 'smile' or kind == 'calm':
        c.arc(0, y-11, 11, 0.22*PI, 0.78*PI); c.stroke()
    elif kind == 'flat':
        c.move_to(-7, y); c.line_to(7, y); c.stroke()
    elif kind in ('sad', 'tired'):
        c.arc(0, y+9, 9, 1.22*PI, 1.78*PI); c.stroke()
    elif kind in ('O', 'surprised', 'shock'):
        ellipse(c, 0, y, 6.5, 8.5); fs(c, hx('#7A2620'), 3)
    elif kind in ('open', 'happy', 'laugh', 'talk'):
        h = 9+8*clamp(talk) if kind == 'talk' else 15
        w = 11 if kind == 'talk' else 15
        c.move_to(-w, y-5); c.curve_to(-w, y+h, w, y+h, w, y-5); c.close_path(); fs(c, hx('#8A2A22'), 3)
        c.save(); c.move_to(-w, y-5); c.curve_to(-w, y+h, w, y+h, w, y-5); c.close_path(); c.clip()
        ellipse(c, 0, y+h-1, w*0.6, h*0.35); c.set_source_rgba(*hx('#E8707A')); c.fill(); c.restore()
    elif kind == 'tongue':       # tired horse-like tongue out
        c.arc(0, y-8, 10, 0.2*PI, 0.8*PI); c.stroke()
        c.move_to(2, y+1); c.curve_to(2, y+14, 14, y+14, 13, y+1); c.close_path(); fs(c, hx('#F07A8A'), 2.6)
    elif kind == 'grin':
        c.move_to(-14, y-6); c.curve_to(-12, y+10, 12, y+10, 14, y-6); c.close_path(); fs(c, WHITE, 3)

# ------------------------------------------------------------------ the character
class Chibi:
    """spec keys: skin (base, shade, hi), hair, hair_len ('short','shoulder','long'), crown ('gold','surya','none'),
    dhoti, dhoti_d, sash, waist, top ('bare','blouse','saree'), tilak ('U','lines','dot','sun',None),
    beard (None|colour), halo (colour|None), lashes, iris, female"""
    def __init__(self, **spec):
        d = dict(skin=SKIN_PEACH, hair=hx('#2A1810'), hair_len='shoulder', crown='gold', dhoti=hx('#F6C33A'), dhoti_d=hx('#D99A1E'),
                 sash=hx('#2F5FC8'), waist=hx('#D8323A'), top='bare', tilak='U', beard=None, halo=None, lashes=False,
                 iris=hx('#7A4A22'), female=False, seed=1, gem=hx('#E0283A'), earrings=True, crown_col=GOLDC)
        d.update(spec); self.__dict__.update(d)

    def draw(self, c, F, x, y, s, pose=None, t=0.0):
        p = dict(aL=0.22, eL=0.25, aR=0.22, eR=0.25, hL='mitten', hR='mitten', expr='smile', mouth=None, look=(0, 0),
                 tilt=0.0, bob=0.0, talk=0.0, lean=0.0, blink=True, legs='stand', step=0.0, holdR=None, holdL=None, scaleY=1.0)
        if pose: p.update(pose)
        sk, sk_d, sk_h = self.skin
        lid = blink_amount(t, self.seed) if p['blink'] and p['expr'] not in ('closed', 'happy', 'calm_closed') else 0.0
        c.save(); c.translate(x, y); c.scale(s, s)
        br = math.sin(t*2.3+self.seed)*0.012           # breathing
        c.rotate(p['lean'])
        c.translate(0, -p['bob'])
        # halo behind
        if self.halo:
            F.glow(x, y-s*300, s*260, self.halo, 0.16)
            pat = cairo.RadialGradient(0, -280, 40, 0, -280, 175)
            pat.add_color_stop_rgba(0, self.halo[0], self.halo[1], self.halo[2], 0.75)
            pat.add_color_stop_rgba(0.75, self.halo[0], self.halo[1], self.halo[2], 0.35)
            pat.add_color_stop_rgba(1, self.halo[0], self.halo[1], self.halo[2], 0)
            c.arc(0, -280, 175, 0, 2*PI); c.set_source(pat); c.fill()
            c.arc(0, -280, 150, 0, 2*PI); c.set_source_rgba(*GOLDC_L[:3], 0.9); c.set_line_width(4); c.stroke()
        # --- back hair
        c.save(); c.translate(0, -262); c.rotate(p['tilt'])
        self.back_hair(c)
        c.restore()
        # --- legs + feet
        self.legs(c, p)
        # --- body
        c.save(); c.scale(1+br, 1-br)
        self.body(c, p)
        c.restore()
        # --- arms
        for side, a, e, hk, hold in ((-1, p['aL'], p['eL'], p['hL'], p['holdL']), (1, p['aR'], p['eR'], p['hR'], p['holdR'])):
            self.arm(c, side, a, e, hk, hold, t)
        # --- head
        c.save(); c.translate(0, -262); c.rotate(p['tilt'])
        self.head(c, F, p, lid, t)
        c.restore()
        c.restore()

    # ----- parts
    def back_hair(self, c):
        if self.hair_len == 'none': return
        L = {'short': 40, 'shoulder': 120, 'long': 260}[self.hair_len]
        c.move_to(-84, -30)
        c.curve_to(-104, 30, -100, L*0.6, -86, L)
        for k in range(6):   # wavy bottom edge
            x0 = -86+k*(172/6)
            c.curve_to(x0+8, L+16, x0+20, L+16, x0+172/6, L)
        c.curve_to(100, L*0.6, 104, 30, 84, -30); c.close_path()
        fs(c, self.hair, 3.2)

    def legs(self, c, p):
        for s in (-1, 1):
            sw = math.sin(p['step']*2*PI + (0 if s < 0 else PI))*0.35 if p['legs'] == 'walk' else 0
            c.save(); c.translate(s*20, -72); c.rotate(sw)
            c.move_to(-13, 0); c.line_to(-12, 56); c.line_to(12, 56); c.line_to(13, 0); c.close_path(); fs(c, self.skin[0], 3)
            rrect(c, -14, 30, 28, 10, 4); fs(c, GOLDC, 2.4)                                 # anklet
            c.save(); c.translate(s*6, 60); ellipse(c, 0, 0, 22, 11); c.restore(); fs(c, self.skin[0], 3)   # foot
            c.restore()

    def body(self, c, p):
        sk = self.skin
        if self.top == 'saree':
            def skirt(cc):
                cc.move_to(-46, -160); cc.line_to(46, -160); cc.curve_to(70, -100, 78, -40, 74, -14)
                cc.curve_to(30, -4, -30, -4, -74, -14); cc.curve_to(-78, -40, -70, -100, -46, -160); cc.close_path()
            skirt(c); fs(c, self.dhoti)
            shade_clip(c, skirt, self.dhoti_d, (20, -170, 70, 170))
            c.set_source_rgba(*GOLDC); c.rectangle(-76, -30, 152, 14); c.fill()
            for k in range(4):     # pleats
                c.move_to(-12+k*8, -110); c.line_to(-16+k*11, -16); c.set_source_rgba(*self.dhoti_d); c.set_line_width(2); c.stroke()
        else:
            def dh(cc):
                cc.move_to(-50, -150); cc.line_to(50, -150); cc.curve_to(62, -110, 64, -80, 56, -62)
                cc.curve_to(20, -54, -20, -54, -56, -62); cc.curve_to(-64, -80, -62, -110, -50, -150); cc.close_path()
            dh(c); fs(c, self.dhoti)
            shade_clip(c, dh, self.dhoti_d, (18, -160, 60, 110))
            c.move_to(-14, -148); c.line_to(14, -148); c.line_to(18, -58); c.line_to(-18, -58); c.close_path(); fs(c, self.waist, 2.6)   # front panel
            c.set_source_rgba(*GOLDC); c.rectangle(-58, -68, 116, 8); c.fill()
        # torso
        def torso(cc):
            cc.move_to(-46, -210); cc.curve_to(-58, -190, -56, -160, -50, -146); cc.line_to(50, -146)
            cc.curve_to(56, -160, 58, -190, 46, -210); cc.curve_to(20, -222, -20, -222, -46, -210); cc.close_path()
        torso(c)
        fill = self.dhoti if self.top == 'blouse' else (self.skin[0] if self.top == 'bare' else self.sash)
        fs(c, fill)
        shade_clip(c, torso, (self.skin[1] if self.top == 'bare' else self.dhoti_d), (16, -230, 50, 90))
        if self.top == 'bare':
            c.set_source_rgba(*self.skin[1][:3], 0.6); c.set_line_width(2.2)
            c.arc(-16, -186, 13, 0.15*PI, 0.85*PI); c.stroke(); c.arc(16, -186, 13, 0.15*PI, 0.85*PI); c.stroke()
        # sash across chest
        c.move_to(-40, -214); c.line_to(-24, -214); c.line_to(48, -150); c.line_to(30, -146); c.close_path(); fs(c, self.sash, 2.6)
        c.set_source_rgba(*GOLDC); c.set_line_width(2.4); c.move_to(-24, -214); c.line_to(48, -150); c.stroke()
        # gold belt + medallion
        rrect(c, -54, -156, 108, 16, 6); fs(c, GOLDC, 2.6)
        c.arc(0, -148, 11, 0, 2*PI); fs(c, GOLDC_L, 2.4); c.arc(0, -148, 5, 0, 2*PI); c.set_source_rgba(*self.gem); c.fill()
        # necklaces
        for r, w in ((30, 4.5), (40, 3.5)):
            c.arc(0, -226, r, 0.2*PI, 0.8*PI); c.set_source_rgba(*GOLDC_D); c.set_line_width(w+2); c.stroke()
            c.arc(0, -226, r, 0.2*PI, 0.8*PI); c.set_source_rgba(*GOLDC); c.set_line_width(w); c.stroke()
        c.save(); c.translate(0, -182); c.scale(0.8, 1.1); c.arc(0, 0, 7, 0, 2*PI); c.restore(); fs(c, self.gem, 2.2)

    def arm(self, c, side, a, e, hk, hold, t):
        c.save(); c.translate(side*48, -204)
        c.rotate(-side*a)
        # shoulder pauldron / armlet
        L1, L2 = 46, 40
        c.move_to(-12, 0); c.line_to(-11, L1); c.line_to(11, L1); c.line_to(12, 0); c.close_path()
        fs(c, self.skin[0], 3)
        c.save(); c.translate(0, 0); ellipse(c, 0, 4, 15, 13); c.restore(); fs(c, self.skin[0], 3)
        rrect(c, -13, 20, 26, 8, 3); fs(c, GOLDC, 2.2)     # armlet
        c.translate(0, L1); c.rotate(-side*e)
        c.move_to(-11, 0); c.line_to(-10, L2); c.line_to(10, L2); c.line_to(11, 0); c.close_path(); fs(c, self.skin[0], 3)
        ellipse(c, 0, 0, 11.5, 8); c.set_source_rgba(*self.skin[0]); c.fill()
        rrect(c, -12, L2-12, 24, 9, 3); fs(c, GOLDC, 2.2)  # bangle
        c.translate(0, L2+10)
        if hold: hold(c, side, t)
        self.hand(c, side, hk)
        c.restore()

    def hand(self, c, side, kind):
        sk = self.skin[0]
        if kind == 'palm':       # open blessing palm (fingers up)
            rrect(c, -14, -34, 28, 40, 12); fs(c, sk, 3)
            c.set_source_rgba(*OL); c.set_line_width(1.8)
            for k in (-5, 3): c.move_to(k, -30); c.line_to(k, -16); c.stroke()
            ellipse(c, side*-15, -6, 7, 11); fs(c, sk, 2.6)
        elif kind == 'fist':
            c.arc(0, 0, 14, 0, 2*PI); fs(c, sk, 3)
            c.set_source_rgba(*OL); c.set_line_width(1.8); c.move_to(-7, -3); c.line_to(7, -3); c.stroke()
        else:                    # soft mitten
            ellipse(c, 0, 2, 13, 16); fs(c, sk, 3)
            ellipse(c, side*-11, -2, 6, 8); fs(c, sk, 2.4)

    def head(self, c, F, p, lid, t):
        sk = self.skin
        # ears + earrings
        for s in (-1, 1):
            ellipse(c, s*82, 14, 13, 18); fs(c, sk[0], 3)
            if self.earrings:
                c.move_to(s*82, 30); c.line_to(s*82, 38); c.set_source_rgba(*GOLDC_D); c.set_line_width(3); c.stroke()
                c.move_to(s*72, 50); c.curve_to(s*72, 38, s*92, 38, s*92, 50); c.close_path(); fs(c, GOLDC, 2.4)   # jhumka bell
                c.arc(s*82, 54, 3.5, 0, 2*PI); c.set_source_rgba(*self.gem); c.fill()
        # face
        def face(cc):
            cc.move_to(-80, -10); cc.curve_to(-82, -70, -44, -88, 0, -88); cc.curve_to(44, -88, 82, -70, 80, -10)
            cc.curve_to(78, 44, 44, 70, 0, 70); cc.curve_to(-44, 70, -78, 44, -80, -10); cc.close_path()
        face(c); fs(c, sk[0], 3.4)
        shade_clip(c, face, sk[1][:3]+(0.55,), (46, -90, 40, 170))
        # blush
        for s in (-1, 1):
            ellipse(c, s*46, 34, 13, 7); c.set_source_rgba(*BLUSH); c.fill()
        # front hair (fringe parted in the middle)
        if self.hair_len != 'none':
            c.move_to(-82, -8); c.curve_to(-84, -66, -46, -92, 0, -90); c.curve_to(46, -92, 84, -66, 82, -8)
            c.curve_to(70, -40, 40, -58, 4, -56); c.curve_to(2, -46, -2, -46, -4, -56); c.curve_to(-40, -58, -70, -40, -82, -8); c.close_path()
            fs(c, self.hair, 3)
        expr = p['expr']
        chibi_eyes(c, look=p['look'], lid=lid, expr=expr, skin=sk, lashes=self.lashes, iris=self.iris)
        chibi_brows(c, expr)
        # tiny nose
        c.set_source_rgba(*OL[:3], 0.7); c.set_line_width(2.4); c.move_to(-2, 26); c.curve_to(0, 30, 3, 30, 5, 27); c.stroke()
        if self.beard is not None:
            c.move_to(-56, 20); c.curve_to(-50, 80, -20, 96, 0, 96); c.curve_to(20, 96, 50, 80, 56, 20)
            c.curve_to(30, 50, -30, 50, -56, 20); c.close_path(); fs(c, self.beard, 3)
        m = p['mouth'] or {'smile': 'smile', 'happy': 'laugh', 'surprised': 'O', 'shock': 'O', 'sad': 'sad', 'worried': 'sad',
                           'angry': 'open', 'calm_closed': 'calm', 'closed': 'calm', 'think': 'flat', 'tired': 'tongue'}.get(expr, 'smile')
        chibi_mouth(c, m, p['talk'])
        # tilak
        if self.tilak == 'U':
            c.set_source_rgba(1, 1, 1, 1); c.set_line_width(4); c.move_to(-6, -60); c.line_to(-4, -40); c.curve_to(-3, -34, 3, -34, 4, -40); c.line_to(6, -60); c.stroke()
            c.set_source_rgba(*RED); c.set_line_width(3); c.move_to(0, -58); c.line_to(0, -40); c.stroke()
        elif self.tilak == 'dot':
            c.arc(0, -44, 5, 0, 2*PI); c.set_source_rgba(*hx('#D8202E')); c.fill()
        elif self.tilak == 'sun':
            c.arc(0, -46, 6, 0, 2*PI); c.set_source_rgba(*hx('#E8202A')); c.fill()
            c.set_source_rgba(*hx('#E8202A')); c.set_line_width(2)
            for k in range(8):
                a = k*PI/4; c.move_to(math.cos(a)*8, -46+math.sin(a)*8); c.line_to(math.cos(a)*12, -46+math.sin(a)*12); c.stroke()
        # crown
        if self.crown == 'gold':
            self.mukut(c, 1.0)
        elif self.crown == 'surya':
            self.mukut(c, 1.08, rays=True)

    def mukut(self, c, k=1.0, rays=False):
        """rounded tiered gold mukut: domed body with scalloped rim, centre lobe, finial, red teardrop gem"""
        c.save(); c.translate(0, -72); c.scale(k, k)
        if rays:
            for i in range(13):
                a = -PI/2 + (i-6)*0.22
                c.move_to(math.cos(a-0.08)*58, -34+math.sin(a-0.08)*58); c.line_to(math.cos(a)*96, -34+math.sin(a)*96)
                c.line_to(math.cos(a+0.08)*58, -34+math.sin(a+0.08)*58); c.close_path(); fs(c, hx('#FFB52E'), 2.2)
        def dome(cc):
            cc.move_to(-60, 6); cc.curve_to(-64, -40, -40, -74, 0, -78); cc.curve_to(40, -74, 64, -40, 60, 6); cc.close_path()
        dome(c); fs(c, self.crown_col, 3.2)
        shade_clip(c, dome, GOLDC_D[:3]+(0.6,), (24, -90, 50, 100))
        # tier lines + scallops
        c.set_source_rgba(*GOLDC_D); c.set_line_width(2.6)
        for yy, ww in ((-26, 56), (-50, 44)):
            c.move_to(-ww, yy+6); c.curve_to(-ww*0.5, yy-4, ww*0.5, yy-4, ww, yy+6); c.stroke()
        for i in range(-3, 4):
            c.arc(i*16, -64+abs(i)*5, 6, PI, 2*PI); c.set_source_rgba(*GOLDC_L); c.fill()
        # centre lobe + finial
        c.move_to(-16, -60); c.curve_to(-18, -92, 18, -92, 16, -60); c.close_path(); fs(c, self.crown_col, 2.8)
        c.arc(0, -96, 7, 0, 2*PI); fs(c, GOLDC_L, 2.4)
        # band
        rrect(c, -66, -6, 132, 18, 7); fs(c, GOLDC_L, 2.6)
        for i in range(-4, 5):
            c.arc(i*14, 3, 2.6, 0, 2*PI); c.set_source_rgba(*GOLDC_D); c.fill()
        # side gems
        for sx in (-34, 34):
            c.arc(sx, -22, 5, 0, 2*PI); fs(c, hx('#2E9E5A'), 2)
        c.move_to(0, -48); c.curve_to(-11, -34, -11, -18, 0, -16); c.curve_to(11, -18, 11, -34, 0, -48); c.close_path(); fs(c, self.gem, 2.6)
        c.arc(-3, -30, 3, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
        c.restore()

# ------------------------------------------------------------------ animals (side view, facing +x; face=-1 flips)
def chibi_horse(c, F, x, y, s, t, col=hx('#FBF7EE'), shade=hx('#E2D8C6'), mane=hx('#F2C24A'), run=1.0, face=1,
                tired=0.0, happy=0.0, seed=0, saddle=hx('#D8323A'), drink=0.0, blink=True):
    c.save(); c.translate(x, y); c.scale(s*face, s)
    g = t*11 + seed
    bob = abs(math.sin(g))*10*run*(1-tired*0.6)
    c.translate(0, -bob)
    # tail
    c.move_to(-96, -128); c.curve_to(-140, -126+math.sin(g)*10*run, -150, -80, -134, -54); c.curve_to(-120, -78, -110, -104, -92, -112); c.close_path(); fs(c, mane, 3)
    # legs (far legs darker)
    for k, (lx, ph) in enumerate(((-58, 0.0), (-36, PI), (52, PI*0.5), (74, PI*1.5))):
        sw = math.sin(g+ph)*0.6*run*(1-tired*0.7)
        c.save(); c.translate(lx, -70); c.rotate(sw)
        cc = shade if k in (1, 3) else col
        rrect(c, -10, 0, 20, 58, 9); fs(c, cc, 3)
        rrect(c, -12, 50, 24, 14, 5); fs(c, hx('#7A5A3A'), 2.6)           # hoof
        c.restore()
    # body (round bean)
    def body(cc): ellipse(cc, 0, -100, 100, 52)
    body(c); fs(c, col, 3.2)
    shade_clip(c, body, shade, (-110, -78, 220, 40))
    # saddle cloth with gold border
    c.move_to(-30, -150); c.line_to(40, -150); c.curve_to(48, -110, 44, -86, 36, -78); c.line_to(-24, -78); c.curve_to(-34, -100, -36, -130, -30, -150); c.close_path()
    fs(c, saddle, 2.6)
    c.set_source_rgba(*GOLDC); c.set_line_width(4); c.move_to(-26, -82); c.line_to(38, -82); c.stroke()
    # neck + head
    hd = drink*0.9 + tired*0.25
    c.save(); c.translate(70, -128); c.rotate(-0.35+hd)
    c.move_to(-26, 10); c.curve_to(-30, -40, -20, -70, 0, -80); c.curve_to(24, -80, 30, -40, 26, 14); c.close_path(); fs(c, col, 3)
    # mane tufts
    for k in range(4):
        ellipse(c, -24, -66+k*20, 13, 15); c.set_source_rgba(*mane); c.fill()
    c.move_to(-36, -76); c.curve_to(-46, -40, -40, -10, -30, 8); c.set_source_rgba(*OL); c.set_line_width(2.4); c.stroke()
    # head (big chibi head)
    c.translate(10, -86); c.rotate(0.4)
    def head(cc):
        cc.move_to(-40, -8); cc.curve_to(-44, -50, -10, -62, 20, -54); cc.curve_to(56, -44, 92, -8, 90, 18)
        cc.curve_to(88, 44, 50, 46, 30, 40); cc.curve_to(0, 44, -36, 34, -40, -8); cc.close_path()
    head(c); fs(c, col, 3.2)
    ellipse(c, 74, 22, 18, 16); c.set_source_rgba(*hx('#F5C6C0')); c.fill()          # muzzle
    c.arc(82, 18, 3.2, 0, 2*PI); c.set_source_rgba(*OL); c.fill()                     # nostril
    # ear + forelock + gold headband with gem
    c.move_to(-14, -46); c.line_to(-6, -88); c.line_to(10, -50); c.close_path(); fs(c, col, 2.8)
    c.move_to(-8, -50); c.curve_to(10, -74, 34, -66, 30, -44); c.close_path(); c.set_source_rgba(*mane); c.fill()
    c.move_to(-34, -20); c.curve_to(10, -40, 50, -30, 70, -4); c.set_source_rgba(*GOLDC); c.set_line_width(7); c.stroke()
    c.arc(20, -32, 7, 0, 2*PI); fs(c, hx('#E0283A'), 2.2)
    # eye (side view almond)
    lid = blink_amount(t, seed+3) if blink else 0
    ex, ey = 26, -6
    if happy > 0.5:
        c.arc(ex, ey+6, 11, 1.15*PI, 1.85*PI); c.set_source_rgba(*OL); c.set_line_width(4); c.stroke()
    else:
        droop = tired*0.6
        ellipse(c, ex, ey, 13, 15); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.save(); ellipse(c, ex, ey, 13, 15); c.clip()
        c.arc(ex+4, ey+2, 9, 0, 2*PI); c.set_source_rgba(*hx('#5A3418')); c.fill()
        c.arc(ex+5, ey+3, 4.5, 0, 2*PI); c.set_source_rgba(*hx('#120806')); c.fill()
        c.arc(ex+1, ey-2, 3, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
        cover = max(lid, droop)
        if cover > 0.02:
            c.set_source_rgba(*col); c.rectangle(ex-16, ey-18, 32, 34*cover); c.fill()
        c.restore()
        c.set_source_rgba(*OL); c.set_line_width(3.6); c.arc(ex, ey, 13.5, 1.05*PI+droop*0.4, 1.95*PI); c.stroke()
    if tired > 0.3:     # tongue out + sweat
        c.move_to(76, 38); c.curve_to(74, 58, 92, 60, 90, 38); c.close_path(); fs(c, hx('#F07A8A'), 2.4)
    c.restore(); c.restore()
    if tired > 0.3:
        for k in range(2):
            ph = (t*1.3+k*0.5+seed) % 1
            sx, sy = x+face*s*(70+k*26), y-s*(250-ph*40)
            c.save(); c.translate(sx, sy); c.scale(s, s)
            c.move_to(0, -10); c.curve_to(8, 0, 8, 10, 0, 10); c.curve_to(-8, 10, -8, 0, 0, -10); c.close_path()
            c.set_source_rgba(0.55, 0.8, 1, 0.9*(1-ph)); c.fill_preserve(); c.set_source_rgba(*OL[:3], 0.6*(1-ph)); c.set_line_width(1.5); c.stroke()
            c.restore()

def chibi_donkey(c, F, x, y, s, t, run=0.0, face=1, seed=0, expr='open', strain=0.0, saddle=hx('#7A4AC0')):
    col, shade = hx('#A7A2AE'), hx('#8A8492'); belly = hx('#E8E4EC')
    c.save(); c.translate(x, y); c.scale(s*face, s)
    g = t*7 + seed
    bob = abs(math.sin(g))*6*run
    c.translate(0, -bob)
    # tail with tuft
    c.move_to(-86, -112); c.curve_to(-112, -100, -118, -76, -112, -60); c.set_source_rgba(*OL); c.set_line_width(5); c.stroke()
    ellipse(c, -112, -56, 9, 12); fs(c, hx('#4A4450'), 2.4)
    for k, (lx, ph) in enumerate(((-50, 0.0), (-30, PI), (46, PI*0.5), (64, PI*1.5))):
        sw = math.sin(g+ph)*0.45*run
        c.save(); c.translate(lx, -62); c.rotate(sw)
        rrect(c, -9, 0, 18, 50, 8); fs(c, shade if k in (1, 3) else col, 3)
        rrect(c, -10, 44, 20, 12, 5); fs(c, hx('#3A3440'), 2.4)
        c.restore()
    def body(cc): ellipse(cc, 0, -92, 90, 46)
    body(c); fs(c, col, 3.2)
    c.save(); body(c); c.clip(); ellipse(c, 0, -60, 70, 26); c.set_source_rgba(*belly); c.fill(); c.restore()
    # little saddle cloth with gold border
    rrect(c, -30, -136, 60, 46, 10); fs(c, saddle, 2.6)
    c.set_source_rgba(*GOLDC); c.set_line_width(4); c.move_to(-28, -94); c.line_to(28, -94); c.stroke()
    # neck + big head
    c.save(); c.translate(62, -116); c.rotate(-0.25+strain*0.25)
    c.move_to(-22, 10); c.curve_to(-26, -30, -14, -54, 4, -60); c.curve_to(24, -58, 26, -20, 22, 12); c.close_path(); fs(c, col, 3)
    for k in range(4):   # short spiky mane
        c.move_to(-20+k*3, -54+k*16); c.line_to(-34+k*3, -48+k*16); c.line_to(-18+k*3, -40+k*16); c.set_source_rgba(*hx('#4A4450')); c.fill()
    c.translate(14, -66); c.rotate(0.3)
    def head(cc):
        cc.move_to(-42, -4); cc.curve_to(-44, -48, -6, -58, 22, -50); cc.curve_to(58, -40, 90, -6, 88, 20)
        cc.curve_to(86, 46, 48, 48, 28, 42); cc.curve_to(-6, 44, -40, 34, -42, -4); cc.close_path()
    # long ears (behind head)
    for k, (ex0, rot) in enumerate(((-10, -0.25), (8, 0.05))):
        c.save(); c.translate(ex0, -44); c.rotate(rot + math.sin(t*2+seed+k)*0.06)
        c.move_to(-12, 0); c.curve_to(-18, -50, -8, -86, 2, -90); c.curve_to(14, -84, 16, -40, 12, 0); c.close_path(); fs(c, col if k else shade, 3)
        c.move_to(-4, -6); c.curve_to(-8, -40, -2, -70, 2, -76); c.curve_to(8, -60, 8, -30, 6, -6); c.close_path(); c.set_source_rgba(*hx('#F2B8C4')); c.fill()
        c.restore()
    head(c); fs(c, col, 3.2)
    ellipse(c, 70, 20, 22, 20); fs(c, belly, 2.6)            # pale muzzle
    c.arc(80, 14, 3.4, 0, 2*PI); c.set_source_rgba(*OL); c.fill()
    # forelock tuft + tiny gold band
    for k in range(3):
        ellipse(c, -6+k*9, -48, 7, 10); c.set_source_rgba(*hx('#4A4450')); c.fill()
    c.move_to(-30, -26); c.curve_to(0, -40, 30, -36, 50, -18); c.set_source_rgba(*GOLDC); c.set_line_width(5); c.stroke()
    # eye
    lid = blink_amount(t, seed+5)
    ex, ey = 22, -8
    if expr == 'happy':
        c.arc(ex, ey+6, 11, 1.15*PI, 1.85*PI); c.set_source_rgba(*OL); c.set_line_width(4); c.stroke()
    else:
        big = 1.2 if expr == 'surprised' else 1.0
        ellipse(c, ex, ey, 12*big, 14*big); c.set_source_rgba(1, 1, 1, 1); c.fill()
        c.save(); ellipse(c, ex, ey, 12*big, 14*big); c.clip()
        c.arc(ex+4, ey+2, 8, 0, 2*PI); c.set_source_rgba(*hx('#3A2418')); c.fill()
        c.arc(ex+3, ey-2, 2.8, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
        if lid > 0.02 or strain > 0.3:
            c.set_source_rgba(*col); c.rectangle(ex-16, ey-18, 32, 30*max(lid, strain*0.45)); c.fill()
        c.restore()
        c.set_source_rgba(*OL); c.set_line_width(3.4); c.arc(ex, ey, 13*big, 1.05*PI, 1.95*PI); c.stroke()
        if strain > 0.3:     # determined brow
            c.move_to(ex-12, ey-22); c.line_to(ex+14, ey-16); c.set_line_width(3.6); c.stroke()
    # mouth
    c.set_source_rgba(*OL); c.set_line_width(2.8)
    if expr == 'surprised': ellipse(c, 64, 38, 6, 7); fs(c, hx('#7A2620'), 2.4)
    elif strain > 0.3: c.move_to(56, 36); c.line_to(82, 34); c.stroke()
    else: c.arc(66, 26, 12, 0.25*PI, 0.75*PI); c.stroke()
    c.restore(); c.restore()

def surya_chariot(c, F, x, y, s, t, spin=1.0, glow=1.0):
    """Surya's single-wheel golden chariot (side view, facing +x). Returns the hitch point (world)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    # big wheel
    a = t*spin*4
    c.arc(-10, -70, 72, 0, 2*PI); fs(c, GOLDC, 4)
    c.arc(-10, -70, 58, 0, 2*PI); fs(c, hx('#FFB84A'), 3)
    for k in range(12):
        ang = a+k*PI/6
        c.move_to(-10, -70); c.line_to(-10+math.cos(ang)*56, -70+math.sin(ang)*56)
        c.set_source_rgba(*GOLDC_D); c.set_line_width(5); c.stroke()
    c.arc(-10, -70, 14, 0, 2*PI); fs(c, GOLDC_L, 3)
    c.arc(-10, -70, 6, 0, 2*PI); c.set_source_rgba(*hx('#E0283A')); c.fill()
    # car body
    def car(cc):
        cc.move_to(-110, -110); cc.line_to(90, -110); cc.curve_to(110, -150, 106, -200, 80, -220)
        cc.line_to(60, -170); cc.line_to(-90, -170); cc.curve_to(-120, -170, -126, -130, -110, -110); cc.close_path()
    car(c); fs(c, GOLDC, 3.6)
    shade_clip(c, car, GOLDC_D[:3]+(0.7,), (-130, -136, 260, 40))
    for k in range(5):
        c.arc(-80+k*36, -140, 9, 0, 2*PI); fs(c, hx('#E0283A'), 2.2)
    c.set_source_rgba(*GOLDC_L); c.set_line_width(4); c.move_to(-100, -160); c.line_to(70, -160); c.stroke()
    # pole to the horses
    c.move_to(96, -126); c.line_to(250, -118); c.set_source_rgba(*GOLDC_D); c.set_line_width(9); c.stroke()
    c.move_to(96, -126); c.line_to(250, -118); c.set_source_rgba(*GOLDC); c.set_line_width(5); c.stroke()
    c.restore()
    if glow > 0:
        F.glow(x, y-s*120, s*260, hx('#FFB347'), 0.35*glow)
    return x+s*250, y-s*118

# ------------------------------------------------------------------ scenery
def soft_hills(c, y, col, amp=40, seed=0, t=0.0, par=0.0):
    c.move_to(-400, H+400); c.line_to(-400, y)
    for i in range(0, 1600, 40):
        xx = -400+i
        c.line_to(xx, y-amp*(0.6+0.4*math.sin(i*0.006+seed))*abs(math.sin(i*0.004+seed*1.7)))
    c.line_to(1200, H+400); c.close_path(); c.set_source_rgba(*col); c.fill()

def cartoon_cloud(c, x, y, s, col=hx('#FFFFFF'), a=1.0, outline=False):
    """soft puffy cloud: one merged shape (no inner circle lines), a darker underside and a curl highlight"""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.push_group()
    blobs = ((-60, 8, 36), (-22, -16, 48), (30, -10, 42), (68, 10, 30), (4, 14, 40))
    for cx, cy, r in blobs:
        c.new_sub_path(); c.arc(cx, cy, r, 0, 2*PI)
    c.set_source_rgba(*col); c.fill()
    c.set_operator(cairo.OPERATOR_ATOP)
    ellipse(c, 0, 40, 110, 22); c.set_source_rgba(col[0]*0.86, col[1]*0.86, min(1, col[2]*0.95), 1); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)
    c.rectangle(-110, 34, 220, 50); c.set_operator(cairo.OPERATOR_CLEAR); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
    c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(3.5); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.arc(-22, -8, 18, 1.0*PI, 1.8*PI); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def tree(c, x, y, s, col=hx('#4FAF4A'), dark=hx('#37883A'), trunk=hx('#8A5A32')):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-12, 0); c.line_to(-8, -90); c.line_to(8, -90); c.line_to(12, 0); c.close_path(); fs(c, trunk, 3)
    for cx, cy, r, cc in ((-40, -110, 44, dark), (40, -112, 42, dark), (0, -150, 56, col), (-36, -128, 40, col), (36, -130, 40, col)):
        c.arc(cx, cy, r, 0, 2*PI); fs(c, cc, 3)
    c.restore()

def lotus_pad(c, x, y, s, flower=True, t=0.0):
    c.save(); c.translate(x, y+math.sin(t*1.5+x)*2); c.scale(s, s)
    ellipse(c, 0, 0, 40, 14); fs(c, hx('#4FAF5A'), 2.4)
    c.move_to(0, 0); c.line_to(36, -4); c.line_to(30, 6); c.close_path(); c.set_source_rgba(*hx('#3E8E48')); c.fill()
    if flower:
        for k, (dx, rot) in enumerate(((-12, -0.5), (12, 0.5), (0, 0))):
            c.save(); c.translate(dx*0.8, -8); c.rotate(rot)
            c.move_to(0, 0); c.curve_to(-12, -12, -8, -30, 0, -38); c.curve_to(8, -30, 12, -12, 0, 0); c.close_path(); fs(c, hx('#FF8FB8') if k < 2 else hx('#FFB8D2'), 2.2)
            c.restore()
    c.restore()

def sparkle(c, F, x, y, r, t, col=GOLDC_L, a=1.0):
    k = 0.6+0.4*math.sin(t*6+x*0.1)
    c.save(); c.translate(x, y); c.scale(k, k)
    c.move_to(0, -r); c.curve_to(2, -2, 2, -2, r, 0); c.curve_to(2, 2, 2, 2, 0, r); c.curve_to(-2, 2, -2, 2, -r, 0); c.curve_to(-2, -2, -2, -2, 0, -r)
    c.set_source_rgba(col[0], col[1], col[2], a); c.fill(); c.restore()
    F.glow(x, y, r*2.2, col, 0.5*a*k)

def smoke_puff(c, x, y, s, p, col=hx('#E8DDF5')):
    """3-5 overlapping discs growing and fading (transformation poof). p 0..1"""
    if p <= 0 or p >= 1: return
    a = 1-p
    for k, (dx, dy, r) in enumerate(((-40, 0, 46), (30, -14, 50), (0, -44, 44), (44, 26, 36), (-30, 30, 38))):
        rr = r*s*(0.5+p*0.9)
        c.arc(x+dx*s*(0.6+p), y+dy*s*(0.6+p), rr, 0, 2*PI); c.set_source_rgba(col[0], col[1], col[2], 0.9*a); c.fill()
        c.arc(x+dx*s*(0.6+p), y+dy*s*(0.6+p), rr, 0, 2*PI); c.set_source_rgba(*OL[:3], 0.25*a); c.set_line_width(2.5); c.stroke()

def dust_puff(c, x, y, s, t, a=0.8):
    for k in range(4):
        ph = (t*1.6+k*0.25) % 1
        c.arc(x-k*14*s-ph*40*s, y-ph*16*s, (10+ph*18)*s, 0, 2*PI); c.set_source_rgba(0.87, 0.78, 0.62, a*(1-ph)); c.fill()

def speed_lines(c, y0, y1, t, a=0.5, col=hx('#FFFFFF')):
    r = np.random.default_rng(3).random((22, 3))
    for px, py, ln in r:
        x = (px*W*1.6 - t*1400) % (W*1.6) - W*0.3
        y = y0+py*(y1-y0)
        c.move_to(x, y); c.line_to(x+60+ln*160, y); c.set_source_rgba(col[0], col[1], col[2], a*(0.4+0.6*ln)); c.set_line_width(3+ln*3); c.stroke()

def qmark2(c, x, y, s, a=1.0, ch='?'):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.select_font_face('DejaVu Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(70)
    c.move_to(-20, 24); c.text_path(ch)
    c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(*OL[:3], a); c.set_line_width(4); c.stroke()
    c.restore()

def heart(c, x, y, s, col=hx('#FF5A78'), a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, 12); c.curve_to(-26, -6, -14, -28, 0, -14); c.curve_to(14, -28, 26, -6, 0, 12)
    c.set_source_rgba(col[0], col[1], col[2], a); c.fill_preserve(); c.set_source_rgba(*OL[:3], a); c.set_line_width(2.4); c.stroke(); c.restore()
