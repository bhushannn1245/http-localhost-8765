"""Extra detail + power effects for Hanuman v2 (fill the screen, glow on power)."""
from fly import *
GLOW_LEVEL = 0.7

def power_aura(c, F, x, y, r, t, col=hx('#FFC24A'), a=1.0, spikes=22):
    a *= GLOW_LEVEL   # user rule 2026-12-12: glow a little softer than the Hanuman v2 reel
    F.glow(x, y, r*1.6, col, 0.55*a)
    F.glow(x, y, r*0.9, hx('#FFF2B0'), 0.45*a)
    # flickering flame tongues
    c.save(); c.translate(x, y)
    for layer, (sc, al, cc) in enumerate(((1.0, 0.35, col), (0.82, 0.45, hx('#FFE07A')))):
        c.new_path()
        for k in range(spikes*2+1):
            ang = k/(spikes*2)*2*PI
            fl = 0.5+0.5*math.sin(t*9+k*1.7+layer)*math.sin(t*5.3+k*0.9)
            rr = r*sc*(1.0+(0.28+0.18*fl if k % 2 == 0 else 0.02))
            c.line_to(math.cos(ang)*rr, math.sin(ang)*rr)
        c.close_path()
        c.set_source_rgba(*cc[:3], al*a); c.fill()
    # rotating dashed energy rings
    for k, (rr, sp) in enumerate(((r*1.25, 0.9), (r*1.45, -0.6))):
        c.set_source_rgba(1, 0.92, 0.6, 0.55*a); c.set_line_width(4)
        for j in range(10):
            a0 = t*sp+j*2*PI/10
            c.arc(0, 0, rr, a0, a0+0.35); c.stroke()
    # orbit sparks
    for j in range(12):
        ang = t*1.6+j*2*PI/12; rr = r*(1.15+0.2*math.sin(t*3+j))
        px, py = math.cos(ang)*rr, math.sin(ang)*rr*0.85
        c.arc(px, py, 4+2*math.sin(t*7+j), 0, 2*PI); c.set_source_rgba(1, 0.97, 0.8, 0.9*a); c.fill()
    c.restore()

def birds(c, t, n=6, y0=300, y1=560, seed=2, col=hx('#3A2030'), speed=40, a=0.8, s=1.0):
    r = np.random.default_rng(seed)
    for k in range(n):
        x = ((r.random()*900+t*speed*(0.7+r.random()*0.6)) % 1000)-140
        y = y0+r.random()*(y1-y0)+math.sin(t*1.3+k)*8
        f = math.sin(t*8+k*2)*0.6
        w = (14+r.random()*10)*s
        c.move_to(x-w, y-w*0.35*(1+f)); c.curve_to(x-w*0.5, y-w*0.5*(1+f), x-w*0.2, y-w*0.15, x, y)
        c.curve_to(x+w*0.2, y-w*0.15, x+w*0.5, y-w*0.5*(1+f), x+w, y-w*0.35*(1+f))
        c.set_source_rgba(*col[:3], a); c.set_line_width(3*s); c.stroke()

def far_mountains(c, y, c1=hx('#7A5A8A'), c2=hx('#5A3E70'), snow=hx('#F4ECF8'), a=1.0, seed=5):
    r = np.random.default_rng(seed)
    x = -200
    while x < W+200:
        w = 160+r.random()*160; h = 120+r.random()*170
        c.move_to(x, y); c.line_to(x+w/2, y-h); c.line_to(x+w, y); c.close_path()
        c.set_source_rgba(*c1[:3], a); c.fill()
        c.move_to(x+w/2, y-h); c.line_to(x+w, y); c.line_to(x+w*0.55, y); c.close_path()
        c.set_source_rgba(*c2[:3], a); c.fill()
        c.move_to(x+w/2, y-h); c.line_to(x+w/2-w*0.14, y-h*0.72); c.line_to(x+w/2-w*0.03, y-h*0.78); c.line_to(x+w/2+w*0.08, y-h*0.7); c.close_path()
        c.set_source_rgba(*snow[:3], 0.9*a); c.fill()
        x += w*0.62

def pines(c, y, t, n=14, col=hx('#2E5A3A'), s=1.0, seed=3):
    r = np.random.default_rng(seed)
    for k in range(n):
        x = -40+k*(W+80)/n+r.random()*30; h = (60+r.random()*50)*s
        for j in range(3):
            yy = y-h*j*0.3
            c.move_to(x-h*0.32*(1-j*0.2), yy); c.line_to(x, yy-h*0.55); c.line_to(x+h*0.32*(1-j*0.2), yy); c.close_path()
        c.set_source_rgba(*col[:3], 1); c.fill()

def flowers_fg(c, y, t, seed=4, n=26, cols=(hx('#F2A12A'), hx('#E8452E'), hx('#F7D046'))):
    r = np.random.default_rng(seed)
    c.set_source_rgba(*hx('#2E6A34')); c.rectangle(-300, y, W+600, 600); c.fill()
    for k in range(70):  # grass blades
        x = -20+k*(W+40)/70+r.random()*8; h = 30+r.random()*45; sw = math.sin(t*2+k*0.7)*6
        c.move_to(x-5, y+4); c.curve_to(x, y-h*0.5, x+sw, y-h*0.8, x+sw*1.5, y-h); c.line_to(x+5, y+4); c.close_path()
        c.set_source_rgba(*hx('#3E8A40' if k % 2 else '#2A6E36')); c.fill()
    for k in range(n):
        x = r.random()*W; yy = y-10+r.random()*40; s = 7+r.random()*7; cc = cols[k % len(cols)]
        for j in range(6):
            ang = j*PI/3+t*0.3
            c.arc(x+math.cos(ang)*s, yy+math.sin(ang)*s, s*0.7, 0, 2*PI); c.set_source_rgba(*cc); c.fill()
        c.arc(x, yy, s*0.55, 0, 2*PI); c.set_source_rgba(*hx('#7A3A10')); c.fill()

CHEER = [dict(aL=2.5, aR=2.5, handL='palm', handR='palm', mouth='open'),
         dict(aL=0.4, aR=2.7, handR='fist', mouth='smile'),
         dict(aL=2.7, aR=0.4, handL='fist', mouth='smile'),
         dict(NAMASTE, mouth='smile')]

def vanara_crowd(F, gt, xs, y, s=0.55, look=(0, -1), cheer=1.0, aura=0.15, seed=0):
    for k, x in enumerate(xs):
        po = dict(CHEER[(k+seed) % 4]) if cheer > 0.5 else dict(aL=0.3, aR=0.3)
        po.update(look=look, eyes='open', bob=breathe(gt, k)+(-abs(math.sin(gt*4+k))*14*cheer if k % 2 == 0 else 0))
        hero(F, HN, x, y+((k*29) % 30), s*(0.92+0.08*((k*7) % 3)), po, col=hx('#FFB347'), aura=aura, stroke=0.5)

def lotus_pond(c, F, y, t):
    c.set_source_rgba(*hx('#3A8AB0')); c.rectangle(-300, y, W+600, 400); c.fill()
    for k in range(6):
        c.set_source_rgba(1, 1, 1, 0.25); c.set_line_width(2)
        yy = y+20+k*30; c.move_to(-50+(t*20+k*40) % 120, yy); c.line_to(W, yy); c.stroke()
    for k, (x, yy) in enumerate(((90, y+60), (250, y+110), (470, y+70), (630, y+120))):
        c.save(); c.translate(x, yy); c.scale(1, 0.35); c.arc(0, 0, 42, 0, 2*PI); c.restore(); c.set_source_rgba(*hx('#3E8A40')); c.fill()
        lotus(c, x, yy-6, 0.42)
