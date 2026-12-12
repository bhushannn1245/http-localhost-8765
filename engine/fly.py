"""Flying Hanuman (user reference: horizontal flight, gada on shoulder, arm forward, legs trailing, scarf streaming)."""
from scenes import *
from lib import gada

def scarf(c, x0, y0, L, t, side=1, col=hx('#2A4AA8'), edge=GOLD):
    # ribbon trailing along +y (behind, in the rotated frame)
    pts = []
    for k in range(13):
        u = k/12; yy = y0+u*L; xx = x0+side*(u*24)+math.sin(t*9-u*6)*22*u
        pts.append((xx, yy))
    w = lambda u: 16*(1-u*0.6)
    c.new_path()
    for k, (xx, yy) in enumerate(pts): c.line_to(xx-w(k/12), yy)
    for k, (xx, yy) in reversed(list(enumerate(pts))): c.line_to(xx+w(k/12), yy)
    c.close_path(); fill_stroke(c, col, 3)
    c.set_source_rgba(*edge); c.set_line_width(3)
    c.new_path()
    for xx, yy in pts: c.line_to(xx+w(0)*0.5, yy)
    c.stroke()

class FlyHN(type(HN)):
    """Hanuman with the tail streaming up and back (flight)."""
    def back_items(self, p, po):
        def tail(c):
            c.move_to(-30, -175); c.curve_to(-70, -120, -150, -60, -190, 30); c.curve_to(-215, 90, -175, 120, -160, 92)
        c = p.c
        if p.mode == 'border':
            c.new_path(); tail(c); c.set_source_rgba(*CREAM); c.set_line_width(26); c.stroke()
        elif p.mode == 'silb':
            c.new_path(); tail(c); c.set_source_rgba(*p.rim); c.set_line_width(22); c.stroke()
        else:
            c.new_path(); tail(c); c.set_source_rgba(*OUT); c.set_line_width(18); c.stroke_preserve()
            c.set_source_rgba(*(BLACK if p.mode == 'sil' else WOOD[0])); c.set_line_width(11); c.stroke()
FHN = FlyHN()

FLY_POSE = dict(aR=2.5, eR=0.2, handR='palm', aL=0.95, eL=-2.25, handL='grip', holdL=gada, wL=-1.0,
                lL=0.04, kL=0.0, lR=-0.12, kR=0.55, eyes='open', mouth='smile', look=(1, -0.2), tilt=-1.05)

def fly(F, x, y, s, t, ang=1.42, pose=None, aura=0.6, col=hx('#FFB347'), trail=True):
    """x, y = body centre on screen; ang = body rotation (1.42 ~ horizontal, head to the right)."""
    c = F.c
    po = dict(FLY_POSE); po.update(pose or {})
    po['tilt'] = po.get('tilt', -1.05) if ang > 1 else -ang*0.7
    # power trail: golden streaks behind him
    if trail:
        dx, dy = -math.sin(ang), math.cos(ang)   # 'behind' direction on screen
        for k in range(7):
            ph = (t*3+k/7) % 1
            L = 160+120*((k*37) % 5)/5
            ox = (k-3)*14
            px, py = x+dx*(80+ph*380)+dy*0+(-dy)*ox, y+dy*(80+ph*380)+dx*ox*0
            c.move_to(px, py+ox); c.line_to(px+dx*L, py+ox+dy*L)
            c.set_source_rgba(1, 0.85, 0.45, 0.45*(1-ph)); c.set_line_width(5); c.stroke()
        F.glow(x+dx*160, y+dy*160, 220*s, hx('#FFB347'), 0.35)
    c.save(); c.translate(x, y); c.rotate(ang)
    scarf(c, -10*s, 60*s, 380*s, t, 1)
    scarf(c, 22*s, 60*s, 260*s, t+0.4, -1, hx('#C8202E'))
    hero(F, FHN, 0, 230*s, s, po, col=col, aura=aura)
    c.restore()
