"""Hanuman v2 scenes: bright ending, flight like the user's reference, more detail and power glow."""
from fx import *
import scenes as S0

def s_hook(F, lt, D, gt, subs):
    S0.s_hook(F, lt, D, gt, subs)
    c = F.c; F.cam(1.1+lt*0.02, 360, 880)
    for k in range(2):   # shooting stars
        ph = (gt*0.35+k*0.5) % 1
        if ph < 0.25:
            q = ph/0.25; x = 80+k*300+q*260; y = 300+k*90+q*120
            c.move_to(x, y); c.line_to(x-90, y-42); c.set_source_rgba(1, 1, 0.9, 0.8*(1-q)); c.set_line_width(3); c.stroke()
    particles(c, F, gt, 18, hx('#FFE9A0'), seed=7, a=0.9)   # fireflies
    F.uncam()

def s_shore(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12-lt*0.01, 360, 900)
    sky(c, hx('#4A2A7A'), hx('#F09050'), -100, 1000)
    sun(c, F, 360, 840, 110, gt, g=0.3)
    cloud(c, 120+gt*5, 470, 1.0, hx('#F4A8A0'), 0.9); cloud(c, 560-gt*4, 560, 0.8, hx('#F0B890'), 0.9)
    birds(c, gt, 7, 380, 640)
    far_mountains(c, 868, hx('#9A6A8A'), hx('#7A4A70'), a=0.9)
    sea(c, F, gt, 860)
    lanka(c, F, 610, 866, 0.28, 0.7)
    c.set_source_rgba(*hx('#E6C48A')); c.rectangle(-500, 1080, W+1000, 700); c.fill()
    back_row(F, gt, [(110, HN, dict(look=(1, -0.5))), (220, HN, dict(look=(1, -1))), (500, JAMB, dict(look=(-1, 0)))], 1110, 0.5, fogcol=hx('#C97A5A'), fa=0.3)
    for k, x in enumerate((180, 300)):
        ph = (lt*0.8+k*0.5) % 1.6
        jy = -math.sin(min(ph, 1)*PI)*140 if ph < 1 else 0
        hero(F, HN, x, 1240+jy, 0.62, dict(aL=2.4, aR=2.4, handL='palm', handR='palm', eyes='open', mouth='open' if jy < -60 else 'smile', bob=breathe(gt, k)), aura=0.15, stroke=0.4)
    hero(F, HN, 560, 1260, 0.78, dict(seated=True, aL=0.4, eL=-1.3, aR=0.4, eR=-1.3, look=(-0.4, 0.6), eyes='open', mouth='flat', bob=breathe(gt, 2)*0.4), col=hx('#FFB347'), aura=0.3)
    flowers_fg(c, 1400, gt)
    vanara_crowd(F, gt, (40, 680), 1540, 0.5, look=(0, -1), cheer=0.0)
    particles(c, F, gt, 24, hx('#FFD9A0'))
    F.uncam()

def s_sun(F, lt, D, gt, subs):
    c = F.c
    u = ease(clamp((lt-0.6)/max(0.8, D-0.9)))
    F.cam(lerp(1.0, 1.2, u), 360, lerp(900, 720, u))
    sky(c, hx('#6A1E4A'), hx('#F6B050'))
    sun(c, F, 480, 470, lerp(120, 180, u), gt, g=0.6)
    F.glow(480, 470, 380, hx('#FFD36A'), 0.4+0.3*u)
    for k in range(4):
        cloud(c, ((150+k*260-gt*(10+k*4)) % 1000)-150, 700+k*110, 1.0-0.1*k, hx('#F4A070' if k % 2 else '#FFC090'), 0.9)
    birds(c, gt, 5, 860, 1040, seed=6, col=hx('#5A2A3A'))
    c.set_source_rgba(*hx('#5A2A3A')); c.move_to(-500, 1350); c.curve_to(100, 1150, 400, 1220, 1200, 1180); c.line_to(1200, 1800); c.line_to(-500, 1800); c.close_path(); c.fill()
    pines(c, 1330, gt, 10, hx('#3A1E30'), 1.1)
    x = lerp(200, 400, u); y = lerp(1120, 640, u)
    if u < 0.04:
        hero(F, HN, 200, 1230, 0.5, dict(aL=2.9, aR=2.9, handL='palm', handR='palm', lL=0.3, kL=0.5, lR=-0.3, kR=0.5, eyes='open', mouth='smile', look=(1, -1)), col=hx('#FFB347'), aura=0.5)
        c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4)
        for k in range(3): c.arc(200, 1240, 30+k*18+lt*30, PI*1.1, PI*1.9); c.stroke()
    else:
        power_aura(c, F, x, y, 120, gt, a=0.6)
        fly(F, x, y, 0.5, gt, ang=0.95, pose=dict(holdL=None, handL='palm', aL=2.5, eL=0.15, aR=2.3, eR=0.1, mouth='open' if u > 0.3 else 'smile', look=(1, -1)), aura=0.6)
    particles(c, F, gt, 36, hx('#FFE0A0'))
    F.uncam()

def s_mischief(F, lt, D, gt, subs):
    c = F.c
    S0.s_mischief(F, lt, D, gt, subs)
    F.cam(1.12, 360, 900)
    birds(c, gt, 5, 380, 560, seed=8, col=hx('#4A5A7A'))
    for k in range(4):   # butterflies
        bx = 100+k*170+math.sin(gt*1.1+k)*40; by = 980+math.cos(gt*1.4+k*2)*50; f = abs(math.sin(gt*14+k))
        for sgn in (-1, 1):
            c.save(); c.translate(bx, by); c.scale(sgn*(0.3+0.7*f), 1)
            c.move_to(0, 0); c.curve_to(14, -16, 24, -4, 0, 4); c.set_source_rgba(*hx('#F28AC0' if k % 2 else '#F7C846')); c.fill(); c.restore()
    flowers_fg(c, 1440, gt, seed=6)
    F.uncam()

def s_curse(F, lt, D, gt, subs):
    S0.s_curse(F, lt, D, gt, subs)
    c = F.c; F.cam(1.15+lt*0.02, 360, 900)
    q = ease(clamp((lt-0.3)/max(0.8, D-0.8)))
    for k in range(10):  # curse runes swirling in
        ang = gt*1.2+k*2*PI/10; rr = lerp(330, 150, q)
        x = 360+math.cos(ang)*rr; y = 1050+math.sin(ang)*rr*0.6
        c.arc(x, y, 6, 0, 2*PI); c.set_source_rgba(0.85, 0.7, 1, 0.8); c.fill(); F.glow(x, y, 30, hx('#B48CFF'), 0.6)
    F.uncam()

def s_jambavan(F, lt, D, gt, subs):
    c = F.c
    st = sub_t(subs, 1, D*0.5)
    F.cam(1.15, 360, 900)
    sky(c, hx('#3A2A7A'), hx('#F09050'), -100, 1000)
    sun(c, F, 360, 860, 100, gt, g=0.3)
    cloud(c, 140+gt*5, 520, 0.9, hx('#F4A8A0'), 0.9); cloud(c, 590-gt*4, 600, 0.8, hx('#F0B890'), 0.9)
    birds(c, gt, 6, 600, 760, seed=3)
    far_mountains(c, 885, hx('#9A6A8A'), hx('#7A4A70'), a=0.85, seed=8)
    sea(c, F, gt, 880)
    c.set_source_rgba(*hx('#E6C48A')); c.rectangle(-500, 1080, W+1000, 700); c.fill()
    hero(F, JAMB, 210, 1250, 0.82, dict(aR=1.9, eR=-0.9, handR='palm', aL=0.3, eyes='open', mouth='open' if int(lt*5) % 2 else 'smile', look=(1, 0)), aura=0.3)
    if lt <= st:
        hero(F, HN, 500, 1260, 0.8, dict(seated=True, aL=0.4, eL=-1.3, aR=0.4, eR=-1.3, look=(-1, 0), eyes='open', mouth='flat'), col=hx('#FFB347'), aura=0.3)
    else:
        q = clamp((lt-st)/1.2)
        power_aura(c, F, 500, 1260-0.86*230, 150*q+20, gt, a=0.7*q)
        hero(F, HN, 500, 1260, 0.86, dict(aL=0.6, aR=1.2, eR=-1.0, handR='fist', look=(-0.5, -0.5), eyes='open', mouth='smile'), col=hx('#FFB347'), aura=lerp(0.3, 0.8, q))
    for k, (bx, by) in enumerate(((330, 700), (450, 600))):
        a = clamp((lt-0.4-k*0.5)/0.4)*clamp((D-lt)/0.4)
        if a > 0:
            F.glow(bx, by, 90, GOLD_L, 0.4*a)
            c.arc(bx, by, 62, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.85*a); c.fill_preserve(); c.set_source_rgba(*OUT[:3], a); c.set_line_width(3); c.stroke()
            if k == 0:
                c.arc(bx, by, 32, 0, 2*PI); c.set_source_rgba(1, 0.6, 0.2, a); c.fill()
            else:
                c.save(); c.translate(bx, by); c.rotate(0.6); c.scale(0.4, 0.4)
                c.rectangle(-6, -60, 12, 120); c.set_source_rgba(0.9, 0.7, 0.2, a); c.fill(); c.restore()
    flowers_fg(c, 1420, gt, seed=9)
    vanara_crowd(F, gt, (30, 690), 1560, 0.5, look=(0, -1), cheer=1.0 if lt > st else 0.0)
    particles(c, F, gt, 24, hx('#FFE0A0'))
    F.uncam()

def s_grow(F, lt, D, gt, subs):
    c = F.c
    g = ease(clamp((lt-0.2)/max(0.8, D*0.7)))
    sh = (math.sin(gt*60)*6*g*(1-g)*4, 0)
    F.cam(lerp(1.15, 0.85, g), 360, lerp(900, 760, g), shake=sh)
    sky(c, hx('#4A2A7A'), hx('#F6A050'), -300, 1100)
    sun(c, F, 360, 600, 160, gt, g=0.45)
    for k in range(4): cloud(c, -150+k*300+math.sin(gt*0.3+k)*30, 260+k*60, 1.1, hx('#F4B0A0'), 0.85)
    birds(c, gt, 8, 380, 700, seed=12, col=hx('#5A2A3A'))
    far_mountains(c, 905, hx('#9A6A8A'), hx('#7A4A70'), a=0.85, seed=2)
    sea(c, F, gt, 900)
    c.set_source_rgba(*hx('#E6C48A')); c.rectangle(-800, 1100, W+1600, 900); c.fill()
    s = lerp(0.85, 2.0, g)
    power_aura(c, F, 360, 1300-s*230, s*190, gt, a=0.4+0.5*g)
    hero(F, HN, 360, 1300, s, dict(aL=0.5, eL=0.2, aR=2.5, eR=0.1, handR='fist', eyes='open', mouth='smile', look=(0, -0.3), bob=breathe(gt)), col=hx('#FFB347'), aura=lerp(0.4, 0.9, g))
    for k in range(3):
        qq = (lt*0.8-k*0.33) % 1
        ring(c, 360, 1300, 60+qq*900, 6, GOLD_L, (1-qq)*g)
    vanara_crowd(F, gt, (40, 130, 590, 680), 1340, 0.45, look=(0, -1), cheer=1.0)
    particles(c, F, gt, 40)
    F.uncam()

def s_leap(F, lt, D, gt, subs):
    """Flight across the ocean, like the user's reference painting."""
    c = F.c
    u = clamp(lt/D)
    F.cam(1.0, 360, 700)
    sky(c, hx('#7A8ACB'), hx('#F4B878'), -100, 1100)
    F.glow(420, 580, 420, hx('#FFF4D0'), 0.55)
    moon(c, F, 420, 580, 165, hx('#FFF8E6'))                    # bright full disc behind him (halo)
    for k in range(5):
        cloud(c, ((800-gt*(140+k*40)-k*260) % 1300)-250, 250+k*95, 0.9+0.15*k, hx('#FFFFFF' if k % 2 else '#F6D2E0'), 0.85)
    birds(c, gt, 6, 820, 960, seed=4, col=hx('#6A4A6A'), speed=-60)
    far_mountains(c, 1020, hx('#C98AA8'), hx('#A86A90'), snow=hx('#FFF4F8'), seed=11)
    pines(c, 1030, gt, 18, hx('#3E7A4A'), 0.8, seed=5)
    sea(c, F, gt*3, 1040, hx('#4A9AD0'), hx('#1E5A9A'), hx('#CFF0FF'))
    for k, (x, yy) in enumerate(((120, 1150), (300, 1230), (520, 1180), (650, 1290))):
        c.save(); c.translate(x, yy); c.scale(1, 0.32); c.arc(0, 0, 40, 0, 2*PI); c.restore(); c.set_source_rgba(*hx('#3E8A40')); c.fill()
        lotus(c, x, yy-5, 0.38)
    lanka(c, F, lerp(860, 600, u), 1050, lerp(0.35, 0.7, u), 1.0)
    speed_lines(c, 330, 640, gt, 0.35)
    y = 640+math.sin(gt*2)*14
    power_aura(c, F, 340, y, 190, gt, a=0.45)
    fly(F, 340, y, 1.05, gt, ang=1.42)
    # sparkles and lotus-petal trail
    petals(c, F, gt, 14, seed=5, a=0.6)
    particles(c, F, gt, 36, hx('#FFF0C0'))
    F.uncam()

def s_lesson(F, lt, D, gt, subs):
    """Bright: Hanuman meditating, inner power glowing, scripture before him."""
    c = F.c
    F.cam(1.1+lt*0.02, 360, 860)
    sky(c, hx('#E89A4A'), hx('#F8D890'), 0, 1100)
    F.glow(360, 700, 520, hx('#FFF2B0'), 0.35)
    for k in range(3): cloud(c, -60+k*300+math.sin(gt*0.4+k)*20, 360+k*40, 1.0, hx('#FFFFFF'), 0.8)
    # temple pillars + arch
    for x in (70, 650):
        c.rectangle(x-28, 420, 56, 760); fill_stroke(c, hx('#E9C27A'), 3)
        c.rectangle(x-38, 400, 76, 34); fill_stroke(c, GOLD, 3)
        c.rectangle(x-38, 1150, 76, 34); fill_stroke(c, GOLD, 3)
        for j in range(4):
            c.set_source_rgba(*hx('#C99A4A')); c.rectangle(x-28, 500+j*170, 56, 8); c.fill()
    c.move_to(70, 420); c.curve_to(150, 240, 570, 240, 650, 420); c.set_source_rgba(*GOLD); c.set_line_width(14); c.stroke()
    for k in range(7):  # hanging bells/garlands
        x = 130+k*77; c.move_to(x, 300+abs(k-3)*18); c.line_to(x, 360+abs(k-3)*18); c.set_source_rgba(*hx('#E8732A')); c.set_line_width(3); c.stroke()
        c.arc(x, 368+abs(k-3)*18, 9, 0, 2*PI); fill_stroke(c, GOLD_L, 2)
    lotus_pond(c, F, 1180, gt)
    q = clamp((lt-sub_t(subs, 1, D*0.4))/0.8)
    power_aura(c, F, 360, 1010-0.78*200, 170+70*q, gt, col=hx('#FFA030'), a=0.3+0.3*q)
    lotus(c, 360, 1050, 1.5)
    hero(F, HN, 360, 1030, 0.78, dict(seated=True, aL=0.4, eL=-1.4, aR=0.4, eR=-1.4, handL='palm', handR='palm', eyes='calm', mouth='smile', bob=breathe(gt)*0.4), col=hx('#FFB347'), aura=0.6)
    book(c, 360, 1300, 0.62, 1.0)
    for x in (150, 570):
        diya(c, F, x, 1250, gt, 1.0)
    petals(c, F, gt, 16, seed=3, a=0.7)
    particles(c, F, gt, 34, hx('#FFF6C0'))
    F.uncam()

def s_end(F, lt, D, gt, subs):
    """Bright finale: Hanuman blessing, the vanara army cheering in full colour."""
    c = F.c
    F.cam(1.08+lt*0.02, 360, 880)
    sky(c, hx('#7AB4E8'), hx('#FFD98A'), -100, 1100)
    sun(c, F, 360, 660, 200, gt, g=0.5)
    F.glow(360, 660, 460, hx('#FFE9A0'), 0.5)
    for k in range(4): cloud(c, ((k*290+gt*12) % 1000)-150, 380+(k % 2)*90, 1.0, hx('#FFFFFF'), 0.9)
    birds(c, gt, 7, 420, 620, seed=9, col=hx('#4A4A7A'))
    far_mountains(c, 1000, hx('#8AA0C8'), hx('#6A80B0'), seed=4)
    pines(c, 1010, gt, 16, hx('#3E8A4A'), 0.8, seed=7)
    c.set_source_rgba(*hx('#8CC060')); c.rectangle(-300, 1000, W+600, 700); c.fill()
    for x in (80, 640):   # saffron flags
        c.move_to(x, 1200); c.line_to(x, 860); c.set_source_rgba(*hx('#6B3E1E')); c.set_line_width(6); c.stroke()
        w = math.sin(gt*4+x)*12
        c.move_to(x, 860); c.curve_to(x+40, 860+w, x+80, 880-w, x+110, 885); c.line_to(x, 940); c.close_path(); fill_stroke(c, hx('#F08A24'), 3)
    vanara_crowd(F, gt, (110, 230, 490, 610), 1170, 0.48, look=(0, -1), cheer=1.0, seed=1)
    power_aura(c, F, 360, 1230-0.95*230, 200, gt, a=0.7)
    hero(F, HN, 360, 1230, 0.95, dict(aR=2.5, eR=0.1, handR='palm', aL=0.5, eL=-0.3, handL='grip', holdL=gada, eyes='open', mouth='smile', look=(0, 0.2), bob=breathe(gt)), col=hx('#FFB347'), aura=0.8)
    flowers_fg(c, 1430, gt, seed=2)
    vanara_crowd(F, gt, (10, 700), 1580, 0.55, look=(0, -1), cheer=1.0, seed=2)
    petals(c, F, gt, 30, seed=9, a=0.85)
    particles(c, F, gt, 30, hx('#FFF0C0'))
    F.uncam()

SCENES = dict(S0.SCENES)
SCENES.update(hook=s_hook, shore=s_shore, sun=s_sun, mischief=s_mischief, curse=s_curse, jambavan=s_jambavan,
              grow=s_grow, leap=s_leap, lesson=s_lesson, end=s_end)
TRANS_IN = dict(shore='ring', sun='flash', indra='lightning', vayu='pan', mischief='magic', curse='violet',
                jambavan='ring', grow='flash', leap='pan', lesson='magic', end='bloom')
timeline = S0.timeline
