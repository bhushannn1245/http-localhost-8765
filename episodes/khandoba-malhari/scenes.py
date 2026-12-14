"""Khandoba (Martanda Bhairava) and the demons Mani and Malla - 13 scenes (Malhari Mahatmya, Jejuri tradition)."""
import sys, json
sys.path.insert(0, '/home/claude/vivah')
from base import *
from scenes2 import fog, back_row, front_row, lightning, petals, GUARD, TOWN1, TOWN2, COURT1, COURT2, MAID1, MAID2

# ---------------------------------------------------------------- cast
TURMERIC = hx('#F6C21C'); TURM_D = hx('#D99A0A'); SUNC = hx('#FFB84A')

class Khandoba(Char):
    """Martanda Bhairava: golden-tan skin, saffron turban with gold band, curled moustache, Shiva's three lines."""
    skin = (hx('#D8A050'), hx('#B07A32'), hx('#F0C27A')); tilak = 'lines'; head_r = (54, 60)
    def crown(self, p):
        c = p.c
        def turban(cc):
            cc.move_to(-62, -26); cc.curve_to(-70, -80, -40, -112, 0, -114); cc.curve_to(40, -112, 70, -80, 62, -26)
            cc.curve_to(30, -42, -30, -42, -62, -26); cc.close_path()
        def tdeco(cc):
            cc.set_source_rgba(*hx('#C85A12')); cc.rectangle(10, -130, 70, 120); cc.fill()
            cc.set_source_rgba(*hx('#FFB04A')); cc.set_line_width(5)
            for k in range(3):
                cc.move_to(-58+k*6, -40-k*22); cc.curve_to(-20, -58-k*22, 20, -58-k*22, 58-k*6, -40-k*22); cc.stroke()
        p.part(turban, hx('#E8731E'), tdeco)
        p.part(lambda cc: rrect(cc, -62, -40, 124, 18, 7), GOLD, lambda cc: (cc.set_source_rgba(*GOLD_D), cc.rectangle(12, -50, 70, 40), cc.fill()))
        if p.full:
            c.save(); c.translate(0, -50); c.scale(0.85, 1.15); c.arc(0, 0, 10, 0, 2*PI); c.restore(); fill_stroke(c, RED, 3)
            # plume (turra)
            c.set_source_rgba(*GOLD_L); c.set_line_width(5); c.move_to(14, -100); c.curve_to(40, -150, 70, -140, 64, -112); c.stroke()
            for k in range(4):
                c.arc(30+k*11, -136+abs(k-1.5)*6, 5, 0, 2*PI); c.set_source_rgba(*CREAM); c.fill()
    def face_extra(self, p):
        if not p.full: return
        c = p.c
        for s in (-1, 1):   # curled moustache
            c.move_to(0, 24); c.curve_to(s*14, 18, s*34, 22, s*42, 30); c.curve_to(s*48, 24, s*50, 16, s*44, 12)
            c.set_source_rgba(*hx('#2A160C')); c.set_line_width(7); c.stroke()
        # turmeric (bhandara) dusting on the forehead
        c.arc(0, -36, 10, 0, 2*PI); c.set_source_rgba(*TURMERIC[:3], 0.85); c.fill()
    def torso_fill(self): return GOLD
    def torso_deco(self, c):
        c.set_source_rgba(*GOLD_D); c.rectangle(18, -320, 60, 170); c.fill()
        c.set_source_rgba(*RED); c.arc(0, -250, 13, 0, 2*PI); c.fill()       # chest medallion
        c.set_source_rgba(*GOLD_L); c.set_line_width(3)
        for y in (-290, -212):
            c.move_to(-50, y); c.line_to(50, y); c.stroke()
        for k in range(13):   # rudraksha mala
            a = 0.15*PI+k*(0.7*PI/12)
            c.arc(math.cos(a)*44, -330+math.sin(a)*58, 4.5, 0, 2*PI); c.set_source_rgba(*hx('#6A2A12')); c.fill()
    def lower(self, p, po):
        def dh(c): c.move_to(-52, -178); c.line_to(52, -178); c.line_to(66, -64); c.curve_to(20, -56, -20, -56, -66, -64); c.close_path()
        p.part(dh, hx('#F4EEDC'), lambda c: (c.set_source_rgba(*hx('#DCCFB0')), c.rectangle(16, -200, 80, 160), c.fill(),
                                             c.set_source_rgba(*hx('#C8202E')), c.rectangle(-60, -182, 120, 16), c.fill()))

KHANDOBA = Khandoba()
MHALSA = Princess('#2FA05A', '#E8B04C')
MALLA = Rakshas()
class Mani(Rakshas):
    skin = (hx('#5A6FA8'), hx('#3E4F80'), hx('#8AA0D8'))
    def torso_fill(self): return hx('#8A3A2A')
MANI = Mani()
RISHI1 = Sage(beard=True, cloth='#E8732A', sash='#C8202E', hair='#EEEEEE')
RISHI2 = Sage(beard=True, cloth='#F2C14A', sash='#8E1E2A', hair='#DDDDDD')
RISHI3 = Sage(beard=True, cloth='#E8E0CC', sash='#C85A18', hair='#EFEFEF')
DEVA1 = Prince(WOOD, '#2F7FBF', 80); DEVA2 = Prince(WOOD, '#C8202E', 80); DEVA3 = Prince(WOOD, '#F08A24', 82)

def khadga(p, side):
    """curved sword"""
    p.part(lambda cc: rrect(cc, -6, -20, 12, 34, 4), hx('#6B3415'), lw=2.5)
    p.part(lambda cc: rrect(cc, -22, -26, 44, 10, 4), GOLD, lw=2.5)
    def blade(cc):
        cc.move_to(-7, -26); cc.curve_to(-10, -120, 10, -190, 34, -230); cc.curve_to(20, -170, 12, -100, 7, -26); cc.close_path()
    p.part(blade, hx('#E2E6EE'), lambda cc: (cc.set_source_rgba(*hx('#B4BAC6')), cc.rectangle(2, -240, 50, 220), cc.fill()), lw=3)

def trishul(p, side):
    p.part(lambda cc: rrect(cc, -5, -260, 10, 330, 4), hx('#8A6A3A'), lw=2.5)
    def head(cc):
        cc.move_to(-40, -250); cc.curve_to(-40, -290, -20, -300, -14, -310); cc.line_to(-20, -262); cc.line_to(-6, -262); cc.line_to(0, -330)
        cc.line_to(6, -262); cc.line_to(20, -262); cc.line_to(14, -310); cc.curve_to(20, -300, 40, -290, 40, -250); cc.close_path()
    p.part(head, hx('#D8DCE4'), lw=3)

def mace(p, side):
    p.part(lambda cc: rrect(cc, -6, -150, 12, 180, 4), hx('#4A2A1A'), lw=2.5)
    p.part(lambda cc: cc.arc(0, -170, 34, 0, 2*PI), hx('#5A5A6A'), lw=3)

K_POSE = dict(aR=2.4, eR=0.4, handR='grip', holdR=khadga, aL=0.5, eL=-0.4, eyes='open', mouth='flat', look=(0, 0))
D_POSE = dict(aR=2.2, eR=0.6, handR='grip', holdR=mace, aL=1.2, eL=-0.6, handL='fist', eyes='open', mouth='open')

def horse(c, F, x, y, s, gt, col=hx('#F4F2EC'), run=0.0, face=1, a=1.0):
    """wooden-puppet white horse, ground at y, facing +x (face=-1 flips). run 0..1 gallop amount"""
    c.save(); c.translate(x, y); c.scale(s*face, s)
    if a < 1: c.push_group()
    sh = hx('#CFC8B8'); g = gt*9
    # tail
    c.set_source_rgba(*hx('#D8D2C4')); c.set_line_width(22)
    c.move_to(-150, -230); c.curve_to(-200, -220, -215, -170, -200, -110+math.sin(g)*8*run); c.stroke()
    # legs (back pair darker)
    for k, (lx, ph) in enumerate(((-110, 0), (-80, 1.6), (95, 0.8), (125, 2.4))):
        sw = math.sin(g+ph)*0.45*run
        c.save(); c.translate(lx, -175); c.rotate(sw)
        cc = sh if k in (1, 3) else col
        c.new_path(); rrect(c, -13, 0, 26, 110, 10); fill_stroke(c, cc, 3.5)
        c.translate(0, 108); c.rotate(-abs(sw)*0.6)
        c.new_path(); rrect(c, -11, 0, 22, 62, 8); fill_stroke(c, cc, 3.5)
        c.new_path(); rrect(c, -14, 56, 28, 16, 5); fill_stroke(c, hx('#3A2A20'), 3)
        c.restore()
    # body
    c.new_path(); c.save(); c.translate(0, -230); c.scale(1.0, 0.55); c.arc(0, 0, 165, 0, 2*PI); c.restore()
    fill_stroke(c, col, 4)
    c.save(); c.translate(0, -230); c.scale(1.0, 0.55); c.arc(0, 0, 165, 0.15*PI, 0.85*PI); c.restore()
    c.set_source_rgba(*sh[:3], 0.7); c.fill()
    # neck + head
    nb = math.sin(g)*0.05*run
    c.save(); c.translate(130, -270); c.rotate(0.55+nb)
    c.new_path(); rrect(c, -36, -140, 72, 160, 30); fill_stroke(c, col, 4)
    # mane
    c.set_source_rgba(*hx('#E8E2D6'))
    for k in range(6):
        c.arc(-34, -125+k*24, 16, 0, 2*PI); c.fill()
    c.translate(-6, -130); c.rotate(0.35)
    c.new_path(); rrect(c, -30, -36, 120, 64, 28); fill_stroke(c, col, 4)
    c.arc(70, -8, 5, 0, 2*PI); c.set_source_rgba(*OUT); c.fill()          # nostril
    c.arc(18, -12, 9, 0, 2*PI); c.set_source_rgba(0.1, 0.06, 0.04, 1); c.fill()   # eye
    c.arc(15, -15, 3, 0, 2*PI); c.set_source_rgba(1, 1, 1, 1); c.fill()
    c.move_to(-18, -36); c.line_to(-10, -64); c.line_to(2, -36); c.close_path(); fill_stroke(c, col, 3)   # ear
    # bridle
    c.set_source_rgba(*GOLD); c.set_line_width(5); c.move_to(-8, -34); c.line_to(-8, 28); c.stroke(); c.move_to(-8, 0); c.line_to(80, 0); c.stroke()
    c.restore()
    # saddle cloth
    c.new_path(); rrect(c, -80, -330, 140, 110, 16); fill_stroke(c, hx('#B8202E'), 3.5)
    c.set_source_rgba(*GOLD); c.rectangle(-80, -240, 140, 14); c.fill()
    for k in range(6): c.arc(-66+k*25, -226, 5, 0, 2*PI); c.set_source_rgba(*GOLD_L); c.fill()
    if a < 1: c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

def rider(F, ch, x, y, s, gt, pose, run=0.0, face=1, col=SUNC, aura=0.5, a=1.0, hcol=hx('#F4F2EC')):
    """horse + seated rider: char hips sit on the saddle"""
    bob = math.sin(gt*9)*6*run
    hs = s*1.18
    horse(F.c, F, x+40*s*face, y+bob*0.3, hs, gt, run=run, face=face, col=hcol, a=a)
    po = dict(pose); po['seated'] = True
    hero(F, ch, x+25*s*face, y-318*hs+bob+150*s*0.88, s*0.88, po, col=col, aura=aura, alpha=a)

def jejuri_hill(c, F, gt, gold=0.0):
    sky(c, hx('#FFB65A'), hx('#FFE9B0'), -100, 1000)
    sun(c, F, 360, 560, 160, gt, g=0.3)
    hill = lerp_col(hx('#7A5A3A'), TURMERIC, gold)
    c.move_to(-200, 1200); c.curve_to(40, 900, 200, 760, 360, 760); c.curve_to(520, 760, 680, 900, 920, 1200); c.line_to(920, 1800); c.line_to(-200, 1800); c.close_path()
    c.set_source_rgba(*hill[:3], 1); c.fill()
    # temple on top: shikhara + deepmal lamp towers
    c.new_path(); rrect(c, 300, 690, 120, 80, 6); fill_stroke(c, hx('#E8D8B8'), 3)
    c.move_to(320, 692); c.curve_to(330, 620, 352, 590, 360, 560); c.curve_to(368, 590, 390, 620, 400, 692); c.close_path(); fill_stroke(c, hx('#F0E2C4'), 3)
    c.arc(360, 556, 9, 0, 2*PI); fill_stroke(c, GOLD, 2.5)
    c.set_source_rgba(*hx('#E8731E')); c.move_to(360, 548); c.line_to(360, 510); c.line_to(392, 522); c.line_to(360, 532); c.fill()
    for dx in (-110, 110):
        c.new_path(); rrect(c, 360+dx-14, 640, 28, 130, 6); fill_stroke(c, hx('#B8A890'), 2.5)
        for k in range(5):
            F.glow(360+dx, 650+k*26, 14, SUNC, 0.6); c.arc(360+dx, 650+k*26, 4, 0, 2*PI); c.set_source_rgba(1, 0.85, 0.4, 1); c.fill()

def lerp_col(a, b, k):
    return tuple(a[i]+(b[i]-a[i])*k for i in range(3))+(1,)

def bhandara(c, F, gt, a=1.0, seed=3, y0=900, n=34):
    """clouds of turmeric thrown in the air"""
    r = np.random.default_rng(seed)
    for k in range(n):
        ph = r.random()*6; sp = 0.4+r.random()*0.5
        q = ((gt*sp+ph) % 3.0)/3.0
        x = r.random()*W + math.sin(gt+k)*20
        y = y0+r.random()*500-q*520
        rad = 18+q*70
        c.arc(x, y, rad, 0, 2*PI); c.set_source_rgba(*TURMERIC[:3], a*0.55*(1-q)); c.fill()
    particles(c, F, gt, 40, TURMERIC, seed=seed, a=0.9*a)

def ashram(c, F, gt, fire=0.0):
    sky(c, hx('#2A1636'), hx('#C8603A') if fire > 0 else hx('#F2B070'), -100, 1050)
    for x in (130, 590):
        c.move_to(x-120, 1100); c.line_to(x, 960); c.line_to(x+120, 1100); c.close_path(); fill_stroke(c, hx('#B8864A'), 3)
        c.new_path(); rrect(c, x-90, 1100, 180, 90, 6); fill_stroke(c, hx('#8A5A2A'), 3)
    c.set_source_rgba(*hx('#5A4A2A')); c.rectangle(-300, 1180, W+600, 700); c.fill()
    if fire > 0:
        for k, x in enumerate((130, 590, 360)):
            for j in range(4):
                ff = 0.5+0.5*math.sin(gt*9+j*1.7+k)
                c.move_to(x-50+j*30, 1110); c.curve_to(x-60+j*30, 1040-ff*40, x-30+j*30, 1000-ff*60, x-35+j*30+ff*10, 960-ff*50)
                c.curve_to(x-10+j*30, 1020, x-10+j*30, 1060, x-20+j*30, 1110); c.close_path()
                c.set_source_rgba(1, 0.45+0.3*ff, 0.1, 0.8*fire); c.fill()
            F.glow(x, 1040, 160, hx('#FF7A2A'), 0.5*fire)

def day_dots(c, F, x, y, n, k, gt):
    """six dots for six days of battle, first k lit"""
    for i in range(n):
        xx = x+(i-(n-1)/2)*70
        lit = i < k
        if lit: F.glow(xx, y, 40, SUNC, 0.7)
        c.arc(xx, y, 20, 0, 2*PI); fill_stroke(c, GOLD_L if lit else hx('#9A7A6A'), 3)

def sub_t(subs, i, default):
    return subs[i] if len(subs) > i else default

# ---------------------------------------------------------------- scenes
def s_hook(F, lt, D, gt, subs):
    """dark: Shiva's silhouette with a demon shadow behind - which name?"""
    c = F.c
    rv = sub_t(subs, 2, D*0.65)
    F.cam(1.1+lt*0.02, 360, 900)
    sky(c, hx('#140A20'), hx('#3A1A3A')); stars(c, gt, 0.8)
    F.glow(360, 760, 420, hx('#7A3AA0'), 0.35)
    MALLA.draw(c, 520, 1240, 1.25, dict(D_POSE, bob=breathe(gt)), mode='sil', rim=hx('#FF3B2E'))
    for d in (-22, 22):
        ex, ey = 520+d*1.25, 1240-1.25*366
        F.glow(ex, ey, 40, hx('#FF3B2E'), 1); c.arc(ex, ey, 8, 0, 2*PI); c.set_source_rgba(1, 0.3, 0.2, 1); c.fill()
    k = clamp((lt-rv)/0.5)
    if k < 1:
        KHANDOBA.draw(c, 260, 1300, 1.1, dict(K_POSE, bob=breathe(gt)), mode='sil', rim=SUNC)
    if k > 0:
        hero(F, KHANDOBA, 260, 1300, 1.1, dict(K_POSE, bob=breathe(gt), look=(1, -0.2)), col=SUNC, aura=0.55*k, alpha=k)
    for j in range(3):
        qmark(c, 150+j*210, 560+math.sin(gt*2+j)*14, 1.0, 0.75*clamp(lt-0.3*j))
    particles(c, F, gt, 25, hx('#C090FF'))
    F.uncam()

def s_brothers(F, lt, D, gt, subs):
    c = F.c
    t2 = sub_t(subs, 1, D*0.4)
    F.cam(1.08, 360, 900)
    sky(c, hx('#1A0A12'), hx('#5A1A1A')); moon(c, F, 560, 560, 70, hx('#F4B0A0'))
    c.set_source_rgba(*hx('#2A1414')); c.rectangle(-300, 1150, W+600, 700); c.fill()
    for k, (ch, x) in enumerate(((MANI, 220), (MALLA, 500))):
        q = back(clamp((lt-(0.2 if k == 0 else t2*0.8))/0.5))
        if q <= 0: continue
        hero(F, ch, x, 1290, 0.95*q, dict(D_POSE, look=(1 if k == 0 else -1, 0), mouth='open' if int(gt*4) % 2 else 'flat', bob=breathe(gt, k)),
             col=hx('#FF3B2E'), aura=0.45)
    F.glow(360, 1250, 300, hx('#FF4A2A'), 0.25)
    particles(c, F, gt, 25, hx('#FF7A4A'))
    F.uncam()

def s_boon(F, lt, D, gt, subs):
    c = F.c
    t2 = sub_t(subs, 1, D*0.6)
    F.cam(1.08, 360, 900)
    sky(c, hx('#1A1030'), hx('#4A2A5A')); stars(c, gt, 0.7)
    c.set_source_rgba(*hx('#2A1A2A')); c.rectangle(-300, 1150, W+600, 700); c.fill()
    pose_med = dict(seated=True, eyes='closed', mouth='flat', aL=0.3, eL=-1.9, aR=0.3, eR=-1.9, handL='palm', handR='palm')
    pose_evil = dict(D_POSE, eyes='open', mouth='open', look=(0, -0.2))
    for k, (ch, x) in enumerate(((MANI, 220), (MALLA, 500))):
        if lt < t2:
            hero(F, ch, x, 1270, 0.9, dict(pose_med, bob=breathe(gt, k)*0.4), col=hx('#C0A0FF'), aura=0.35)
        else:
            hero(F, ch, x, 1290, 0.95, dict(pose_evil, bob=breathe(gt, k)), col=hx('#FF3B2E'), aura=0.55)
    # boon light from the sky
    b = clamp((lt-0.8)/1.0)*(1-clamp((lt-t2)/0.6))
    if b > 0:
        for x in (220, 500):
            c.move_to(x-30, 300); c.line_to(x+30, 300); c.line_to(x+90, 1200); c.line_to(x-90, 1200); c.close_path()
            c.set_source_rgba(1, 0.9, 0.55, 0.22*b); c.fill()
        F.glow(360, 380, 200, GOLD_L, 0.6*b)
        lotus(c, 360, 420, 1.2*b)
    if lt > t2:
        q = clamp((lt-t2)/0.8)
        ashram_fire = q
        F.glow(360, 1300, 380, hx('#FF3B2E'), 0.4*q)
        for k in range(5):
            xx = 80+k*140; ff = 0.5+0.5*math.sin(gt*8+k)
            c.move_to(xx-40, 1180); c.curve_to(xx-50, 1110-ff*40, xx, 1060-ff*60, xx+5, 1020); c.curve_to(xx+20, 1080, xx+40, 1120, xx+40, 1180); c.close_path()
            c.set_source_rgba(1, 0.4+0.3*ff, 0.1, 0.75*q); c.fill()
    particles(c, F, gt, 25)
    F.uncam()

def s_sages(F, lt, D, gt, subs):
    c = F.c
    t3 = sub_t(subs, 3, D*0.7)
    pray = lt > t3
    F.cam(1.08, 360, 900)
    if not pray:
        ashram(c, F, gt, fire=clamp(lt/0.6))
        for k, (ch, x) in enumerate(((RISHI1, 150), (RISHI2, 360), (RISHI3, 570))):
            run = math.sin(gt*8+k)*0.4
            hero(F, ch, x-lt*12*(1 if k == 2 else -1), 1330, 0.75, dict(eyes='open', mouth='open', lL=run, lR=-run, aL=1.8, aR=1.8, look=(0, -0.4)), col=hx('#FF8A4A'), aura=0.25)
        c.arc(340, 1330-0.75*395, 8, 0, 2*PI); c.set_source_rgba(0.5, 0.8, 1, 0.9); c.fill()
    else:
        q = clamp((lt-t3)/0.6)
        sky(c, hx('#2A4A8A'), hx('#CFE6FF'), -100, 1100)
        far = hx('#E8F2FF')
        c.move_to(-100, 1000); c.line_to(200, 600); c.line_to(360, 420); c.line_to(520, 600); c.line_to(820, 1000); c.close_path(); fill_stroke(c, hx('#9AB4D8'), 3)
        c.move_to(290, 500); c.line_to(360, 420); c.line_to(430, 500); c.close_path(); c.set_source_rgba(*far); c.fill()
        F.glow(360, 470, 260, hx('#BFE3FF'), 0.7*q)
        rays(c, 360, 470, 14, 60, 360, gt, hx('#E8F6FF'), 0.25*q)
        c.set_source_rgba(*hx('#6A7A9A')); c.rectangle(-300, 1150, W+600, 700); c.fill()
        for k, (ch, x) in enumerate(((RISHI1, 150), (RISHI2, 360), (RISHI3, 570))):
            hero(F, ch, x, 1330, 0.75, dict(NAMASTE, eyes='open', mouth='flat', look=(0, -0.9), bob=breathe(gt, k)), col=hx('#BFE3FF'), aura=0.3)
    particles(c, F, gt, 20)
    F.uncam()

def s_bhairava(F, lt, D, gt, subs):
    """sun-bloom reveal: Martanda Bhairava on the white horse, sword raised"""
    c = F.c
    t1 = sub_t(subs, 1, D*0.45)
    u = ease(clamp(lt/1.2))
    F.cam(lerp(1.25, 1.05, u), 360, 900)
    sky(c, hx('#FF8A2A'), hx('#FFE7A8'), -100, 1050)
    sun(c, F, 360, 700, 260, gt, g=0.6)
    rays(c, 360, 700, 18, 120, 900, gt*0.6, hx('#FFF2C0'), 0.35)
    c.set_source_rgba(*hx('#C88A3A')); c.rectangle(-300, 1150, W+600, 700); c.fill()
    a = clamp(lt/0.6)
    rider(F, KHANDOBA, 340, 1420, 0.92, gt, dict(K_POSE, aR=lerp(1.2, 2.6, clamp((lt-t1)/0.6)), look=(0.3, -0.1), mouth='smile'), run=0.25, col=SUNC, aura=0.7, a=a)
    F.glow(360, 760, 300, SUNC, 0.35*clamp((lt-t1)/0.5))
    particles(c, F, gt, 30, hx('#FFE08A'))
    F.uncam()
    return 0.25*(1-u)

def s_mhalsa(F, lt, D, gt, subs):
    c = F.c
    t2 = sub_t(subs, 2, D*0.6)
    F.cam(1.06, 360, 920)
    sky(c, hx('#F28A3A'), hx('#FFE2A0'), -100, 1050)
    sun(c, F, 520, 640, 150, gt, g=0.3)
    c.set_source_rgba(*hx('#B8803A')); c.rectangle(-300, 1120, W+600, 700); c.fill()
    q = clamp((lt-t2)/0.8)
    if q > 0:
        soldier_row(c, 1150, 12, 0.4, hx('#6A8A5A'), seed=3)
        back_row(F, gt, [(90, DEVA1, dict(look=(1, 0))), (630, DEVA2, dict(look=(-1, 0)))], 1160, 0.5, fogcol=hx('#E8A860'), fa=0.2*q)
    rider(F, KHANDOBA, 250, 1440, 0.8, gt, dict(K_POSE, look=(1, 0), mouth='smile'), run=0.15, col=SUNC, aura=0.5)
    k = back(clamp((lt-0.5)/0.6))
    hero(F, MHALSA, 530, 1420, 0.86*max(0.01, k), dict(eyes='open', mouth='smile', look=(-1, -0.2), aR=0.5, eR=-0.3, bob=breathe(gt, 2)), col=hx('#9AF0B0'), aura=0.45)
    particles(c, F, gt, 25)
    F.uncam()

def s_battle(F, lt, D, gt, subs):
    c = F.c
    sh = (math.sin(gt*50)*4, 0)
    F.cam(1.08, 360, 900, shake=sh)
    battlefield(c, F, gt, sunx=360, suny=560, sunr=130)
    days = min(6, 1+int(lt/max(0.3, (D-0.6)/6)))
    day_dots(c, F, 360, 440, 6, days, gt)
    sw = math.sin(gt*6)
    rider(F, KHANDOBA, 200, 1420, 0.72, gt, dict(K_POSE, aR=1.6+sw*0.9, look=(1, 0)), run=0.8, col=SUNC, aura=0.5)
    for k, (ch, x) in enumerate(((MALLA, 520), (MANI, 640))):
        hero(F, ch, x, 1360+k*30, 0.78-k*0.08, dict(D_POSE, aR=2.0-sw*0.6, look=(-1, 0), bob=breathe(gt, k)), col=hx('#FF3B2E'), aura=0.4)
    if int(gt*4) % 2:
        F.glow(400, 1000, 120, hx('#FFF2C0'), 0.6)
    dust(c, 360, 1420, 1.3, gt, 0.6)
    particles(c, F, gt, 25, hx('#FFB080'))
    F.uncam()

def s_victory(F, lt, D, gt, subs):
    """Shashthi: the strike - Malla falls"""
    c = F.c
    hit = sub_t(subs, 2, D*0.55)
    q = lt-hit
    sh = (math.sin(gt*80)*10*clamp(1-q/0.5), 0) if 0 < q < 0.5 else (0, 0)
    F.cam(1.1, 360, 900, shake=sh)
    sky(c, hx('#3A1A1A'), hx('#FF9A4A'), -100, 1050)
    sun(c, F, 360, 640, 200, gt, g=0.5)
    c.set_source_rgba(*hx('#5A3A2A')); c.rectangle(-300, 1150, W+600, 700); c.fill()
    day_dots(c, F, 360, 440, 6, 6, gt)
    swing = ease(clamp((lt-hit+0.4)/0.4))
    rider(F, KHANDOBA, 220, 1430, 0.8, gt, dict(K_POSE, aR=lerp(2.7, 0.9, swing), eR=lerp(0.4, -0.2, swing), look=(1, 0.2)), run=0.3, col=SUNC, aura=0.6)
    if q < 0:
        hero(F, MALLA, 520, 1340, 0.85, dict(D_POSE, look=(-1, 0), mouth='open'), col=hx('#FF3B2E'), aura=0.4)
    else:
        fall = ease(clamp(q/0.5))
        c.save(); c.translate(540, 1340); c.rotate(lerp(0, PI/2, fall))
        MALLA.draw(c, 0, 0, 0.85, dict(D_POSE, eyes='closed', mouth='open', aR=0.3))
        c.restore()
        if q < 0.3:
            c.set_source_rgba(1, 1, 0.9, 0.8*(1-q/0.3)); c.paint()
        for k in range(4):
            ring(c, 450, 1100, 40+q*500+k*60, 6, SUNC, max(0, 0.8-q*0.6-k*0.15))
    particles(c, F, gt, 30, hx('#FFD07A'))
    F.uncam()

def s_malhari(F, lt, D, gt, subs):
    """the name: Malla's red essence flows into Shiva's golden glow -> Malhari"""
    c = F.c
    m = sub_t(subs, 2, D*0.3)
    F.cam(1.06+lt*0.01, 360, 880)
    sky(c, hx('#2A1446'), hx('#FFB060'), -100, 1100)
    k = clamp((lt-m)/2.5)
    F.glow(360, 760, 420, SUNC, 0.4+0.3*k)
    rays(c, 360, 760, 16, 120, 700, gt*0.5, hx('#FFF2C0'), 0.25+0.2*k)
    c.set_source_rgba(*hx('#5A3A2A')); c.rectangle(-300, 1150, W+600, 700); c.fill()
    # red ribbon of Malla's essence spiralling into the hero
    for j in range(24):
        f = j/23
        tq = clamp(k*1.3-f*0.3)
        ang = gt*2+f*6
        x = lerp(620, 360, tq)+math.cos(ang)*60*(1-tq)
        y = lerp(1250, 900, tq)+math.sin(ang)*40*(1-tq)
        if tq < 1:
            c.arc(x, y, 12*(1-f*0.5), 0, 2*PI); c.set_source_rgba(1, 0.3, 0.2, 0.8*(1-tq)); c.fill()
    hero(F, KHANDOBA, 360, 1300, 1.05, dict(aR=2.2, eR=0.3, handR='grip', holdR=khadga, aL=2.2, eL=0.3, handL='grip', holdL=trishul,
                                          eyes='open', mouth='smile', look=(0, -0.2), bob=breathe(gt)), col=SUNC, aura=0.6+0.3*k)
    hero(F, MHALSA, 590, 1330, 0.72, dict(NAMASTE, eyes='open', mouth='smile', look=(-1, -0.3), bob=breathe(gt, 2)), col=hx('#9AF0B0'), aura=0.3)
    particles(c, F, gt, 35, hx('#FFE08A'))
    F.uncam()

def s_mani(F, lt, D, gt, subs):
    """Mani offers his white horse and bows at the Lord's feet"""
    c = F.c
    t2 = sub_t(subs, 2, D*0.6)
    F.cam(1.08, 360, 920)
    sky(c, hx('#F2A050'), hx('#FFF0C8'), -100, 1100)
    sun(c, F, 360, 640, 160, gt, g=0.3)
    c.set_source_rgba(*hx('#C89A5A')); c.rectangle(-300, 1140, W+600, 700); c.fill()
    hero(F, KHANDOBA, 220, 1320, 0.95, dict(aR=0.5, eR=-0.4, handR='grip', holdR=khadga, aL=1.4, eL=-0.4, handL='palm', eyes='open', mouth='smile', look=(1, 0.3), bob=breathe(gt)), col=SUNC, aura=0.5)
    w = clamp(lt/2.0)
    horse(c, F, lerp(760, 540, ease(w)), 1360, 0.55, gt, run=0.5*(1-w))
    if lt < t2:
        hero(F, MANI, 470, 1330, 0.75, dict(NAMASTE, eyes='open', mouth='flat', look=(-1, -0.3), bob=breathe(gt, 3)), col=hx('#9AB0FF'), aura=0.3)
    else:
        q = ease(clamp((lt-t2)/0.6))
        hero(F, MANI, lerp(470, 360, q), 1330+40*q, 0.75, dict(NAMASTE, seated=True, eyes='closed', mouth='flat', tilt=0.3*q, look=(-1, 0.5)), col=hx('#FFE08A'), aura=0.3+0.3*q)
        F.glow(330, 1270, 140, GOLD_L, 0.5*q)
    particles(c, F, gt, 25)
    F.uncam()

def s_jejuri(F, lt, D, gt, subs):
    """the same form worshipped today as Khandoba - Champa Shashti"""
    c = F.c
    t2 = sub_t(subs, 1, D*0.6)
    F.cam(1.04+lt*0.015, 360, 860)
    jejuri_hill(c, F, gt, gold=0.0)
    for k, x in enumerate((70, 650)):
        (TOWN1, TOWN2)[k].draw(c, x, 1330, 0.55, dict(NAMASTE, bob=breathe(gt, k)))
    rider(F, KHANDOBA, 290, 1450, 0.78, gt, dict(K_POSE, aR=1.5, look=(0.4, 0), mouth='smile'), run=0.0, col=SUNC, aura=0.55)
    hero(F, MHALSA, 520, 1430, 0.78, dict(eyes='open', mouth='smile', look=(-1, -0.2), bob=breathe(gt, 2)), col=hx('#9AF0B0'), aura=0.35)
    if lt > t2:
        q = clamp((lt-t2)/0.8)
        for j in range(6):
            fx = 360+math.cos(gt+j)*280; fy = 560+math.sin(gt*1.3+j)*120
            c.arc(fx, fy, 7, 0, 2*PI); c.set_source_rgba(1, 0.8, 0.2, 0.8*q); c.fill()
        F.glow(360, 600, 320, TURMERIC, 0.35*q)
    particles(c, F, gt, 25)
    F.uncam()

def s_bhandara(F, lt, D, gt, subs):
    c = F.c
    t1 = sub_t(subs, 1, D*0.5)
    g = clamp((lt-t1)/2.5)
    F.cam(1.06, 360, 900)
    jejuri_hill(c, F, gt, gold=g)
    xs = (90, 230, 490, 630)
    for k, x in enumerate(xs):
        ch = (COURT1, MAID1, TOWN2, COURT2)[k]
        throw = 0.5+0.5*math.sin(gt*3+k)
        ch.draw(c, x, 1420+(k % 2)*30, 0.62, dict(aL=lerp(1.2, 2.8, throw), eL=-0.3, aR=lerp(-1.2, -2.8, throw), eR=0.3, eyes='open', mouth='smile', bob=breathe(gt, k)))
    bhandara(c, F, gt, a=0.6+0.4*clamp(lt/1.0), y0=900)
    c.set_source_rgba(*TURMERIC[:3], 0.18*g); c.paint()
    F.uncam()

def s_end(F, lt, D, gt, subs):
    """bright finale: Khandoba and Mhalsa on the horse, devotees with turmeric, arms raised"""
    c = F.c
    F.cam(1.06+lt*0.02, 360, 900)
    sky(c, hx('#FFB84A'), hx('#FFF2C0'), -100, 1100)
    sun(c, F, 360, 640, 240, gt, g=0.25)
    rays(c, 360, 640, 16, 200, 900, gt*0.4, hx('#FFF6D0'), 0.3)
    c.set_source_rgba(*TURMERIC); c.rectangle(-300, 1100, W+600, 700); c.fill()
    rider(F, KHANDOBA, 320, 1400, 0.85, gt, dict(K_POSE, aR=2.5, look=(0, 0), mouth='smile'), run=0.1, col=SUNC, aura=0.6)
    hero(F, MHALSA, 560, 1370, 0.7, dict(NAMASTE, eyes='open', mouth='smile', look=(-1, -0.2), bob=breathe(gt, 2)), col=hx('#9AF0B0'), aura=0.35)
    raise_ = ease(clamp((lt-sub_t(subs, 2, D*0.5))/0.8))
    for k, x in enumerate((40, 170, 560, 690)):
        (COURT1, MAID2, TOWN2, COURT2)[k].draw(c, x, 1620+(k % 2)*25, 0.62,
            dict(aL=lerp(0.3, 2.6, raise_), eL=-0.3, aR=lerp(-0.3, -2.6, raise_), eR=0.3, eyes='open', mouth='smile', bob=breathe(gt, k)))
    bhandara(c, F, gt, a=0.7, seed=9, y0=1000, n=24)
    F.uncam()

SCENES = dict(hook=s_hook, brothers=s_brothers, boon=s_boon, sages=s_sages, bhairava=s_bhairava, mhalsa=s_mhalsa, battle=s_battle,
              victory=s_victory, malhari=s_malhari, mani=s_mani, jejuri=s_jejuri, bhandara=s_bhandara, end=s_end)
ORDER = ['hook', 'brothers', 'boon', 'sages', 'bhairava', 'mhalsa', 'battle', 'victory', 'malhari', 'mani', 'jejuri', 'bhandara', 'end']
TRANS_IN = dict(brothers='scroll', boon='page', sages='lightning', bhairava='bloom', mhalsa='whip', battle='whip',
                victory='lightning', malhari='bloom', mani='page', jejuri='scroll', bhandara='whip', end='burn')

def timeline(path='timing.json'):
    T = json.load(open(path))
    L = T['paras']; out = []
    for i, p in enumerate(L):
        st = 0.0 if i == 0 else p['start']-0.12
        en = T['total'] if i == len(L)-1 else L[i+1]['start']-0.12
        out.append((ORDER[i], st, en, [s-st for s in p['subs']]))
    return out, T['total']
