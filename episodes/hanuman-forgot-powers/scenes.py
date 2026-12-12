"""Why Hanuman forgot his powers - 12 scenes (Valmiki Ramayana, Kishkindha Kanda 66-67, Uttara Kanda 35-36)."""
import sys, json
sys.path.insert(0, '/home/claude/vivah')
from base import *
from scenes2 import fog, back_row, front_row, lightning, petals, Sage as _S

_FCUR = [None]

# ---------------------------------------------------------------- cast
HN = Hanuman()
JAMB = Sage(beard=True, cloth='#6B4A2A', sash='#E8B04C', hair='#2A1A10', skin=(hx('#5E3B22'), hx('#472B17'), hx('#7A5232')))
INDRA = Prince(WOOD, '#E8B04C', 112)
VAYU = Sage(cloth='#8FC8EE', sash='#F4FAFF', hair='#E8F4FF', skin=(hx('#9FC6E8'), hx('#7FA8CE'), hx('#C4DEF4')))
RISHI1 = Sage(beard=True, cloth='#E8732A', sash='#C8202E', hair='#EEEEEE')
RISHI2 = Sage(beard=True, cloth='#F0E6D2', sash='#E8732A', hair='#DDDDDD')
RISHI3 = Sage(beard=True, cloth='#E8B04C', sash='#8E3FB0', hair='#F4F4F4')
DEVA1 = Prince(WOOD, '#2F7FBF', 80); DEVA2 = Prince(WOOD, '#C8202E', 80); DEVA3 = Prince((hx('#F2D9A0'), hx('#D9BC80'), hx('#FFF0C8')), '#F4F4F4', 70)
CHILD_POSE = dict(eyes='open', mouth='smile')
SEA_C = (hx('#1E4C7A'), hx('#2E6FA6'), hx('#8FD3F0'))

def vajra(p, side):
    p.part(lambda cc: rrect(cc, -6, -60, 12, 120, 5), GOLD, lw=2.5)
    for sgn in (-1, 1):
        def prong(cc, sgn=sgn):
            cc.move_to(-16, sgn*60); cc.curve_to(-20, sgn*92, -6, sgn*104, 0, sgn*120); cc.curve_to(6, sgn*104, 20, sgn*92, 16, sgn*60); cc.close_path()
        p.part(prong, GOLD_L, lw=2.5)

def kamandal(p, side):
    p.part(lambda cc: (cc.save(), cc.scale(1, 0.85), cc.arc(0, 18, 22, 0, 2*PI), cc.restore()), hx('#8A4A20'), lw=2.5)
    p.part(lambda cc: rrect(cc, -6, -20, 12, 22, 4), hx('#8A4A20'), lw=2.5)

# ---------------------------------------------------------------- props
def sea(c, F, t, y, top=SEA_C[1], deep=SEA_C[0], foam=SEA_C[2], a=1.0):
    pat = cairo.LinearGradient(0, y, 0, H+200)
    pat.add_color_stop_rgba(0, *top[:3], a); pat.add_color_stop_rgba(1, *deep[:3], a)
    c.set_source(pat); c.rectangle(-500, y, W+1000, H+600); c.fill()
    for k in range(9):
        yy = y+14+k*k*9; amp = 3+k*1.2; wl = 60+k*18
        c.set_source_rgba(*foam[:3], a*(0.55-k*0.04)); c.set_line_width(1.5+k*0.35)
        x0 = -500+((t*(18+k*6)) % wl)
        c.move_to(x0, yy)
        x = x0
        while x < W+500:
            c.curve_to(x+wl*0.25, yy-amp, x+wl*0.75, yy+amp, x+wl, yy); x += wl
        c.stroke()

def rock(c, x, y, w, h, col=hx('#3A2A3A')):
    c.move_to(x-w/2, y); c.curve_to(x-w/2, y-h*0.8, x-w*0.2, y-h, x+w*0.05, y-h); c.curve_to(x+w*0.35, y-h, x+w/2, y-h*0.6, x+w/2, y)
    c.close_path(); fill_stroke(c, col, 3)
    c.set_source_rgba(1, 1, 1, 0.08); c.move_to(x-w*0.3, y-h*0.7); c.line_to(x+w*0.05, y-h*0.92); c.set_line_width(5); c.stroke()

def lanka(c, F, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.push_group()
    for dx, w, h in ((-90, 40, 70), (-40, 50, 120), (20, 60, 160), (80, 44, 95), (130, 36, 60)):
        c.rectangle(dx-w/2, -h, w, h); c.set_source_rgba(*hx('#E8B04C')); c.fill()
        c.arc(dx, -h, w*0.42, PI, 2*PI); c.fill()
        c.move_to(dx-4, -h-w*0.42); c.line_to(dx, -h-w*0.42-24); c.line_to(dx+4, -h-w*0.42); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()
    F.glow(x, y-60*s, 160*s, GOLD, 0.45*a)

def hut(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.rectangle(-60, -70, 120, 70); fill_stroke(c, hx('#B07A44'), 3)
    c.move_to(-82, -66); c.line_to(0, -150); c.line_to(82, -66); c.close_path(); fill_stroke(c, hx('#D9B060'), 3)
    c.set_source_rgba(*hx('#9A7A30')); c.set_line_width(2)
    for k in range(-3, 4):
        c.move_to(k*18, -66); c.line_to(0, -148); c.stroke()
    rrect(c, -18, -50, 36, 50, 10); fill_stroke(c, hx('#3A2010'), 3)
    c.restore()

def tree(c, x, y, s=1.0, sway=0.0, col=hx('#2E7A4A')):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.rectangle(-9, -120, 18, 120); fill_stroke(c, hx('#6B3E1E'), 3)
    c.translate(0, -130); c.rotate(sway)
    for cx, cy, r in ((-40, 10, 46), (36, 6, 44), (0, -30, 56), (-10, 24, 40), (28, 30, 34)):
        c.arc(cx, cy, r, 0, 2*PI)
    fill_stroke(c, col, 3)
    c.restore()

def swirl(c, x, y, r, t, a=0.7, col=hx('#DDF2FF')):
    c.set_source_rgba(*col[:3], a); c.set_line_width(3.5)
    for k in range(3):
        rr = r*(1-k*0.25); ph = t*2+k
        c.arc(x, y, rr, ph, ph+PI*1.2); c.stroke()

def speed_lines(c, cx, cy, t, a=0.6, n=26, seed=3):
    r = np.random.default_rng(seed)
    for k in range(n):
        ang = r.random()*2*PI; d0 = 220+r.random()*200; L = 120+r.random()*220
        ph = (t*2.2+r.random()) % 1
        d = d0+ph*500
        c.move_to(cx+math.cos(ang)*d, cy+math.sin(ang)*d); c.line_to(cx+math.cos(ang)*(d+L), cy+math.sin(ang)*(d+L))
        c.set_source_rgba(1, 1, 1, a*(1-ph)); c.set_line_width(3); c.stroke()

def eyes_glow(c, F, x, y, s, col=GOLD_L):
    ey = y-s*368
    for d in (-23, 23):
        F.glow(x+d*s, ey, 40*s, col, 1); c.arc(x+d*s, ey, 8*s, 0, 2*PI); c.set_source_rgba(1, 0.95, 0.7, 1); c.fill()

def vanara_row(F, gt, xs, y, s=0.6, rim=hx('#8A7AB8'), look=(0, 0)):
    for k, x in enumerate(xs):
        HN.draw(F.c, x, y+((k*29) % 30), s*(0.92+0.08*((k*7) % 3)), dict(bob=breathe(gt, k), look=look), mode='sil', rim=rim)

def sub_t(subs, i, default):
    return subs[i] if len(subs) > i else default

# ---------------------------------------------------------------- scenes
def s_hook(F, lt, D, gt, subs):
    c = F.c
    rv = sub_t(subs, 1, D*0.62)
    F.cam(1.1+lt*0.02, 360, 880)
    sky(c, hx('#0C0820'), hx('#2A1A4A'))
    stars(c, gt); moon(c, F, 520, 520, 120, hx('#D8CCAA'))
    cloud(c, 120+lt*6, 640, 1.1, hx('#3A2A60'))
    sea(c, F, gt, 900, hx('#1A2A55'), hx('#0A1028'), hx('#6A8AC8'))
    lanka(c, F, 600, 905, 0.35, 0.6)
    rock(c, 330, 1260, 420, 230, hx('#1A1428'))
    q = lt > rv
    pose = dict(seated=True, aL=0.5, eL=-1.2, aR=0.4, eR=-1.5, handR='palm', look=(0.6, 0.4), eyes='open', mouth='flat', bob=breathe(gt)*0.4)
    if not q:
        HN.draw(c, 330, 1080, 1.0, pose, mode='sil', rim=GOLD_L); eyes_glow(c, F, 330, 1080+120*1.0*0+0, 1.0)
    else:
        hero(F, HN, 330, 1080, 1.0, pose, col=hx('#FFB347'), aura=0.35*clamp((lt-rv)/0.6))
        for k in range(3):
            tt = lt-rv-k*0.25
            if tt > 0:
                qmark(c, 470+k*55, 640-k*70-tt*30, 1.2+0.2*k, clamp(tt/0.3)*clamp((D-lt)/0.4))
    front_row(F, gt, (-30, 90, 640, 760), 1560, 0.72, rim=hx('#6A5AA8'), chars=(HN,))
    particles(c, F, gt, 25, hx('#BFD8FF'))
    F.uncam()

def s_shore(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12-lt*0.01, 360, 900)
    sky(c, hx('#3A1E5A'), hx('#E2804A'), -100, 1000)
    sun(c, F, 360, 840, 110, gt, g=0.25)
    sea(c, F, gt, 860)
    lanka(c, F, 610, 866, 0.28, 0.55)
    c.set_source_rgba(*hx('#E6C48A')); c.rectangle(-500, 1080, W+1000, 700); c.fill()
    back_row(F, gt, [(110, HN, dict(look=(1, -0.5))), (220, HN, dict(look=(1, -1))), (500, JAMB, dict(look=(-1, 0)))], 1110, 0.5, fogcol=hx('#C97A5A'), fa=0.3)
    # monkeys trying and failing
    for k, x in enumerate((180, 300)):
        ph = (lt*0.8+k*0.5) % 1.6
        jy = -math.sin(min(ph, 1)*PI)*140 if ph < 1 else 0
        hero(F, HN, x, 1240+jy, 0.62, dict(aL=2.4, aR=2.4, handL='palm', handR='palm', eyes='open', mouth='open' if jy < -60 else 'smile', bob=breathe(gt, k)), aura=0.15, stroke=0.4)
        if 0.9 < ph < 1.3: red_x = True
    # Hanuman quiet to one side
    hero(F, HN, 560, 1260, 0.78, dict(seated=True, aL=0.4, eL=-1.3, aR=0.4, eR=-1.3, look=(-0.4, 0.6), eyes='open', mouth='flat', bob=breathe(gt, 2)*0.4), col=hx('#FFB347'), aura=0.3)
    front_row(F, gt, (-20, 100, 620, 750), 1580, 0.72, chars=(HN,))
    particles(c, F, gt, 20, hx('#FFD9A0'))
    F.uncam()

def s_sun(F, lt, D, gt, subs):
    c = F.c
    u = ease(clamp((lt-0.6)/max(0.8, D-0.9)))
    F.cam(lerp(1.0, 1.25, u), 360, lerp(900, 700, u))
    sky(c, hx('#5A1A3A'), hx('#F0A048'))
    sun(c, F, 470, 470, lerp(110, 170, u), gt, g=0.5)
    cloud(c, 150-gt*8, 820, 1.1, hx('#F4A070')); cloud(c, 620+gt*6, 980, 0.9, hx('#E88A60'))
    c.set_source_rgba(*hx('#5A2A3A')); c.move_to(-500, 1350); c.curve_to(100, 1150, 400, 1220, 1200, 1180); c.line_to(1200, 1800); c.line_to(-500, 1800); c.close_path(); c.fill()
    x = lerp(220, 410, u); y = lerp(1180, 610, u)
    if u > 0.02:
        for k in range(5):  # afterimage trail
            uu = max(0, u-0.05*(k+1)); xx = lerp(220, 410, uu); yy = lerp(1180, 610, uu)
            HN.draw(c, xx, yy, 0.5, dict(aL=2.9, aR=2.9, handL='palm', handR='palm', lL=0.4, lR=-0.2), mode='sil', rim=GOLD_L, alpha=0.18*(1-k/5))
    hero(F, HN, x, y, 0.5, dict(aL=2.9, eL=0.1, aR=2.9, eR=0.1, handL='palm', handR='palm', lL=0.5, kL=0.6, lR=-0.2, eyes='open', mouth='open' if u > 0.2 else 'smile', look=(1, -1)), col=hx('#FFB347'), aura=0.5)
    if u < 0.1:
        c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4)
        for k in range(3): c.arc(220, 1190, 30+k*18+lt*30, PI*1.1, PI*1.9); c.stroke()
    particles(c, F, gt, 30, hx('#FFE0A0'))
    F.uncam()

def s_indra(F, lt, D, gt, subs):
    c = F.c
    hitT = min(D*0.45, sub_t(subs, 1, D*0.45)-0.3) if len(subs) > 1 else D*0.4
    q = lt-hitT
    sh = (math.sin(gt*90)*12*clamp(1-q/0.45), 0) if 0 < q < 0.45 else (0, 0)
    F.cam(1.1, 360, 760, shake=sh)
    sky(c, hx('#2A1444'), hx('#C06048'))
    sun(c, F, 560, 420, 140, gt, g=0.35)
    cloud(c, 150, 600, 1.5, hx('#F0E6FF')); cloud(c, 250, 640, 1.2, hx('#E0D2F4'))
    hero(F, INDRA, 190, 640, 0.62, dict(aR=2.2 if q < 0 else 1.2, eR=-0.6, handR='grip', holdR=vajra, aL=0.4, eyes='open', mouth='flat', look=(1, 0)), col=GOLD_L, aura=0.45)
    if q < 0:
        hero(F, HN, 470, 760, 0.48, dict(aL=2.9, aR=2.9, handL='palm', handR='palm', lL=0.4, eyes='open', mouth='open', look=(1, -1)), col=hx('#FFB347'), aura=0.4)
        if lt > hitT-0.5:
            a = clamp((lt-(hitT-0.5))/0.5)
            lightning(c, F, 240, 560, lerp(240, 470, a), lerp(560, 600, a), int(gt*10), 1.0, GOLD_L)
    else:
        fall = ease(clamp(q/1.4))
        x = lerp(470, 430, fall); y = lerp(760, 1240, fall)
        hero(F, HN, x, y, 0.48, dict(aL=1.4, aR=1.0, lL=0.3, tilt=fall*1.4, eyes='closed', mouth='flat'), col=hx('#FFB347'), aura=0.25, alpha=1.0)
        for k in range(3):
            qq = q-k*0.1
            if 0 < qq < 0.7: ring(c, 470, 600, 30+qq*500, 7, GOLD_L, 1-qq/0.7)
        if q > 0.6:
            k = back(clamp((q-0.6)/0.4))
            c.save(); c.translate(x+42, y-330*0.48); c.scale(k, k)
            c.arc(0, 0, 16, 0, 2*PI); c.set_source_rgba(1, 0.85, 0.4, 0.9); c.fill(); c.restore()
            F.glow(x+42, y-330*0.48, 60, GOLD_L, 0.6*k)
    c.set_source_rgba(*hx('#3A1830')); c.rectangle(-500, 1280, W+1000, 600); c.fill()
    particles(c, F, gt, 20)
    F.uncam()
    return 0.6 if 0 <= q < 0.1 else 0.0

def s_vayu(F, lt, D, gt, subs):
    c = F.c
    bt = sub_t(subs, 1, D*0.5)
    bless = lt > bt
    F.cam(1.12+lt*0.015, 360, 880)
    if not bless:
        sky(c, hx('#2A2A3A'), hx('#6A6A7A'))
    else:
        sky(c, hx('#3A1E6A'), hx('#F0B060'))
    c.set_source_rgba(*hx('#3A3A44' if not bless else '#4A2A3A')); c.rectangle(-500, 1150, W+1000, 700); c.fill()
    for k, x in enumerate((60, 660)):
        tree(c, x, 1180, 1.1, sway=0.0 if not bless else math.sin(gt*2+k)*0.05, col=hx('#4A5A4A' if not bless else '#2E7A4A'))
    if bless:
        back_row(F, gt, [(150, DEVA1, NAMASTE), (270, DEVA3, dict(aR=2.4, handR='palm')), (450, DEVA2, dict(aR=2.4, handR='palm')), (570, RISHI1, NAMASTE)], 1050, 0.5, fogcol=hx('#6A3A8A'), fa=0.25)
    hero(F, VAYU, 360, 1240, 0.95, dict(aL=0.9, eL=-1.6, aR=0.9, eR=-1.6, eyes='open', mouth='flat' if not bless else 'smile', look=(0, 0.5)), col=hx('#CDEBFF'), aura=0.45)
    HN.draw(c, 360, 1060, 0.42, dict(tilt=1.45, eyes='closed' if not bless else 'open', mouth='smile'))
    if not bless:
        for k in range(5):
            swirl(c, 120+k*130, 520+((k*97) % 160), 40, 0.0, 0.35)  # frozen wind
        c.set_source_rgba(0.1, 0.1, 0.15, 0.25); c.paint()
    else:
        q = lt-bt
        for k in range(6):  # boons arriving as golden orbs
            ph = clamp((q-k*0.25)/0.9)
            if ph > 0:
                sx, sy = (150, 270, 450, 570, 210, 510)[k], 820
                x = lerp(sx, 360, ease(ph)); y = lerp(sy, 1000, ease(ph))
                c.arc(x, y, 12, 0, 2*PI); c.set_source_rgba(1, 0.9, 0.5, 1-ph*0.6); c.fill(); F.glow(x, y, 50, GOLD_L, 0.8)
        F.glow(360, 1000, 120, GOLD_L, 0.5*clamp(q/1.5))
        petals(c, F, gt, 18, seed=4, a=0.7)
    F.uncam()

def s_mischief(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12, 360, 900)
    sky(c, hx('#7AC0E8'), hx('#F4E0B0'))
    cloud(c, 160+gt*6, 520, 1.0, hx('#FFFFFF')); cloud(c, 560-gt*5, 600, 0.8, hx('#FFF4E6'))
    c.set_source_rgba(*hx('#8AB060')); c.rectangle(-500, 1100, W+1000, 700); c.fill()
    tree(c, 640, 1110, 1.2); hut(c, 120, 1110, 1.1)
    hero(F, RISHI1, 230, 1250, 0.72, dict(seated=True, aL=0.4, eL=-1.5, aR=0.4, eR=-1.5, eyes='closed' if lt < D*0.5 else 'open', mouth='flat' if lt < D*0.5 else 'open', look=(1, -1)), aura=0.2)
    hero(F, RISHI2, 470, 1250, 0.72, dict(seated=True, aL=0.4, eL=-1.5, aR=0.4, eR=-1.5, eyes='closed' if lt < D*0.6 else 'open', mouth='flat', look=(-1, -1)), aura=0.2)
    # little Hanuman bouncing around, tugging things
    ph = lt*1.6
    x = 360+math.sin(ph*1.3)*170; y = 1130-abs(math.sin(ph*PI*0.9))*240
    hero(F, HN, x, y, 0.42, dict(aL=2.6, aR=2.2, handL='palm', handR='grip', holdR=kamandal, lL=0.5, kL=0.5, eyes='open', mouth='smile', look=(math.cos(ph), 0)), col=hx('#FFB347'), aura=0.3)
    for k in range(3):   # flying leaves / spilled water
        tt = (lt*0.9+k*0.33) % 1
        c.arc(lerp(x, x+(k-1)*120, tt), lerp(y-60, y+200, tt*tt), 7, 0, 2*PI); c.set_source_rgba(0.5, 0.8, 1, 1-tt); c.fill()
    particles(c, F, gt, 15, hx('#FFFFFF'))
    F.uncam()

def s_curse(F, lt, D, gt, subs):
    c = F.c
    q = ease(clamp((lt-0.3)/max(0.8, D-0.8)))
    F.cam(1.15+lt*0.02, 360, 900)
    sky(c, hx('#1A0E2A'), hx('#4A2A5A'))
    stars(c, gt, 0.6)
    c.set_source_rgba(*hx('#2A1E2A')); c.rectangle(-500, 1150, W+1000, 700); c.fill()
    for k, (x, ch) in enumerate(((160, RISHI1), (560, RISHI2))):
        hero(F, ch, x, 1250, 0.78, dict(aR=2.5, eR=-0.2, handR='palm', aL=0.3, eyes='open', mouth='flat', look=(1 if x < 360 else -1, 0)), aura=0.35, col=hx('#C8A8FF'))
    back_row(F, gt, [(260, RISHI3, dict(aR=2.3, handR='palm')), (460, RISHI1, dict(aL=2.3, handL='palm'))], 1110, 0.5, fogcol=hx('#2A1840'), fa=0.4)
    # Hanuman's glow fades: power forgotten
    aura = lerp(0.7, 0.05, q)
    hero(F, HN, 360, 1200, 0.55, dict(eyes='open' if q < 0.8 else 'calm', mouth='open' if q < 0.5 else 'flat', look=(0, -0.5)), col=hx('#FFB347'), aura=aura)
    for k in range(3):  # curse rings tighten around him
        r = lerp(300, 120, q)+k*30
        c.set_source_rgba(0.75, 0.6, 1, 0.5*(1-q*0.6)); c.set_line_width(4); c.arc(360, 1050, r, gt*0.8+k, gt*0.8+k+PI*1.4); c.stroke()
    F.glow(360, 1050, lerp(260, 80, q), hx('#B48CFF'), 0.6)
    particles(c, F, gt, 20, hx('#C8A8FF'))
    F.uncam()

def s_jambavan(F, lt, D, gt, subs):
    c = F.c
    st = sub_t(subs, 1, D*0.5)
    F.cam(1.15, 360, 900)
    sky(c, hx('#2A1E5A'), hx('#E2804A'), -100, 1000)
    sun(c, F, 360, 860, 100, gt, g=0.2)
    sea(c, F, gt, 880)
    c.set_source_rgba(*hx('#E6C48A')); c.rectangle(-500, 1080, W+1000, 700); c.fill()
    hero(F, JAMB, 210, 1250, 0.82, dict(aR=1.9, eR=-0.9, handR='palm', aL=0.3, eyes='open', mouth='open' if int(lt*5) % 2 else 'smile', look=(1, 0)), aura=0.3)
    stand = lt > st
    if not stand:
        hero(F, HN, 500, 1260, 0.8, dict(seated=True, aL=0.4, eL=-1.3, aR=0.4, eR=-1.3, look=(-1, 0), eyes='open', mouth='flat'), col=hx('#FFB347'), aura=0.3)
    else:
        q = lt-st
        hero(F, HN, 500, 1260, 0.86, dict(aL=0.6, aR=1.2, eR=-1.0, handR='fist', look=(-0.5, -0.5), eyes='open', mouth='smile'), col=hx('#FFB347'), aura=lerp(0.3, 0.7, clamp(q/1.2)))
    # memory bubbles: sun and thunderbolt
    for k, (bx, by) in enumerate(((330, 700), (450, 600))):
        a = clamp((lt-0.4-k*0.5)/0.4)*clamp((D-lt)/0.4)
        if a > 0:
            c.arc(bx, by, 62, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.85*a); c.fill_preserve(); c.set_source_rgba(*OUT[:3], a); c.set_line_width(3); c.stroke()
            if k == 0:
                c.arc(bx, by, 32, 0, 2*PI); c.set_source_rgba(1, 0.6, 0.2, a); c.fill()
            else:
                c.save(); c.translate(bx, by); c.rotate(0.6); c.scale(0.4, 0.4)
                c.rectangle(-6, -60, 12, 120); c.set_source_rgba(0.9, 0.7, 0.2, a); c.fill(); c.restore()
    front_row(F, gt, (-20, 120, 620, 760), 1580, 0.72, chars=(HN,))
    F.uncam()

def s_grow(F, lt, D, gt, subs):
    c = F.c
    g = ease(clamp((lt-0.2)/max(0.8, D*0.7)))
    sh = (math.sin(gt*60)*6*g*(1-g)*4, 0)
    F.cam(lerp(1.15, 0.85, g), 360, lerp(900, 760, g), shake=sh)
    sky(c, hx('#3A1E5A'), hx('#F0904A'), -300, 1100)
    sun(c, F, 360, 600, 160, gt, g=0.35)
    sea(c, F, gt, 900)
    c.set_source_rgba(*hx('#E6C48A')); c.rectangle(-800, 1100, W+1600, 900); c.fill()
    s = lerp(0.85, 2.0, g)
    hero(F, HN, 360, 1300, s, dict(aL=0.5, eL=0.2, aR=2.5, eR=0.1, handR='fist', eyes='open', mouth='smile', look=(0, -0.3), bob=breathe(gt)), col=hx('#FFB347'), aura=lerp(0.4, 0.8, g))
    for k in range(3):
        qq = (lt*0.8-k*0.33) % 1
        ring(c, 360, 1300, 60+qq*900, 6, GOLD_L, (1-qq)*g)
    vanara_row(F, gt, (40, 120, 600, 680), 1330, 0.45, rim=GOLD_L, look=(0, -1))
    particles(c, F, gt, 35)
    F.uncam()

def s_leap(F, lt, D, gt, subs):
    c = F.c
    u = clamp(lt/D)
    F.cam(1.0, 360, 760)
    sky(c, hx('#1E1A4A'), hx('#E07A4A'))
    stars(c, gt, 0.4)
    for k in range(4):
        cloud(c, ((600-gt*260-k*300) % 1400)-300, 420+k*170, 1.0+0.2*k, hx('#F0B090'), 0.8)
    sea(c, F, gt*3, 1050)
    lanka(c, F, lerp(820, 560, u), 1060, lerp(0.4, 0.75, u), 1.0)
    speed_lines(c, 300, 720, gt, 0.5)
    hero(F, HN, 300, 860+math.sin(gt*2)*12, 0.95, dict(aL=2.8, eL=0.0, aR=0.6, eR=-0.4, handL='fist', lL=0.9, kL=0.9, lR=0.2, kR=0.2, tilt=0.75, eyes='open', mouth='smile', look=(1, 0)), col=hx('#FFB347'), aura=0.6)
    particles(c, F, gt, 30, hx('#FFE0A0'))
    F.uncam()

def s_lesson(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.1+lt*0.02, 360, 860)
    sky(c, hx('#2A0E30'), hx('#7A3A3A'))
    F.glow(360, 760, 420, GOLD, 0.35)
    book(c, 360, 1050, 1.6, 1.0)
    F.glow(360, 980, 200, GOLD_L, 0.6)
    HN.draw(c, 360, 960, 0.6, dict(NAMASTE, eyes='closed', mouth='smile'), mode='sil', rim=GOLD_L)
    q = clamp((lt-sub_t(subs, 1, D*0.4))/0.8)
    if q > 0:
        F.glow(360, 960-0.6*250, 90*q, hx('#FFF2B0'), 0.9*q)   # strength inside
    front_row(F, gt, (-20, 100, 620, 740), 1570, 0.72, rim=GOLD_L)
    particles(c, F, gt, 30)
    F.uncam()

def s_end(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12+lt*0.02, 360, 900)
    sky(c, hx('#2A0E30'), hx('#E06A3A'), -100, 1100)
    sun(c, F, 360, 720, 280, gt, g=0.15)
    c.set_source_rgba(*hx('#200814')); c.rectangle(-300, 1080, W+600, 600); c.fill()
    HN.draw(c, 360, 1220, 1.0, dict(aR=2.5, eR=0.1, handR='palm', bob=breathe(gt)), mode='sil', rim=GOLD_L)
    eyes_glow(c, F, 360, 1220, 1.0)
    vanara_row(F, gt, (80, 180, 540, 640), 1230, 0.52, rim=GOLD_L)
    front_row(F, gt, (-20, 100, 230, 490, 620, 740), 1560, 0.76, rim=GOLD_L, raise_=ease(clamp((lt-sub_t(subs, 1, D*0.5))/0.8)))
    petals(c, F, gt, 25, seed=9, a=0.8)
    F.uncam()

SCENES = dict(hook=s_hook, shore=s_shore, sun=s_sun, indra=s_indra, vayu=s_vayu, mischief=s_mischief, curse=s_curse,
              jambavan=s_jambavan, grow=s_grow, leap=s_leap, lesson=s_lesson, end=s_end)
ORDER = ['hook', 'shore', 'sun', 'indra', 'vayu', 'mischief', 'curse', 'jambavan', 'grow', 'leap', 'lesson', 'end']
TRANS_IN = dict(shore='scroll', sun='bloom', indra='lightning', vayu='whip', mischief='petals', curse='burn',
                jambavan='page', grow='chakra', leap='whip', lesson='page', end='burn')

def timeline(path='timing.json'):
    T = json.load(open(path))
    L = T['paras']; out = []
    for i, p in enumerate(L):
        st = 0.0 if i == 0 else p['start']-0.12
        en = T['total'] if i == len(L)-1 else L[i+1]['start']-0.12
        out.append((ORDER[i], st, en, [s-st for s in p['subs']]))
    return out, T['total']
