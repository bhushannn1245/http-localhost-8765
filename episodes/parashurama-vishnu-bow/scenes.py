"""Parashurama and the bow of Vishnu - 12 scenes (Valmiki Ramayana, Bala Kanda 74-77)."""
import sys, json
sys.path.insert(0, '/home/claude/vivah')
from base import *
from scenes2 import (fog, back_row, front_row, lightning, petals, bow_at, RAM, LAK, BHA, SHA, SITA, URM, VIS,
                     COURT1, COURT2, TOWN1, TOWN2, GUARD, GUARD_POSE, MAID1, SHIVA_C)

_FCUR = [None]

# ---------------------------------------------------------------- cast
PARASHU = Sage(beard=False, cloth='#C8502A', sash='#7A3B1A', hair='#2A160C',
               skin=(hx('#B8743E'), hx('#94562A'), hx('#D9965C')))
DASH = King()
VARUNA = Sage(beard=True, cloth='#E8F4FF', sash='#1F66C9', hair='#DDEBFF', skin=(hx('#4A8FC8'), hx('#3672A8'), hx('#7AB4E4')))
DEVA1 = Prince(WOOD, '#2F7FBF', 80); DEVA2 = Prince(WOOD, '#C8202E', 80)
APS = SITA.__class__('#E86AA8', '#E8B04C')
GOLD_BOW = hx('#FFD98A')
STORM = hx('#9A7A5A')

def parashu(p, side):
    """axe: long wooden haft + crescent blade"""
    p.part(lambda cc: rrect(cc, -5, -170, 10, 230, 4), hx('#6B3415'), lw=2.5)
    def blade(cc):
        cc.move_to(4, -160); cc.curve_to(60, -190, 78, -130, 70, -100); cc.curve_to(50, -118, 24, -118, 4, -112); cc.close_path()
    p.part(blade, hx('#D8DCE4'), lambda cc: (cc.set_source_rgba(*hx('#A8AEB8')), cc.rectangle(30, -200, 60, 120), cc.fill()), lw=3)

def vbow(p, side):
    """Vishnu's bow (gold), held in the hand"""
    bow(p, side)

def arrow_h(c, x, y, L, a=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.set_source_rgba(*OUT[:3], a); c.set_line_width(7); c.move_to(-L/2, 0); c.line_to(L/2, 0); c.stroke()
    c.set_source_rgba(*GOLD_L[:3], a); c.set_line_width(3.5); c.move_to(-L/2, 0); c.line_to(L/2, 0); c.stroke()
    c.move_to(L/2+22, 0); c.line_to(L/2-4, -10); c.line_to(L/2-4, 10); c.close_path(); fill_stroke(c, hx('#D8DCE4'), 2.5)
    for s in (-1, 1):
        c.move_to(-L/2, 0); c.line_to(-L/2-14, s*12); c.line_to(-L/2+18, 0); c.close_path(); c.set_source_rgba(*hx('#2FA05A')[:3], a); c.fill()
    c.restore()

def drawn_bow(c, F, x, y, s, draw=1.0, a=1.0):
    """big gold bow held vertically, string pulled back by `draw` (0..1), arrow nocked pointing up-right"""
    c.save(); c.translate(x, y); c.scale(s, s)
    R = 230
    c.set_source_rgba(*OUT[:3], a); c.set_line_width(20); c.arc(-40, 0, R, -0.42*PI, 0.42*PI); c.stroke()
    c.set_source_rgba(*GOLD[:3], a); c.set_line_width(11); c.arc(-40, 0, R, -0.42*PI, 0.42*PI); c.stroke()
    tx, ty = -40+R*math.cos(-0.42*PI), R*math.sin(-0.42*PI)
    bx, by = tx, -ty
    px = tx-90*draw
    c.set_source_rgba(1, 1, 0.9, a); c.set_line_width(3); c.move_to(tx, ty); c.line_to(px, 0); c.line_to(bx, by); c.stroke()
    for yy in (ty, by):
        c.arc(tx, yy, 10, 0, 2*PI); fill_stroke(c, GOLD_L, 2.5)
    c.restore()
    F.glow(x+60*s, y, 260*s, GOLD_BOW, 0.5*a)
    if draw > 0.05: arrow_h(c, x+(tx+110-90*draw)*s, y, 260*s, a)

def dust_storm(c, F, gt, a=1.0, y0=700):
    for k in range(7):
        xx = ((gt*(90+k*25)+k*170) % 1100)-200
        dust(c, xx, y0+((k*131) % 500), 1.0+0.25*(k % 3), gt+k, a*0.55)
    c.set_source_rgba(*STORM[:3], 0.25*a); c.paint()

def road_bg(c, F, gt, dark=0.0):
    sky(c, hx('#5A2A4A'), hx('#F0A060'), -100, 1050)
    sun(c, F, 520, 820, 100, gt, g=0.2*(1-dark))
    cloud(c, 140+gt*5, 560, 1.0, hx('#F4B090')); cloud(c, 600-gt*4, 640, 0.8, hx('#E8907A'))
    c.set_source_rgba(*hx('#7A4A3A')); c.move_to(-500, 1000); c.curve_to(100, 930, 500, 960, 1200, 920); c.line_to(1200, 1800); c.line_to(-500, 1800); c.close_path(); c.fill()
    c.set_source_rgba(*hx('#C9A27A')); c.move_to(160, 1800); c.line_to(330, 1000); c.line_to(400, 1000); c.line_to(620, 1800); c.close_path(); c.fill()
    if dark > 0:
        c.set_source_rgba(0.08, 0.05, 0.08, 0.62*dark); c.paint()

def storm_bg(c, F, gt):
    sky(c, hx('#1A1020'), hx('#5A3A3A'))
    cloud(c, 120-gt*10, 560, 1.4, hx('#3A2A3A')); cloud(c, 560+gt*8, 640, 1.2, hx('#4A3040'))
    c.set_source_rgba(*hx('#3A2A26')); c.rectangle(-500, 1080, W+1000, 700); c.fill()

def worlds_orb(c, F, x, y, r, gt, a=1.0):
    F.glow(x, y, r*2.2, hx('#B48CFF'), 0.6*a)
    c.arc(x, y, r, 0, 2*PI); c.set_source_rgba(*hx('#2A1A5A')[:3], a); c.fill_preserve(); c.set_source_rgba(*GOLD_L[:3], a); c.set_line_width(4); c.stroke()
    for k in range(5):
        ang = gt*0.8+k*1.256; rr = r*0.55
        c.arc(x+math.cos(ang)*rr, y+math.sin(ang)*rr*0.5, r*0.16, 0, 2*PI); c.set_source_rgba(1, 0.88, 0.55, a); c.fill()
    galaxy(c, x, y, r*0.4, gt, hx('#FF8FD0'))

def wind_orb(c, F, x, y, r, gt, a=1.0):
    F.glow(x, y, r*2.0, hx('#CDEBFF'), 0.5*a)
    c.arc(x, y, r, 0, 2*PI); c.set_source_rgba(*hx('#1E4C7A')[:3], a); c.fill_preserve(); c.set_source_rgba(*hx('#CDEBFF')[:3], a); c.set_line_width(4); c.stroke()
    c.set_source_rgba(0.85, 0.95, 1, a*0.8); c.set_line_width(4)
    for k in range(3):
        rr = r*(0.75-k*0.2); ph = gt*3+k
        c.arc(x, y, rr, ph, ph+PI*1.2); c.stroke()

def shards(c, x, y, q, n=14, col=GOLD_L):
    r = np.random.default_rng(7)
    for k in range(n):
        ang = r.random()*2*PI; d = q*(120+r.random()*260)
        c.save(); c.translate(x+math.cos(ang)*d, y+math.sin(ang)*d+q*q*120); c.rotate(ang+q*4)
        c.move_to(0, -14); c.line_to(10, 10); c.line_to(-10, 10); c.close_path()
        c.set_source_rgba(*col[:3], max(0, 1-q)); c.fill(); c.restore()

def mountain(c, x, y, w, h, col=hx('#4A3A6A')):
    c.move_to(x-w/2, y); c.line_to(x-w*0.1, y-h); c.line_to(x+w/2, y); c.close_path(); fill_stroke(c, col, 3)
    c.move_to(x-w*0.22, y-h*0.72); c.line_to(x-w*0.1, y-h); c.line_to(x+w*0.05, y-h*0.74); c.close_path(); c.set_source_rgba(*hx('#F4F0FF')); c.fill()

def sub_t(subs, i, default):
    return subs[i] if len(subs) > i else default

P_AXE = dict(aR=2.6, eR=0.5, handR='grip', holdR=parashu, aL=0.5, eL=-0.3, handL='grip', holdL=vbow)

# ---------------------------------------------------------------- scenes
def s_hook(F, lt, D, gt, subs):
    c = F.c
    rv = sub_t(subs, 2, D*0.7)
    F.cam(1.1+lt*0.02, 360, 900)
    storm_bg(c, F, gt)
    if lt < 1.2:   # echo rings of the broken bow
        for k in range(3):
            q = lt-k*0.25
            if 0 < q < 1: ring(c, 360, 760, 40+q*600, 6, SHIVA_C, 1-q)
    if int(gt*1.7) % 3 == 0:
        lightning(c, F, 120, 260, 220, 700, int(gt*6), 0.7)
    pose = dict(P_AXE, eyes='open', mouth='flat', look=(0, 0.3), bob=breathe(gt)*0.5)
    if lt < rv:
        PARASHU.draw(c, 360, 1260, 1.05, pose, mode='sil', rim=hx('#FF8A4A'))
        ey = 1260-1.05*368
        for d in (-23, 23):
            F.glow(360+d*1.05, ey, 40, hx('#FF8A4A'), 1); c.arc(360+d*1.05, ey, 8, 0, 2*PI); c.set_source_rgba(1, 0.85, 0.6, 1); c.fill()
    else:
        k = clamp((lt-rv)/0.4)
        hero(F, PARASHU, 360, 1260, 1.05, pose, col=hx('#FF8A4A'), aura=0.55*k)
    front_row(F, gt, (-30, 100, 620, 750), 1580, 0.72, rim=hx('#8A5A4A'), chars=(GUARD, TOWN1))
    particles(c, F, gt, 25, hx('#FFB080'))
    F.uncam()

def s_journey(F, lt, D, gt, subs):
    c = F.c
    st = sub_t(subs, 1, D*0.55)
    dark = ease(clamp((lt-st)/1.2))
    F.cam(1.1, 360, 940)
    road_bg(c, F, gt, dark)
    back_row(F, gt, [(110, LAK, dict(look=(1, 0))), (200, URM, dict(look=(1, 0))), (520, BHA, dict(look=(-1, 0))), (610, SHA, dict(look=(-1, 0)))], 1110, 0.5, fogcol=hx('#8A4A4A'), fa=0.25)
    walk = math.sin(gt*5)*4
    hero(F, DASH, 200, 1280+walk, 0.82, dict(eyes='open', mouth='smile' if dark < 0.3 else 'open', look=(1, -0.3 if dark > 0.3 else 0)), aura=0.3)
    hero(F, RAM, 410, 1290-walk, 0.84, dict(aL=1.0, eL=0.6, handL='grip', holdL=bow, eyes='open', mouth='smile', look=(-0.5, -0.5 if dark > 0.3 else 0)), aura=0.35)
    hero(F, SITA, 560, 1300+walk, 0.8, dict(eyes='open', mouth='smile', look=(-1, 0)), aura=0.3)
    if dark > 0: dust_storm(c, F, gt, dark*0.6, 1250)
    F.uncam()

def s_appear(F, lt, D, gt, subs):
    c = F.c
    u = ease(clamp(lt/max(1.0, D*0.6)))
    sh = (math.sin(gt*70)*5*(1-u), 0)
    F.cam(lerp(1.0, 1.15, u), 360, 880, shake=sh)
    storm_bg(c, F, gt)
    dust_storm(c, F, gt, 1-u*0.5, 900)
    x = 360; y = lerp(1180, 1260, u); s = lerp(0.7, 1.05, u)
    a = clamp(lt/0.8)
    hero(F, PARASHU, x, y, s, dict(P_AXE, eyes='open', mouth='flat', look=(0, 0.2), bob=breathe(gt)), col=hx('#FF8A4A'), aura=0.5*a, alpha=a)
    dust(c, 360, 1300, 1.2, gt, 0.5*(1-u))
    particles(c, F, gt, 25, hx('#FFB080'))
    F.uncam()
    return 0.0

def s_plea(F, lt, D, gt, subs):
    c = F.c
    st = sub_t(subs, 2, D*0.6)
    F.cam(1.12, 360, 900)
    storm_bg(c, F, gt)
    back_row(F, gt, [(90, LAK, dict(look=(1, 0))), (620, VIS, dict(look=(-1, 0)))], 1110, 0.48, fogcol=hx('#3A2A3A'), fa=0.3)
    hero(F, DASH, 190, 1290, 0.82, dict(NAMASTE, eyes='open', mouth='open', look=(1, -0.3), bob=breathe(gt)), aura=0.25)
    c.arc(160, 1290-0.82*395, 9, 0, 2*PI); c.set_source_rgba(0.5, 0.8, 1, 0.9); c.fill()   # sweat drop (fear)
    lk = (-1, 0) if lt < st else (0.6, 0.2)
    hero(F, PARASHU, 520, 1280, 0.95, dict(P_AXE, eyes='open', mouth='flat', look=lk), col=hx('#FF8A4A'), aura=0.4)
    if lt > st:
        hero(F, RAM, 380, 1330, 0.7, dict(eyes='open', mouth='flat', look=(1, -0.5)), aura=0.4*clamp((lt-st)/0.5))
    F.uncam()

def s_twobows(F, lt, D, gt, subs):
    c = F.c
    t2 = subs[-1] if len(subs) > 2 else D*0.6
    F.cam(1.05, 360, 860)
    sky(c, hx('#1A0E30'), hx('#3A2A5A'))
    stars(c, gt, 0.6)
    F.glow(360, 760, 380, GOLD, 0.25)
    # Vishwakarma's two bows rise
    k1 = back(clamp((lt-0.4)/0.5))
    if k1 > 0:
        snap = clamp((lt-(subs[-2] if len(subs) > 2 else D*0.35)-0.6)/0.6)
        bow_at(F, 360, 640, 440*k1, snap=snap*0.6, glow=SHIVA_C, ga=0.6)
    k2 = back(clamp((lt-t2)/0.5))
    if k2 > 0:
        bow_at(F, 360, 900, 440*k2, glow=GOLD_BOW, ga=0.8)
        F.glow(360, 900, 200*k2, GOLD_L, 0.4)
    hero(F, PARASHU, 360, 1400, 0.7, dict(aR=1.7, eR=-0.2, handR='palm', aL=0.5, eL=-0.3, handL='grip', holdL=parashu, eyes='open', mouth='open' if int(lt*5) % 2 else 'flat', look=(1 if lt > t2 else -1, -0.6)), col=hx('#FF8A4A'), aura=0.35)
    particles(c, F, gt, 25)
    F.uncam()

def s_challenge(F, lt, D, gt, subs):
    c = F.c
    p = back(clamp(lt/0.5))
    sh = (math.sin(gt*60)*6*clamp(1-lt/0.4), 0)
    F.cam(lerp(1.0, 1.18, ease(clamp(lt/1.0))), 360, 900, shake=sh)
    storm_bg(c, F, gt)
    hero(F, RAM, 170, 1300, 0.85, dict(eyes='open', mouth='smile', look=(1, -0.2)), aura=0.45)
    hero(F, PARASHU, 500, 1290, 1.0, dict(aL=lerp(0.6, 1.5, p), eL=-0.1, handL='grip', holdL=vbow, aR=0.4, eR=-0.6, handR='grip', holdR=parashu, eyes='open', mouth='open', look=(-1, 0)), col=hx('#FF8A4A'), aura=0.5)
    F.glow(400, 1000, 160, GOLD_BOW, 0.6*p)
    front_row(F, gt, (-30, 100, 620, 750), 1580, 0.72, rim=hx('#8A5A4A'), chars=(GUARD, COURT1))
    F.uncam()

def s_string(F, lt, D, gt, subs):
    c = F.c
    gods_t = sub_t(subs, 1, D*0.6)
    draw = ease(clamp((lt-1.2)/1.6))
    F.cam(1.08, 360, 900)
    q = clamp((lt-gods_t)/0.8)
    sky(c, hx('#2A1846'), hx('#E2904A'))
    if q > 0:
        F.glow(360, 650, 360, GOLD, 0.35*q)
        for k, (x, ch) in enumerate(((150, DEVA1), (300, APS), (440, DEVA2), (580, APS))):
            cloud(c, x, 690, 0.55, hx('#F4E6FF'), q)
            hero(F, ch, x, 680-((k*17) % 20), 0.34, dict(NAMASTE, eyes='open', mouth='smile', look=(0, 1)), aura=0.25*q, stroke=0.3*q, alpha=q)
    c.set_source_rgba(*hx('#4A2A3A')); c.rectangle(-500, 1120, W+1000, 700); c.fill()
    hero(F, PARASHU, 615, 1310, 0.7, dict(aR=0.5, aL=0.5, handR='grip', holdR=parashu, eyes='open', mouth='open' if draw > 0.5 else 'flat', look=(-1, -0.4)), col=hx('#FF8A4A'), aura=0.2)
    hero(F, RAM, 280, 1290, 0.95, dict(aR=1.55, eR=0.0, handR='fist', aL=0.4, eL=-2.0, handL='fist', eyes='open', mouth='smile', look=(1, -0.6)), col=GOLD_L, aura=lerp(0.4, 0.75, draw))
    drawn_bow(c, F, 280+0.95*95, 1290-0.95*292, 0.75, draw)
    particles(c, F, gt, 30)
    F.uncam()

def s_choice(F, lt, D, gt, subs):
    c = F.c
    ch = subs[-1]-0.2 if len(subs) > 2 else D*0.6
    k = back(clamp((lt-ch)/0.5))
    F.cam(1.1, 360, 900)
    sky(c, hx('#1E1036'), hx('#6A3A5A'))
    stars(c, gt, 0.7)
    if k > 0:
        wind_orb(c, F, 190, 700, 80*k, gt, 1.0)
        worlds_orb(c, F, 530, 700, 90*k, gt, 1.0)
    c.set_source_rgba(*hx('#2A1A2A')); c.rectangle(-500, 1120, W+1000, 700); c.fill()
    hero(F, RAM, 230, 1290, 0.92, dict(aR=1.55, eR=0.0, handR='fist', aL=0.4, eL=-2.0, handL='fist', eyes='open', mouth='open' if int(lt*5) % 2 and lt < D-0.6 else 'flat', look=(1, -0.3)), col=GOLD_L, aura=0.6)
    drawn_bow(c, F, 230+0.92*95, 1290-0.92*292, 0.72, 1.0)
    hero(F, PARASHU, 560, 1300, 0.82, dict(aR=0.5, aL=0.5, eyes='open', mouth='open', look=(-1, -0.6 if k > 0 else 0)), col=hx('#FF8A4A'), aura=0.25)
    F.uncam()

def s_arrow(F, lt, D, gt, subs):
    c = F.c
    rel = sub_t(subs, 1, D*0.45)
    q = lt-rel
    sh = (math.sin(gt*80)*8*clamp(1-(q-0.5)/0.4), 0) if 0.5 < q < 0.9 else (0, 0)
    F.cam(1.08, 360, 880, shake=sh)
    sky(c, hx('#1E1036'), hx('#6A3A5A'))
    stars(c, gt, 0.7)
    wind_orb(c, F, 190, 700, 80, gt, 1.0)
    hit = 0.55
    if q < hit:
        worlds_orb(c, F, 530, 700, 90, gt, 1.0)
    else:
        qq = clamp((q-hit)/1.2)
        worlds_orb(c, F, 530, 700, 90*(1-qq), gt, 1-qq)
        shards(c, 530, 700, qq)
        for kk in range(3):
            r0 = clamp((q-hit-kk*0.12)/0.8)
            if 0 < r0 < 1: ring(c, 530, 700, 40+r0*420, 7, GOLD_L, 1-r0)
    c.set_source_rgba(*hx('#2A1A2A')); c.rectangle(-500, 1120, W+1000, 700); c.fill()
    hero(F, RAM, 230, 1290, 0.92, dict(aR=1.55, eR=0.0, handR='fist', aL=0.4 if q < 0 else 1.2, eL=-2.0 if q < 0 else -0.4, handL='fist' if q < 0 else 'palm', eyes='open', mouth='flat', look=(1, -0.8)), col=GOLD_L, aura=0.6)
    drawn_bow(c, F, 230+0.92*95, 1290-0.92*292, 0.72, 1.0 if q < 0 else 0.0)
    if 0 <= q < hit:
        u = q/hit
        sx, sy = 230+0.92*95+150, 1290-0.92*292; ex, ey = 530, 700
        ang = math.atan2(ey-sy, ex-sx)
        for t2 in range(4):
            uu = max(0, u-t2*0.06)
            arrow_h(c, lerp(sx, ex, uu), lerp(sy, ey, uu), 180, 1-t2*0.25, ang)
        F.glow(lerp(sx, ex, u), lerp(sy, ey, u), 90, GOLD_L, 0.8)
    hero(F, PARASHU, 560, 1300, 0.82, dict(aR=0.5, aL=0.5, eyes='open', mouth='open' if q > hit else 'flat', look=(0, -1)), col=hx('#FF8A4A'), aura=0.25)
    particles(c, F, gt, 25)
    F.uncam()
    return 0.5 if hit <= q < hit+0.08 else 0.0

def s_vishnu(F, lt, D, gt, subs):
    c = F.c
    rv = sub_t(subs, 1, D*0.35)
    pr = sub_t(subs, 2, D*0.65)
    k = ease(clamp((lt-rv)/0.8))
    F.cam(1.1+lt*0.01, 360, 900)
    sky(c, hx('#2A1446'), hx('#F0B060'))
    F.glow(360, 760, 420, GOLD, 0.3+0.3*k)
    if k > 0:
        for kk in range(4):   # Vishnu's chakra, conch glow behind Ram
            ang = gt*0.6+kk*PI/2
        chakra(c, F, 360, 760, 70*k, gt, glow=True)
        ring(c, 360, 900, 230, 6, GOLD_L, 0.6*k)
    c.set_source_rgba(*hx('#5A3A3A')); c.rectangle(-500, 1120, W+1000, 700); c.fill()
    hero(F, RAM, 360, 1260, 0.98, dict(aR=2.3, eR=0.2, handR='palm', eyes='open', mouth='smile', look=(0.4, 0.2)), col=GOLD_L, aura=0.5+0.4*k)
    if lt < pr:
        hero(F, PARASHU, 580, 1310, 0.8, dict(NAMASTE, eyes='open', mouth='open' if k > 0.5 else 'flat', look=(-1, -0.5)), col=hx('#FF8A4A'), aura=0.25)
    else:
        u = ease(clamp((lt-pr)/max(0.8, D-pr-0.3)))
        ang = PI*0.15+u*PI*1.7
        x = 360+math.cos(ang)*230; y = 1300+math.sin(ang)*40
        sc = 0.8 if math.sin(ang) > 0 else 0.7
        a = 1.0 if math.sin(ang) > -0.2 else 0.6
        hero(F, PARASHU, x, y, sc, dict(NAMASTE, eyes='open', mouth='smile', look=(-1 if x > 360 else 1, -0.5)), col=hx('#FF8A4A'), aura=0.2, alpha=a)
    petals(c, F, gt, 18, seed=6, a=0.6*k)
    particles(c, F, gt, 30)
    F.uncam()

def s_varuna(F, lt, D, gt, subs):
    c = F.c
    hm = sub_t(subs, 1, D*0.45)
    F.cam(1.08, 360, 900)
    if lt < hm:
        sky(c, hx('#1E3A6A'), hx('#8FC8EE'))
        c.set_source_rgba(*hx('#1E4C7A')); c.rectangle(-500, 1000, W+1000, 800); c.fill()
        c.set_source_rgba(0.7, 0.9, 1, 0.5); c.set_line_width(3)
        for k in range(6):
            yy = 1030+k*k*14; c.move_to(-500, yy)
            x = -500+(gt*30 % 80)
            while x < W+500: c.curve_to(x+20, yy-5, x+60, yy+5, x+80, yy); x += 80
            c.stroke()
        rise = ease(clamp(lt/1.0))
        hero(F, VARUNA, 520, lerp(1500, 1260, rise), 0.95, dict(aL=2.0, eL=-0.8, handL='palm', aR=2.0, eR=-0.8, handR='palm', eyes='open', mouth='smile', look=(-1, 0)), col=hx('#CDEBFF'), aura=0.5)
        hero(F, RAM, 200, 1300, 0.9, dict(aR=1.6, eR=-0.4, handR='grip', holdR=vbow, eyes='open', mouth='smile', look=(1, 0)), aura=0.45)
        F.glow(350, 1000, 140, GOLD_BOW, 0.5)
    else:
        # bright, full-colour homecoming (user rule v11: no dark / silhouette finale)
        sky(c, hx('#5FA8E8'), hx('#FFE2A8'), -100, 1100)
        sun(c, F, 360, 820, 150, gt, g=0.25)
        c.set_source_rgba(*hx('#C9905A')); c.rectangle(-500, 1060, W+1000, 800); c.fill()
        for x in (180, 300, 420, 540):
            onion_dome(c, x, 1060, 80, 130, GOLD)
        for x in (240, 480): arch_window(c, F, x, 1000, 50, 80)
        back_row(F, gt, [(110, TOWN1, NAMASTE), (620, TOWN2, NAMASTE)], 1200, 0.45, fogcol=hx('#F2C98A'), fa=0.15)
        hero(F, RAM, 300, 1330, 0.85, dict(eyes='open', mouth='smile', look=(0.5, -0.3)), aura=0.35)
        hero(F, SITA, 460, 1330, 0.82, dict(eyes='open', mouth='smile', look=(-0.5, -0.3)), aura=0.3)
        petals(c, F, gt, 20, seed=2, a=0.8)
    F.uncam()

def s_end(F, lt, D, gt, subs):
    """bright full-colour finale: Ram with the bow, Sita, Lakshmana and the people of Ayodhya cheering"""
    c = F.c
    F.cam(1.08+lt*0.02, 360, 900)
    sky(c, hx('#4F9BE0'), hx('#FFE7B0'), -100, 1100)
    sun(c, F, 360, 720, 230, gt, g=0.2)
    c.set_source_rgba(*hx('#D7A266')); c.rectangle(-300, 1080, W+600, 700); c.fill()
    for x in (60, 660):
        onion_dome(c, x, 1080, 90, 150, GOLD)
    for k, x in enumerate((90, 630)):
        (TOWN1, TOWN2)[k].draw(c, x, 1215, 0.52, dict(NAMASTE, bob=breathe(gt, k)))
    hero(F, LAK, 140, 1250, 0.82, dict(NAMASTE, eyes='open', mouth='smile', look=(1, 0), bob=breathe(gt, 2)), aura=0.3)
    hero(F, SITA, 580, 1250, 0.82, dict(eyes='open', mouth='smile', look=(-1, 0), bob=breathe(gt, 3)), aura=0.3)
    hero(F, RAM, 360, 1260, 1.0, dict(aL=1.0, eL=0.6, handL='grip', holdL=bow, aR=0.35, eR=-0.4, eyes='open', mouth='smile', bob=breathe(gt)), aura=0.5)
    raise_ = ease(clamp((lt-sub_t(subs, 1, D*0.5))/0.8))
    for k, x in enumerate((40, 170, 560, 690)):
        (COURT1, MAID1, TOWN2, COURT2)[k].draw(c, x, 1600+(k % 2)*25, 0.62,
            dict(aL=lerp(0.3, 2.6, raise_), eL=-0.3, aR=lerp(-0.3, -2.6, raise_), eR=0.3, eyes='open', mouth='smile', bob=breathe(gt, k)))
    petals(c, F, gt, 30, seed=9, a=0.85)
    F.uncam()

SCENES = dict(hook=s_hook, journey=s_journey, appear=s_appear, plea=s_plea, twobows=s_twobows, challenge=s_challenge,
              string=s_string, choice=s_choice, arrow=s_arrow, vishnu=s_vishnu, varuna=s_varuna, end=s_end)
ORDER = ['hook', 'journey', 'appear', 'plea', 'twobows', 'challenge', 'string', 'choice', 'arrow', 'vishnu', 'varuna', 'end']
TRANS_IN = dict(journey='scroll', appear='whip', plea='page', twobows='page', challenge='lightning', string='whip',
                choice='chakra', arrow='whip', vishnu='bloom', varuna='scroll', end='burn')

def timeline(path='timing.json'):
    T = json.load(open(path))
    L = T['paras']; out = []
    for i, p in enumerate(L):
        st = 0.0 if i == 0 else p['start']-0.12
        en = T['total'] if i == len(L)-1 else L[i+1]['start']-0.12
        out.append((ORDER[i], st, en, [s-st for s in p['subs']]))
    return out, T['total']
