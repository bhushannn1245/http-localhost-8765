from lib import *
import json

KR, AR, SJ, VY, KG, HN = Krishna(), Arjun(), Sage(), Sage(beard=True, cloth='#E8732A', sash='#C8202E', hair='#EEEEEE'), King(), Hanuman()
NAMASTE = dict(aL=0.3, eL=-2.3, aR=0.3, eR=-2.3, wL=-1.05, wR=-1.05, handL='palm', handR='palm')

def breathe(t, ph=0): return math.sin(t*2.2+ph)*3

def hero(F, ch, x, y, s, pose=None, col=GOLD_L, aura=0.45, stroke=0.9, mode='full', rim=GOLD, alpha=1.0, pulse=0.0, gt=0.0, clip_y=None):
    c = F.c
    # soft aura BEHIND the body (drawn on canvas before the character)
    if aura > 0:
        cx, cy, r = x, y-s*230, s*320
        pat = cairo.RadialGradient(cx, cy, 0, cx, cy, r)
        pat.add_color_stop_rgba(0, col[0], col[1], col[2], 0.55*aura*alpha)
        pat.add_color_stop_rgba(0.5, col[0], col[1], col[2], 0.22*aura*alpha)
        pat.add_color_stop_rgba(1, col[0], col[1], col[2], 0)
        c.set_source(pat); c.arc(cx, cy, r, 0, 2*PI); c.fill()
    # glow stroke: layered soft outlines behind the character
    if stroke > 0:
        c.save()
        if clip_y is not None: c.rectangle(-3000, -3000, 9000, clip_y+3000); c.clip()
        for w, a in ((46, 0.10), (32, 0.16), (20, 0.30), (12, 0.55)):
            c.push_group()
            ch.draw(c, x, y, s, pose, mode='stroke', rim=col, rimw=w)
            c.pop_group_to_source(); c.paint_with_alpha(a*stroke*alpha)
        c.restore()
    ch.draw(c, x, y, s, pose, mode=mode, rim=rim, alpha=alpha)

def name_card(c, F, s, lt, y=150, size=86, sub=None, t0=0.15):
    k = back(clamp((lt-t0)/0.45))
    if k <= 0: return
    F.glow(W/2, y, 260, GOLD, 0.35*clamp((lt-t0)/0.4))
    draw_text(c, s, W/2, y, size, alpha=clamp((lt-t0)/0.2), scale=k, shine_t=clamp((lt-t0-0.45)/0.7))
    if sub:
        u = clamp((lt-t0-0.25)/0.5)
        scroll_tag(c, F, sub, W/2, y+size*0.9, 32, k=back(clamp((lt-t0-0.25)/0.45)), unroll=ease(u))

def battlefield(c, F, t, sunx=360, suny=520, sunr=150, rows=True):
    sky(c, hx('#3A1030'), hx('#E2572B'), -200, 900)
    sun(c, F, sunx, suny, sunr, t)
    cloud(c, 120+t*6, 300, 1.0, hx('#F0905A'), 0.9); cloud(c, 600-t*5, 220, 0.8, hx('#E4785A'), 0.9)
    c.set_source_rgba(*hx('#6A2230')); c.rectangle(-400, 820, W+800, 900); c.fill()
    if rows:
        soldier_row(c, 830, 60, 70, hx('#4A1626'), seed=1)
        soldier_row(c, 880, 46, 95, hx('#3A0F1C'), seed=2)
    pat = cairo.LinearGradient(0, 860, 0, 1400)
    pat.add_color_stop_rgba(0, *hx('#5A1C26')); pat.add_color_stop_rgba(1, *hx('#24090F'))
    c.set_source(pat); c.rectangle(-400, 900, W+800, 900); c.fill()

def dust(c, x, y, s, t, a=1.0):
    for k, (dx, dy, r) in enumerate(((-90, 0, 60), (-20, -20, 75), (60, 0, 64), (130, 15, 48), (-150, 20, 44))):
        rr = r*s*(1+0.04*math.sin(t*2+k))
        c.arc(x+dx*s+math.sin(t+k)*5, y+dy*s, rr, 0, 2*PI); c.set_source_rgba(*hx('#C9A27A', a)); c.fill()
        c.arc(x+dx*s+math.sin(t+k)*5, y+dy*s-rr*0.25, rr*0.8, 0, 2*PI); c.set_source_rgba(*hx('#E2C29A', a)); c.fill()

def palace_room(c, F, t, warm=False):
    sky(c, hx('#2A1846'), hx('#1A0E2C'))
    c.set_source_rgba(*hx('#33204F')); c.rectangle(-400, 220, W+800, 1200); c.fill()
    for x in (60, 250, 470, 660):
        arch_window(c, F, x, 420, 110, 300)
    meander(c, -100, 230, W+200, 34); meander(c, -100, 880, W+200, 34)
    c.set_source_rgba(*hx('#22143A')); c.rectangle(-400, 914, W+800, 800); c.fill()
    for x in (150, 570):
        rrect(c, x-24, 250, 48, 640, 8); fill_stroke(c, hx('#2A1846'), 3, hx('#140A22'))
        c.set_source_rgba(*GOLD); c.rectangle(x-24, 250, 48, 18); c.fill(); c.rectangle(x-24, 862, 48, 18); c.fill()

def throne(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-150, 0); c.line_to(-150, -330); c.curve_to(-150, -470, 150, -470, 150, -330); c.line_to(150, 0); c.close_path()
    fill_stroke(c, GOLD, 5); c.move_to(-110, 0); c.line_to(-110, -320); c.curve_to(-110, -420, 110, -420, 110, -320); c.line_to(110, 0); c.close_path()
    fill_stroke(c, hx('#8E1E2A'), 4)
    c.arc(0, -400, 16, 0, 2*PI); fill_stroke(c, RED, 3)
    c.restore()

def throne_front(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -170, -150, 340, 150, 14); fill_stroke(c, GOLD, 5)
    meander(c, -165, -140, 330, 30, GOLD_D)
    c.set_source_rgba(*hx('#8E1E2A')); c.rectangle(-150, -100, 300, 70); c.fill()
    c.restore()

def bust_sil(ch, rim=GOLD_L, s=0.5, dy=175):
    return lambda c: ch.draw(c, 0, dy, s, dict(eyes='open'), mode='sil', rim=rim)

def bust_col(ch, pose=None, s=0.5, dy=175):
    return lambda c: ch.draw(c, 0, dy, s, pose or {})

# ======================================================================= scenes
def s_hook(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.02)
    sky(c, hx('#120820'), hx('#2C1848'))
    stars(c, gt); moon(c, F, 360, 470, 230, hx('#8E7AA8'))
    cloud(c, 100+lt*8, 640, 1.1, hx('#3D2A66')); cloud(c, 640-lt*8, 600, 0.9, hx('#3D2A66'))
    # glowing Gita book
    by = 470+math.sin(lt*2)*8
    rays(c, 360, by, 16, 60, 420, lt*0.3, GOLD_L, 0.3)
    F.glow(360, by, 260, GOLD_L, 0.4)
    book(c, 360, by, 0.45)
    draw_text(c, 'गीता', 360, by-6, 70, alpha=1)
    c.set_source_rgba(*hx('#0E0618')); c.rectangle(-300, 1000, W+600, 600); c.fill()
    xs = (110, 270, 450, 615)
    chars = (AR, SJ, KG, HN)
    for k, (x, ch) in enumerate(zip(xs, chars)):
        ap = clamp((lt-0.2-k*0.18)/0.35)
        if ap <= 0: continue
        pose = dict(bob=breathe(gt, k), eyes='open', seated=(ch is KG))
        reveal = ch is AR and lt > 2.6
        if reveal:
            hero(F, ch, x, 1150, 0.62, dict(pose, eyes='wide', mouth='O'), alpha=clamp((lt-2.6)/0.35), gt=gt)
            if lt < 2.95: ch.draw(c, x, 1150, 0.62, pose, mode='sil', rim=GOLD_L, alpha=1-clamp((lt-2.6)/0.35))
            if lt > 2.6: ring(c, x, 900, 40+(lt-2.6)*500, 6, GOLD_L, clamp(1-(lt-2.6)/0.5))
        else:
            ch.draw(c, x, 1150 + (1-eout(ap))*60, 0.62, pose, mode='sil', rim=GOLD_L, alpha=ap)
            F.glow(x-20, 1150-0.62*366, 22, GOLD_L, 0.8*ap); F.glow(x+20, 1150-0.62*366, 22, GOLD_L, 0.8*ap)
        if not reveal and lt > 1.0+k*0.2:
            qa = clamp((lt-1.0-k*0.2)/0.3)
            qmark(c, x+50+math.sin(gt*3+k)*6, 820-k % 2*30+math.cos(gt*2+k)*6, 1.0, qa)
    particles(c, F, gt, 30)
    F.uncam()

def s_title(F, lt, D, gt):
    c = F.c
    F.cam(1.12-lt*0.03, 360, 700)
    battlefield(c, F, gt)
    # chariot small center
    pc = P(c, 'border')
    c.save(); c.translate(360, 1110); c.scale(0.48, 0.48)
    for m in ('border', 'fill'): chariot(P(c, m), F, gt)
    c.restore()
    hero(F, KR, 300, 1035, 0.36, dict(bob=breathe(gt)), aura=0.35, clip_y=1110-170*0.48)
    hero(F, AR, 410, 1010, 0.4, dict(bob=breathe(gt, 1), aL=1.0, eL=0.5, handL='grip', holdL=bow), col=hx('#FFB060'), aura=0.3, clip_y=1110-170*0.48)
    c.save(); c.translate(360, 1110); c.scale(0.48, 0.48)
    for m in ('border', 'fill'): chariot(P(c, m), F, gt, flag=False)
    c.restore()
    dust(c, 120, 1180, 0.9, gt); dust(c, 610, 1200, 0.8, gt+2)
    particles(c, F, gt, 25, hx('#FFC27A'))
    F.uncam()
    name_card(c, F, 'कुरुक्षेत्र', lt, 170, 110, 'मार्गशीर्ष शुक्ल एकादशी')

def chariot_scene(c, F, gt, kr_pose, ar_pose, sx=360, sy=1160, s=0.95, flag=True):
    c.save(); c.translate(sx, sy); c.scale(s, s)
    for m in ('border', 'fill'): chariot(P(c, m), F, gt, flag=flag)
    c.restore()
    hero(F, AR, sx+95*s, sy-150*s, 0.78*s, ar_pose, col=hx('#FFB060'), aura=0.35, clip_y=sy-170*s)
    hero(F, KR, sx-115*s, sy-110*s, 0.74*s, kr_pose, aura=0.5, clip_y=sy-170*s)
    c.save(); c.translate(sx, sy); c.scale(s, s)
    for m in ('border', 'fill'): chariot(P(c, m), F, gt, flag=False)
    c.restore()

def s_upadesh(F, lt, D, gt):
    c = F.c
    z = lerp(0.8, 1.25, eout(lt/0.4)) + lt*0.02
    F.cam(z, 360, 820)
    battlefield(c, F, gt, 250, 560, 170)
    # halo behind Krishna
    hx_, hy_ = 360-115*0.95, 1160-110*0.95-0.74*0.95*362
    rays(c, hx_, hy_, 20, 50, 360, gt*0.3, GOLD_L, 0.5)
    ring(c, hx_, hy_, 70, 4, GOLD_L, 0.9); F.glow(hx_, hy_, 200, GOLD_L, 0.8)
    chariot_scene(c, F, gt, dict(aR=2.7, eR=0.15, handR='palm', eyes='calm', bob=breathe(gt), look=(1, 0)),
                  dict(NAMASTE, eyes='open', look=(-1, 0), bob=breathe(gt, 1), mouth='flat'))
    # glowing syllables flowing Krishna -> Arjun
    syl = ['ॐ', 'क', 'र्म', 'ध', 'र्म', 'ज्ञा', 'न']
    for k in range(7):
        ph = ((lt*0.55+k/7) % 1)
        x = lerp(hx_+40, 360+95*0.95, ph); y = lerp(hy_+40, 1160-150*0.95-0.78*0.95*362, ph)-math.sin(ph*PI)*120
        a = math.sin(ph*PI)
        draw_text(c, syl[k], x, y, 44, alpha=a, scale=0.8+0.4*a)
        F.glow(x, y, 40, GOLD_L, 0.6*a)
    particles(c, F, gt, 30)
    F.uncam()

def s_four(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.02)
    sky(c, hx('#1A0E30'), hx('#3A1A50'))
    rays(c, 360, 640, 24, 40, 900, gt*0.1, hx('#8E5CD8'), 0.35)
    stars(c, gt, 0.7)
    pos = ((205, 470), (515, 470), (205, 850), (515, 850))
    nums = ('१', '२', '३', '४')
    chs = (AR, SJ, KG, HN)
    for k in range(4):
        kk = back(clamp((lt-0.25-k*0.45)/0.45))
        if kk <= 0: continue
        x, y = pos[k]
        medallion(c, F, x, y, 120, nums[k], bust_sil(chs[k], s=0.62, dy=215), a=clamp((lt-0.25-k*0.45)/0.15), sc=kk)
        F.glow(x-0.62*22, y+215-0.62*366-0.62*4-0+0, 1, GOLD_L, 0)
    kk = back(clamp((lt-0.05)/0.4))
    if kk > 0:
        draw_text(c, '4', 360, 660, 150, scale=kk*(1+0.03*math.sin(gt*4)), alpha=clamp(lt/0.2))
    particles(c, F, gt, 30)
    F.uncam()

def s_arjun(F, lt, D, gt):
    c = F.c
    F.cam(1.05+lt*0.025, 360, 680)
    battlefield(c, F, gt, 540, 470, 130)
    # relatives / elders silhouettes in front row
    for k, (x, ch) in enumerate(((60, VY), (180, KG), (560, SJ), (680, VY))):
        ch.draw(c, x, 980, 0.42, dict(bob=breathe(gt, k), seated=False), mode='sil', rim=hx('#E2572B'), sil=None) if False else \
            ch.draw(c, x, 980, 0.42, dict(bob=breathe(gt, k)), mode='sil', rim=hx('#F08A4A'))
    drop = clamp((lt-1.6)/1.4)
    a1 = lerp(1.1, 0.12, ease(drop)); e1 = lerp(0.55, 0.05, ease(drop))
    pose = dict(aL=a1, eL=e1, handL='fist' if lt > 2.4 else 'grip', holdL=bow if lt <= 2.4 else None,
                aR=0.15, eR=0.1, eyes='sad', mouth='sad', look=(0, 1), tilt=0.06*ease(drop), bob=breathe(gt))
    hero(F, AR, 360, 1190, 1.0, pose, col=hx('#FFB060'), aura=0.5)
    if lt > 2.4:  # falling bow
        f = clamp((lt-2.4)/0.7)
        c.save(); c.translate(lerp(220, 170, f), lerp(860, 1150, eout(f)**1.3)); c.rotate(lerp(-0.4, -1.45, eout(f)))
        for m in ('border', 'fill'): bow(P(c, m), -1)
        c.restore()
        if f >= 1: dust(c, 170, 1190, 0.5, gt, clamp(1-(lt-3.1)/1.5))
    # tear
    if lt > 3.2:
        ty = 1190-362+lerp(0, 50, clamp((lt-3.2)/1.2))
        c.save(); c.translate(360-22, ty+10); c.move_to(0, -10); c.curve_to(-8, 4, -6, 12, 0, 12); c.curve_to(6, 12, 8, 4, 0, -10); c.close_path()
        c.set_source_rgba(*hx('#9FD4FF')); c.fill(); c.restore()
    medallion(c, F, 110, 210, 70, '१', bust_col(AR, dict(eyes='sad'), s=0.38, dy=130), sc=back(clamp(lt/0.4)))
    F.uncam()
    name_card(c, F, 'अर्जुन', lt, 160, 96)

def s_sanjay(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.03, 360, 700)
    palace_room(c, F, gt)
    on = lt > 2.0
    # Vyas halo
    rays(c, 220, 1180-0.9*362, 14, 40, 260, gt*0.2, GOLD_L, 0.35); ring(c, 220, 1180-0.9*362, 66, 4, GOLD_L, 0.8)
    hero(F, VY, 220, 1180, 0.9, dict(aR=lerp(0.3, 1.75, ease((lt-0.4)/0.8)), eR=lerp(0.1, 0.9, ease((lt-0.4)/0.8)), handR='palm', eyes='calm', bob=breathe(gt)), aura=0.4)
    hero(F, SJ, 520, 1200, 0.95, dict(eyes='glow' if on else 'wide' if lt > 1.4 else 'open', mouth='O' if lt > 1.4 else 'flat', look=(-1, 0),
                                     bob=breathe(gt, 1), **(NAMASTE if on else {})), aura=0.3+0.35*on, stroke=0.5+0.5*on)
    if on:
        ey = 1200-0.95*366
        F.glow(520-21, ey, 60, GOLD_L, 1.0); F.glow(520+21, ey, 60, GOLD_L, 1.0)
        for k in range(3):
            q = (lt-2.0)-k*0.18
            if 0 < q < 0.9: ring(c, 520, ey, 30+q*520, 7, GOLD_L, 1-q/0.9)
    # light beam from palm to forehead
    if 1.2 < lt < 2.4:
        a = math.sin(clamp((lt-1.2)/1.2)*PI)
        c.move_to(300, 790); c.line_to(520, 1200-0.95*400); c.set_source_rgba(*GOLD_L[:3], a); c.set_line_width(8); c.stroke()
        F.glow(410, 760, 120, GOLD_L, a)
    particles(c, F, gt, 30)
    medallion(c, F, 110, 210, 70, '२', bust_col(SJ, dict(eyes='glow'), s=0.38, dy=130), sc=back(clamp(lt/0.4)))
    F.uncam()
    name_card(c, F, 'संजय', lt, 160, 96, 'दिव्य दृष्टि', t0=0.2)

def mini_battle(c, F, gt):
    battlefield(c, F, gt, 360, 560, 120)
    chariot_scene(c, F, gt, dict(aR=2.7, handR='palm', eyes='calm'), dict(NAMASTE), s=0.8, sy=1100)

def s_sanjay2(F, lt, D, gt):
    c = F.c
    zt = clamp((lt-(D-0.7))/0.7)
    F.cam(1.0+lt*0.015+ease(zt)*2.2, 360, lerp(640, 470, ease(zt)))
    sky(c, hx('#140A26'), hx('#3A2060'))
    stars(c, gt); moon(c, F, 600, 160, 70)
    # palace skyline
    c.set_source_rgba(*hx('#2A1846')); c.rectangle(-300, 820, W+600, 700); c.fill()
    for x, w, h in ((60, 90, 130), (200, 130, 190), (360, 170, 250), (520, 130, 190), (660, 90, 130)):
        c.set_source_rgba(*hx('#2A1846')); c.rectangle(x-w/2, 820-h*0.3, w, 400); c.fill()
        onion_dome(c, x, 820-h*0.3, w, h*0.8)
    for x in (100, 250, 470, 620):
        arch_window(c, F, x, 900, 60, 90, 0.8)
    meander(c, -100, 860, W+200, 26)
    c.set_source_rgba(*hx('#1C1030')); c.rectangle(-300, 1040, W+600, 400); c.fill()
    # vision portal
    pr = 210*back(clamp((lt-0.3)/0.6))
    px, py = 360, 470
    if pr > 2:
        c.save(); c.arc(px, py, pr, 0, 2*PI); c.clip()
        c.translate(px, py); c.scale(pr/560, pr/560); c.translate(-360, -800)
        mini_battle(c, F, gt)
        c.restore()
        ring(c, px, py, pr, 12, GOLD, 1); ring(c, px, py, pr+12, 3, GOLD_L, 0.8)
        F.glow(px, py, pr*1.6, GOLD_L, 0.6)
        for k in range(10):
            a = gt*0.8+k*2*PI/10
            draw_text(c, ('ॐ', 'श्री', 'ह्रीं', 'क्लीं')[k % 4], px+math.cos(a)*(pr+50), py+math.sin(a)*(pr+50), 34, alpha=0.8)
    # beams from eyes
    ey = 1180-0.85*366
    a = clamp((lt-0.6)/0.5)
    if a > 0:
        for s_ in (-1, 1):
            c.move_to(360+s_*18, ey); c.line_to(px+s_*60, py+pr*0.9)
        c.set_source_rgba(*GOLD_L[:3], 0.6*a); c.set_line_width(6); c.stroke()
    hero(F, SJ, 360, 1180, 0.85, dict(eyes='glow', bob=breathe(gt), **NAMASTE), aura=0.55)
    F.glow(360-18, ey, 50, GOLD_L, 1); F.glow(360+18, ey, 50, GOLD_L, 1)
    draw_text(c, 'हस्तिनापुर', 360, 745, 50, alpha=clamp((lt-0.5)/0.4))
    particles(c, F, gt, 30)
    F.uncam()

def s_dhrit(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.03, 360, 720)
    palace_room(c, F, gt)
    throne(c, 330, 1130, 1.0)
    hero(F, KG, 330, 1130, 0.95, dict(eyes='closed', mouth='flat', seated=True, tilt=lerp(0, 0.12, ease((lt-1.0)/1.0)), bob=breathe(gt),
                                    aL=0.15, eL=-0.5, aR=0.15, eR=-0.5), col=hx('#C9A6FF'), aura=0.4, clip_y=1020)
    throne_front(c, 330, 1170, 1.0)
    hero(F, SJ, 600, 1200, 0.8, dict(eyes='glow', mouth='open' if (gt*6) % 2 < 1 else 'flat', look=(-1, 0), bob=breathe(gt, 1), aL=0.9, eL=0.8, handL='palm'), aura=0.4)
    F.glow(600-18, 1200-0.8*366, 40, GOLD_L, 0.9); F.glow(600+18, 1200-0.8*366, 40, GOLD_L, 0.9)
    # sound arcs
    for k in range(4):
        q = ((lt*1.2+k/4) % 1)
        x = lerp(540, 400, q)
        c.arc(x+60, 1200-0.8*380, 30+q*30, 0.75*PI, 1.25*PI); c.set_source_rgba(*GOLD_L[:3], math.sin(q*PI)); c.set_line_width(5); c.stroke()
    particles(c, F, gt, 25)
    medallion(c, F, 110, 210, 70, '३', bust_col(KG, dict(eyes='closed'), s=0.36, dy=130), sc=back(clamp(lt/0.4)))
    F.uncam()
    name_card(c, F, 'धृतराष्ट्र', lt, 160, 96)

def s_shlok(F, lt, D, gt):
    c = F.c
    F.cam(1.05+lt*0.04, 360, 720)
    sky(c, hx('#3A2214'), hx('#1E120A'))
    for x in (150, 360, 570):
        arch_window(c, F, x, 300, 120, 260)
    meander(c, -100, 140, W+200, 34, GOLD); meander(c, -100, 1130, W+200, 34, GOLD)
    F.glow(360, 870, 380, GOLD_L, 0.5)
    book(c, 360, 880, 1.25)
    diya(c, F, 70, 1100, gt, 1.2); diya(c, F, 650, 1100, gt, 1.2)
    w1 = clamp((lt-0.1)/0.35); w2 = clamp((lt-0.85)/0.35)
    if w1 > 0: draw_text(c, 'धर्मक्षेत्रे', 360, 560, 92, alpha=w1, scale=back(w1)); F.glow(360, 560, 240, GOLD_L, 0.5*w1)
    if w2 > 0: draw_text(c, 'कुरुक्षेत्रे', 360, 680, 92, alpha=w2, scale=back(w2)); F.glow(360, 680, 240, GOLD_L, 0.5*w2)
    draw_text(c, 'अध्याय 1 • श्लोक 1', 360, 1060, 40, alpha=0.9, fill=hx('#5A2A10'), grad=False, stroke=hx('#F3E3BE'), sw=2)
    particles(c, F, gt, 30, hx('#FFC27A'))
    F.uncam()

def s_hanu(F, lt, D, gt):
    c = F.c
    sh = (math.sin(gt*70)*8*clamp(1-(lt-1.0)/0.4), 0) if 1.0 < lt < 1.4 else (0, 0)
    F.cam(1.0+lt*0.04, 360, 680, shake=sh)
    sky(c, hx('#120820'), hx('#2E1848'))
    stars(c, gt); moon(c, F, 360, 600, 290, hx('#D9CBA6'))
    cloud(c, 90, 860, 1.2, hx('#3D2A66')); cloud(c, 640, 840, 1.1, hx('#3D2A66'))
    c.set_source_rgba(*hx('#0E0618')); c.rectangle(-300, 1080, W+600, 600); c.fill()
    if lt < 1.0:
        HN.draw(c, 360, 1150, 1.05, dict(bob=breathe(gt)), mode='sil', rim=GOLD_L)
        ey = 1150-1.05*368
        F.glow(360-23, ey, 40, GOLD_L, 1); F.glow(360+23, ey, 40, GOLD_L, 1)
        c.arc(360-23, ey, 8, 0, 2*PI); c.arc(360+23, ey, 8, 0, 2*PI); c.set_source_rgba(1, 0.95, 0.7, 1); c.fill()
    else:
        hero(F, HN, 360, 1150, 1.05, dict(bob=breathe(gt), aR=2.6, eR=0.2, handR='palm', eyes='open', look=(0, 0)), col=hx('#FFB347'), aura=0.55)
        q = lt-1.0
        for k in range(3):
            qq = q-k*0.15
            if 0 < qq < 1: ring(c, 360, 780, 60+qq*700, 8, GOLD_L, 1-qq)
    F.uncam()

def s_hanu2(F, lt, D, gt):
    c = F.c
    u = ease(clamp((lt-0.15)/max(0.5, D-0.5)))
    F.cam(lerp(1.0, 1.75, u), 360, lerp(820, 440, u))
    sky(c, hx('#3A1030'), hx('#E2572B'), -300, 1000)
    sun(c, F, 520, 380, 140, gt)
    cloud(c, 140+gt*5, 260, 1.0, hx('#F0905A')); cloud(c, 560-gt*4, 120, 0.8, hx('#E4785A'))
    c.set_source_rgba(*hx('#6A2230')); c.rectangle(-400, 980, W+800, 900); c.fill()
    soldier_row(c, 990, 50, 85, hx('#4A1626'), seed=4)
    c.set_source_rgba(*hx('#3A0F1C')); c.rectangle(-400, 1040, W+800, 900); c.fill()
    s = 1.0; sx, sy = 300, 1220
    # chariot with flag
    chariot_scene(c, F, gt, dict(aR=2.7, handR='palm', eyes='calm', bob=breathe(gt)), dict(NAMASTE, look=(-1, 0), bob=breathe(gt, 1)), sx=sx, sy=sy, s=s)
    # Hanuman on the flag top
    fx, fy = sx+134*s, sy-620*s
    c.arc(fx, fy, 16, 0, 2*PI); fill_stroke(c, GOLD, 3)
    rays(c, fx, fy-120, 16, 30, 260, gt*0.3, GOLD_L, 0.4); F.glow(fx, fy-120, 180, GOLD_L, 0.7)
    hero(F, HN, fx, fy-6, 0.42, dict(seated=True, bob=breathe(gt, 2)*0.5, aR=2.5, handR='palm', eyes='calm'), col=hx('#FFB347'), aura=0.6)
    if u > 0.85:
        k = back(clamp((u-0.85)/0.15))
        draw_text(c, 'कपिध्वज', fx, fy+70, 50, scale=k, alpha=clamp((u-0.85)/0.1))
    particles(c, F, gt, 25, hx('#FFC27A'))
    F.uncam()
    medallion(c, F, 110, 210, 70, '४', bust_col(HN, dict(eyes='open'), s=0.36, dy=130), sc=back(clamp(lt/0.4)))
    name_card(c, F, 'हनुमान जी', lt, 160, 92, t0=0.3)

def s_hanu3(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.03, 360, 640)
    sky(c, hx('#5A1C3A'), hx('#E2802B'))
    rays(c, 380, 520, 22, 60, 900, gt*0.15, GOLD_L, 0.45)
    F.glow(380, 520, 400, GOLD_L, 0.6)
    hero(F, HN, 380, 1480, 1.85, dict(aR=1.75, eR=1.9, handR='palm', eyes='calm', mouth='smile', tilt=0.08, bob=breathe(gt)), col=hx('#FFB347'), aura=0.5)
    syl = ['क', 'र्म', 'यो', 'ग', 'भ', 'क्ति', 'ज्ञा', 'न', 'ॐ']
    for k in range(9):
        ph = ((lt*0.5+k/9) % 1)
        x = lerp(-40, 470, ph); y = lerp(380, 720, ph)+math.sin(ph*PI*2+k)*40
        a = math.sin(ph*PI)
        draw_text(c, syl[k], x, y, 52, alpha=a); F.glow(x, y, 50, GOLD_L, 0.6*a)
    particles(c, F, gt, 35)
    F.uncam()

def s_count(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.03)
    sky(c, hx('#1A0E30'), hx('#3A1A50'))
    rays(c, 360, 640, 24, 40, 900, gt*0.12, GOLD, 0.3)
    k1 = back(clamp((lt-0.05)/0.4)); k2 = back(clamp((lt-1.05)/0.4))
    if k1 > 0:
        n = int(lerp(1, 18, clamp((lt-0.05)/0.7)))
        F.glow(360, 380, 260, GOLD_L, 0.5)
        draw_text(c, str(n), 360, 360, 190, scale=k1); draw_text(c, 'अध्याय', 360, 510, 70, scale=k1)
        for i in range(18):
            x = 360+(i-8.5)*30
            on = i < n
            c.arc(x, 600, 9, 0, 2*PI); c.set_source_rgba(*(GOLD_L if on else hx('#4A3A6A'))); c.fill()
            if on: F.glow(x, 600, 20, GOLD_L, 0.6)
    if k2 > 0:
        n = int(lerp(1, 700, clamp((lt-1.05)/0.8)))
        F.glow(360, 840, 280, GOLD_L, 0.5)
        draw_text(c, str(n), 360, 820, 190, scale=k2); draw_text(c, 'श्लोक', 360, 980, 70, scale=k2)
    book(c, 360, 1160, 0.5); F.glow(360, 1160, 160, GOLD_L, 0.5)
    particles(c, F, gt, 30)
    F.uncam()

def extra_arms(c, F, x, y, s, gt, n=4):
    items = ['chakra', 'conch', 'lotus', 'gada', 'palm', 'chakra']
    for m in ('border', 'fill'):
        p = P(c, m)
        for side in (-1, 1):
            for k in range(n):
                a1 = 0.75+k*0.55; a1 += 0.05*math.sin(gt*1.5+k)
                c.save(); c.translate(x, y); c.scale(s, s); c.translate(side*56, -292); c.rotate(-side*a1)
                p.part(tube(66, 16, 13), BLUE[0], shade_deco(*BLUE, 30)); c.translate(0, 66); band(p, 0, 13)
                c.rotate(-side*(0.5)); p.part(tube(56, 12, 11), BLUE[0], shade_deco(*BLUE, 24)); band(p, 54, 11)
                c.translate(0, 60); hand(p, 'palm', BLUE)
                if m == 'fill':
                    it = items[(k+(side > 0)) % len(items)]
                    c.translate(0, 70)
                    if it == 'chakra': chakra(c, F, 0, 0, 30, gt, glow=False)
                    elif it == 'lotus': lotus(c, 0, 20, 0.6)
                    elif it == 'conch': conch(P(c, 'fill'), 1)
                    elif it == 'gada': c.save(); c.scale(0.5, 0.5); gada(P(c, 'fill'), 1); c.restore()
                c.restore()

def s_virat(F, lt, D, gt):
    c = F.c
    F.cam(lerp(1.3, 1.0, ease(lt/2.0)), 360, lerp(560, 640, ease(lt/2.0)))
    sky(c, hx('#06030E'), hx('#1E0C34'))
    stars(c, gt, 1.0, 1.0)
    for gx, gy, gr, col in ((120, 200, 60, hx('#FF8FD0')), (610, 330, 50, hx('#9FB8FF')), (90, 820, 45, hx('#FFB070')), (640, 900, 55, hx('#FF8FD0'))):
        galaxy(c, gx, gy, gr, gt); F.glow(gx, gy, gr*2, col, 0.5)
    rays(c, 360, 420, 30, 80, 1000, gt*0.2, GOLD_L, 0.45)
    for k in range(4):
        ring(c, 360, 420, 150+k*80+math.sin(gt*2+k)*6, 3, GOLD_L, 0.5)
    F.glow(360, 460, 520, hx('#FFD98A'), 0.7)
    extra_arms(c, F, 360, 1080, 1.45, gt)
    hero(F, KR, 360, 1080, 1.45, dict(aR=2.6, eR=0.2, handR='palm', aL=2.6, eL=0.2, handL='palm', eyes='open', look=(0, 0.2), bob=breathe(gt)), aura=0.6, stroke=1.0)
    ey = 1080-1.45*366
    F.glow(360-32, ey, 40, GOLD_L, 0.6); F.glow(360+32, ey, 40, GOLD_L, 0.6)
    # Arjun witnessing
    hero(F, AR, 150, 1300, 0.62, dict(NAMASTE, eyes='wide', mouth='O', look=(1, -1), bob=breathe(gt, 1)), col=hx('#FFB060'), aura=0.35)
    # Sanjay too
    k = back(clamp((lt-3.6)/0.5))
    if k > 0:
        medallion(c, F, 580, 1080, 95, 'संजय', bust_col(SJ, dict(eyes='glow', mouth='O'), s=0.5, dy=175), sc=k)
        F.glow(580, 1000, 80, GOLD_L, 0.8*k)
    particles(c, F, gt, 40)
    F.uncam()

def s_date(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.03)
    sky(c, hx('#5A1C3A'), hx('#F08A3A'))
    rays(c, 360, 560, 28, 60, 1000, gt*0.12, GOLD_L, 0.45)
    F.glow(360, 560, 420, GOLD_L, 0.6)
    cloud(c, 120, 1030, 1.2, hx('#F2A07A')); cloud(c, 620, 1060, 1.1, hx('#F2A07A'))
    k = back(clamp((lt-0.1)/0.45))
    if k > 0:
        c.save(); c.translate(360, 560); c.scale(k, k)
        rrect(c, -290, -230, 580, 460, 34); fill_stroke(c, GOLD, 6)
        rrect(c, -265, -205, 530, 410, 26); fill_stroke(c, hx('#F6E6BE'), 3, GOLD_D)
        meander(c, -250, -195, 500, 30, GOLD_D); meander(c, -250, 165, 500, 30, GOLD_D)
        c.restore()
        draw_text(c, 'गीता जयंती', 360, 470, 96, scale=k, stroke=hx('#5A1A08'))
        draw_text(c, '20 दिसंबर', 360, 615, 110, scale=k, fill=hx('#A3182A'), grad=False, stroke=hx('#F6E6BE'), sw=3)
    k2 = back(clamp((lt-0.7)/0.45))
    if k2 > 0:
        name_card(c, F, '', lt, 0, 1) if False else None
        c.save(); c.translate(360, 860); c.scale(k2, k2)
        c.move_to(-230, -30); c.line_to(230, -30); c.line_to(210, 0); c.line_to(230, 30); c.line_to(-230, 30); c.line_to(-210, 0); c.close_path()
        fill_stroke(c, hx('#A3182A'), 3); c.restore()
        draw_text(c, 'मोक्षदा एकादशी', 360, 860, 42, scale=k2, fill=CREAM, grad=False, stroke=hx('#4A0A14'), sw=2)
    lotus(c, 360, 1210, 1.3)
    diya(c, F, 150, 1200, gt, 1.3); diya(c, F, 570, 1200, gt, 1.3)
    particles(c, F, gt, 35)
    F.uncam()

def s_end(F, lt, D, gt):
    c = F.c
    F.cam(1.0+lt*0.025, 360, 680)
    sky(c, hx('#4A1430'), hx('#F08A2A'), -100, 1100)
    sun(c, F, 360, 690, 300, gt, g=0.15)
    c.set_source_rgba(*hx('#2A0A14')); c.rectangle(-300, 1060, W+600, 600); c.fill()
    soldier_row(c, 1065, 50, 70, hx('#2A0A14'), seed=9)
    s = 0.9; sx, sy = 340, 1200
    c.save(); c.translate(sx, sy); c.scale(s, s)
    for m in ('silb', 'sil'): chariot(P(c, m, rim=GOLD_L), F, gt)
    c.restore()
    hero(F, AR, sx+95*s, sy-150*s, 0.78*s, dict(aL=1.2, eL=0.6, handL='grip', holdL=bow, bob=breathe(gt, 1)), mode='sil', rim=GOLD_L, aura=0.0, clip_y=sy-170*s)
    hero(F, KR, sx-115*s, sy-110*s, 0.74*s, dict(aR=2.7, handR='palm', bob=breathe(gt)), mode='sil', rim=GOLD_L, aura=0.0, clip_y=sy-170*s)
    c.save(); c.translate(sx, sy); c.scale(s, s)
    for m in ('silb', 'sil'): chariot(P(c, m, rim=GOLD_L), F, gt, flag=False)
    c.restore()
    for (x, y, sc) in ((sx+95*s, sy-150*s, 0.78*s), (sx-115*s, sy-110*s, 0.74*s)):
        ey = y-sc*366
        for d in (-22, 22):
            c.arc(x+d*sc, ey, 6*sc/0.7, 0, 2*PI); c.set_source_rgba(1, 0.95, 0.7, 1); c.fill(); F.glow(x+d*sc, ey, 30, GOLD_L, 1)
    particles(c, F, gt, 40, hx('#FFE0A0'))
    F.uncam()
    k = back(clamp((lt-0.2)/0.5))
    if k > 0:
        F.glow(360, 190, 300, GOLD, 0.5)
        draw_text(c, 'कर्म करो', 360, 180, 120, scale=k)
    name_card(c, F, '', 0, 0) if False else None
    k2 = back(clamp((lt-2.6)/0.5))
    if k2 > 0:
        c.save(); c.translate(360, 310); c.scale(k2, k2)
        c.move_to(-290, -32); c.line_to(290, -32); c.line_to(268, 0); c.line_to(290, 32); c.line_to(-290, 32); c.line_to(-268, 0); c.close_path()
        fill_stroke(c, hx('#A3182A'), 3); c.restore()
        draw_text(c, 'फल की चिंता मत करो', 360, 310, 46, scale=k2, fill=CREAM, grad=False, stroke=hx('#4A0A14'), sw=2)

