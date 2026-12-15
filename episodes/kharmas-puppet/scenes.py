"""Kharmas: when two donkeys pulled the Sun's chariot - wooden-puppet style (skill v12, 12 Dec 2026)."""
import sys, json
sys.path.insert(0, '/home/claude/vivah')
from base import *
from scenes2 import fog, back_row, front_row, petals, PRIEST, TOWN1, TOWN2, COURT1, COURT2, MAID1, MAID2

# ---------------------------------------------------------------- timing
T = json.load(open(__file__.replace('scenes.py', 'timing.json')))
PH = [(p['start'], p['end']) for p in T['paras']]
ORDER = [('hook', 0), ('seven', 2), ('nonstop', 3), ('tired', 5), ('thirst', 6), ('pity', 7), ('lake', 8), ('cantstop', 10),
         ('donkeys', 11), ('yoke', 13), ('struggle', 14), ('dim', 15), ('month', 17), ('rested', 18), ('kharmas', 20),
         ('lowsun', 22), ('hold', 23), ('puja', 24), ('end', 25)]

def timeline():
    tot = T['total']
    st = [max(0.0, PH[i][0]-0.12) if k else 0.0 for k, (_, i) in enumerate(ORDER)]
    return [(sid, st[k], st[k+1] if k+1 < len(st) else tot, i) for k, (sid, i) in enumerate(ORDER)], tot

_ST = {sid: st for sid, st, en, i in timeline()[0]}
def at(sid, k):
    """local time (s) inside scene sid when phrase k starts"""
    return PH[k][0]-_ST[sid]

# ---------------------------------------------------------------- cast
SUNSKIN = (hx('#E8A848'), hx('#C4842A'), hx('#FFCF7A'))
SUNC = hx('#FFC24A')
RAINBOW = [hx(h) for h in ('#E8402A', '#F08A24', '#F6C33A', '#3FA84A', '#2F7FD8', '#4A4AB8', '#8E44C8')]

class Surya(Prince):
    """Surya Dev: golden skin, sun-ray crown, red dhoti, golden halo disc behind the head"""
    def __init__(self):
        super().__init__(SUNSKIN, '#E8402A', 95); self.tilak = 'dot'
    def crown(self, p):
        c = p.c
        def rays_(cc):
            for k in range(11):
                a = PI+PI*k/10
                cc.move_to(math.cos(a-0.09)*58, -40+math.sin(a-0.09)*58)
                cc.line_to(math.cos(a)*118, -40+math.sin(a)*118)
                cc.line_to(math.cos(a+0.09)*58, -40+math.sin(a+0.09)*58)
            cc.close_path()
        p.part(rays_, GOLD_L, lw=3)
        crown_cone(p, h=78)
    def back_items(self, p, po):
        if p.full:
            c = p.c
            pat = cairo.RadialGradient(0, -400, 0, 0, -400, 150)
            pat.add_color_stop_rgba(0, *hx('#FFF2B0', 0.95)); pat.add_color_stop_rgba(0.7, *hx('#FFB347', 0.75)); pat.add_color_stop_rgba(1, *hx('#FF8A2A', 0))
            c.arc(0, -400, 150, 0, 2*PI); c.set_source(pat); c.fill()

SURYA = Surya()
GROOM = Prince(WOOD, '#F4EEDC', 85)
BRIDE = Princess('#C8202E', '#E8B04C')

S_POSE = dict(aR=2.1, eR=0.5, handR='palm', aL=0.6, eL=-0.5, handL='grip', eyes='open', mouth='smile', look=(1, 0))

# ---------------------------------------------------------------- animals (wooden puppet)
def horse(c, x, y, s, gt, col=hx('#F4F2EC'), saddle=RED, run=0.0, face=1, tired=0.0, drink=0.0, happy=0.0, a=1.0, ph=0.0):
    """wooden-puppet horse, ground at y, facing +x. tired 0..1 droops head + sweat; drink lowers the head to water"""
    c.save(); c.translate(x, y); c.scale(s*face, s)
    if a < 1: c.push_group()
    sh = hx('#CFC8B8'); g = gt*9*(1-0.6*tired)+ph
    c.set_source_rgba(*hx('#D8D2C4')); c.set_line_width(22)
    c.move_to(-150, -230); c.curve_to(-200, -220, -215, -170, -200, -110+math.sin(g)*8*run); c.stroke()
    for k, (lx, p2) in enumerate(((-110, 0), (-80, 1.6), (95, 0.8), (125, 2.4))):
        sw = math.sin(g+p2)*0.45*run
        c.save(); c.translate(lx, -175); c.rotate(sw)
        cc = sh if k in (1, 3) else col
        c.new_path(); rrect(c, -13, 0, 26, 110, 10); fill_stroke(c, cc, 3.5)
        c.translate(0, 108); c.rotate(-abs(sw)*0.6)
        c.new_path(); rrect(c, -11, 0, 22, 62, 8); fill_stroke(c, cc, 3.5)
        c.new_path(); rrect(c, -14, 56, 28, 16, 5); fill_stroke(c, hx('#3A2A20'), 3)
        c.restore()
    c.new_path(); c.save(); c.translate(0, -230); c.scale(1.0, 0.55); c.arc(0, 0, 165, 0, 2*PI); c.restore()
    fill_stroke(c, col, 4)
    c.save(); c.translate(0, -230); c.scale(1.0, 0.55); c.arc(0, 0, 165, 0.15*PI, 0.85*PI); c.restore()
    c.set_source_rgba(*sh[:3], 0.7); c.fill()
    nb = math.sin(g)*0.05*run + 0.55*tired + 1.25*drink - 0.15*happy*abs(math.sin(gt*5))
    c.save(); c.translate(130, -270); c.rotate(0.55+nb)
    c.new_path(); rrect(c, -36, -140, 72, 160, 30); fill_stroke(c, col, 4)
    c.set_source_rgba(*hx('#F2C24A'))
    for k in range(6):
        c.arc(-34, -125+k*24, 16, 0, 2*PI); c.fill()
    c.translate(-6, -130); c.rotate(0.35)
    c.new_path(); rrect(c, -30, -36, 120, 64, 28); fill_stroke(c, col, 4)
    c.arc(70, -8, 5, 0, 2*PI); c.set_source_rgba(*OUT); c.fill()
    # eye: big, white, amber iris, shine; tired = lid half down
    c.arc(18, -12, 13, 0, 2*PI); fill_stroke(c, WHITE, 2.5)
    c.arc(21, -11, 8, 0, 2*PI); c.set_source_rgba(*hx('#7A4A1A')); c.fill()
    c.arc(22, -11, 4.5, 0, 2*PI); c.set_source_rgba(0.06, 0.03, 0.02, 1); c.fill()
    c.arc(18, -15, 2.4, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
    if tired > 0.3:
        c.save(); c.arc(18, -12, 13.5, 0, 2*PI); c.clip(); c.rectangle(0, -30, 40, 16*tired); c.set_source_rgba(*col); c.fill(); c.restore()
        c.save(); c.translate(2, -34); c.scale(1, 1.3); c.arc(0, 0, 7*tired, 0, 2*PI); c.restore(); c.set_source_rgba(*hx('#7EC8F0', 0.9)); c.fill()
        c.move_to(66, 14); c.curve_to(72, 30, 62, 40, 56, 30); c.set_source_rgba(*hx('#E86A7A')); c.fill()   # tongue
    c.move_to(-18, -36); c.line_to(-10, -64); c.line_to(2, -36); c.close_path(); fill_stroke(c, col, 3)
    c.set_source_rgba(*GOLD); c.set_line_width(5); c.move_to(-8, -34); c.line_to(-8, 28); c.stroke(); c.move_to(-8, 0); c.line_to(80, 0); c.stroke()
    c.restore()
    c.new_path(); rrect(c, -80, -330, 140, 110, 16); fill_stroke(c, saddle, 3.5)
    c.set_source_rgba(*GOLD); c.rectangle(-80, -240, 140, 14); c.fill()
    for k in range(6): c.arc(-66+k*25, -226, 5, 0, 2*PI); c.set_source_rgba(*GOLD_L); c.fill()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def donkey(c, x, y, s, gt, run=0.0, face=1, strain=0.0, surprise=0.0, happy=0.0, a=1.0, ph=0.0):
    """wooden-puppet grey donkey: shorter legs, long ears, dark mane, purple saddle cloth"""
    col = hx('#A8A4A8'); sh = hx('#878289'); belly = hx('#E6E2E4')
    c.save(); c.translate(x, y); c.scale(s*face, s)
    if a < 1: c.push_group()
    g = gt*6+ph
    c.set_source_rgba(*sh); c.set_line_width(12)
    c.move_to(-140, -200); c.curve_to(-180, -190, -190, -150, -178, -110+math.sin(g)*6*run); c.stroke()
    c.arc(-178, -104, 12, 0, 2*PI); c.set_source_rgba(*hx('#3A3038')); c.fill()
    for k, (lx, p2) in enumerate(((-100, 0), (-72, 1.6), (85, 0.8), (112, 2.4))):
        sw = math.sin(g+p2)*0.32*run + (0.25 if strain > 0 and k < 2 else 0)*strain
        c.save(); c.translate(lx, -150); c.rotate(sw)
        cc = sh if k in (1, 3) else col
        c.new_path(); rrect(c, -13, 0, 26, 90, 10); fill_stroke(c, cc, 3.5)
        c.new_path(); rrect(c, -14, 84, 28, 16, 5); fill_stroke(c, hx('#3A2A20'), 3)
        c.restore()
    c.new_path(); c.save(); c.translate(0, -200); c.scale(1.0, 0.56); c.arc(0, 0, 150, 0, 2*PI); c.restore(); fill_stroke(c, col, 4)
    c.save(); c.translate(0, -200); c.scale(1.0, 0.56); c.arc(0, 0, 150, 0.2*PI, 0.8*PI); c.restore()
    c.set_source_rgba(*belly[:3], 0.85); c.fill()
    nb = 0.25*strain + math.sin(g)*0.04*run - 0.1*surprise
    c.save(); c.translate(118, -230); c.rotate(0.35+nb)
    c.new_path(); rrect(c, -32, -110, 64, 130, 26); fill_stroke(c, col, 4)
    c.set_source_rgba(*hx('#3A3038')); c.set_line_width(12); c.move_to(-28, -100); c.line_to(-28, 0); c.stroke()
    c.translate(-4, -104); c.rotate(0.5)
    # long ears
    for e, (ex, ea) in enumerate(((-14, -0.25), (6, 0.12))):
        c.save(); c.translate(ex, -28); c.rotate(ea+0.08*math.sin(gt*3+e)-0.25*surprise)
        c.new_path(); c.save(); c.translate(0, -50); c.scale(0.32, 1); c.arc(0, 0, 50, 0, 2*PI); c.restore(); fill_stroke(c, col, 3)
        c.save(); c.translate(0, -50); c.scale(0.16, 0.7); c.arc(0, 0, 50, 0, 2*PI); c.restore(); c.set_source_rgba(*hx('#F2B8C4')); c.fill()
        c.restore()
    c.new_path(); rrect(c, -30, -34, 118, 66, 30); fill_stroke(c, col, 4)
    c.new_path(); c.save(); c.translate(80, 4); c.scale(1, 0.8); c.arc(0, 0, 26, 0, 2*PI); c.restore(); fill_stroke(c, belly, 3)
    c.arc(84, -2, 4, 0, 2*PI); c.set_source_rgba(*OUT); c.fill()
    er = 13+5*surprise
    c.arc(22, -10, er, 0, 2*PI); fill_stroke(c, WHITE, 2.5)
    c.arc(25, -9, 8, 0, 2*PI); c.set_source_rgba(*hx('#5A3A1A')); c.fill()
    c.arc(26, -9, 4.5, 0, 2*PI); c.set_source_rgba(0.06, 0.03, 0.02, 1); c.fill()
    c.arc(22, -13, 2.4, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
    if happy > 0:
        c.move_to(60, 20); c.curve_to(72, 32, 88, 30, 96, 18); c.set_source_rgba(*OUT); c.set_line_width(3); c.stroke()
    if strain > 0.3:
        c.rectangle(58, 18, 36, 10); fill_stroke(c, WHITE, 2)
        c.save(); c.translate(6, -40); c.scale(1, 1.3); c.arc(0, 0, 7, 0, 2*PI); c.restore(); c.set_source_rgba(*hx('#7EC8F0', 0.9)); c.fill()
    c.restore()
    c.new_path(); rrect(c, -70, -290, 130, 96, 14); fill_stroke(c, hx('#6A3AA8'), 3.5)
    c.set_source_rgba(*GOLD); c.rectangle(-70, -210, 130, 12); c.fill()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def harness(c, x0, y0, x1, y1, a=1.0):
    c.set_source_rgba(*GOLD_D[:3], a); c.set_line_width(5); c.move_to(x0, y0); c.curve_to(x0+60, y0+20, x1-60, y1+20, x1, y1); c.stroke()

def team(F, gt, x, y, s, kind='horses', run=1.0, tired=0.0, strain=0.0, n=7, pose=None, aura=0.5, chariot_on=True, drink=0.0):
    """Surya in his chariot with the team in front (to the right). x,y = chariot floor."""
    c = F.c
    pose = pose or S_POSE
    if kind == 'horses':
        pos = [(x+250*s+j*95*s+45*s, y-46*s, 0.42*s, j) for j in range(4)] + [(x+250*s+j*95*s, y, 0.47*s, 4+j) for j in range(3)]
        pos = pos[:n] if n < 7 else pos
        harness(c, x+150*s, y-130*s, x+250*s+3*95*s, y-150*s)
        for px, py, ps, k in pos:
            horse(c, px, py, ps, gt, saddle=RAINBOW[k % 7], run=run, tired=tired, drink=drink, ph=k*0.9)
    else:
        harness(c, x+150*s, y-130*s, x+470*s, y-130*s)
        for k in range(2):
            donkey(c, x+290*s+k*170*s, y-k*24*s, 0.52*s, gt, run=run, strain=strain, ph=k*1.3)
    if chariot_on:
        c.save(); c.translate(x, y); c.scale(0.62*s, 0.62*s)
        for m in ('border', 'fill'): chariot(P(c, m), F, gt*run, flag=False)
        c.restore()
        hero(F, SURYA, x+10*s, y-80*s, 0.62*s, pose, col=SUNC, aura=aura, clip_y=y-100*s)
        c.save(); c.translate(x, y); c.scale(0.62*s, 0.62*s)
        for m in ('border', 'fill'): chariot(P(c, m), F, gt*run, flag=False)
        c.restore()

# ---------------------------------------------------------------- scenery
def day_sky(c, F, gt, top='#FFB86A', bot='#FFF0C8', sunx=560, suny=330, sunr=120, g=0.4, dim=0.0):
    sky(c, hx(top), hx(bot))
    sun(c, F, sunx, suny, sunr*(1-0.15*dim), gt, g=g*(1-0.6*dim))
    if dim > 0:
        c.set_source_rgba(0.55, 0.6, 0.7, 0.28*dim); c.paint()

def cloud_floor(c, gt, y, speed=60, col=hx('#FFF4E8')):
    for k in range(9):
        x = (k*170 - gt*speed) % 1500 - 300
        cloud(c, x, y+(k % 3)*40, 1.5, col, 0.95)
    c.set_source_rgba(*col); c.rectangle(-400, y+60, W+800, H); c.fill()

def drift_clouds(c, gt, y=420, a=0.9):
    for k in range(4):
        x = (k*260 + gt*18) % 1100 - 200
        cloud(c, x, y+k*70, 0.7+0.2*(k % 2), hx('#FFF8F0'), a)

def hills(c, y, col1=hx('#8CC46A'), col2=hx('#5FA548')):
    c.set_source_rgba(*col1); c.move_to(-300, y)
    for k in range(9): c.curve_to(-300+k*170+60, y-90, -300+k*170+110, y-90, -300+(k+1)*170, y)
    c.line_to(W+400, H+400); c.line_to(-300, H+400); c.close_path(); c.fill()
    c.set_source_rgba(*col2); c.rectangle(-300, y+60, W+700, H); c.fill()

def pond(c, F, x, y, w, h, gt):
    c.save(); c.translate(x, y); c.scale(w, h); c.arc(0, 0, 1, 0, 2*PI); c.restore()
    pat = cairo.LinearGradient(0, y-h, 0, y+h)
    pat.add_color_stop_rgba(0, *hx('#7FD0F0')); pat.add_color_stop_rgba(1, *hx('#2F8FC8'))
    c.set_source(pat); c.fill_preserve(); c.set_source_rgba(*hx('#1F5F88')); c.set_line_width(4); c.stroke()
    for k in range(5):
        lx = x-w*0.7+k*w*0.35; ly = y+math.sin(k*2.1)*h*0.4
        c.save(); c.translate(lx, ly); c.scale(1, 0.45); c.arc(0, 0, 26, 0.2, 2*PI-0.2); c.line_to(0, 0); c.restore()
        c.set_source_rgba(*hx('#3FA84A')); c.fill()
        if k % 2 == 0: lotus(c, lx+4, ly-6, 0.5)
    for k in range(3):
        rr = ((gt*0.5+k/3) % 1)
        c.save(); c.translate(x+w*0.2, y); c.scale(1, 0.35); c.arc(0, 0, 30+rr*w*0.6, 0, 2*PI); c.restore()
        c.set_source_rgba(1, 1, 1, 0.35*(1-rr)); c.set_line_width(3); c.stroke()

def trees(c, xs, y, s=1.0):
    for x in xs:
        c.set_source_rgba(*hx('#7A4A22')); c.rectangle(x-8*s, y-70*s, 16*s, 70*s); c.fill()
        for dx, dy, r in ((0, -110, 52), (-36, -86, 40), (36, -86, 40)):
            c.arc(x+dx*s, y+dy*s, r*s, 0, 2*PI); c.set_source_rgba(*hx('#3F9A48')); c.fill()
        c.arc(x+14*s, y-124*s, 24*s, 0, 2*PI); c.set_source_rgba(*hx('#5DB85A')); c.fill()

def mark(c, x, y, s, a, ch='!'):
    draw_text(c, ch, x, y, int(64*s), alpha=a, fill=WHITE, grad=False, stroke=hx('#2A1840'), sw=4)

def dust(c, x, y, s, gt, a=0.7):
    for k in range(5):
        r = ((gt*1.5+k/5) % 1)
        c.arc(x-r*80*s, y-r*30*s, (14+r*26)*s, 0, 2*PI); c.set_source_rgba(0.88, 0.8, 0.66, a*(1-r)); c.fill()

def heat(c, gt, y0=700, a=0.25):
    c.set_line_width(3)
    for k in range(6):
        x = 80+k*120
        c.move_to(x, y0)
        for j in range(8): c.line_to(x+math.sin(gt*4+j+k)*10, y0-j*22)
        c.set_source_rgba(1, 0.95, 0.8, a); c.stroke()

def temple(c, F, x, y, s, gt):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-150, 0); c.line_to(150, 0); c.line_to(150, -230); c.line_to(-150, -230); c.close_path(); fill_stroke(c, hx('#F2E2C0'), 4)
    c.move_to(-120, -230); c.curve_to(-110, -420, -30, -520, 0, -560); c.curve_to(30, -520, 110, -420, 120, -230); c.close_path()
    fill_stroke(c, hx('#F6C86A'), 4)
    c.set_source_rgba(*hx('#E0A440')); c.set_line_width(4)
    for k in range(5): c.move_to(-110+k*10, -260-k*55); c.line_to(110-k*10, -260-k*55); c.stroke()
    c.arc(0, -570, 18, 0, 2*PI); fill_stroke(c, GOLD, 3)
    c.set_source_rgba(*GOLD_D); c.set_line_width(4); c.move_to(0, -588); c.line_to(0, -680); c.stroke()
    fl = math.sin(gt*4)*8
    c.move_to(0, -680); c.curve_to(40, -680+fl, 70, -660-fl, 90, -664); c.line_to(0, -630); c.close_path(); fill_stroke(c, hx('#F08A24'), 3)
    c.move_to(-50, 0); c.line_to(-50, -120); c.curve_to(-50, -170, 50, -170, 50, -120); c.line_to(50, 0); c.close_path(); fill_stroke(c, hx('#7A3A1A'), 4)
    c.restore()
    F.glow(x, y-60*s, 160*s, hx('#FFB040'), 0.5)

def mandap(c, F, x, y, s, gt):
    c.save(); c.translate(x, y); c.scale(s, s)
    for px in (-230, 230):
        c.new_path(); rrect(c, px-14, -520, 28, 520, 6); fill_stroke(c, GOLD, 4)
    c.move_to(-280, -520); c.line_to(280, -520); c.line_to(250, -600); c.line_to(-250, -600); c.close_path(); fill_stroke(c, RED, 4)
    for k in range(9):
        x0 = -220+k*55
        for j in range(5):
            c.arc(x0, -505+j*22, 9, 0, 2*PI); c.set_source_rgba(*(hx('#F6A11A') if (j+k) % 2 else hx('#FFD23A'))); c.fill()
    c.restore()

def scene_end(F):
    F.uncam()

# ---------------------------------------------------------------- scenes (720x1280 layout)
def s_hook(F, lt, D, gt, sb):
    """Surya's chariot races the sky - then the horses swap into two donkeys: ?"""
    c = F.c
    sw = at('hook', 1)+3.2                    # '...but by donkeys?'
    F.cam(1.0+lt*0.012, 360, 860)
    day_sky(c, F, gt, '#FF9E5A', '#FFE6B8', 560, 300, 120)
    drift_clouds(c, gt, 380)
    cloud_floor(c, gt, 1160, 70)
    k = clamp((lt-sw)/0.6)
    if k < 1:
        c.push_group(); team(F, gt, 195, 1100, 0.82, 'horses', run=1.0); c.pop_group_to_source(); c.paint_with_alpha(1-k)
    if k > 0:
        c.push_group(); team(F, gt, 195, 1100, 0.82, 'donkeys', run=0.4, strain=0.4,
                             pose=dict(S_POSE, mouth='open', look=(1, -0.3))); c.pop_group_to_source(); c.paint_with_alpha(k)
        for j in range(2): qmark(c, 470+j*170, 760+math.sin(gt*3+j)*10, 1.1, k)
    particles(c, F, gt, 25)
    F.uncam()

def s_seven(F, lt, D, gt, sb):
    c = F.c
    F.cam(1.12+lt*0.03, 420, 900)
    day_sky(c, F, gt, '#FFA860', '#FFF0C8', 520, 330, 140, g=0.5)
    cloud_floor(c, gt, 1150, 140)
    for k in range(7):
        x = 120+(k % 4)*150+(k//4)*70; y = 1130-(k//4)*70
        F.glow(x, y-120, 90, RAINBOW[k], 0.35)
        horse(c, x, y, 0.42, gt, saddle=RAINBOW[k], run=1.0, ph=k*0.9)
    F.uncam()

def s_nonstop(F, lt, D, gt, sb):
    """wide: the chariot crosses the sky above a village; the world below depends on it"""
    c = F.c
    w2 = at('nonstop', 4)
    F.cam(1.0, 360, 640)
    sky(c, hx('#6EC6F2'), hx('#FFE9B8'))
    drift_clouds(c, gt, 330)
    x = -120+lt*95
    team(F, gt, x, 640, 0.55, 'horses', run=1.0)
    hills(c, 1000)
    for k, hxp in enumerate((150, 300, 470, 600)):
        c.move_to(hxp-40, 1050); c.line_to(hxp, 1010); c.line_to(hxp+40, 1050); c.close_path(); fill_stroke(c, hx('#C8502E'), 3)
        c.rectangle(hxp-32, 1050, 64, 46); fill_stroke(c, hx('#F2E2C0'), 3)
    trees(c, (60, 390, 680), 1110, 0.7)
    if lt > w2:
        for k, xx in enumerate((200, 380, 540)):
            (TOWN1, TOWN2, MAID1)[k].draw(c, xx, 1250, 0.42, dict(aR=2.6, eR=0.2, handR='palm', eyes='open', look=(0, -1), mouth='O', bob=breathe(gt, k)))
    F.uncam()

def s_tired(F, lt, D, gt, sb):
    c = F.c
    tt = clamp(lt/(D*0.8))
    F.cam(1.1+lt*0.02, 380, 900)
    day_sky(c, F, gt, '#FF9A50', '#FFE0A8', 560, 300, 130)
    cloud_floor(c, gt, 1160, lerp(90, 30, tt))
    team(F, gt, 195, 1110, 0.82, 'horses', run=lerp(1.0, 0.35, tt), tired=tt, pose=dict(S_POSE, look=(1, 0.3), mouth='flat'))
    F.uncam()

def s_thirst(F, lt, D, gt, sb):
    """close: two thirsty horses, tongues out, sweat, heat over cracked earth"""
    c = F.c
    F.cam(1.0+lt*0.04, 360, 900)
    sky(c, hx('#F6A85A'), hx('#F8D9A0')); sun(c, F, 560, 320, 110, gt, g=0.6)
    c.set_source_rgba(*hx('#D8A86A')); c.rectangle(-300, 1000, W+600, 600); c.fill()
    c.set_source_rgba(*hx('#9A6A3A')); c.set_line_width(3)
    for k in range(10):
        x0 = 40+k*70; y0 = 1060+(k % 3)*60
        c.move_to(x0, y0); c.line_to(x0+20, y0+14); c.line_to(x0+8, y0+30); c.line_to(x0+28, y0+46); c.stroke()
    heat(c, gt, 960)
    horse(c, 210, 1200, 0.78, gt, saddle=RAINBOW[0], tired=1.0)
    horse(c, 480, 1260, 0.78, gt, saddle=RAINBOW[4], tired=1.0, face=-1, ph=1.0)
    F.uncam()

def s_pity(F, lt, D, gt, sb):
    """close-up: Surya Dev feels for his horses"""
    c = F.c
    F.cam(1.0+lt*0.04, 360, 760)
    sky(c, hx('#FFB86A'), hx('#FFE6B8'))
    F.glow(360, 620, 400, SUNC, 0.5)
    drift_clouds(c, gt, 380)
    cloud_floor(c, gt, 1240, 10)
    horse(c, 40, 1500, 0.6, gt, saddle=RAINBOW[2], tired=1.0)
    horse(c, 690, 1500, 0.6, gt, saddle=RAINBOW[5], tired=1.0, face=-1)
    hero(F, SURYA, 360, 1330, 1.35, dict(aR=2.6, eR=-2.0, handR='palm', aL=0.3, eL=0.2, eyes='open', mouth='flat', look=(0.6, 0.4),
                                         bob=breathe(gt)), col=SUNC, aura=0.6)
    particles(c, F, gt, 30, hx('#FFE0A0'))
    F.uncam()

def s_lake(F, lt, D, gt, sb):
    """the chariot comes down beside a lotus pond; horses drink"""
    c = F.c
    dk = at('lake', 9)
    land = ease(clamp(lt/1.4))
    F.cam(1.05+lt*0.015, 380, 900)
    sky(c, hx('#7CCBF0'), hx('#FFF0C8')); sun(c, F, 600, 260, 90, gt, g=0.35)
    drift_clouds(c, gt, 360)
    hills(c, 980); trees(c, (40, 680), 1000, 0.8)
    pond(c, F, 470, 1230, 230, 70, gt)
    dr = ease(clamp((lt-dk)/0.8))
    team(F, gt, 195, lerp(760, 1160, land), 0.8, 'horses', run=lerp(1.0, 0.0, land), drink=dr, pose=dict(S_POSE, mouth='smile', look=(1, 0.2)))
    F.uncam()

def s_cantstop(F, lt, D, gt, sb):
    """the chariot wheel can't stop: it keeps turning, Surya worried"""
    c = F.c
    F.cam(1.25+lt*0.05, 300, 980)
    sky(c, hx('#7CCBF0'), hx('#FFF0C8'))
    hills(c, 980); pond(c, F, 520, 1230, 230, 70, gt)
    team(F, gt*2.2, 195, 1160, 0.82, 'horses', run=0.0, drink=1.0, pose=dict(S_POSE, mouth='O', look=(-0.6, 0.4), aR=2.5, eR=-1.8))
    F.glow(195-35, 1166, 110, hx('#FFD27A'), 0.6+0.3*math.sin(gt*8))
    mark(c, 260, 720, 1.2, clamp(lt/0.3)); mark(c, 320, 760, 0.9, clamp((lt-0.2)/0.3))
    F.uncam()

def s_donkeys(F, lt, D, gt, sb):
    """by the pond: two donkeys (khar) pop up"""
    c = F.c
    t2 = at('donkeys', 12)
    F.cam(1.12-lt*0.015, 400, 940)
    sky(c, hx('#7CCBF0'), hx('#FFF0C8')); sun(c, F, 620, 260, 80, gt, g=0.3)
    hills(c, 980); trees(c, (90, 640), 1020, 0.85)
    pond(c, F, 360, 1260, 260, 70, gt)
    hero(F, SURYA, 150, 1300, 0.72, dict(S_POSE, look=(1, 0), mouth='O', aR=2.0, eR=0.0, handR='palm'), col=SUNC, aura=0.4)
    for k in range(2):
        q = back(clamp((lt-0.25-k*0.25)/0.5))
        if q > 0:
            donkey(c, 400+k*170, 1180+k*20, 0.6*q, gt, surprise=1.0 if lt < t2 else 0.3, happy=1.0 if lt > t2 else 0.0, face=-1 if k else 1)
            mark(c, 440+k*170, 860+k*20, 1.0, clamp((lt-0.5-k*0.25)/0.3))
    F.uncam()

def s_yoke(F, lt, D, gt, sb):
    c = F.c
    k = ease(clamp((lt-0.4)/1.2))
    F.cam(1.08+lt*0.02, 400, 920)
    sky(c, hx('#7CCBF0'), hx('#FFF0C8')); hills(c, 980); trees(c, (60, 700), 1020, 0.8)
    pond(c, F, 600, 1260, 200, 60, gt)
    team(F, gt, 195, 1180, 0.82, 'donkeys', run=0.0, pose=dict(S_POSE, look=(1, 0.2), aR=1.8, eR=0.4))
    for j in range(5):
        a2 = gt*2+j*1.3
        c.arc(330+math.cos(a2)*170*k, 1030+math.sin(a2)*40, 6, 0, 2*PI); c.set_source_rgba(1, 0.85, 0.3, 0.8*k); c.fill()
    F.glow(330, 1060, 220, GOLD_L, 0.4*k)
    F.uncam()

def s_struggle(F, lt, D, gt, sb):
    """donkeys strain to pull the heavy chariot through the sky"""
    c = F.c
    F.cam(1.12+lt*0.02, 380, 920)
    day_sky(c, F, gt, '#FFB070', '#FFEBC0', 560, 300, 120)
    cloud_floor(c, gt, 1160, 25)
    sway = math.sin(gt*2)*0.08
    team(F, gt, 195, 1110+math.sin(gt*3)*6, 0.82, 'donkeys', run=0.5, strain=1.0, pose=dict(S_POSE, tilt=sway, mouth='O', look=(1, 0.2)))
    dust(c, 360, 1080, 1.0, gt); dust(c, 560, 1060, 1.0, gt+0.4)
    F.uncam()

def s_dim(F, lt, D, gt, sb):
    """the chariot slows and the Sun's glow grows soft"""
    c = F.c
    d = ease(clamp(lt/(D*0.7)))
    F.cam(1.0+0.08*(1-lt/D), 360, 760)
    day_sky(c, F, gt, '#C9D6E6', '#F4EAD8', 360, 380, 160, g=0.55, dim=d)
    cloud_floor(c, gt, 1160, 20, hx('#F4F2F0'))
    team(F, gt, 195, 1110, 0.82, 'donkeys', run=0.4, strain=0.6, aura=lerp(0.5, 0.2, d))
    F.uncam()

def s_month(F, lt, D, gt, sb):
    """a whole month: days and nights roll by while the donkeys plod on"""
    c = F.c
    F.cam(1.04, 360, 860)
    cyc = lt*1.6
    day = 0.5+0.5*math.cos(cyc*2*PI)
    sky(c, (lerp(0.12, 0.98, day), lerp(0.1, 0.84, day), lerp(0.24, 0.66, day), 1), (lerp(0.2, 1.0, day), lerp(0.16, 0.95, day), lerp(0.3, 0.84, day), 1))
    if day < 0.5: stars(c, gt, 1-day*2)
    ang = cyc*2*PI
    bx, by = 360+math.sin(ang)*300, 640-math.cos(ang)*260
    if day > 0.5: sun(c, F, bx, by, 90, gt, g=0.3)
    else: moon(c, F, 360-math.sin(ang)*300, 640+math.cos(ang)*260, 60)
    cloud_floor(c, gt, 1160, 20, (lerp(0.5, 1, day), lerp(0.5, 0.96, day), lerp(0.62, 0.92, day), 1))
    team(F, gt, 195, 1110, 0.82, 'donkeys', run=0.5, strain=0.4, aura=0.3)
    F.uncam()

def s_rested(F, lt, D, gt, sb):
    """the horses are rested; donkeys step aside and the seven horses are yoked back"""
    c = F.c
    sw = at('rested', 19)
    F.cam(1.06+lt*0.015, 380, 900)
    sky(c, hx('#7CCBF0'), hx('#FFF0C8')); sun(c, F, 600, 260, 100, gt, g=0.5)
    hills(c, 980); trees(c, (60, 690), 1010, 0.8)
    pond(c, F, 470, 1250, 230, 64, gt)
    if lt < sw:
        for k in range(4):
            horse(c, 300+k*110, 1130-(k % 2)*30, 0.42, gt, saddle=RAINBOW[k], happy=1.0, ph=k)
        team(F, gt, 195, 1180, 0.8, 'donkeys', run=0.0, pose=dict(S_POSE, mouth='smile'))
    else:
        k = clamp((lt-sw)/0.6)
        team(F, gt, 195, 1180, 0.8, 'horses', run=0.4, pose=dict(S_POSE, mouth='smile', aR=2.6))
        for j in range(2): donkey(c, 210+j*300, 1330+j*10, 0.42, gt, happy=1.0, face=-1 if j else 1)
        F.glow(400, 1000, 300, GOLD_L, 0.4*(1-k)+0.15)
    particles(c, F, gt, 25)
    F.uncam()

def s_kharmas(F, lt, D, gt, sb):
    """big donkey hero shot: khar means donkey"""
    c = F.c
    F.cam(1.0+lt*0.035, 360, 900)
    sky(c, hx('#FFD38A'), hx('#FFF4D8'))
    F.glow(360, 820, 420, GOLD_L, 0.55)
    c.set_source_rgba(*hx('#E8C27A')); c.rectangle(-300, 1150, W+600, 600); c.fill()
    donkey(c, 330, 1260, 1.35, gt, happy=1.0)
    for j in range(5):
        a2 = gt*1.5+j*1.26
        c.arc(360+math.cos(a2)*260, 860+math.sin(a2)*90, 7, 0, 2*PI); c.set_source_rgba(1, 0.86, 0.35, 0.8); c.fill()
    F.uncam()

def s_lowsun(F, lt, D, gt, sb):
    """a pale low winter sun over the fields"""
    c = F.c
    F.cam(1.04+lt*0.01, 360, 760)
    sky(c, hx('#B8C8DC'), hx('#F4E6CC'))
    sun(c, F, 360, 700, 110, gt, g=0.25)
    c.set_source_rgba(1, 1, 1, 0.25); c.rectangle(-300, 600, W+600, 200); c.fill()
    hills(c, 1000, hx('#9CB88A'), hx('#7A9E6A'))
    trees(c, (60, 660), 1040, 0.8)
    for j in range(5):
        bx = (j*150+gt*30) % 900-100; by = 480+(j % 3)*40
        c.move_to(bx-14, by); c.curve_to(bx-7, by-8, bx-2, by-6, bx, by); c.curve_to(bx+2, by-6, bx+7, by-8, bx+14, by)
        c.set_source_rgba(*hx('#4A3A4A')); c.set_line_width(3); c.stroke()
    for k, x in enumerate((200, 520)):
        (TOWN1, MAID1)[k].draw(c, x, 1290, 0.62, dict(aR=0.9, eR=-2.0, aL=0.9, eL=2.0, eyes='open', look=(0, -0.6), mouth='flat', bob=breathe(gt, k)))
    F.uncam()

def s_hold(F, lt, D, gt, sb):
    """the wedding waits: bride and groom at the mandap, the priest raises his palm - not now"""
    c = F.c
    F.cam(1.12-lt*0.015, 360, 940)
    sky(c, hx('#F6D7A8'), hx('#FFF2DA'))
    c.set_source_rgba(*hx('#C8302A')); c.rectangle(-300, 1180, W+600, 600); c.fill()
    mandap(c, F, 360, 1180, 1.0, gt)
    hero(F, GROOM, 210, 1330, 0.7, dict(NAMASTE, eyes='open', mouth='flat', look=(1, 0), bob=breathe(gt)), col=GOLD_L, aura=0.3)
    hero(F, BRIDE, 510, 1330, 0.7, dict(NAMASTE, eyes='open', mouth='flat', look=(-1, 0), bob=breathe(gt, 1)), col=GOLD_L, aura=0.3)
    PRIEST.draw(c, 360, 1400, 0.6, dict(aR=2.7, eR=-0.4, handR='palm', eyes='open', mouth='flat', look=(0, 0), bob=breathe(gt, 2)))
    k = clamp((lt-0.6)/0.4)
    if k > 0:
        c.save(); c.translate(360, 760); c.scale(back(k), back(k))
        c.arc(0, 0, 70, 0, 2*PI); fill_stroke(c, WHITE, 5)
        c.set_source_rgba(*RED); c.rectangle(-30, -38, 20, 76); c.rectangle(10, -38, 20, 76); c.fill()
        c.restore()
    F.uncam()

def s_puja(F, lt, D, gt, sb):
    """puja, charity and devotion at the temple"""
    c = F.c
    t2 = at('puja', 24)+2.0
    F.cam(1.06+lt*0.015, 360, 920)
    sky(c, hx('#FFB86A'), hx('#FFF0C8')); sun(c, F, 600, 300, 90, gt, g=0.4)
    c.set_source_rgba(*hx('#E8C890')); c.rectangle(-300, 1150, W+600, 600); c.fill()
    temple(c, F, 360, 1160, 0.9, gt)
    for k, x in enumerate((120, 600)):
        diya(c, F, x, 1180, gt, 1.0); incense(c, x+30, 1170, gt, 0.8)
    TOWN2.draw(c, 150, 1380, 0.62, dict(NAMASTE, eyes='open', mouth='smile', look=(1, -0.3), bob=breathe(gt)))
    MAID2.draw(c, 570, 1380, 0.62, dict(NAMASTE, eyes='open', mouth='smile', look=(-1, -0.3), bob=breathe(gt, 1)))
    if lt > t2:
        q = clamp((lt-t2)/0.6)
        PRIEST.draw(c, 360, 1420, 0.6, dict(aR=1.2, eR=-0.6, handR='palm', eyes='open', mouth='smile', look=(0, 0), bob=breathe(gt, 2)), alpha=q)
    F.uncam()

def s_end(F, lt, D, gt, sb):
    """bright finale: Surya Dev's chariot with all seven horses at sunrise, petals, devotees with raised hands"""
    c = F.c
    F.cam(1.0+lt*0.015, 360, 900)
    sky(c, hx('#FF9E4A'), hx('#FFF2C0'))
    sun(c, F, 360, 520, 200, gt, g=0.5)
    cloud_floor(c, gt, 1080, 50)
    team(F, gt, 195, 1030, 0.82, 'horses', run=1.0, pose=dict(S_POSE, aR=2.7, eR=0.2, handR='palm'), aura=0.6)
    raise_ = ease(clamp((lt-at('end', 26))/0.8))
    for k, x in enumerate((60, 200, 520, 660)):
        (TOWN1, MAID1, TOWN2, MAID2)[k].draw(c, x, 1450+(k % 2)*25, 0.55,
            dict(aL=lerp(0.3, 2.6, raise_), eL=-0.3, aR=lerp(-0.3, -2.6, raise_), eR=0.3, eyes='open', mouth='smile', bob=breathe(gt, k)))
    for j in range(2): donkey(c, 250+j*240, 1330, 0.36, gt, happy=1.0, face=-1 if j else 1)
    petals(c, F, gt, 40)
    F.uncam()

SCENES = dict(hook=s_hook, seven=s_seven, nonstop=s_nonstop, tired=s_tired, thirst=s_thirst, pity=s_pity, lake=s_lake,
              cantstop=s_cantstop, donkeys=s_donkeys, yoke=s_yoke, struggle=s_struggle, dim=s_dim, month=s_month,
              rested=s_rested, kharmas=s_kharmas, lowsun=s_lowsun, hold=s_hold, puja=s_puja, end=s_end)
TRANS_IN = dict(seven='whip', nonstop='scroll', tired='page', thirst='whip', pity='bloom', lake='scroll', cantstop='whip', donkeys='page',
                yoke='chakra', struggle='whip', dim='page', month='scroll', rested='bloom', kharmas='chakra', lowsun='page', hold='scroll',
                puja='bloom', end='petals')
