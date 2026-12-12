"""Nachiketa and Yama - the secret of death (Katha Upanishad). Weekly long video, 16:9.
Layout space is 1280x720 (rendered at 1.5x = 1920x1080). Run with PO_WIDE=1.
Captions live in the low-third band (y ~ 0.875 H), so faces stay above y ~ 560."""
import os, sys, json
os.environ['PO_WIDE'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'engine'), os.path.join(ROOT, 'episodes', 'vivah-panchami')]
from base import *
from scenes2 import fog, lightning, petals, fire_kund, marigold_strings
import lib
assert W == 1280 and H == 720, 'run with PO_WIDE=1'

GY = 660          # ground line (feet)
GLOW = 0.7        # user rule v11.1: hero aura at ~70%

# ---------------------------------------------------------------- cast
class Yama(Prince):
    """Yamaraj: dark blue-green skin, tall gold crown, deep red dhoti, gada + noose"""
    def __init__(self):
        Prince.__init__(self, (hx('#3E5E6E'), hx('#2C4654'), hx('#6A8E9C')), '#8E1E2A', 128)
    def back_items(self, p, po):
        pass

def noose(p, side):
    c = p.c
    p.part(lambda cc: (cc.arc(0, -70, 34, 0, 2*PI), cc.arc_negative(0, -70, 26, 2*PI, 0)), GOLD_D, lw=2.5)
    p.part(lambda cc: rrect(cc, -4, -40, 8, 70, 3), GOLD_D, lw=2.5)

NACH = Sage(cloth='#F08A24', sash='#FFD98A', hair='#1A1020')          # the boy (drawn small)
FATHER = Sage(beard=True, cloth='#F0E6D2', sash='#E8732A', hair='#EEEEEE')
YAMA = Yama()
PRIEST1 = Sage(beard=True, cloth='#E8732A', sash='#C8202E', hair='#DDDDDD')
PRIEST2 = Sage(beard=True, cloth='#E8B04C', sash='#8E3FB0', hair='#F4F4F4')
PRIEST3 = Sage(cloth='#F3ECDD', sash='#E8732A', hair='#1A1020')
ATT1 = Prince((hx('#4A3A5A'), hx('#3A2A48'), hx('#6A5A7A')), '#3A1A2A', 60)   # Yama's attendants
ATT2 = Sage(cloth='#3A1A2A', sash='#8E1E2A', hair='#141018', skin=(hx('#4A3A5A'), hx('#3A2A48'), hx('#6A5A7A')))
DEVA1 = Prince(WOOD, '#2F7FBF', 80); DEVA2 = Prince(WOOD, '#C8202E', 80); DEVA3 = Prince(WOOD, '#2FA05A', 75)
APS1 = Princess('#C8202E', '#E8B04C'); APS2 = Princess('#2F7FBF', '#E8B04C'); APS3 = Princess('#8E3FB0', '#E8B04C')
MONK = Sage(cloth='#E8732A', sash='#E8732A', hair='#E8732A')
BOY_S = 0.62     # boy scale
ADULT_S = 0.9

def staff(p, side):
    p.part(lambda cc: rrect(cc, -4, -260, 8, 330, 3), hx('#6B3415'), lw=2.5)

def ladle(p, side):
    p.part(lambda cc: rrect(cc, -4, -150, 8, 170, 3), hx('#8A5A2A'), lw=2.5)
    p.part(lambda cc: (cc.save(), cc.scale(1, 0.6), cc.arc(0, -260, 22, 0, 2*PI), cc.restore()), hx('#B07A44'), lw=2.5)

YAMA_POSE = dict(aR=0.5, eR=-1.3, handR='grip', holdR=gada, aL=0.45, eL=-1.1, handL='grip', holdL=noose, eyes='open', mouth='flat')

def boy(F, x, y=GY, s=BOY_S, gt=0.0, aura=0.35, **pose):
    po = dict(bob=breathe(gt, 1)*0.6, eyes='open', mouth='smile'); po.update(pose)
    hero(F, NACH, x, y, s, po, col=hx('#FFC870'), aura=aura*GLOW, stroke=0.7)

def yama(F, x, y=GY, s=1.05, gt=0.0, aura=0.4, col=hx('#C04040'), **pose):
    po = dict(YAMA_POSE); po.update(bob=breathe(gt, 2)*0.7); po.update(pose)
    s *= 0.9   # keep the tall crown inside the frame on close shots
    hero(F, YAMA, x, y, s, po, col=col, aura=aura*GLOW, stroke=0.9)

def father(F, x, y=GY, s=ADULT_S, gt=0.0, aura=0.25, **pose):
    po = dict(bob=breathe(gt, 3)*0.6, eyes='open', mouth='flat'); po.update(pose)
    hero(F, FATHER, x, y, s, po, aura=aura*GLOW, stroke=0.6)

# ---------------------------------------------------------------- helpers
def sub_t(subs, i, default):
    return subs[i] if len(subs) > i else default

def beat(lt, subs):
    """index of the current sub-phrase and time since it started"""
    k = 0
    for i, s in enumerate(subs):
        if lt >= s - 0.05: k = i
    st = subs[k] if subs else 0.0
    return k, lt - st

def shot_cam(F, lt, subs, shots, push=0.012, shake=(0, 0)):
    """camera framing changes on every sub-phrase (new visual every few seconds), eased over 0.5 s"""
    k, q = beat(lt, subs)
    a = shots[k % len(shots)]; b = shots[(k-1) % len(shots)] if k > 0 else a
    u = ease(clamp(q/0.55))
    z = lerp(b[0], a[0], u) + q*push
    F.cam(z, lerp(b[1], a[1], u), lerp(b[2], a[2], u), shake=shake)
    return k, q

def ground(c, y, col, col2=None):
    pat = cairo.LinearGradient(0, y, 0, y+200)
    pat.add_color_stop_rgba(0, *col); pat.add_color_stop_rgba(1, *(col2 or tuple(v*0.6 for v in col[:3])+(1,)))
    c.set_source(pat); c.rectangle(-800, y, W+1600, 700); c.fill()

def hills(c, y, col, amp=60, seed=0, n=6):
    r = np.random.default_rng(seed)
    c.move_to(-800, y+300); c.line_to(-800, y)
    xs = np.linspace(-800, W+800, n+1)
    for k in range(n):
        x0, x1 = xs[k], xs[k+1]; h = amp*(0.5+r.random())
        c.curve_to(x0+(x1-x0)*0.3, y-h, x0+(x1-x0)*0.7, y-h, x1, y)
    c.line_to(W+800, y+300); c.close_path(); c.set_source_rgba(*col); c.fill()

def peaks(c, y, col, seed=0, n=9, hmin=80, hmax=200, snow=None):
    r = np.random.default_rng(seed)
    xs = np.linspace(-700, W+700, n)
    for x in xs:
        h = hmin+r.random()*(hmax-hmin); w = h*(0.9+r.random()*0.5)
        c.move_to(x-w, y); c.line_to(x, y-h); c.line_to(x+w, y); c.close_path(); c.set_source_rgba(*col); c.fill()
        c.move_to(x, y-h); c.line_to(x+w, y); c.line_to(x+w*0.3, y); c.close_path(); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
        if snow:
            c.move_to(x-w*0.22, y-h*0.78); c.line_to(x, y-h); c.line_to(x+w*0.22, y-h*0.78); c.line_to(x+w*0.08, y-h*0.72); c.line_to(x-w*0.05, y-h*0.8); c.close_path()
            c.set_source_rgba(*snow); c.fill()

def tree(c, x, y, s=1.0, sway=0.0, col=hx('#2E7A4A')):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.rectangle(-9, -120, 18, 120); fill_stroke(c, hx('#6B3E1E'), 3)
    c.translate(0, -130); c.rotate(sway)
    for cx, cy, r in ((-40, 10, 46), (36, 6, 44), (0, -30, 56), (-10, 24, 40), (28, 30, 34)):
        c.arc(cx, cy, r, 0, 2*PI)
    fill_stroke(c, col, 3)
    c.set_source_rgba(1, 1, 1, 0.12)
    for cx, cy, r in ((-14, -44, 18), (-50, 0, 12)):
        c.arc(cx, cy, r, 0, 2*PI); c.fill()
    c.restore()

def hut(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.rectangle(-60, -70, 120, 70); fill_stroke(c, hx('#B07A44'), 3)
    c.move_to(-82, -66); c.line_to(0, -150); c.line_to(82, -66); c.close_path(); fill_stroke(c, hx('#D9B060'), 3)
    c.set_source_rgba(*hx('#9A7A30')); c.set_line_width(2)
    for k in range(-3, 4):
        c.move_to(k*18, -66); c.line_to(0, -148); c.stroke()
    rrect(c, -18, -50, 36, 50, 10); fill_stroke(c, hx('#3A2010'), 3)
    c.restore()

def cow(c, x, y, s=1.0, t=0.0, old=True, walk=0.0, col=None, a=1.0, flip=False):
    """puppet cow, feet at y. old=True: thin, ribs showing, drooping head"""
    col = col or (hx('#D8CBB4') if old else hx('#F2E6D0'))
    sh = tuple(v*0.82 for v in col[:3])+(1,)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    if a < 1: c.push_group()
    th = 0.8 if old else 1.0
    for k, lx in enumerate((-62, -40, 44, 64)):       # legs (walk cycle)
        ang = math.sin(walk*2*PI+k*PI)*0.25
        c.save(); c.translate(lx, -78); c.rotate(ang)
        rrect(c, -7*th, 0, 14*th, 80, 5); fill_stroke(c, sh if k % 2 else col, 3)
        rrect(c, -9, 70, 18, 12, 4); fill_stroke(c, hx('#3A2A20'), 2.5)
        c.restore()
    c.save(); c.translate(0, -112); c.scale(1, th)        # body
    c.move_to(-95, -30); c.curve_to(-90, -62, 80, -66, 92, -30); c.curve_to(104, 10, 80, 40, 60, 40)
    c.curve_to(20, 46, -20, 46, -70, 40); c.curve_to(-100, 34, -104, 0, -95, -30); c.close_path()
    fill_stroke(c, col, 3.5)
    c.set_source_rgba(*sh); c.arc(30, -6, 26, 0, 2*PI); c.fill()
    if old:
        c.set_source_rgba(*OUT[:3], 0.45); c.set_line_width(2.5)
        for k in range(4):
            c.arc(-10+k*14, -10, 30, 0.35*PI, 0.65*PI); c.stroke()
    c.restore()
    c.save(); c.translate(-92, -130)                       # tail
    c.move_to(0, 0); c.curve_to(-14, 20, -10, 50, -16, 70); c.set_source_rgba(*OUT); c.set_line_width(3); c.stroke(); c.restore()
    hd = 0.35 if old else 0.0                              # head (droops when old)
    c.save(); c.translate(98, -140); c.rotate(hd+math.sin(t*1.5)*0.04)
    c.move_to(0, -8); c.curve_to(30, -30, 62, -16, 66, 14); c.curve_to(64, 34, 46, 40, 30, 36); c.curve_to(8, 30, -6, 16, 0, -8); c.close_path()
    fill_stroke(c, col, 3)
    c.move_to(16, -22); c.curve_to(10, -44, 22, -54, 34, -50); c.set_source_rgba(*hx('#E8DCC0')); c.set_line_width(6); c.stroke()
    c.move_to(14, -18); c.curve_to(-6, -14, -14, -2, -10, 6); c.set_source_rgba(*sh); c.set_line_width(9); c.stroke()
    c.arc(40, 0, 6, 0, 2*PI); c.set_source_rgba(*OUT); c.fill()
    c.arc(42, -2, 2, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.arc(58, 26, 4, 0, 2*PI); c.set_source_rgba(*hx('#6A4A3A')); c.fill()
    c.restore()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def horse(c, x, y, s=1.0, t=0.0, gallop=1.0, col=hx('#F4F0E8'), mane=hx('#C8A060'), wild=False, a=1.0, flip=False):
    sh = tuple(v*0.82 for v in col[:3])+(1,)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    if a < 1: c.push_group()
    ph = t*(3.2 if not wild else 4.6)
    bob = -abs(math.sin(ph*PI))*10*gallop
    c.translate(0, bob)
    for k, (lx, off) in enumerate(((-58, 0), (-40, 0.5), (46, 0.25), (64, 0.75))):
        ang = math.sin((ph+off)*2*PI)*0.55*gallop
        c.save(); c.translate(lx, -86); c.rotate(ang)
        rrect(c, -8, 0, 16, 56, 6); fill_stroke(c, sh if k % 2 else col, 3)
        c.translate(0, 52); c.rotate(-abs(ang)*0.8)
        rrect(c, -6, 0, 12, 36, 5); fill_stroke(c, sh if k % 2 else col, 3)
        rrect(c, -8, 32, 16, 10, 3); fill_stroke(c, hx('#3A2A20'), 2.5)
        c.restore()
    c.save(); c.translate(0, -118)
    c.move_to(-88, -20); c.curve_to(-80, -52, 70, -56, 88, -22); c.curve_to(96, 14, 70, 34, 50, 32); c.curve_to(10, 38, -30, 38, -70, 32); c.curve_to(-96, 24, -98, 0, -88, -20); c.close_path()
    fill_stroke(c, col, 3.5)
    c.set_source_rgba(*RED); c.rectangle(-30, -44, 50, 70); c.fill()
    meander(c, -30, -46, 50, 14, GOLD)
    c.restore()
    c.save(); c.translate(-88, -130); c.rotate(math.sin(ph*2*PI)*0.2)
    c.move_to(0, 0); c.curve_to(-30, 10, -40, 40, -34, 70); c.set_source_rgba(*mane); c.set_line_width(12); c.stroke(); c.restore()
    c.save(); c.translate(78, -150); c.rotate(-0.5+math.sin(ph*2*PI)*0.08+(0.25 if wild else 0))
    rrect(c, -18, -70, 40, 90, 16); fill_stroke(c, col, 3)
    c.translate(10, -70); c.rotate(1.0)
    rrect(c, -16, -20, 74, 36, 16); fill_stroke(c, col, 3)
    c.arc(12, -6, 5, 0, 2*PI); c.set_source_rgba(*OUT); c.fill()
    c.move_to(-6, -20); c.line_to(-2, -38); c.line_to(6, -20); c.close_path(); fill_stroke(c, col, 2.5)
    c.restore()
    c.save(); c.translate(70, -210)
    for k in range(5):
        c.move_to(-k*10, k*14); c.line_to(-k*10-16, k*14+10); c.set_source_rgba(*mane); c.set_line_width(9); c.stroke()
    c.restore()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def elephant(c, x, y, s=1.0, t=0.0, col=hx('#8E8AA0'), a=1.0, flip=False):
    sh = tuple(v*0.82 for v in col[:3])+(1,)
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    if a < 1: c.push_group()
    for k, lx in enumerate((-80, -45, 40, 75)):
        lift = max(0, math.sin(t*2+k*PI/2))*8
        rrect(c, lx-18, -110-lift, 36, 110, 10); fill_stroke(c, sh if k % 2 else col, 3)
    c.move_to(-120, -110); c.curve_to(-120, -230, 110, -240, 120, -120); c.curve_to(120, -80, -120, -80, -120, -110); c.close_path()
    fill_stroke(c, col, 3.5)
    c.set_source_rgba(*RED); rrect(c, -60, -220, 110, 70, 10); c.fill()
    meander(c, -60, -160, 110, 14, GOLD)
    c.save(); c.translate(115, -170)
    c.arc(30, 0, 48, 0, 2*PI); fill_stroke(c, col, 3)
    c.move_to(55, 20); c.curve_to(90, 50+math.sin(t*1.7)*10, 70, 110, 90, 130); c.set_source_rgba(*OUT); c.set_line_width(26); c.stroke()
    c.move_to(55, 20); c.curve_to(90, 50+math.sin(t*1.7)*10, 70, 110, 90, 130); c.set_source_rgba(*col); c.set_line_width(20); c.stroke()
    c.move_to(-14, -30); c.curve_to(-60, -40, -60, 50, -10, 40); c.close_path(); fill_stroke(c, sh, 3)
    c.move_to(46, 28); c.curve_to(70, 46, 86, 44, 96, 34); c.set_source_rgba(*CREAM); c.set_line_width(8); c.stroke()
    c.arc(42, -10, 6, 0, 2*PI); c.set_source_rgba(*OUT); c.fill()
    c.arc(30, -40, 10, 0, 2*PI); c.set_source_rgba(*GOLD); c.fill()
    c.restore()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def gold_pile(c, F, x, y, s=1.0, t=0.0, a=1.0, grey=0.0):
    col = tuple(lerp(g, v, grey) for g, v in zip(GOLD[:3], (0.45, 0.45, 0.5)))+(1,)
    dk = tuple(lerp(g, v, grey) for g, v in zip(GOLD_D[:3], (0.3, 0.3, 0.35)))+(1,)
    c.save(); c.translate(x, y); c.scale(s, s)
    if a < 1: c.push_group()
    c.move_to(-120, 0); c.curve_to(-90, -80, 90, -80, 120, 0); c.close_path(); fill_stroke(c, col, 3)
    r = np.random.default_rng(4)
    for k in range(26):
        px = (r.random()-0.5)*200; py = -r.random()*55*(1-abs(px)/120)
        c.save(); c.translate(px, py); c.scale(1, 0.45); c.arc(0, 0, 14, 0, 2*PI); c.restore()
        c.set_source_rgba(*dk); c.fill_preserve(); c.set_source_rgba(*OUT[:3], 0.6); c.set_line_width(1.5); c.stroke()
    c.save(); c.translate(-60, -60); rrect(c, -36, -36, 72, 50, 8); fill_stroke(c, hx('#8E1E2A'), 3); meander(c, -36, -36, 72, 12, col); c.restore()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()
    if grey < 0.5:
        F.glow(x, y-30*s, 140*s, GOLD_L, 0.5*a*(1-grey))
        for k in range(3):
            ph = (t*0.7+k*0.33) % 1
            sx = x+(k-1)*60*s; sy = y-40*s-ph*30
            c.save(); c.translate(sx, sy); c.rotate(PI/4); c.set_source_rgba(1, 1, 0.9, a*math.sin(ph*PI)); c.rectangle(-3, -3, 6, 6); c.fill(); c.restore()

def yama_gate(c, F, x, y, s=1.0, t=0.0, open_=0.0):
    """huge dark gate of Yamaloka with gold trim and flame braziers"""
    c.save(); c.translate(x, y); c.scale(s, s)
    for sd in (-1, 1):
        rrect(c, sd*230-50, -520, 100, 520, 8); fill_stroke(c, hx('#2A1A2E'), 4)
        meander(c, sd*230-50, -520, 100, 22, GOLD_D); meander(c, sd*230-50, -40, 100, 22, GOLD_D)
        c.move_to(sd*230-60, -520); c.line_to(sd*230, -600); c.line_to(sd*230+60, -520); c.close_path(); fill_stroke(c, hx('#3A1E30'), 4)
    c.move_to(-180, 0); c.line_to(-180, -380); c.curve_to(-180, -520, 180, -520, 180, -380); c.line_to(180, 0); c.close_path()
    c.set_source_rgba(*hx('#120814')); c.fill()
    w = 180*(1-open_)
    for sd in (-1, 1):
        c.save()
        c.move_to(0, 0); c.line_to(0, -486); c.curve_to(sd*90, -480, sd*180, -460, sd*180, -380); c.line_to(sd*180, 0); c.close_path(); c.clip()
        c.translate(sd*(180-w), 0)
        c.move_to(0, 0); c.line_to(0, -486); c.curve_to(sd*90, -480, sd*180, -460, sd*180, -380); c.line_to(sd*180, 0); c.close_path()
        c.set_source_rgba(*hx('#3A2438')); c.fill_preserve(); c.set_source_rgba(*GOLD_D); c.set_line_width(5); c.stroke()
        for ry in (-380, -260, -140):
            for rx in (40, 90, 140):
                c.arc(sd*rx, ry, 8, 0, 2*PI); c.set_source_rgba(*GOLD); c.fill()
        c.restore()
    c.restore()
    for sd in (-1, 1):
        bx = x+sd*230*s; by = y-520*s-10
        F.glow(bx, by-30*s, 90*s, hx('#FF5A2A'), 0.8)
        fl = 1+0.15*math.sin(t*11+sd)
        c.save(); c.translate(bx, by); c.scale(s, s*fl)
        c.move_to(-24, 0); c.curve_to(-30, -40, -6, -60, 0, -84); c.curve_to(6, -60, 30, -40, 24, 0); c.close_path()
        c.set_source_rgba(*hx('#FF7A2A')); c.fill()
        c.move_to(-12, 0); c.curve_to(-14, -24, -2, -36, 0, -50); c.curve_to(2, -36, 14, -24, 12, 0); c.close_path()
        c.set_source_rgba(*hx('#FFD23A')); c.fill(); c.restore()

def bg_night(c, F, gt, moonx=980, moony=150, top='#0C0820', bot='#2A1A4A'):
    sky(c, hx(top), hx(bot)); stars(c, gt)
    moon(c, F, moonx, moony, 70, hx('#D8CCAA'))
    cloud(c, 200+gt*5, 180, 1.0, hx('#3A2A60'), 0.8); cloud(c, 760-gt*4, 120, 0.8, hx('#3A2A60'), 0.7)

def bg_yamaloka(c, F, gt, glow=0.5):
    sky(c, hx('#12060E'), hx('#5A1424'))
    stars(c, gt, 0.35)
    F.glow(640, 520, 700, hx('#B0302A'), 0.25*glow)
    peaks(c, 560, hx('#2A0E1A'), seed=3, n=10, hmin=120, hmax=260)
    peaks(c, 610, hx('#1C0812'), seed=8, n=12, hmin=60, hmax=150)
    ground(c, 600, hx('#22101A'), hx('#0A0408'))
    c.set_source_rgba(*hx('#FF5A2A')); c.set_line_width(2.5)   # lava cracks
    r = np.random.default_rng(5)
    for k in range(9):
        x0 = r.random()*W; y0 = 620+r.random()*90
        c.move_to(x0, y0)
        for j in range(4): x0 += 20+r.random()*40; y0 += (r.random()-0.5)*20; c.line_to(x0, y0)
        a = 0.5+0.5*math.sin(gt*2+k)
        c.set_source_rgba(1, 0.35+0.2*a, 0.15, 0.5+0.4*a); c.stroke()

def bg_ashram(c, F, gt, warm=True):
    sky(c, hx('#3A1E5A'), hx('#F0A060') if warm else hx('#7AC0E8'))
    sun(c, F, 980, 300, 70, gt, g=0.25) if warm else None
    cloud(c, 260+gt*5, 180, 1.0, hx('#F4B090') if warm else hx('#FFFFFF'), 0.9); cloud(c, 820-gt*4, 120, 0.8, hx('#F0A080') if warm else hx('#FFF4E6'), 0.8)
    peaks(c, 520, hx('#6A4A7A'), seed=2, n=8, hmin=80, hmax=170, snow=hx('#F4E6F0'))
    hills(c, 560, hx('#4E7A4A'), 50, seed=1)
    ground(c, 600, hx('#8AB060'), hx('#5A8040'))
    tree(c, 90, 610, 1.15, math.sin(gt*0.9)*0.03); tree(c, 1180, 615, 1.2, math.sin(gt*0.8+1)*0.03, hx('#2A6A40'))
    hut(c, 1010, 612, 0.95)

def yagya_hall(c, F, gt, dim=0.0):
    sky(c, hx('#3A0E1A'), hx('#B04A2A'))
    F.glow(640, 420, 700, hx('#FFB060'), 0.3*(1-dim))
    for x in (110, 400, 880, 1170):
        rrect(c, x-24, 60, 48, 600, 10); fill_stroke(c, hx('#B5532A'), 4)
        c.set_source_rgba(*GOLD); c.rectangle(x-24, 90, 48, 12); c.fill(); c.rectangle(x-24, 600, 48, 12); c.fill()
    c.move_to(-60, 90); c.curve_to(300, 0, 980, 0, 1340, 90); c.line_to(1340, 40); c.curve_to(980, -50, 300, -50, -60, 40); c.close_path()
    fill_stroke(c, GOLD, 4)
    marigold_strings(c, 70, 7, gt) if False else None
    ground(c, 620, hx('#5A1A1A'), hx('#2A0A0E'))
    if dim > 0: c.set_source_rgba(0.05, 0.02, 0.08, dim); c.paint()

def bg_cosmic(c, F, gt):
    sky(c, hx('#0A0418'), hx('#2A1050'))
    stars(c, gt, 1.0, 1.4)
    galaxy(c, 250, 200, 160, gt); galaxy(c, 1050, 160, 120, gt*0.8, hx('#9AB0FF'))
    F.glow(640, 360, 500, hx('#6A3AC8'), 0.25)

def bg_heaven(c, F, gt):
    sky(c, hx('#7A9AF0'), hx('#FFE6C0'))
    F.glow(640, 200, 600, hx('#FFF2C0'), 0.4)
    for k, (x, y, s) in enumerate(((180, 380, 0.6), (1100, 360, 0.7), (640, 300, 0.5))):
        c.save(); c.translate(x, y); c.scale(s, s)
        for dx, w, h in ((-90, 50, 120), (0, 70, 200), (90, 50, 120)):
            c.rectangle(dx-w/2, -h, w, h); fill_stroke(c, hx('#FFF4E0'), 3)
            onion_dome(c, dx, -h, w*1.1, w*0.9, GOLD)
        c.restore()
    for k in range(6):
        cloud(c, ((k*260+gt*12) % (W+400))-200, 470+(k % 3)*50, 1.5, hx('#FFFFFF'), 0.95)
    c.set_source_rgba(*hx('#FFFFFF')); c.rectangle(-800, 600, W+1600, 400); c.fill()
    for k in range(10):
        cloud(c, k*150-60, 620+(k % 2)*20, 1.3, hx('#F4F0FF'))

def front_sil(F, gt, xs, y=GY+150, s=0.6, rim=GOLD, chars=(PRIEST3, PRIEST1, PRIEST2), raise_=0.0):
    for k, x in enumerate(xs):
        ch = chars[k % len(chars)]
        po = dict(bob=breathe(gt, k)*0.6)
        if raise_ > 0 and k % 2 == 0: po.update(aR=lerp(0.3, 2.6, raise_), handR='palm')
        ch.draw(F.c, x, y+((k*37) % 30), s, po, mode='sil', rim=rim)

def orb(c, F, x, y, r, gt, col=GOLD_L, a=1.0):
    F.glow(x, y, r*3, col, 0.8*a)
    pat = cairo.RadialGradient(x-r*0.3, y-r*0.3, 0, x, y, r)
    pat.add_color_stop_rgba(0, 1, 1, 0.95, a); pat.add_color_stop_rgba(1, col[0], col[1], col[2], 0.85*a)
    c.arc(x, y, r*(1+0.05*math.sin(gt*3)), 0, 2*PI); c.set_source(pat); c.fill()
    ring(c, x, y, r*1.35+3*math.sin(gt*2), 2, col, 0.6*a)

def three_orbs(c, F, gt, cx, cy, lit=(1, 1, 1), spread=110, r=20, active=-1):
    for k in range(3):
        x = cx+(k-1)*spread; y = cy+math.sin(gt*1.6+k)*8
        a = lit[k]
        if a <= 0: continue
        rr = r*(1.35 if k == active else 1.0)
        orb(c, F, x, y, rr*back(min(1, a)), gt, GOLD_L if k != active else hx('#FFF2B0'), min(1, a))

def thought(c, F, x, y, r, a, inner=None):
    if a <= 0: return
    for k, (dx, dy, rr) in enumerate(((-r*0.9, r*1.25, r*0.12), (-r*0.6, r*0.95, r*0.2))):
        c.arc(x+dx, y+dy, rr, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.85*a); c.fill()
    c.save(); c.translate(x, y)
    c.push_group()
    for cx, cy, rr in ((-r*0.5, 0, r*0.62), (r*0.45, -r*0.05, r*0.66), (0, -r*0.45, r*0.6), (0, r*0.35, r*0.62)):
        c.arc(cx, cy, rr, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
    if inner:
        c.save(); c.arc(0, 0, r*0.85, 0, 2*PI); c.clip(); inner(c); c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(0.92*a)
    c.restore()

def sil(ch, x, y, s, pose=None, rim=GOLD_L, a=1.0):
    return lambda cc: ch.draw(cc, x, y, s, pose or {}, mode='sil', rim=rim, alpha=a)

def eyes_glow(c, F, x, y, s, col=GOLD_L, a=1.0):
    ey = y-s*368
    for d in (-23, 23):
        F.glow(x+d*s, ey, 40*s, col, a); c.arc(x+d*s, ey, 7*s, 0, 2*PI); c.set_source_rgba(col[0], col[1], col[2], a); c.fill()

# ================================================================ scenes
# signature: f(F, lt, D, gt, subs)

def s_hook(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.35, 640, 330), (1.15, 560, 360)])
    bg_yamaloka(c, F, gt)
    yama_gate(c, F, 640, GY, 1.0, gt)
    YAMA.draw(c, 640, GY-40, 1.25, dict(YAMA_POSE, bob=breathe(gt)), mode='sil', rim=hx('#FF6A3A'), alpha=0.9)
    eyes_glow(c, F, 640, GY-40, 1.25, hx('#FF5A3A'), 0.9)
    fog(c, 380, 700, hx('#3A0E1A'), 0.45)
    boy(F, 560, GY, 0.55, gt, aura=0.5, look=(1, -1), mouth='flat')
    if lt > sub_t(subs, 2, D*0.7):
        a = clamp((lt-sub_t(subs, 2, D*0.7))/0.6)
        orb(c, F, 560, GY-0.55*500-40, 18, gt, hx('#FFF2B0'), a)
    particles(c, F, gt, 30, hx('#FF9A5A'))
    F.uncam()

def s_treasure(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 760, 380), (1.25, 420, 360)])
    sky(c, hx('#2A0E30'), hx('#8A3A2A'))
    F.glow(760, 420, 500, GOLD, 0.35)
    ground(c, 600, hx('#3A1820'))
    turn = lt > sub_t(subs, 2, D*0.6)
    for i, (x, s) in enumerate(((700, 0.9), (860, 1.1), (1040, 0.8))):
        gold_pile(c, F, x, 640, s, gt, clamp((lt-0.2-i*0.3)/0.4), grey=0.0)
    elephant(c, 1060, 580, 0.6, gt, a=clamp((lt-0.8)/0.5))
    horse(c, 860, 600, 0.65, gt, gallop=0.0, a=clamp((lt-1.2)/0.5))
    YAMA.draw(c, 980, 520, 0.8, dict(YAMA_POSE, aL=2.2, eL=0.2, handL='palm', holdL=None), mode='sil', rim=hx('#FF8A4A'), alpha=0.8)
    boy(F, 330, GY, BOY_S, gt, aura=0.45, look=(-1, 0) if turn else (1, 0), mouth='flat' if turn else 'O' if lt < 1.5 else 'smile',
        aR=0.4 if not turn else 2.3, eR=-0.6 if not turn else 0.1, handR='palm')
    if turn:
        qmark(c, 250, 250+math.sin(gt*2)*6, 1.0, clamp((lt-sub_t(subs, 2, D*0.6)-0.4)/0.3))
    particles(c, F, gt, 25)
    F.uncam()

def s_cosmic(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 640, 320), (1.0, 640, 360), (1.3, 640, 300)])
    bg_cosmic(c, F, gt)
    # silhouettes of people fading in and out (do we remain?)
    for i in range(5):
        x = 160+i*240; ph = (gt*0.25+i*0.21) % 1
        a = math.sin(ph*PI)*0.7
        PRIEST3.draw(c, x, GY+20, 0.55, dict(bob=0), mode='sil', rim=hx('#9A8AE0'), alpha=a)
        orb(c, F, x, GY+20-0.55*240, 8, gt, hx('#CFC0FF'), a*0.8)
    # the boy seated before Yama: teacher and pupil
    yama(F, 820, GY, 0.95, gt, aura=0.5, col=hx('#9A7AE0'), aR=2.2, eR=-0.3, handR='palm', holdR=None, look=(-1, 0.3), mouth='smile')
    boy(F, 480, GY, BOY_S, gt, aura=0.5, seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', look=(1, -0.6))
    for i in range(3):
        qmark(c, 420+i*60, 230-i*20+math.sin(gt*2+i)*6, 0.8, clamp((lt-0.4-i*0.25)/0.3)*clamp((sub_t(subs, 2, D*0.5)-lt)/0.3+1))
    particles(c, F, gt, 30, hx('#BFAEFF'))
    F.uncam()

def s_title(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.3, 640, 400), (1.0, 640, 360)])
    sky(c, hx('#2A0E30'), hx('#C06A3A'))
    sun(c, F, 640, 420, 140, gt, g=0.3)
    hills(c, 560, hx('#5A2A3A'), 60, seed=4)
    ground(c, 600, hx('#3A1420'))
    F.glow(640, 470, 300, GOLD_L, 0.45)
    book(c, 640, 480, 0.55, 1.0)
    for i in range(6):   # floating syllable-sparks from the scripture
        ph = (lt*0.3+i/6) % 1
        x = 640+math.sin(i*2.1)*200*ph; y = 450-ph*260
        c.arc(x, y, 3, 0, 2*PI); c.set_source_rgba(1, 0.9, 0.6, math.sin(ph*PI)); c.fill(); F.glow(x, y, 20, GOLD_L, 0.6*math.sin(ph*PI))
    NACH.draw(c, 300, GY, BOY_S, dict(look=(1, -0.5)), mode='sil', rim=GOLD_L)
    YAMA.draw(c, 980, GY, 1.0, dict(YAMA_POSE, look=(-1, 0)), mode='sil', rim=hx('#FF8A4A'))
    if lt > sub_t(subs, 2, D*0.7):   # dawn of the story: fires of yagya
        a = clamp((lt-sub_t(subs, 2, D*0.7))/0.8)
        F.glow(640, 300, 600, hx('#FFC060'), 0.4*a)
    particles(c, F, gt, 35)
    F.uncam()

def s_ashram(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.4, 520, 330), (1.2, 640, 360), (1.45, 760, 360)])
    bg_ashram(c, F, gt)
    father(F, 520, GY, ADULT_S, gt, aura=0.3, aR=0.4, eR=-1.4, handR='grip', holdR=staff, look=(1, 0.3), mouth='smile')
    boy(F, 760, GY, BOY_S, gt, aura=0.4, look=(-1, -0.6),
        aR=2.3 if k >= 3 else 0.3, handR='palm' if k >= 3 else 'fist')
    for i, x in enumerate((240, 330)):
        cow(c, x, GY-10, 0.5, gt, old=False, flip=bool(i))
    particles(c, F, gt, 20, hx('#FFF0C0'))
    F.uncam()

def s_yagya(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.35, 640, 400), (1.25, 420, 360), (1.2, 860, 360)])
    yagya_hall(c, F, gt)
    for i, (x, ch) in enumerate(((240, PRIEST1), (380, PRIEST3), (900, PRIEST2), (1040, PRIEST1))):
        hero(F, ch, x, GY-60, 0.62, dict(seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm',
                                          eyes='closed' if i % 2 else 'open', mouth='open' if int(gt*3+i) % 2 else 'smile', bob=breathe(gt, i)*0.5), aura=0.15, stroke=0.35)
    fog(c, 380, 640, hx('#5A1A1A'), 0.3)
    fire_kund(c, F, 640, GY-20, gt, 1.0)
    father(F, 820, GY+10, ADULT_S, gt, aura=0.35, col=hx('#FFB060'), aR=1.4, eR=-0.6, handR='grip', holdR=ladle, look=(-1, 0.4), mouth='open' if int(gt*2.5) % 2 else 'smile')
    boy(F, 330, GY+20, BOY_S, gt, aura=0.35, look=(1, 0), NAMASTE=None) if False else boy(F, 330, GY+20, BOY_S, gt, aura=0.35, look=(1, 0), aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')
    incense(c, 520, GY-10, gt, 1.0, 0.4); incense(c, 760, GY-10, gt+1, 1.0, 0.4)
    # cows being led out (second yagya paragraph)
    if lt > sub_t(subs, 2, D*0.65):
        u = (lt-sub_t(subs, 2, D*0.65))
        for i in range(3):
            x = 1350-(u*60)+i*190
            cow(c, x, GY+60, 0.55, gt, old=True, walk=u*0.8+i*0.3, flip=True)
    front_sil(F, gt, (60, 1220), GY+170, 0.62, rim=hx('#FFB060'))
    particles(c, F, gt, 30, hx('#FFB060'))
    F.uncam()

def s_cows(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.4, 700, 400), (1.25, 520, 380), (1.5, 760, 420), (1.1, 640, 360)])
    yagya_hall(c, F, gt, 0.25)
    fire_kund(c, F, 180, GY-20, gt, 0.7)
    for i in range(4):
        x = 1350+i*220-lt*42
        cow(c, x, GY+30, 0.72, gt, old=True, walk=lt*0.55+i*0.27, flip=True)
    # close look: drooping heads, ribs, dry udders (beats)
    if k >= 1:
        a = clamp(q/0.3)
        for i in range(min(k, 3)):
            x = 1350+i*220-lt*42-80
            ring(c, x, GY-60, 70, 3, hx('#FFD98A'), 0.25*a)
    boy(F, 330, GY+20, BOY_S, gt, aura=0.4, look=(1, 0.3), mouth='flat' if k < 4 else 'O', eyes='open')
    if k >= 4:
        for j in range(2): qmark(c, 380+j*50, 240-j*30+math.sin(gt*3+j)*5, 0.9, clamp(q/0.3))
    particles(c, F, gt, 20, hx('#FFB060'))
    F.uncam()

def s_think(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.3, 560, 380), (1.6, 560, 330), (1.3, 640, 360), (1.6, 600, 330)])
    yagya_hall(c, F, gt, 0.45)
    fire_kund(c, F, 900, GY-20, gt, 0.8)
    boy(F, 560, GY, BOY_S+0.05, gt, aura=0.55, col=hx('#FFE8A0'), look=(0.6, -0.8), mouth='flat', aR=1.2, eR=-2.0, handR='fist')
    F.glow(560, GY-(BOY_S+0.05)*240, 60, GOLD_L, 0.6)        # faith awakens in the heart
    def inner(cc):
        cc.set_source_rgba(*hx('#3A1E30')); cc.paint()
        for i in range(3): cow(cc, -70+i*70, 40, 0.3, gt, old=True)
        cc.set_source_rgba(0.2, 0.1, 0.2, 0.35); cc.paint()
    thought(c, F, 740, 230, 95, clamp((lt-0.4)/0.4), inner)
    particles(c, F, gt, 20, hx('#FFE8A0'))
    F.uncam()

def s_think2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.25, 640, 360), (1.5, 520, 340), (1.5, 760, 340)])
    yagya_hall(c, F, gt, 0.3)
    fire_kund(c, F, 640, GY-20, gt, 0.9)
    father(F, 880, GY+10, ADULT_S, gt, aura=0.3, col=hx('#FFB060'), aR=1.4, eR=-0.6, handR='grip', holdR=ladle, look=(-1, 0.4))
    boy(F, 400, GY+10, BOY_S, gt, aura=0.5, look=(1, -0.3), mouth='flat', aR=1.0, eR=-2.2, handR='palm')
    def inner(cc):
        cc.set_source_rgba(*hx('#F4E0B0')); cc.paint()
        FATHER.draw(cc, -30, 110, 0.32, dict(aR=1.2, eR=0.3, handR='palm'))
        NACH.draw(cc, 40, 110, 0.24, dict(look=(-1, -1)))
    thought(c, F, 540, 220, 92, clamp((lt-0.3)/0.4), inner)
    particles(c, F, gt, 20, hx('#FFB060'))
    F.uncam()

def s_ask(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.1, 640, 360), (1.45, 560, 330), (1.3, 700, 350)])
    yagya_hall(c, F, gt, 0.15)
    fire_kund(c, F, 300, GY-20, gt, 0.8)
    father(F, 760, GY, ADULT_S, gt, aura=0.3, col=hx('#FFB060'), aR=1.4, eR=-0.6, handR='grip', holdR=ladle, look=(-1, 0.6))
    boy(F, 560, GY, BOY_S, gt, aura=0.45, look=(1, -1), mouth='open' if int(gt*5) % 2 and k >= 1 else 'smile',
        aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')
    if k >= 1: qmark(c, 600, 250+math.sin(gt*3)*6, 1.0, clamp(q/0.3))
    particles(c, F, gt, 20, hx('#FFB060'))
    F.uncam()

def s_ask2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.1, 640, 360), (1.35, 720, 340), (1.4, 520, 340), (1.5, 560, 330), (1.6, 560, 320)])
    yagya_hall(c, F, gt, 0.2)
    fire_kund(c, F, 300, GY-20, gt, 0.8)
    father(F, 780, GY, ADULT_S, gt, aura=0.3, col=hx('#FFB060'), aR=1.6, eR=-0.3, handR='grip', holdR=ladle, look=(1, 0.5), mouth='open' if int(gt*2) % 2 else 'flat')
    boy(F, 560, GY, BOY_S, gt, aura=0.45, look=(1, -1), mouth='open' if int(gt*5) % 2 else 'flat', aR=1.6, eR=-0.4, handR='palm')
    n = min(3, 1+(k >= 2)+(k >= 4))
    for j in range(n): qmark(c, 600+j*48, 250-j*26+math.sin(gt*3+j)*6, 0.9+0.15*j, 1.0)
    particles(c, F, gt, 20, hx('#FFB060'))
    F.uncam()

def s_anger(F, lt, D, gt, subs):
    c = F.c
    hit = sub_t(subs, 1, D*0.35)
    qq = lt-hit
    sh = (math.sin(gt*80)*10*clamp(1-qq/0.5), 0) if 0 < qq < 0.5 else (0, 0)
    F.cam(lerp(1.15, 1.45, ease(clamp(lt/0.6))), 720, 330, shake=sh)
    yagya_hall(c, F, gt, 0.1)
    c.set_source_rgba(0.6, 0.05, 0.05, 0.25+0.15*clamp(qq/0.3) if qq > 0 else 0.15); c.paint()
    fire_kund(c, F, 300, GY-20, gt*1.6, 1.1)
    father(F, 780, GY, ADULT_S, gt, aura=0.6, col=hx('#FF3A2A'), aR=1.7, eR=0.0, handR='fist', look=(-1, 0), mouth='open', aL=0.3)
    boy(F, 540, GY, BOY_S, gt, aura=0.3, look=(1, -1), mouth='O', eyes='open')
    if qq > 0:
        for j in range(3):
            r = 20+((qq*1.2+j*0.33) % 1)*400
            ring(c, 780, 330, r, 5, hx('#FF5A3A'), 1-((qq*1.2+j*0.33) % 1))
    particles(c, F, gt, 30, hx('#FF7A3A'))
    F.uncam()
    return 0.5 if 0 <= qq < 0.08 else 0.0

def s_silence(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 420), (1.45, 560, 340), (1.2, 760, 340)], push=0.006)
    yagya_hall(c, F, gt, 0.55)
    fire_kund(c, F, 640, GY-20, gt*0.6, 0.9)
    for i, (x, ch) in enumerate(((200, PRIEST1), (1080, PRIEST2))):
        hero(F, ch, x, GY-40, 0.62, dict(seated=True, eyes='open', mouth='O', look=(1 if x < 640 else -1, 0)), aura=0.1, stroke=0.3)
    father(F, 900, GY, ADULT_S, gt, aura=0.2, aR=0.3, look=(-1, 0.6), mouth='flat', eyes='open')
    boy(F, 420, GY, BOY_S, gt, aura=0.35, look=(1, -0.8), mouth='flat')
    if k >= 2:   # the vow: a dark seal forms between them
        a = clamp(q/0.6)
        ring(c, 660, 300, 40+20*math.sin(gt*2), 4, hx('#B04A4A'), 0.7*a); F.glow(660, 300, 80, hx('#B04A4A'), 0.4*a)
    particles(c, F, gt, 12, hx('#FFB060'), a=0.5)
    F.uncam()

def s_reflect(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 340), (1.1, 500, 360), (1.4, 420, 330)])
    bg_night(c, F, gt)
    hills(c, 560, hx('#1E1838'), 50, seed=6)
    ground(c, 600, hx('#1A1430'))
    # crowds: many ahead, many around
    for i in range(9):
        x = ((i*150-gt*14) % 1500)-120; s = 0.4+0.08*(i % 3)
        ch = (PRIEST3, PRIEST1, FATHER, PRIEST2)[i % 4]
        ch.draw(c, x, GY-30-(i % 3)*14, s, dict(bob=breathe(gt, i)), mode='sil', rim=hx('#8A7AC8'), alpha=0.7)
    fog(c, 380, 640, hx('#1A1430'), 0.4)
    boy(F, 420, GY+20, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.4), mouth='smile', aL=0.4, eL=-1.3, aR=0.4, eR=-1.3)
    particles(c, F, gt, 25, hx('#BFD8FF'))
    F.uncam()

def grain_stalk(c, x, y, h, ripe, bend, sway):
    c.save(); c.translate(x, y); c.rotate(bend+sway)
    col = (lerp(0.35, 0.92, ripe), lerp(0.7, 0.75, ripe), lerp(0.3, 0.3, ripe))
    c.move_to(0, 0); c.curve_to(2, -h*0.4, -2, -h*0.7, 0, -h); c.set_source_rgba(*col, 1); c.set_line_width(3); c.stroke()
    for k in range(6):
        yy = -h+k*9
        for sd in (-1, 1):
            c.save(); c.translate(sd*4, yy); c.rotate(sd*0.5); c.scale(0.55, 1)
            c.arc(0, 0, 7, 0, 2*PI); c.restore()
            c.set_source_rgba(*col, 1); c.fill()
    c.restore()

def s_grain(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 420), (1.5, 640, 470), (1.15, 640, 380)])
    sky(c, hx('#3A1E5A'), hx('#F0B060'))
    sun(c, F, 640, 330, 90, gt, g=0.3)
    hills(c, 520, hx('#7A5A6A'), 40, seed=9)
    ground(c, 560, hx('#B08A40'), hx('#6A4A20'))
    # grain cycle: sprout -> ripen -> fall -> sprout again (rows, phase shifted)
    for row in range(3):
        for i in range(26):
            x = -40+i*52+row*18; y = 580+row*40
            ph = (lt*0.22+i*0.02+row*0.1) % 1
            grow = clamp(ph/0.4); ripe = clamp((ph-0.3)/0.3); fall = ease(clamp((ph-0.75)/0.2))
            if ph > 0.95: continue
            grain_stalk(c, x, y, 30+60*grow+row*10, ripe, fall*1.3, math.sin(gt*1.4+i*0.5)*0.06)
    for i, (x, ch) in enumerate(((150, PRIEST3), (1130, FATHER))):
        ch.draw(c, x, GY-50, 0.45, dict(bob=0), mode='sil', rim=GOLD_L, alpha=0.5)
    father(F, 820, GY, ADULT_S*0.9, gt, aura=0.25, look=(-1, 0.3), mouth='flat')
    boy(F, 520, GY, BOY_S, gt, aura=0.45, look=(1, -0.6), aR=1.9, eR=-0.4, handR='palm', mouth='open' if int(gt*4) % 2 else 'smile')
    particles(c, F, gt, 30, hx('#FFE0A0'))
    F.uncam()

def s_journey(F, lt, D, gt, subs):
    c = F.c
    u = clamp(lt/D)
    F.cam(lerp(1.0, 1.15, u), lerp(560, 700, u), 360)
    sky(c, hx('#1A1030'), hx('#6A2A50'))
    stars(c, gt, 0.7)
    F.glow(1100, 470, 260, hx('#FF5A3A'), 0.5)           # distant glow of Yamaloka
    yama_gate(c, F, 1100, 560, 0.28, gt)
    peaks(c, 590, hx('#1A0A16'), seed=11, n=12, hmin=50, hmax=140)
    ground(c, 600, hx('#2A1428'))
    # winding path to the gate
    c.move_to(-200, 720); c.curve_to(300, 640, 700, 660, 1100, 580); c.set_source_rgba(*hx('#3A2030')); c.set_line_width(46); c.stroke()
    x = lerp(160, 560, u)
    wk = math.sin(gt*5)
    boy(F, x, GY+10, BOY_S*0.9, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.2), mouth='flat', lL=wk*0.35, lR=-wk*0.35, aL=-wk*0.3+0.2, aR=wk*0.3+0.2)
    fog(c, 420, 720, hx('#2A1020'), 0.5)
    particles(c, F, gt, 20, hx('#FF9A7A'), a=0.5)
    F.uncam()

def s_journey2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.35, 640, 340), (1.2, 560, 360), (1.45, 640, 320)])
    sky(c, hx('#1A1030'), hx('#5A2448'))
    stars(c, gt, 0.7)
    moon(c, F, 1050, 140, 55, hx('#D8CCAA'))
    for i in range(4):   # dead trees passing (parallax)
        x = ((i*380-gt*40) % 1700)-200
        c.save(); c.translate(x, GY-10); c.set_source_rgba(*hx('#1A0E18')); c.set_line_width(14)
        c.move_to(0, 0); c.line_to(0, -200); c.stroke(); c.set_line_width(7)
        c.move_to(0, -120); c.line_to(-50, -170); c.move_to(0, -150); c.line_to(40, -210); c.stroke(); c.restore()
    ground(c, 600, hx('#2A1428'))
    wk = math.sin(gt*5)
    boy(F, 640, GY, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), look=(1, -0.2), mouth='flat', lL=wk*0.35, lR=-wk*0.35, aL=-wk*0.3+0.2, aR=wk*0.3+0.2)
    F.glow(640, GY-BOY_S*240, 50+10*math.sin(gt*3), GOLD_L, 0.7)    # truth and faith: inner light
    fog(c, 450, 720, hx('#2A1020'), 0.45)
    particles(c, F, gt, 25, hx('#FFE8A0'), a=0.6)
    F.uncam()

def s_door(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(0.95, 640, 330), (1.2, 640, 300), (1.0, 640, 360), (1.35, 640, 380)])
    bg_yamaloka(c, F, gt)
    yama_gate(c, F, 640, GY, 1.05, gt, open_=0.0)
    for x in (330, 950):    # stone guardians (empty, silent)
        hero(F, ATT1, x, GY, 0.75, dict(GUARD_POSE if False else dict(aR=0.5, eR=-1.2, handR='grip', holdR=staff), eyes='closed'), aura=0.0, stroke=0.2, alpha=0.9)
    boy(F, 640, GY+30, BOY_S*0.9, gt, aura=0.55, col=hx('#FFE8A0'), look=(0, -1), mouth='flat')
    fog(c, 500, 720, hx('#3A0E1A'), 0.35)
    particles(c, F, gt, 25, hx('#FF9A5A'))
    F.uncam()

def s_wait(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.1+lt*0.01, 640, 350)
    # three nights pass: the moon crosses the sky three times
    n = 3; u = clamp((lt-0.3)/(D-0.8))*n
    night = min(n-1, int(u)); ph = u-night
    sky(c, hx('#0A0612'), hx('#4A1428'))
    stars(c, gt, 0.8)
    mx = lerp(80, 1200, ph); my = 260-math.sin(ph*PI)*170
    moon(c, F, mx, my, 50, hx('#E0D4B4'))
    peaks(c, 600, hx('#22101A'), seed=3, n=10, hmin=90, hmax=200)
    ground(c, 600, hx('#22101A'), hx('#0A0408'))
    yama_gate(c, F, 640, GY, 0.95, gt)
    boy(F, 640, GY+40, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05,
        handL='palm', handR='palm', eyes='closed' if ph > 0.45 and ph < 0.7 else 'open', mouth='flat')
    for i in range(3):   # three night lamps lit one by one (count without words)
        if i <= night:
            diya(c, F, 520+i*120, GY+70, gt, 0.6)
    fog(c, 520, 720, hx('#3A0E1A'), 0.3)
    particles(c, F, gt, 15, hx('#FFD0A0'), a=0.5)
    F.uncam()

def s_yama_arrive(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 860, 330), (1.25, 560, 350), (1.4, 700, 330)])
    bg_yamaloka(c, F, gt, 0.8)
    yama_gate(c, F, 640, GY-10, 0.9, gt, open_=clamp(lt/1.5))
    a = ease(clamp(lt/1.2))
    for i, x in enumerate((1000, 1140)):
        hero(F, ATT2, x, GY, 0.68, dict(aR=0.5, eR=-1.2, handR='grip', holdR=staff, look=(-1, 0), mouth='open' if k >= 1 and int(gt*4+i) % 2 else 'flat'), aura=0.1, stroke=0.3, alpha=a)
    yama(F, lerp(1300, 880, a), GY, 1.0, gt, aura=0.5, col=hx('#FF5A3A'), look=(-1, 0.3), mouth='flat' if k < 3 else 'O')
    boy(F, 420, GY+20, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', look=(1, 0))
    if k >= 1:   # "a guest is like fire": the boy is outlined in flame-gold
        F.glow(420, GY-120, 140, hx('#FFB040'), 0.45*clamp(q/0.5))
    particles(c, F, gt, 25, hx('#FF9A5A'))
    F.uncam()

def s_yama_bow(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.35, 800, 330), (1.3, 520, 340), (1.1, 640, 330), (1.2, 640, 300)])
    bg_yamaloka(c, F, gt, 0.6)
    yama_gate(c, F, 640, GY-10, 0.9, gt, open_=1.0)
    yama(F, 820, GY, 1.0, gt, aura=0.55, col=hx('#FFB060'), look=(-1, 0.3), mouth='smile',
         aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', holdL=None, holdR=None)
    boy(F, 460, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.6), mouth='O' if k < 2 else 'smile')
    tb = sub_t(subs, max(1, len(subs)-2), D*0.6)
    if lt > tb:
        u = lt-tb
        three_orbs(c, F, gt, 640, 170, tuple(clamp((u-i*0.35)/0.35) for i in range(3)), 120, 22)
    particles(c, F, gt, 25, GOLD_L)
    F.uncam()

def s_boon1(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.4, 480, 330), (1.25, 640, 330), (1.3, 760, 340), (1.1, 640, 330)])
    bg_yamaloka(c, F, gt, 0.5)
    yama(F, 880, GY, 1.0, gt, aura=0.5, col=hx('#FFB060'), look=(-1, 0.3), mouth='smile')
    boy(F, 420, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.6), mouth='open' if int(gt*4) % 2 else 'smile',
        aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')
    three_orbs(c, F, gt, 640, 150, (1, 0.35, 0.35), 110, 20, active=0)
    def inner(cc):
        warm = clamp((lt-sub_t(subs, 2, D*0.4))/0.8)
        cc.set_source_rgba(lerp(0.35, 0.95, warm), lerp(0.12, 0.8, warm), lerp(0.15, 0.55, warm), 1); cc.paint()
        FATHER.draw(cc, 0, 110, 0.32, dict(aR=lerp(1.6, 2.3, warm), eR=0.0, handR='fist' if warm < 0.5 else 'palm', mouth='flat' if warm < 0.5 else 'smile'))
    thought(c, F, 640, 330, 88, clamp((lt-0.6)/0.4), inner)
    particles(c, F, gt, 20, GOLD_L)
    F.uncam()

def s_boon1b(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.4, 560, 320), (1.1, 640, 360), (1.5, 640, 330), (1.2, 640, 360)], push=0.008)
    bg_yamaloka(c, F, gt, 0.4)
    YAMA.draw(c, 900, GY, 1.15, dict(YAMA_POSE), mode='sil', rim=hx('#FF6A3A'))
    eyes_glow(c, F, 900, GY, 1.15, hx('#FF5A3A'), 0.8)
    boy(F, 560, GY+10, BOY_S, gt, aura=0.7, col=hx('#FFE8A0'), look=(1, -0.6), mouth='smile', aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')
    F.glow(560, GY-BOY_S*240, 70, GOLD_L, 0.6)
    if k >= 2:   # memory of the angry father
        def inner(cc):
            cc.set_source_rgba(*hx('#5A1A1A')); cc.paint()
            FATHER.draw(cc, 0, 110, 0.32, dict(aR=1.7, eR=0.0, handR='fist', mouth='open'))
        thought(c, F, 380, 260, 80, clamp(q/0.4), inner)
    particles(c, F, gt, 15, GOLD_L)
    F.uncam()

def s_boon1c(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.1, 640, 360), (1.2, 640, 360), (1.0, 640, 360), (1.3, 640, 340)])
    t1 = sub_t(subs, 1, D*0.3)
    if lt < t1:
        bg_yamaloka(c, F, gt, 0.6)
        yama(F, 820, GY, 1.0, gt, aura=0.6, col=hx('#FFD080'), aR=2.3, eR=0.1, handR='palm', holdR=None, look=(-1, 0.3), mouth='smile')
        boy(F, 460, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.6), mouth='smile')
        three_orbs(c, F, gt, 640, 150, (1, 0.35, 0.35), 110, 20, active=0)
        for j in range(3): ring(c, 640-110, 150, 20+((lt*1.2+j*0.33) % 1)*120, 3, GOLD_L, 1-((lt*1.2+j*0.33) % 1))
    else:   # vision: the father at peace in the ashram, sleeping peacefully under the moon
        bg_night(c, F, gt, 900, 140, '#141030', '#3A2A60')
        hills(c, 560, hx('#2A3A4A'), 50, seed=1)
        ground(c, 600, hx('#2A4A3A'))
        hut(c, 980, 612, 1.0); tree(c, 140, 615, 1.1, 0, hx('#1E4A30'))
        u = lt-t1
        father(F, 600, GY, ADULT_S, gt, aura=0.5, col=hx('#FFE0A0'), eyes='calm' if u < 2.5 else 'closed', mouth='smile', aR=1.2 if u < 2.5 else 0.3, eR=-1.8 if u < 2.5 else 0.1, handR='palm', look=(1, 0))
        F.glow(600, GY-ADULT_S*240, 120, GOLD_L, 0.35)
        particles(c, F, gt, 20, hx('#DDE8FF'), a=0.5)
    particles(c, F, gt, 15, GOLD_L)
    F.uncam()

def s_heaven(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 640, 320), (1.3, 400, 360), (1.3, 880, 360), (1.1, 640, 330)])
    bg_heaven(c, F, gt)
    for i, (x, ch, po) in enumerate(((300, DEVA1, NAMASTE), (450, APS1, dict(aR=2.3, handR='palm')), (830, DEVA2, dict(aR=2.3, handR='palm')), (980, APS2, NAMASTE))):
        hero(F, ch, x, 600, 0.6, dict(po, eyes='open', mouth='smile', bob=breathe(gt, i)), aura=0.3, stroke=0.4)
    lotus(c, 640, 610, 1.2)
    petals(c, F, gt, 25, seed=4, a=0.7)
    # inset: the boy asking, bottom-left medallion
    medallion(c, F, 150, 150, 90, None, lambda cc: (cc.set_source_rgba(*hx('#3A0E20')), cc.paint(), NACH.draw(cc, 0, 120, 0.3, dict(aR=2.2, handR='palm', mouth='open' if int(gt*4) % 2 else 'smile'))), a=clamp(lt/0.4), sc=back(clamp(lt/0.5)))
    particles(c, F, gt, 30, hx('#FFF2C0'))
    F.uncam()

def s_heaven2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.1, 640, 360), (1.35, 640, 330), (1.2, 520, 350)])
    bg_yamaloka(c, F, gt, 0.6)
    F.glow(640, 200, 300, hx('#FFC060'), 0.4)
    cloud(c, 640, 150, 1.3, hx('#FFE6C0'), 0.5)       # heaven above, beyond reach
    yama(F, 860, GY, 1.0, gt, aura=0.45, col=hx('#FFB060'), look=(-1, 0.3), mouth='smile')
    boy(F, 440, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.6), mouth='open' if int(gt*4) % 2 else 'smile',
        aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')
    three_orbs(c, F, gt, 640, 330, (0.4, 1, 0.35), 110, 20, active=1)
    particles(c, F, gt, 20, GOLD_L)
    F.uncam()

def altar(c, F, x, y, n, gt, lit=0.0):
    """fire altar of bricks: n bricks placed so far (layered, falcon-like spread)"""
    rows = [10, 9, 8, 6, 4]
    k = 0
    for r, cnt in enumerate(rows):
        for i in range(cnt):
            if k >= n: break
            bx = x+(i-(cnt-1)/2)*34; by = y-r*16
            rrect(c, bx-16, by-14, 32, 14, 2); fill_stroke(c, hx('#B5532A') if (i+r) % 2 else hx('#C8683A'), 2)
            k += 1
    if lit > 0:
        fire_kund(c, F, x, y-80, gt, 0.9*lit) if False else None
        for j, (dx, h, col) in enumerate(((-30, 90, '#F05A1A'), (25, 110, '#F7A21B'), (0, 150, '#FFD23A'))):
            f = (1+0.12*math.sin(gt*9+j*2))*lit
            c.save(); c.translate(x+dx, y-74); c.scale(1, f)
            c.move_to(-30, 0); c.curve_to(-34, -h*0.5, -6, -h*0.7, 0, -h); c.curve_to(6, -h*0.7, 34, -h*0.5, 30, 0); c.close_path()
            c.set_source_rgba(*hx(col)); c.fill(); c.restore()
        F.glow(x, y-140, 260, hx('#FFA030'), 0.8*lit)

def s_fire(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.4, 640, 420), (1.3, 640, 400), (1.25, 420, 350), (1.1, 640, 360)])
    bg_yamaloka(c, F, gt, 0.7)
    yama(F, 900, GY, 1.0, gt, aura=0.5, col=hx('#FFB060'), aR=2.0, eR=-0.4, handR='palm', holdR=None, look=(-1, 0.5), mouth='open' if int(gt*3) % 2 else 'smile')
    n = int(clamp((lt-0.5)/(D*0.65))*37)
    altar(c, F, 640, GY-10, n, gt, clamp((lt-D*0.75)/0.8))
    boy(F, 380, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, 0.3),
        mouth='open' if (lt > D*0.7 and int(gt*5) % 2) else 'smile', aR=1.4 if lt > D*0.7 else 0.3, eR=-0.8, handR='palm')
    particles(c, F, gt, 25, hx('#FFB060'))
    F.uncam()

def chain(c, F, x, y, r, gt, a=1.0):
    cols = ('#E8B04C', '#C8202E', '#2FA05A', '#2F7FBF', '#8E3FB0', '#F08A24')
    for k in range(18):
        ang = 0.1*PI+k*(0.8*PI/17)
        px = x+math.cos(ang)*r; py = y+math.sin(ang)*r*1.2
        c.arc(px, py, 9, 0, 2*PI); fill_stroke(c, hx(cols[k % 6], a), 2.5)
    F.glow(x, y+r*0.6, r*1.6, GOLD_L, 0.6*a)

def s_fire2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.3, 640, 330), (1.4, 640, 380), (1.35, 460, 330), (1.1, 640, 360)])
    bg_yamaloka(c, F, gt, 0.9)
    altar(c, F, 640, GY-10, 37, gt, 1.0)
    yama(F, 920, GY, 1.0, gt, aura=0.6, col=hx('#FFD080'), aR=2.3, eR=0.1, handR='palm', holdR=None, look=(-1, 0.3), mouth='smile')
    boy(F, 380, GY+10, BOY_S, gt, aura=0.65, col=hx('#FFE8A0'), look=(1, -0.6), mouth='O' if lt < D*0.4 else 'smile')
    tc = sub_t(subs, max(1, len(subs)-1), D*0.7)
    if lt > tc:   # the many-coloured chain floats down onto the boy
        u = ease(clamp((lt-tc)/1.4))
        chain(c, F, 380, lerp(120, GY-BOY_S*300, u), 36, gt, clamp((lt-tc)/0.4))
    for j in range(3):
        rr = ((lt*0.8+j*0.33) % 1)
        ring(c, 640, GY-150, 40+rr*300, 4, GOLD_L, (1-rr)*0.6)
    particles(c, F, gt, 35, hx('#FFC060'))
    F.uncam()

def s_boon3(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 250), (1.2, 640, 340)])
    bg_cosmic(c, F, gt)
    three_orbs(c, F, gt, 640, 180, (0.4, 0.4, 1), 140, 24, active=2)
    for i in range(7):   # every human heart: rows of silhouettes with tiny questions
        x = 100+i*180
        PRIEST3.draw(c, x, GY+30, 0.45, dict(bob=breathe(gt, i)*0.5, look=(0, -1)), mode='sil', rim=hx('#9A8AE0'), alpha=0.75)
        if k >= 1: qmark(c, x, GY-200+math.sin(gt*2+i)*6, 0.55, clamp((q-i*0.12)/0.3))
    boy(F, 640, GY, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), look=(0, -1), mouth='flat')
    particles(c, F, gt, 25, hx('#BFAEFF'))
    F.uncam()

def s_boon3b(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.2, 420, 360), (1.2, 860, 360), (1.3, 560, 330), (1.1, 640, 330)])
    bg_cosmic(c, F, gt)
    # left: a soul-light rising from a body ("he is"); right: nothing ("he is not")
    PRIEST3.draw(c, 300, GY, 0.55, dict(tilt=1.4, eyes='closed'), mode='sil', rim=hx('#8A7AC8'))
    u = (lt*0.4) % 1
    orb(c, F, 300, lerp(GY-60, 160, u), 12, gt, hx('#CFE0FF'), math.sin(u*PI))
    PRIEST3.draw(c, 980, GY, 0.55, dict(tilt=1.4, eyes='closed'), mode='sil', rim=hx('#5A4A78'))
    c.set_source_rgba(0, 0, 0, 0.35); c.arc(980, 380, 120, 0, 2*PI); c.fill()
    yama(F, 1100, GY, 0.95, gt, aura=0.4, col=hx('#9A7AE0'), look=(-1, 0.3), mouth='flat') if k >= 3 else None
    boy(F, 640, GY+10, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), look=(1 if k >= 3 else 0, -0.8), aR=2.2 if k >= 3 else 0.3, eR=0.0, handR='palm',
        mouth='open' if int(gt*4) % 2 else 'flat')
    three_orbs(c, F, gt, 640, 120, (0.35, 0.35, 1), 120, 18, active=2)
    particles(c, F, gt, 25, hx('#BFAEFF'))
    F.uncam()

def s_refuse_y(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.1, 760, 330), (1.0, 640, 360), (1.3, 640, 250), (1.2, 820, 330), (1.1, 640, 360)])
    bg_yamaloka(c, F, gt, 0.5)
    if k in (1, 2):   # gods of old, in doubt
        for i, (x, ch) in enumerate(((420, DEVA1), (560, DEVA2), (700, DEVA3))):
            hero(F, ch, x, 330, 0.42, dict(look=(0, -1), mouth='O', bob=breathe(gt, i)), aura=0.2, stroke=0.3, alpha=0.85)
            qmark(c, x+20, 120+math.sin(gt*3+i)*6, 0.7, clamp(q/0.3))
        cloud(c, 560, 350, 1.6, hx('#5A3A70'), 0.7)
    yama(F, 900, GY, 1.05, gt, aura=0.45, col=hx('#C04040'), look=(-1, 0.4), mouth='flat', aR=1.0 if k >= 3 else 0.5, eR=-0.8, handR='palm' if k >= 3 else 'grip', holdR=None if k >= 3 else gada)
    boy(F, 400, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.6), mouth='flat')
    particles(c, F, gt, 20, hx('#FF9A5A'))
    F.uncam()

def s_firm(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.25, 480, 330), (1.05, 640, 360), (1.35, 480, 320), (1.15, 640, 350)])
    bg_yamaloka(c, F, gt, 0.5)
    yama(F, 880, GY, 1.0, gt, aura=0.45, col=hx('#C06040'), look=(-1, 0.4), mouth='flat' if k < 3 else 'O')
    boy(F, 450, GY+10, BOY_S+0.04, gt, aura=0.75, col=hx('#FFE8A0'), look=(1, -0.5), mouth='open' if int(gt*4) % 2 else 'smile',
        aR=1.9, eR=-0.6, handR='palm', aL=0.3)
    F.glow(450, GY-(BOY_S+0.04)*240, 60, GOLD_L, 0.6)
    for j in range(2):
        ring(c, 450, GY-150, 60+((lt*0.6+j*0.5) % 1)*160, 3, GOLD_L, 0.5*(1-((lt*0.6+j*0.5) % 1)))
    particles(c, F, gt, 20, GOLD_L)
    F.uncam()

def treasure_room(c, F, gt):
    sky(c, hx('#2A0E30'), hx('#7A2A3A'))
    F.glow(640, 380, 700, GOLD, 0.25)
    for x in (80, 1200):
        rrect(c, x-24, 40, 48, 640, 10); fill_stroke(c, hx('#5A1A3A'), 4)
        c.set_source_rgba(*GOLD); c.rectangle(x-24, 70, 48, 12); c.fill()
    ground(c, 610, hx('#3A1428'))

def s_tempt1(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.25, 900, 380), (1.25, 640, 380), (1.3, 400, 380), (1.1, 640, 360)])
    treasure_room(c, F, gt)
    t2 = sub_t(subs, 1, D*0.3)
    # sons and grandsons: a long line of descendants
    for i in range(6):
        a = clamp((lt-t2-i*0.2)/0.4) if k <= 2 else 0.35
        if a > 0:
            hero(F, (DEVA1, DEVA2, DEVA3)[i % 3], 260+i*150, 420, 0.4-i*0.02, dict(NAMASTE, bob=breathe(gt, i)), aura=0.15, stroke=0.2, alpha=a)
    if k >= 2:
        u = lt-sub_t(subs, 2, D*0.6)
        for i in range(3): cow(c, 1300-u*40+i*120, GY-20, 0.45, gt, old=False, walk=u*0.6+i*0.3, flip=True)
        elephant(c, 260, 620, 0.6, gt, a=clamp((u-0.4)/0.5))
        gold_pile(c, F, 640, 660, 0.9, gt, clamp((u-0.8)/0.5))
        horse(c, 1000, 640, 0.6, gt, 0.4, a=clamp((u-1.2)/0.5))
    yama(F, 1100, GY, 0.95, gt, aura=0.4, col=hx('#FFB060'), aR=2.0, eR=0.1, handR='palm', holdR=None, look=(-1, 0), mouth='smile')
    boy(F, 140, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.2), mouth='flat')
    particles(c, F, gt, 30)
    F.uncam()

def s_tempt2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 640, 330), (1.3, 760, 360), (1.15, 520, 360)])
    sky(c, hx('#3A1E5A'), hx('#F0A060'))
    sun(c, F, 640, 280, 80, gt, g=0.25)
    peaks(c, 500, hx('#6A4A7A'), seed=2, n=8, hmin=60, hmax=150, snow=hx('#F4E6F0'))
    hills(c, 540, hx('#4E7A4A'), 40, seed=12)
    ground(c, 580, hx('#6A9A50'), hx('#3A6A30'))
    # a whole kingdom: palace city with domes
    c.save(); c.translate(640, 560); s = lerp(0.7, 1.0, ease(clamp(lt/2)))
    c.scale(s, s)
    for dx, w, h in ((-300, 60, 120), (-200, 80, 180), (-80, 100, 240), (60, 120, 300), (200, 90, 200), (320, 60, 130)):
        c.rectangle(dx-w/2, -h, w, h); fill_stroke(c, hx('#7A3AA0'), 3)
        meander(c, dx-w/2, -h, w, 14, GOLD)
        onion_dome(c, dx, -h, w*1.05, w*0.9, GOLD)
        for wy in range(-h+40, -20, 50):
            c.arc(dx, wy, 8, 0, 2*PI); c.set_source_rgba(*hx('#FFC060')); c.fill()
    c.restore()
    F.glow(640, 420, 300, hx('#FFB040'), 0.3)
    if k >= 1:   # long life: many suns and moons turning over the boy
        u = (lt*0.5) % 1
        c.arc(640+math.cos(u*2*PI)*520, 380+math.sin(u*2*PI)*300, 24, 0, 2*PI); c.set_source_rgba(1, 0.85, 0.4, 0.9); c.fill()
    yama(F, 1080, GY, 0.95, gt, aura=0.4, col=hx('#FFB060'), aR=2.2, eR=0.2, handR='palm', holdR=None, look=(-1, 0), mouth='smile')
    boy(F, 220, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.3), mouth='flat')
    particles(c, F, gt, 25)
    F.uncam()

def apsara_chariot(c, F, x, y, s, gt, ch, pose):
    c.save(); c.translate(x, y); c.scale(s, s)
    for m in ('border', 'fill'): chariot(P(c, m), F, gt, flag=False)
    c.restore()
    hero(F, ch, x+10*s, y-150*s, 0.75*s, pose, col=hx('#FF9AD0'), aura=0.35, stroke=0.6, clip_y=y-170*s)

def veena(p, side):
    p.part(lambda cc: rrect(cc, -5, -160, 10, 220, 4), hx('#8A4A20'), lw=2.5)
    p.part(lambda cc: cc.arc(0, 60, 26, 0, 2*PI), hx('#B07A44'), lw=2.5)
    p.part(lambda cc: cc.arc(0, -150, 20, 0, 2*PI), hx('#B07A44'), lw=2.5)

def s_tempt3(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.25, 640, 330), (1.3, 400, 360), (1.3, 880, 360), (1.2, 520, 350)])
    sky(c, hx('#4A1A5A'), hx('#F08AB0'))
    F.glow(640, 300, 600, hx('#FFC0E0'), 0.35)
    for k2 in range(4): cloud(c, ((k2*360+gt*14) % 1700)-200, 140+(k2 % 2)*60, 1.2, hx('#FFD0E8'), 0.8)
    ground(c, 610, hx('#5A2A4A'))
    for i, (ch, x) in enumerate(((APS1, 300), (APS2, 640), (APS3, 980))):
        dy = math.sin(gt*1.2+i)*8
        apsara_chariot(c, F, x, 600+dy, 0.55, gt, ch, dict(aL=1.0, eL=-1.6, handL='grip', holdL=veena, aR=0.9, eR=-1.8, handR='palm', eyes='open', mouth='smile', bob=breathe(gt, i)))
    petals(c, F, gt, 30, seed=7, a=0.8)
    if k >= 3:   # "but do not ask about death": shadow falls
        a = clamp(q/0.6)
        c.set_source_rgba(0.1, 0.02, 0.08, 0.45*a); c.paint()
        YAMA.draw(c, 1150, GY, 1.0, dict(YAMA_POSE, aR=1.6, eR=0.0, handR='palm', holdR=None), mode='sil', rim=hx('#FF6A3A'), alpha=a)
        eyes_glow(c, F, 1150, GY, 1.0, hx('#FF5A3A'), a)
    boy(F, 120, GY+10, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1, -0.2), mouth='flat')
    particles(c, F, gt, 25, hx('#FFD0E8'))
    F.uncam()

def s_boy_refuse(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.1, 640, 360), (1.35, 420, 330), (1.2, 760, 380), (1.3, 640, 340), (1.1, 640, 360)])
    treasure_room(c, F, gt)
    fade = clamp((lt-sub_t(subs, 1, D*0.3))/max(1, D*0.5))       # treasures turn grey and crumble
    for i, (x, s) in enumerate(((620, 0.8), (800, 1.0), (980, 0.75))):
        gold_pile(c, F, x, 660, s, gt, 1-fade*0.6, grey=fade)
    horse(c, 760, 560, 0.55, gt, 0.0, col=tuple(lerp(a, 0.5, fade) for a in (0.96, 0.94, 0.9))+(1,), a=1-fade*0.7)
    for i in range(int(fade*30)):     # dust
        r = np.random.default_rng(i); x = 600+r.random()*420; y = 640-((lt*30+r.random()*200) % 200)
        c.arc(x, y, 2, 0, 2*PI); c.set_source_rgba(0.6, 0.6, 0.6, 0.5); c.fill()
    boy(F, 360, GY+10, BOY_S+0.03, gt, aura=0.65, col=hx('#FFE8A0'), look=(1, -0.2), mouth='open' if int(gt*4) % 2 else 'smile',
        aR=1.6, eR=0.2, handR='palm', aL=0.3)
    yama(F, 1150, GY, 0.9, gt, aura=0.35, col=hx('#FFB060'), look=(-1, 0), mouth='O' if k >= 3 else 'flat')
    particles(c, F, gt, 20)
    F.uncam()

def s_boy_refuse2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.2, 560, 340), (1.05, 640, 360), (1.4, 520, 320)])
    bg_yamaloka(c, F, gt, 0.5)
    gold_pile(c, F, 260, 660, 0.7, gt, 0.6, grey=0.9)
    yama(F, 900, GY, 1.0, gt, aura=0.45, col=hx('#FFB060'), look=(-1, 0.4), mouth='flat')
    boy(F, 520, GY+10, BOY_S+0.03, gt, aura=0.7, col=hx('#FFE8A0'), look=(1, -0.5), mouth='open' if int(gt*4) % 2 else 'smile',
        aR=2.0, eR=-0.3, handR='palm', aL=0.3)
    if k >= 2:
        orb(c, F, 640, 200, 26, gt, hx('#FFF2B0'), clamp(q/0.4))   # the one secret he wants
    particles(c, F, gt, 20, GOLD_L)
    F.uncam()

def s_boy_refuse3(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.25, 640, 300), (1.3, 480, 340)])
    bg_heaven(c, F, gt)
    c.set_source_rgba(0.2, 0.1, 0.3, 0.35); c.paint()
    for i, (x, ch) in enumerate(((420, DEVA1), (860, DEVA2))):
        hero(F, ch, x, 560, 0.55, dict(NAMASTE, eyes='calm', mouth='smile', bob=breathe(gt, i)), aura=0.5, stroke=0.5)
    # fleeting joys: bubbles that pop
    for i in range(8):
        ph = (lt*0.35+i/8) % 1
        x = 200+i*130; y = 600-ph*400
        r = 14+ph*14
        if ph < 0.85:
            c.arc(x, y, r, 0, 2*PI); c.set_source_rgba(1, 0.75, 0.9, 0.5*(1-ph)); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.7*(1-ph)); c.set_line_width(2); c.stroke()
        else:
            ring(c, x, y, r*1.4, 2, WHITE, (1-ph)*4)
    boy(F, 640, GY+10, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), look=(0, -1), mouth='flat')
    particles(c, F, gt, 20, hx('#FFF2C0'))
    F.uncam()

def s_pass(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.3, 860, 320), (1.0, 640, 360), (1.2, 640, 330), (1.05, 640, 340)])
    sky(c, hx('#3A1228'), hx('#E07A3A'))
    F.glow(640, 300, 700, GOLD, 0.35*clamp(lt/2))
    peaks(c, 580, hx('#4A1E2A'), seed=3, n=10, hmin=100, hmax=200)
    ground(c, 600, hx('#3A1820'))
    yama(F, 860, GY, 1.05, gt, aura=0.7, col=GOLD_L, aR=2.2, eR=0.2, handR='palm', holdR=None, look=(-1, 0.3), mouth='smile')
    boy(F, 460, GY+10, BOY_S, gt, aura=0.7, col=hx('#FFE8A0'), look=(1, -0.6), mouth='smile', aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')
    if lt > sub_t(subs, 2, D*0.7):
        u = lt-sub_t(subs, 2, D*0.7)
        for j in range(3): ring(c, 460, GY-160, 30+((u*0.9+j*0.33) % 1)*300, 5, GOLD_L, 1-((u*0.9+j*0.33) % 1))
        petals(c, F, gt, 25, seed=3, a=clamp(u/0.5))
    particles(c, F, gt, 30)
    F.uncam()

def fork_paths(c, F, gt, glow_l=1.0, glow_r=1.0, dark_l=0.0):
    sky(c, hx('#1E1A4A'), hx('#F0A060'))
    # right: steep path up to a bright peak (the good)
    F.glow(1050, 120, 260, hx('#FFF2B0'), 0.6*glow_r)
    c.move_to(640, 800); c.line_to(900, 400); c.line_to(1050, 130); c.line_to(1500, 800); c.close_path(); c.set_source_rgba(*hx('#5A4A7A')); c.fill()
    c.move_to(1050, 130); c.line_to(1200, 330); c.line_to(1500, 800); c.line_to(1100, 800); c.close_path(); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
    c.move_to(640, 700); c.curve_to(760, 560, 900, 420, 1050, 150); c.set_source_rgba(*hx('#E8D0A0')); c.set_line_width(18); c.stroke()
    orb(c, F, 1050, 120, 16, gt, hx('#FFF2B0'), glow_r)
    # left: easy flower-lined road downhill into glitter and fog (the pleasant)
    ground(c, 560, hx('#4E7A4A'), hx('#2A4A2A'))
    c.move_to(640, 720); c.curve_to(500, 640, 300, 600, -100, 590); c.set_source_rgba(*hx('#E8C080')); c.set_line_width(60); c.stroke()
    for i in range(12):
        x = 520-i*55; y = 640-i*5
        for sd in (-1, 1):
            c.arc(x, y+sd*38, 7, 0, 2*PI); c.set_source_rgba(*hx(('#FF6AA0', '#FFD23A', '#FF8A3A')[i % 3])); c.fill()
    for i in range(5):
        gold_pile(c, F, 120+i*70, 600, 0.25, gt, glow_l)
    if dark_l > 0:
        fog(c, 380, 720, hx('#1A1030'), 0.6*dark_l)
    # restore right mountain over the ground
    c.move_to(860, 470); c.line_to(1050, 130); c.line_to(1400, 720); c.line_to(860, 720); c.close_path(); c.set_source_rgba(*hx('#5A4A7A')); c.fill()
    c.move_to(1050, 130); c.line_to(1200, 330); c.line_to(1400, 720); c.line_to(1100, 720); c.close_path(); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
    c.move_to(700, 680); c.curve_to(820, 560, 930, 420, 1050, 150); c.set_source_rgba(*hx('#E8D0A0')); c.set_line_width(16); c.stroke()

def s_paths(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 940, 300), (1.0, 640, 360), (1.3, 340, 520), (1.05, 640, 360)])
    fork_paths(c, F, gt)
    YAMA.draw(c, 200, 420, 0.5, dict(YAMA_POSE), mode='sil', rim=hx('#FF8A4A'), alpha=0.6) if False else None
    boy(F, 660, GY+30, BOY_S, gt, aura=0.5, col=hx('#FFE8A0'), look=(1 if k in (1, 2) else -1, -0.5), mouth='flat')
    particles(c, F, gt, 30)
    F.uncam()

def s_paths2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.25, 920, 330), (1.25, 340, 480), (1.05, 640, 360)])
    fork_paths(c, F, gt, dark_l=clamp((lt-sub_t(subs, 2, D*0.6))/1.0))
    # two travellers: one climbs toward the light, one wanders off down the easy road
    u = clamp(lt/D)
    PRIEST3.draw(c, lerp(760, 960, u), lerp(580, 360, u), lerp(0.4, 0.3, u), dict(lL=math.sin(gt*5)*0.3, lR=-math.sin(gt*5)*0.3), mode='sil', rim=GOLD_L)
    PRIEST1.draw(c, lerp(520, 160, u), lerp(660, 610, u), 0.42, dict(lL=math.sin(gt*5)*0.3, lR=-math.sin(gt*5)*0.3), mode='sil', rim=hx('#FF7AA0'))
    orb(c, F, lerp(760, 960, u), lerp(580, 360, u)-0.4*400, 6, gt, hx('#FFF2B0'), 0.8)
    particles(c, F, gt, 25)
    F.uncam()

def s_paths3(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 500, 420), (1.25, 860, 330), (1.1, 760, 340)])
    fork_paths(c, F, gt, glow_l=0.5, dark_l=0.6)
    u = ease(clamp((lt-sub_t(subs, 2, D*0.55))/max(1, D*0.4)))
    x = lerp(660, 900, u); y = lerp(GY+30, 470, u)
    wk = math.sin(gt*5)*(1 if 0 < u < 1 else 0)
    boy(F, x, y, BOY_S*lerp(1, 0.7, u), gt, aura=0.6, col=hx('#FFE8A0'), look=(1, -0.6), mouth='smile', lL=wk*0.3, lR=-wk*0.3)
    if u >= 1:
        petals(c, F, gt, 20, seed=2, a=0.8)
    particles(c, F, gt, 30)
    F.uncam()

def s_paths4(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.3, 640, 400), (1.15, 560, 380)])
    sky(c, hx('#0A0612'), hx('#2A1430'))
    fog(c, 100, 720, hx('#1A1030'), 0.5)
    ground(c, 600, hx('#1A1020'))
    # the blind leading the blind, walking in a circle
    for i in range(5):
        ang = gt*0.35+i*2*PI/5
        x = 640+math.cos(ang)*300; y = GY-10+math.sin(ang)*40
        wk = math.sin(gt*4+i)
        ch = (PRIEST3, PRIEST1, PRIEST2)[i % 3]
        hero(F, ch, x, y, 0.5+0.06*math.sin(ang), dict(eyes='closed', aR=1.5, eR=-0.2, handR='palm', lL=wk*0.3, lR=-wk*0.3, mouth='flat', look=(math.cos(ang+PI/2), 0)), aura=0.05, stroke=0.2)
    c.set_source_rgba(0.6, 0.55, 0.8, 0.4); c.set_line_width(2); c.save(); c.translate(640, GY+5); c.scale(1, 0.13); c.arc(0, 0, 300, 0, 2*PI); c.restore(); c.stroke()
    particles(c, F, gt, 15, hx('#8A7AC8'), a=0.4)
    F.uncam()

def s_secret(F, lt, D, gt, subs):
    c = F.c
    z = lerp(1.0, 1.3, ease(clamp(lt/D)))
    F.cam(z, 640, 330)
    bg_cosmic(c, F, gt)
    u = ease(clamp((lt-0.4)/1.5))
    for j in range(4):
        rr = ((lt*0.5+j*0.25) % 1)
        ring(c, 640, 300, 30+rr*500, 4, GOLD_L, (1-rr)*0.6*u)
    orb(c, F, 640, 300, 30*u+1, gt, hx('#FFF2B0'), u)
    yama(F, 880, GY, 1.0, gt, aura=0.6, col=hx('#FFD080'), aR=2.4, eR=0.2, handR='palm', holdR=None, look=(-1, -0.3), mouth='smile')
    boy(F, 420, GY+10, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', look=(1, -1))
    particles(c, F, gt, 30, hx('#FFF2C0'))
    F.uncam()

def s_atman(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 640, 330), (1.1, 640, 360), (1.3, 640, 330), (1.0, 640, 360), (1.25, 640, 330)])
    bg_cosmic(c, F, gt)
    # the same light passes through body after body: child, youth, elder - bodies fade, light stays
    cyc = 5.0; ph = (lt % cyc)/cyc; stage = int(lt // cyc) % 3
    ch, s = ((NACH, 0.55), (PRIEST3, 0.85), (FATHER, 0.85))[stage]
    a = clamp(ph/0.2)*clamp((1-ph)/0.2)
    ch.draw(c, 640, GY, s, dict(bob=breathe(gt)*0.5, eyes='calm'), mode='sil', rim=hx('#9AB0FF'), alpha=0.85*a)
    orb(c, F, 640, GY-s*240, 22, gt, hx('#FFF2B0'), 1.0)
    for j in range(3):
        rr = ((lt*0.4+j*0.33) % 1)
        ring(c, 640, GY-s*240, 30+rr*200, 3, GOLD_L, (1-rr)*0.5)
    particles(c, F, gt, 35, hx('#FFF2C0'))
    F.uncam()

def s_atman3(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.05, 640, 360), (1.25, 500, 340), (1.25, 780, 340), (1.1, 640, 330)])
    sky(c, hx('#2A0E1A'), hx('#8A3A2A'))
    ground(c, 600, hx('#2A1218'))
    # a warrior strikes, the other falls; their inner lights are untouched
    t1 = sub_t(subs, 1, D*0.35)
    fall = ease(clamp((lt-t1)/0.8))
    hero(F, DEVA2, 480, GY, 0.85, dict(aR=2.6 if lt < t1 else 1.2, eR=0.2, handR='grip', holdR=gada, look=(1, 0), mouth='flat', eyes='open'), aura=0.2, stroke=0.4,
         col=hx('#FF7A5A'))
    hero(F, DEVA1, 780, GY, 0.85, dict(tilt=fall*1.4, eyes='closed' if fall > 0.5 else 'open', mouth='O' if fall > 0 else 'flat', look=(-1, 0)), aura=0.2, stroke=0.4)
    for x, y in ((480, GY-0.85*240), (lerp(780, 860, fall), lerp(GY-0.85*240, GY-40, fall))):
        orb(c, F, x, y, 14, gt, hx('#FFF2B0'), 1.0)
    if k >= 2:
        c.set_source_rgba(0.05, 0.02, 0.1, 0.35*clamp(q/0.5)); c.paint()
        orb(c, F, 480, GY-0.85*240, 18, gt, hx('#FFF2B0'), 1.0); orb(c, F, lerp(780, 860, fall), lerp(GY-0.85*240, GY-40, fall), 18, gt, hx('#FFF2B0'), 1.0)
    particles(c, F, gt, 20, hx('#FFB060'))
    F.uncam()

def s_atman2(F, lt, D, gt, subs):
    c = F.c
    u = ease(clamp(lt/(D*0.5)))
    t2 = sub_t(subs, 2, D*0.6)
    if lt < t2:
        F.cam(lerp(3.0, 0.8, u), 640, 360)     # from the tiniest spark out to the galaxies
        bg_cosmic(c, F, gt)
        for i in range(6):
            galaxy(c, 640+math.cos(i)*380, 360+math.sin(i*1.3)*220, 70, gt+i, hx(('#FF8FD0', '#9AB0FF', '#FFD98A')[i % 3]))
        orb(c, F, 640, 360, 6, gt, hx('#FFF2B0'), 1.0)
        F.uncam()
    else:   # hidden in the cave of the heart
        q = lt-t2
        F.cam(lerp(1.0, 1.4, ease(clamp(q/3))), 640, 380)
        sky(c, hx('#0A0410'), hx('#2A1030'))
        c.move_to(300, 720); c.curve_to(300, 200, 980, 200, 980, 720); c.close_path(); c.set_source_rgba(*hx('#3A1A2A')); c.fill()
        c.move_to(420, 720); c.curve_to(420, 330, 860, 330, 860, 720); c.close_path(); c.set_source_rgba(*hx('#120610')); c.fill()
        diya(c, F, 640, 600, gt, 1.0)
        orb(c, F, 640, 520, 14, gt, hx('#FFF2B0'), clamp(q/0.5))
        F.uncam()
    particles(c, F, gt, 25, hx('#FFF2C0'))

def s_atman4(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 420, 360), (1.2, 860, 360), (1.1, 640, 330), (1.3, 640, 330)])
    yagya_hall(c, F, gt, 0.5)
    # learned men with books and talk... the light chooses the quiet seeker
    for i, x in enumerate((200, 380, 900, 1080)):
        hero(F, (PRIEST1, PRIEST2)[i % 2], x, GY, 0.6, dict(aR=1.8, eR=-0.4, handR='palm', mouth='open' if int(gt*4+i) % 2 else 'flat', eyes='open', look=(0, -0.5)), aura=0.1, stroke=0.3)
        book(c, x, GY-60, 0.12, 1.0)
    boy(F, 640, GY+10, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', eyes='closed', mouth='smile')
    tc = sub_t(subs, max(1, len(subs)-1), D*0.6)
    u = ease(clamp((lt-tc)/1.2))
    if lt > tc:
        orb(c, F, 640, lerp(80, GY-BOY_S*240, u), 18, gt, hx('#FFF2B0'), 1.0)
        F.glow(640, GY-BOY_S*200, 200*u, GOLD_L, 0.5*u)
    particles(c, F, gt, 20)
    F.uncam()

def s_gita(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 600, 330), (1.2, 700, 340), (1.35, 560, 300)])
    battlefield(c, F, gt, 1000, 220, 110, rows=True)
    hx_, hy_ = 640-115*0.85, GY-110*0.85-0.74*0.85*362
    ring(c, hx_, hy_, 60, 4, GOLD_L, 0.9); F.glow(hx_, hy_, 180, GOLD_L, 0.8)
    chariot_scene(c, F, gt, dict(aR=2.7, eR=0.15, handR='palm', eyes='calm', bob=breathe(gt), look=(1, 0)),
                  dict(NAMASTE, eyes='open', look=(-1, 0), bob=breathe(gt, 1), mouth='flat'), sx=640, sy=GY, s=0.85)
    for j in range(5):   # light flowing from Krishna to Arjuna
        ph = ((lt*0.5+j/5) % 1)
        x = lerp(hx_+30, 640+95*0.85, ph); y = lerp(hy_+20, GY-150*0.85-0.78*0.85*362, ph)-math.sin(ph*PI)*80
        orb(c, F, x, y, 6, gt, GOLD_L, math.sin(ph*PI))
    particles(c, F, gt, 30)
    F.uncam()

def ratha(c, F, x, y, s, gt, wild=0.0, lit=1.0, n=5):
    """body-chariot: 5 horses (senses), charioteer (intellect), reins (mind), the Self seated (light)"""
    cols = (hx('#F4F0E8'), hx('#E8D8C0'), hx('#D8C8B0'), hx('#F0E0D0'), hx('#E0D0C0'))
    hxs = []
    for i in range(n):
        hxp = x+170*s+((i % 2)*60+(i//2)*120)*s+(math.sin(gt*7+i)*25*s*wild)
        hyp = y-((i % 2)*18)*s+(math.sin(gt*9+i*1.7)*12*s*wild)
        hxs.append((hxp, hyp))
    for i, (hxp, hyp) in sorted(enumerate(hxs), key=lambda e: -e[0] if False else e[1][1]):
        horse(c, hxp, hyp, 0.55*s, gt+i*0.13, gallop=1.0, col=cols[i], wild=wild > 0.5)
    c.save(); c.translate(x, y); c.scale(0.75*s, 0.75*s)
    for m in ('border', 'fill'): chariot(P(c, m), F, gt, flag=True)
    c.restore()
    # charioteer + reins
    cx, cy = x-40*s, y-130*s
    hero(F, PRIEST3, cx, cy, 0.55*s, dict(aR=1.3, eR=-0.6, handR='grip', aL=1.3, eL=-0.6, handL='grip', look=(1, 0), mouth='flat' if wild > 0.5 else 'smile', eyes='open'), aura=0.15*lit, stroke=0.3, clip_y=cy-20*s)
    for (hxp, hyp) in hxs:
        c.move_to(cx+40*s, cy-140*s); c.curve_to(cx+120*s, cy-100*s+wild*40*s*math.sin(gt*6), hxp-20*s, hyp-170*s, hxp+40*s, hyp-0.55*s*150)
    c.set_source_rgba(*hx('#8A4A20')); c.set_line_width(2.5*s); c.stroke()
    # the Self: seated light behind
    sx, sy = x-110*s, y-140*s
    NACH.draw(c, sx, sy, 0.5*s, dict(seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', eyes='calm'), mode='sil', rim=GOLD_L)
    orb(c, F, sx, sy-0.5*s*240, 12*s, gt, hx('#FFF2B0'), lit)

def road(c, gt, y, col=hx('#C8A060')):
    c.set_source_rgba(*col); c.rectangle(-800, y-10, W+1600, 60); c.fill()
    c.set_source_rgba(1, 1, 1, 0.25)
    for k in range(20):
        x = ((k*140-gt*320) % 2000)-300
        c.rectangle(x, y+15, 60, 6); c.fill()

def s_chariot(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 600, 330), (1.4, 420, 380), (1.4, 520, 300), (1.4, 720, 330)])
    sky(c, hx('#3A1E5A'), hx('#F0A060'))
    sun(c, F, 1000, 260, 70, gt, g=0.25)
    for i in range(3): cloud(c, ((i*500-gt*30) % 1800)-200, 150+i*40, 1.0, hx('#F4B090'), 0.8)
    hills(c, 520, hx('#6A4A7A'), 50, seed=5)
    ground(c, 560, hx('#8AB060'), hx('#5A8040'))
    road(c, gt, 640)
    ratha(c, F, 470, 660, 0.9, gt)
    particles(c, F, gt, 25)
    F.uncam()

def s_chariot2(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.25, 820, 360), (1.0, 640, 360), (1.3, 1000, 380)])
    sky(c, hx('#3A1E5A'), hx('#F0A060'))
    for i in range(3): cloud(c, ((i*500-gt*30) % 1800)-200, 150+i*40, 1.0, hx('#F4B090'), 0.8)
    hills(c, 520, hx('#6A4A7A'), 50, seed=5)
    ground(c, 560, hx('#8AB060'), hx('#5A8040'))
    # the roads: objects of the senses along the way (sweets, gold, flowers, music)
    road(c, gt, 640)
    for i in range(6):
        x = ((i*260-gt*120) % 1800)-200
        if i % 3 == 0: gold_pile(c, F, x, 610, 0.3, gt)
        elif i % 3 == 1: lotus(c, x, 600, 0.6)
        else: diya(c, F, x, 610, gt, 0.7)
    ratha(c, F, 380, 660, 0.85, gt)
    particles(c, F, gt, 25)
    F.uncam()

def s_chariot3(F, lt, D, gt, subs):
    c = F.c
    t2 = sub_t(subs, 2, D*0.5)
    wild = 1.0 if lt < t2 else max(0.0, 1-(lt-t2)/1.0)
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.25, 640, 360), (1.0, 640, 360), (1.3, 600, 330), (1.1, 640, 350)],
                    shake=(math.sin(gt*40)*4*wild, 0))
    if wild > 0.5:
        sky(c, hx('#1A0E2A'), hx('#7A2A3A'))
        lightning(c, F, 200, -20, 280, 300, int(gt*8), 0.6*wild)
    else:
        sky(c, hx('#3A1E5A'), hx('#F0B060'))
        sun(c, F, 1000, 260, 80, gt, g=0.3)
    hills(c, 520, hx('#4A3A5A'), 50, seed=5)
    ground(c, 560, hx('#5A7A40') if wild < 0.5 else hx('#3A3A2A'))
    road(c, gt*(1+wild), 640, hx('#C8A060') if wild < 0.5 else hx('#7A6040'))
    ratha(c, F, 470, 660, 0.9, gt, wild=wild, lit=lerp(1.0, 0.3, wild))
    particles(c, F, gt, 25)
    F.uncam()

def s_chariot4(F, lt, D, gt, subs):
    c = F.c
    n = max(1, len(subs))
    k, q = beat(lt, subs)
    u = ease(clamp(lt/D))
    F.cam(lerp(1.0, 1.25, u), 640, lerp(380, 300, u))
    bg_cosmic(c, F, gt)
    # a stair of rising light: senses -> objects -> mind -> intellect -> great Self -> unmanifest -> Purusha
    steps = 7
    lit = clamp((lt+0.3)/(D*0.85))*steps
    for i in range(steps):
        x = 220+i*140; y = 620-i*75
        a = clamp(lit-i)
        rrect(c, x-50, y, 100, 18, 6); fill_stroke(c, tuple(lerp(0.3, 1.0, a)*v for v in GOLD[:3])+(1,), 3)
        if a > 0: F.glow(x, y, 70, GOLD_L, 0.4*a)
    top = clamp(lit-steps+1)
    orb(c, F, 220+6*140, 620-6*75-60, 26, gt, hx('#FFF2B0'), max(0.15, top))
    bi = min(steps-1, int(lit))
    NACH.draw(c, 220+bi*140, 620-bi*75, 0.35, dict(seated=False), mode='sil', rim=GOLD_L)
    particles(c, F, gt, 30, hx('#FFF2C0'))
    F.uncam()

def s_arise(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 330), (1.1, 640, 360), (1.25, 640, 320)])
    up = ease(clamp(lt/D))
    sky(c, hx('#1E1A4A'), hx('#F0A060'))
    sun(c, F, 640, lerp(520, 300, up), 110, gt, g=0.4)
    peaks(c, 560, hx('#5A3A6A'), seed=2, n=8, hmin=80, hmax=200, snow=hx('#F4E6F0'))
    ground(c, 580, hx('#3A2A3A'))
    t1 = sub_t(subs, 1, D*0.4)
    standing = lt > t1
    if not standing:
        boy(F, 640, GY+10, BOY_S+0.05, gt, aura=0.5, col=hx('#FFE8A0'), seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm', eyes='closed', mouth='smile')
    else:
        u = lt-t1
        boy(F, 640, GY+10, BOY_S+0.05, gt, aura=lerp(0.5, 0.9, clamp(u/1.5)), col=hx('#FFE8A0'), aR=2.6, eR=0.1, handR='palm', eyes='open', mouth='smile', look=(0, -1))
        for j in range(3): ring(c, 640, GY-150, 40+((u*0.8+j*0.33) % 1)*400, 5, GOLD_L, 0.8*(1-((u*0.8+j*0.33) % 1)))
    front_sil(F, gt, (120, 300, 980, 1160), GY+160, 0.6, rim=GOLD_L, raise_=ease(clamp((lt-t1-0.5)/1.0)))
    particles(c, F, gt, 35)
    F.uncam()

def s_razor(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.4, 560, 300), (1.2, 760, 300)])
    sky(c, hx('#2A1A4A'), hx('#F0A060'))
    F.glow(1150, 120, 300, hx('#FFF2B0'), 0.5)
    orb(c, F, 1150, 120, 20, gt, hx('#FFF2B0'))
    # razor ridge: knife-thin edge rising to the light, abyss on both sides
    c.move_to(-100, 720); c.line_to(1150, 160); c.line_to(1160, 200); c.line_to(400, 720); c.close_path(); c.set_source_rgba(*hx('#4A3A5A')); c.fill()
    c.move_to(-100, 720); c.line_to(1150, 160); c.set_source_rgba(*hx('#E8E0F0')); c.set_line_width(3); c.stroke()
    fog(c, 420, 720, hx('#2A1A3A'), 0.6)
    u = clamp(lt/D)
    x = lerp(300, 720, u); y = 720-(x+100)*(560/1250)
    wk = math.sin(gt*4)
    boy(F, x, y, 0.5, gt, aura=0.6, col=hx('#FFE8A0'), aL=1.3, eL=0.0, aR=1.3, eR=0.0, handL='palm', handR='palm', lL=wk*0.25, lR=-wk*0.25, look=(1, -0.6), mouth='flat', tilt=math.sin(gt*2.3)*0.06)
    particles(c, F, gt, 20)
    F.uncam()

def s_monk(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 330), (1.15, 560, 350)])
    sky(c, hx('#2A0E30'), hx('#F08A3A'))
    sun(c, F, 640, 440, 160, gt, g=0.35)
    # sea and a rock at land's end
    c.set_source_rgba(*hx('#1E3A6A')); c.rectangle(-800, 470, W+1600, 400); c.fill()
    for i in range(6):
        y = 490+i*i*7; c.set_source_rgba(0.7, 0.85, 1.0, 0.4-i*0.05); c.set_line_width(2)
        x0 = -400+((gt*20+i*30) % 80); c.move_to(x0, y)
        x = x0
        while x < W+400: c.curve_to(x+20, y-3, x+60, y+3, x+80, y); x += 80
        c.stroke()
    c.move_to(380, 720); c.curve_to(400, 600, 520, 560, 640, 560); c.curve_to(760, 560, 880, 600, 900, 720); c.close_path(); fill_stroke(c, hx('#2A1A20'), 3)
    MONK.draw(c, 640, 570, 0.75, dict(aL=0.6, eL=-2.0, aR=0.6, eR=-2.0, bob=breathe(gt)*0.4), mode='sil', rim=GOLD_L)
    if k >= 1:   # the call spreads across the land
        u = q
        for j in range(4):
            rr = ((u*0.5+j*0.25) % 1)
            ring(c, 640, 400, 60+rr*700, 4, GOLD_L, 0.6*(1-rr))
    particles(c, F, gt, 30)
    F.uncam()

def s_moksha(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.2, 640, 330), (1.3, 640, 300), (1.1, 640, 330), (1.0, 640, 320)])
    bg_cosmic(c, F, gt)
    u = ease(clamp(lt/D))
    F.glow(640, 300, 200+500*u, hx('#FFF2B0'), 0.3+0.4*u)
    boy(F, 640, lerp(GY+10, GY-60, u), BOY_S+0.05, gt, aura=lerp(0.6, 1.0, u), col=hx('#FFF2B0'), seated=True, aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05,
        handL='palm', handR='palm', eyes='closed', mouth='smile')
    lotus(c, 640, lerp(GY+20, GY-50, u), 1.3)
    for j in range(4):
        rr = ((lt*0.4+j*0.25) % 1)
        ring(c, 640, GY-150, 40+rr*500, 3, GOLD_L, (1-rr)*0.6)
    YAMA.draw(c, 1050, GY, 0.9, dict(NAMASTE, eyes='calm'), mode='sil', rim=GOLD_L, alpha=0.5) if k >= 1 else None
    petals(c, F, gt, 20, seed=5, a=0.6*u)
    particles(c, F, gt, 40, hx('#FFF2C0'))
    F.uncam()

def s_lesson(F, lt, D, gt, subs):
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.3, 640, 360), (1.2, 400, 450), (1.2, 900, 320), (1.0, 640, 360)])
    fork_paths(c, F, gt, glow_l=0.8, dark_l=0.3 if k >= 3 else 0.0)
    boy(F, 660, GY+30, BOY_S, gt, aura=0.6, col=hx('#FFE8A0'), look=(1, -0.6) if k >= 3 else (-1, -0.2), mouth='smile')
    particles(c, F, gt, 30)
    F.uncam()

def s_end(F, lt, D, gt, subs):
    """bright, full-colour finale (user rule v11: no silhouette finale, no fade to black)"""
    c = F.c
    k, q = shot_cam(F, lt, subs, [(1.0, 640, 360), (1.15, 640, 340), (1.05, 640, 350), (1.2, 640, 330), (1.0, 640, 360)])
    sky(c, hx('#6A8AE0'), hx('#FFD6A0'), -100, 760)
    sun(c, F, 640, 330, 120, gt, g=0.3)
    for i in range(4): cloud(c, ((i*380+gt*10) % 1700)-200, 140+(i % 2)*60, 1.1, hx('#FFFFFF'), 0.9)
    peaks(c, 540, hx('#8A7AB8'), seed=2, n=8, hmin=80, hmax=170, snow=hx('#FFF4FA'))
    hills(c, 570, hx('#5A9A5A'), 40, seed=1)
    ground(c, 600, hx('#8AC060'), hx('#5A9040'))
    tree(c, 90, 615, 1.15, math.sin(gt*0.9)*0.03); tree(c, 1190, 615, 1.2, math.sin(gt*0.8+1)*0.03, hx('#2A6A40'))
    for i, (x, ch) in enumerate(((250, PRIEST1), (360, PRIEST3), (930, PRIEST2), (1040, FATHER))):
        hero(F, ch, x, GY-40, 0.55, dict(aR=lerp(0.3, 2.5, ease(clamp((lt-0.5-i*0.2)/0.8))), eR=0.1, handR='palm', mouth='smile', eyes='open', bob=breathe(gt, i), look=(1 if x < 640 else -1, -0.3)), aura=0.15, stroke=0.35)
    yama(F, 800, GY, 1.0, gt, aura=0.5, col=GOLD_L, aR=2.2, eR=0.2, handR='palm', holdR=None, look=(-1, -0.2), mouth='smile')
    boy(F, 520, GY+10, BOY_S+0.05, gt, aura=0.7, col=hx('#FFE8A0'), aR=2.6, eR=0.1, handR='palm', look=(0.3, -1), mouth='smile')
    three_orbs(c, F, gt, 640, 130, (1, 1, 1), 130, 20, active=2 if k >= 1 else -1)
    petals(c, F, gt, 30, seed=9, a=0.8)
    for i in range(3):   # birds
        bx = ((gt*40+i*300) % 1600)-200; by = 200+i*40+math.sin(gt*2+i)*10
        c.move_to(bx-12, by); c.curve_to(bx-6, by-8, bx-2, by-6, bx, by); c.curve_to(bx+2, by-6, bx+6, by-8, bx+12, by)
        c.set_source_rgba(*hx('#3A2A4A')); c.set_line_width(2.5); c.stroke()
    particles(c, F, gt, 30, hx('#FFF2C0'))
    F.uncam()

SCENES = {k[2:]: v for k, v in globals().items() if k.startswith('s_') and callable(v)}

# chapter starts get a signature transition (vary, never same twice in a row); inside chapters mostly soft dissolves
CH_TRANS = ['burn', 'scroll', 'page', 'lightning', 'scroll', 'bloom', 'chakra', 'whip', 'petals', 'page', 'chakra', 'bloom']
INNER_TRANS = {'end': 'bloom', 'anger': 'lightning', 'treasure': 'whip', 'cosmic': 'chakra', 'journey': 'scroll', 'yama_arrive': 'whip', 'fire2': 'bloom',
               'tempt3': 'petals', 'pass': 'bloom', 'secret': 'chakra', 'gita': 'page', 'chariot': 'scroll', 'arise': 'bloom', 'monk': 'burn',
               'moksha': 'bloom', 'boon1c': 'bloom', 'atman2': 'chakra', 'cows': 'page'}

def plan():
    sys.path.insert(0, HERE)
    from script import P
    items = []
    ch = 0
    for i, (chap, key, hi, en) in enumerate(P):
        sid = f'{i:02d}_{key}'
        tr = None
        if chap:
            tr = CH_TRANS[ch % len(CH_TRANS)] if i > 0 else None
            ch += 1
        else:
            tr = INNER_TRANS.get(key)
        items.append((sid, key, chap, tr))
    return items

def timeline(path=None):
    T = json.load(open(path or os.path.join(HERE, 'timing.json')))
    L = T['paras']; out = []
    items = plan()
    for i, p in enumerate(L):
        st = 0.0 if i == 0 else p['start']-0.12
        en = T['total'] if i == len(L)-1 else L[i+1]['start']-0.12
        out.append((items[i][0], st, en, [s-st for s in p['subs']]))
    return out, T['total']
