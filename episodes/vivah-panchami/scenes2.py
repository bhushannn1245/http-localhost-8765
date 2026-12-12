from base import *
import json

RAM = Prince(SHYAM, '#F4C220'); LAK = Prince(WOOD, '#F08A24', 85)
BHA = Prince(WOOD, '#2FA05A', 85); SHA = Prince(WOOD, '#C8202E', 80)
SITA = Princess('#C8202E', '#E8B04C'); URM = Princess('#E89A20', '#C8202E')
MAN = Princess('#2F7FBF', '#E8B04C'); SHR = Princess('#8E3FB0', '#E8B04C')
JAN = Janak(); VIS = Sage(beard=True, cloth='#E8732A', sash='#C8202E', hair='#EEEEEE')
KING1 = Prince(WOOD, '#5A3A9A', 80); KING2 = Prince((hx('#B0784A'), hx('#8E5A30'), hx('#CC9A6A')), '#2F7FBF', 70); RAK = Rakshas()
SHIVA_C = hx('#BFE3FF')
COURT1 = Sage(cloth='#2F7FBF', sash='#E8B04C', hair='#1A1020'); COURT2 = Sage(cloth='#8E3FB0', sash='#E8B04C', hair='#3A2A20')
COURT3 = Sage(cloth='#2FA05A', sash='#C8202E', hair='#1A1020'); PRIEST = Sage(beard=True, cloth='#F08A24', sash='#C8202E', hair='#DDDDDD')
GUARD = Prince(WOOD, '#8E1E2A', 55); MAID1 = Princess('#2FA05A', '#E8B04C'); MAID2 = Princess('#E89A20', '#C8202E'); MAID3 = Princess('#2F7FBF', '#E8B04C')
TOWN1 = Sage(cloth='#F3ECDD', sash='#E8732A', hair='#1A1020'); TOWN2 = Sage(cloth='#E8B04C', sash='#2F7FBF', hair='#3A2A20')

def spear(p, side):
    p.part(lambda cc: rrect(cc, -4, -300, 8, 360, 3), hx('#6B3415'), lw=2.5)
    p.part(lambda cc: (cc.move_to(-12, -296), cc.line_to(0, -350), cc.line_to(12, -296), cc.close_path()), GOLD, lw=2.5)

def lamp(p, side):
    p.part(lambda cc: (cc.move_to(-22, -6), cc.curve_to(-18, 14, 18, 14, 22, -6), cc.close_path()), hx('#B5532A'), lw=2.5)
    if p.full:
        c = p.c; c.move_to(0, -8); c.curve_to(-7, -16, -3, -28, 0, -34); c.curve_to(3, -28, 7, -16, 0, -8); c.set_source_rgba(*hx('#FFC23A')); c.fill()

GUARD_POSE = dict(aR=0.55, eR=-1.2, handR='grip', holdR=spear, eyes='open')
LAMP_POSE = dict(aL=0.35, eL=-1.9, handL='grip', holdL=lamp, eyes='open', mouth='smile')

def fog(c, y0, y1, col=hx('#2A1846'), a=0.38):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, col[0], col[1], col[2], 0); g.add_color_stop_rgba(0.35, col[0], col[1], col[2], a); g.add_color_stop_rgba(1, col[0], col[1], col[2], a*0.6)
    c.set_source(g); c.rectangle(-600, y0, W+1200, y1-y0); c.fill()

def back_row(F, gt, items, y, s=0.55, fogcol=hx('#2A1846'), fa=0.38):
    """supporting characters standing behind the action, pushed back with depth fog"""
    for k, (x, ch, pose) in enumerate(items):
        po = dict(bob=breathe(gt, k+3)); po.update(pose or {})
        hero(F, ch, x, y, s, po, aura=0.12, stroke=0.35)
    fog(F.c, y-s*520, y+20, fogcol, fa)

def front_row(F, gt, xs, y=1540, s=0.78, rim=hx('#E8B04C'), chars=None, raise_=0.0):
    """audience silhouettes at the bottom edge (over-the-shoulder depth)"""
    pool = chars or (COURT1, TOWN1, COURT2, GUARD, TOWN2, COURT3)
    for k, x in enumerate(xs):
        ch = pool[k % len(pool)]
        po = dict(bob=breathe(gt, k)*0.6)
        if raise_ > 0 and k % 2 == 0: po.update(aR=lerp(0.3, 2.6, raise_), handR='palm')
        ch.draw(F.c, x, y+((k*37) % 40), s*(0.95+0.1*((k*13) % 3)/2), po, mode='sil', rim=rim)


def bow_at(F, x, y, length, mode='full', snap=0.0, glow=SHIVA_C, ga=0.6, rot=0.0):
    """Shiva's bow centred at (x,y). snap 0..1 splits it in the middle and flings halves apart."""
    c = F.c; s = length/900
    if ga > 0: F.glow(x, y+20*s, length*0.55, glow, ga)
    halves = [None] if snap <= 0 else [-1, 1]
    for hs in halves:
        c.save(); c.translate(x, y); c.rotate(rot)
        if hs is not None:
            k = eout(snap)
            c.translate(hs*k*160, -k*40+k*k*120); c.rotate(hs*k*0.9)
            c.rectangle(0 if hs > 0 else -2000, -2000, 2000, 4000); c.clip()
        c.scale(s, s)
        for m in (('border', 'fill') if mode == 'full' else ('silb', 'sil')):
            shiv_dhanush(P(c, m, rim=GOLD_L), 900)
        c.restore()

def lightning(c, F, x0, y0, x1, y1, seed, a=1.0, col=SHIVA_C):
    r = np.random.default_rng(seed); pts = [(x0, y0)]
    n = 9
    for k in range(1, n):
        t = k/n; pts.append((lerp(x0, x1, t)+r.normal()*28, lerp(y0, y1, t)+r.normal()*10))
    pts.append((x1, y1))
    for w, al in ((14, 0.25), (6, 0.6), (2.5, 1.0)):
        c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(col[0], col[1], col[2], al*a) if w > 3 else c.set_source_rgba(1, 1, 1, a)
        c.set_line_width(w); c.stroke()
    for p in pts[::3]: F.glow(p[0], p[1], 60, col, 0.5*a)

def red_x(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for w, col in ((22, CREAM), (14, hx('#D8202E'))):
        c.set_line_width(w); c.set_source_rgba(col[0], col[1], col[2], a)
        c.move_to(-30, -30); c.line_to(30, 30); c.move_to(30, -30); c.line_to(-30, 30); c.stroke()
    c.restore()

def petals(c, F, t, n=40, seed=3, a=1.0):
    r = np.random.default_rng(seed); P_ = r.random((n, 4))
    for px, py, sp, ph in P_:
        y = ((py*1500 + t*(60+sp*80)) % 1500)-100; x = px*W+math.sin(t*1.2+ph*9)*30
        c.save(); c.translate(x, y); c.rotate(t*2+ph*10); c.scale(1, 0.6)
        c.arc(0, 0, 7+sp*5, 0, 2*PI); c.set_source_rgba(*(hx('#F08A24', a) if ph > 0.5 else hx('#E8304A', a))); c.fill()
        c.restore()

def marigold_strings(c, y0=0, n=7, t=0):
    for k in range(n):
        x = 40+k*(W-80)/(n-1); L = 160+((k*53) % 90)
        for j in range(int(L/18)):
            yy = y0+j*18+math.sin(t*1.5+k)*2
            c.arc(x+math.sin(j*0.6+t+k)*3, yy, 9, 0, 2*PI)
            c.set_source_rgba(*(hx('#F7A21B') if j % 2 else hx('#F05A1A'))); c.fill()

def mandap_bg(c, F, t):
    sky(c, hx('#5A1020'), hx('#C83A2A'))
    F.glow(360, 700, 600, hx('#FFB060'), 0.35)
    for x in (70, 650):
        rrect(c, x-26, 260, 52, 900, 10); fill_stroke(c, hx('#B5532A'), 4)
        c.set_source_rgba(*GOLD); c.rectangle(x-26, 300, 52, 14); c.fill(); c.rectangle(x-26, 1100, 52, 14); c.fill()
    c.move_to(20, 280); c.curve_to(200, 170, 520, 170, 700, 280); c.line_to(700, 230); c.curve_to(520, 110, 200, 110, 20, 230); c.close_path()
    fill_stroke(c, GOLD, 4)
    meander(c, 60, 200, 600, 26, GOLD_D)
    marigold_strings(c, 260, 8, t)
    c.set_source_rgba(*hx('#3A0A14')); c.rectangle(-300, 1150, W+600, 400); c.fill()

def fire_kund(c, F, x, y, t, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-90, 0); c.line_to(90, 0); c.line_to(70, 50); c.line_to(-70, 50); c.close_path(); fill_stroke(c, hx('#B5532A'), 4)
    for k, (dx, h, col) in enumerate(((-30, 90, '#F05A1A'), (25, 110, '#F7A21B'), (0, 140, '#FFD23A'))):
        f = 1+0.12*math.sin(t*9+k*2)
        c.save(); c.translate(dx, 0); c.scale(1, f)
        c.move_to(-30, 0); c.curve_to(-34, -h*0.5, -6, -h*0.7, 0, -h); c.curve_to(6, -h*0.7, 34, -h*0.5, 30, 0); c.close_path()
        c.set_source_rgba(*hx(col)); c.fill(); c.restore()
    c.restore()
    F.glow(x, y-60*s, 220*s, hx('#FFA030'), 0.8)
    r = np.random.default_rng(21)
    for k in range(14):                       # drifting embers
        ph = r.random(); sp = 40+r.random()*60
        yy = y-80*s-((t*sp+ph*300) % 300); xx = x+math.sin(t*2+ph*9)*30*s+(r.random()-0.5)*120*s
        a = 1-((t*sp+ph*300) % 300)/300
        c.arc(xx, yy, 2.5, 0, 2*PI); c.set_source_rgba(1, 0.7, 0.25, a); c.fill(); F.glow(xx, yy, 12, hx('#FFA030'), 0.5*a)

def court(c, F, t):
    palace_room(c, F, t)
    soldier_row(c, 905, 34, 80, hx('#1C1030'), seed=11, flags=False)

def iron_chest(c, F, x, y, s, t, roll=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k in range(4):   # back wheels (smaller, darker)
        wx = -270+k*180+40
        c.save(); c.translate(wx, -20); c.arc(0, 0, 42, 0, 2*PI); fill_stroke(c, hx('#3A2418'), 4)
        c.restore()
    rrect(c, -330, -230, 660, 200, 16); fill_stroke(c, hx('#4A4E5A'), 5)
    c.set_source_rgba(*hx('#3A3E48')); c.rectangle(-330, -130, 660, 100); c.fill()
    for bx in (-250, -80, 80, 250):
        c.set_source_rgba(*GOLD); c.rectangle(bx-12, -230, 24, 200); c.fill()
    for bx in range(-310, 320, 40):
        c.new_sub_path(); c.arc(bx, -215, 4, 0, 2*PI); c.new_sub_path(); c.arc(bx, -45, 4, 0, 2*PI)
    c.set_source_rgba(*GOLD_L); c.fill()
    for k in range(4):   # front wheels
        wx = -270+k*180
        c.save(); c.translate(wx, 10); c.arc(0, 0, 52, 0, 2*PI); fill_stroke(c, hx('#6B3415'), 4)
        c.rotate(-roll)
        for j in range(8):
            a = j*PI/4; c.move_to(0, 0); c.line_to(math.cos(a)*46, math.sin(a)*46)
        c.set_source_rgba(*GOLD); c.set_line_width(6); c.stroke()
        c.arc(0, 0, 12, 0, 2*PI); fill_stroke(c, GOLD_L, 3); c.restore()
    c.restore()
    F.glow(x, y-130*s, 260*s, SHIVA_C, 0.3)

def puller(c, x, y, s, t, ph):
    """tiny silhouette man leaning left pulling a rope"""
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.35+0.05*math.sin(t*6+ph))
    c.set_source_rgba(*hx('#120814'))
    c.arc(0, -78, 11, 0, 2*PI); c.fill(); rrect(c, -10, -66, 20, 44, 5); c.fill()
    c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND)
    st = math.sin(t*6+ph)*10
    c.move_to(-4, -22); c.line_to(-14+st, 0); c.stroke(); c.move_to(4, -22); c.line_to(12-st, 0); c.stroke()
    c.move_to(0, -58); c.line_to(-26, -46); c.stroke()
    c.restore()

def text_w(s, size, **kw):
    kw.setdefault('sw', 6); kw['sw'] = max(1, int(round(kw['sw']*SS)))
    return text_surf(s, int(size*SS), **kw)[1]/SS

_FCUR = [None]
def ribbon(c, s, x, y, size=34, k=1.0, col=None):
    """all tags are granth scrolls now (user rule)"""
    if k <= 0: return
    scroll_tag(c, _FCUR[0], s, x, y, size, k=k, unroll=ease(clamp(k*1.15)))

def sub_t(subs, i, default):
    return subs[i] if i < len(subs) else default

# ======================================================================= scenes
def s_hook(F, lt, D, gt, subs):
    c = F.c
    snapT = sub_t(subs, 1, D*0.55)+1.7
    sn = clamp((lt-snapT)/0.6)
    sh = (math.sin(gt*80)*10*(1-clamp((lt-snapT)/0.4)), 0) if 0 < lt-snapT < 0.4 else (0, 0)
    F.cam(1.12+lt*0.025, 360, 860, shake=sh)
    sky(c, hx('#0E0820'), hx('#2C1848'))
    stars(c, gt)
    moon(c, F, 360, 520, 250, hx('#8E7AA8'))
    cloud(c, 90+lt*8, 720, 1.2, hx('#3D2A66')); cloud(c, 640-lt*8, 690, 1.0, hx('#3D2A66'))
    if 0.2 < lt < snapT+0.4:
        for k in range(3):
            a = max(0, math.sin((lt*1.7+k*0.33)*PI*2))**8
            if a > 0.05: lightning(c, F, 120+k*240, -50, 200+k*160, 300, int(gt*7)+k, a)
    c.set_source_rgba(*hx('#0B0614')); c.rectangle(-300, 1080, W+600, 600); c.fill()
    for k, x in enumerate((40, 150, 570, 680)):   # watching kings in the dark
        (KING1, KING2, RAK, COURT2)[k].draw(c, x, 1150, 0.55, dict(bob=breathe(gt, k), look=(1 if x < 360 else -1, -1)), mode='sil', rim=hx('#8A7AB8'))
    reveal = lt > snapT
    pose = dict(aL=2.75, eL=0.05, aR=2.75, eR=0.05, handL='fist', handR='fist', eyes='calm', mouth='smile', bob=breathe(gt))
    bow_y = 1150-0.95*560
    if not reveal:
        bow_at(F, 360, bow_y, 760, mode='sil', ga=0.5)
        hero(F, RAM, 360, 1150, 0.95, pose, mode='sil', rim=GOLD_L, col=GOLD_L, aura=0.35)
        ey = 1150-0.95*366
        for d in (-21, 21):
            c.arc(360+d*0.95, ey, 7, 0, 2*PI); c.set_source_rgba(1, 0.95, 0.7, 1); c.fill(); F.glow(360+d*0.95, ey, 40, GOLD_L, 1)
    else:
        bow_at(F, 360, bow_y, 760, snap=sn, ga=0.8*(1-sn*0.6))
        hero(F, RAM, 360, 1150, 0.95, pose, aura=0.6)
        q = lt-snapT
        for k in range(3):
            qq = q-k*0.12
            if 0 < qq < 0.9: ring(c, 360, bow_y, 40+qq*700, 8, SHIVA_C, 1-qq/0.9)
        r = np.random.default_rng(5)
        for k in range(26):  # gold shards
            a = r.random()*2*PI; v = 300+r.random()*500
            x = 360+math.cos(a)*v*q; y = bow_y+math.sin(a)*v*q+300*q*q
            if q < 1.6:
                c.save(); c.translate(x, y); c.rotate(a+q*6)
                c.move_to(0, -9); c.line_to(7, 7); c.line_to(-7, 7); c.close_path(); c.set_source_rgba(*GOLD_L[:3], 1-q/1.6); c.fill(); c.restore()
    front_row(F, gt, (-20, 110, 610, 740), 1545, 0.78, rim=hx('#8A7AB8'))
    particles(c, F, gt, 30)
    F.uncam()
    k = back(clamp((lt-0.3)/0.45))
    if k > 0 and not reveal:
        F.glow(360, 190, 220, GOLD, 0.3)
        draw_text(c, '5000', 360, 175, 130, scale=k, shine_t=clamp((lt-0.8)/0.7))
        ribbon(c, 'men to pull it', 360, 280, 34, back(clamp((lt-0.5)/0.4)))
    return 0.55 if 0 <= lt-snapT < 0.12 else 0.0

def s_sita(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12+lt*0.02, 360, 880)
    sky(c, hx('#F2A65A'), hx('#FBE3B0'), 0, 820)
    sun(c, F, 560, 420, 110, gt, g=0.3)
    cloud(c, 160+lt*5, 300, 0.9, hx('#FFF0D8')); cloud(c, 560-lt*4, 230, 0.7, hx('#FFF0D8'))
    c.set_source_rgba(*hx('#7A9A3A')); c.rectangle(-300, 780, W+600, 80); c.fill()
    pat = cairo.LinearGradient(0, 840, 0, 1400); pat.add_color_stop_rgba(0, *hx('#8A5A2A')); pat.add_color_stop_rgba(1, *hx('#4A2A12'))
    c.set_source(pat); c.rectangle(-300, 840, W+600, 700); c.fill()
    c.set_source_rgba(*hx('#5A3416')); c.set_line_width(5)
    for k in range(-8, 9):
        c.move_to(360+k*30, 850); c.line_to(360+k*170, 1400); c.stroke()
    back_row(F, gt, [(620, MAID1, dict(NAMASTE, look=(-1, 0.3))), (700, TOWN1, dict(look=(-1, 0.3))), (40, TOWN2, dict(look=(1, 0.3)))],
             1030, 0.5, fogcol=hx('#F2C890'), fa=0.25)
    # plough + Janak
    hero(F, JAN, 170, 1180, 0.8, dict(aR=0.9, eR=0.9, handR='grip', eyes='wide' if lt > 1.2 else 'open', mouth='O' if lt > 1.2 else 'smile',
                                      look=(1, 0.5), bob=breathe(gt)), col=GOLD_L, aura=0.3)
    c.save(); c.translate(290, 1110); c.rotate(0.25)
    rrect(c, -8, -150, 16, 220, 6); fill_stroke(c, hx('#7A4A22'), 3)
    c.move_to(-10, 70); c.line_to(70, 90); c.line_to(-10, 100); c.close_path(); fill_stroke(c, hx('#8A8E98'), 3)
    c.restore()
    # glow from the furrow, lotus, then Sita appears
    g = clamp((lt-0.8)/1.0)
    if g > 0:
        F.glow(450, 1060, 260*g, GOLD_L, 0.9*g)
        lotus(c, 450, 1090, 0.9*back(g))
    nameT = subs[-1] if len(subs) > 1 else D*0.8
    r = clamp((lt-nameT+0.3)/0.6)
    if r > 0:
        hero(F, SITA, 450, 1050, 0.72, dict(NAMASTE, eyes='calm', mouth='smile', bob=breathe(gt)), col=GOLD_L, aura=0.6*r, alpha=r)
    particles(c, F, gt, 25)
    F.uncam()
    if r > 0: name_card(c, F, 'Sita', lt-nameT+0.3, 190, 120, 'Found in the earth')

def s_dhanush(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.06+lt*0.025, 360, 760)
    sky(c, hx('#0A0A24'), hx('#22205A'))
    stars(c, gt, 0.9, 1.0)
    by = 560+math.sin(gt*1.5)*10
    bow_at(F, 360, by, 640, ga=0.9)
    if (gt*3) % 1 < 0.15: lightning(c, F, 120, by-30, 600, by+40, int(gt*5), 0.8)
    for k in range(6):
        a = gt*1.2+k*PI/3
        F.glow(360+math.cos(a)*300, by+math.sin(a)*80, 30, SHIVA_C, 0.6)
    for k in range(11):                     # hosts of devas / asuras behind
        x = 20+k*68; chh = (KING1, RAK, Rakshas())[k % 3]
        chh.draw(c, x, 1000, 0.36, dict(bob=breathe(gt, k)), mode='sil', rim=SHIVA_C if k % 3 == 0 else hx('#FF6A5A'))
        if k % 3 == 0: ring(c, x, 1000-0.36*440, 30, 3, GOLD_L, 0.6)
    fog(c, 760, 1020, hx('#0A0A24'), 0.45)
    labels = ('Devas', 'Asuras', 'Rakshasas')
    chars = (KING1, RAK, Rakshas())
    xs = (130, 360, 590)
    t0 = sub_t(subs, 1, D*0.3)
    for k in range(3):
        tk = t0+k*0.55
        a = clamp((lt-tk+0.5)/0.3)
        if a <= 0: continue
        if k == 0: ring(c, xs[k], 1110-0.55*440, 46, 4, GOLD_L, a)
        hero(F, chars[k], xs[k], 1110, 0.55, dict(bob=breathe(gt, k)), mode='sil', rim=SHIVA_C if k == 0 else hx('#FF6A5A'),
             col=SHIVA_C if k == 0 else hx('#FF6A5A'), aura=0.25*a, stroke=0.6*a, alpha=a)
        ribbon(c, labels[k], xs[k], 1150, 30, back(a))
        xa = clamp((lt-tk-0.25)/0.25)
        if xa > 0: red_x(c, xs[k], 1110-0.55*250, back(xa)*1.1, 1.0)
    particles(c, F, gt, 25, SHIVA_C)
    F.uncam()
    name_card(c, F, "Shiva's Bow", lt, 170, 96)

def s_pran(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12+lt*0.025, 360, 870)
    court(c, F, gt)
    back_row(F, gt, [(430, COURT1, dict(look=(-1, 0))), (640, COURT2, dict(look=(-1, 0))), (700, GUARD, GUARD_POSE)], 1050, 0.55)
    throne(c, 250, 1150, 0.9)
    hero(F, MAID3, 80, 1110, 0.6, dict(LAMP_POSE, look=(1, 0)), aura=0.15, stroke=0.4)
    up = ease(clamp((lt-0.3)/0.6))
    hero(F, JAN, 250, 1150, 0.9, dict(aR=lerp(0.2, 2.55, up), eR=lerp(0.1, 0.25, up), handR='palm', eyes='open', mouth='open' if (gt*5) % 2 < 1 else 'flat', bob=breathe(gt)), aura=0.4)
    hero(F, SITA, 540, 1180, 0.82, dict(NAMASTE, eyes='calm', look=(-1, 0), bob=breathe(gt, 1)), aura=0.45)
    # varmala in Sita's hands
    c.save(); c.translate(540, 1180-0.82*250); c.scale(1, 0.55)
    for j in range(22):
        a = PI*0.05+j*PI*0.9/21; c.arc(math.cos(a)*62, math.sin(a)*110, 8, 0, 2*PI)
        c.set_source_rgba(*(hx('#F7A21B') if j % 2 else hx('#F05A1A'))); c.fill()
    c.restore()
    front_row(F, gt, (-10, 120, 600, 730), 1545, 0.78)
    particles(c, F, gt, 25)
    F.uncam()
    k = back(clamp((lt-0.9)/0.45))
    if k > 0:
        F.glow(360, 190, 260, GOLD, 0.3)
        draw_text(c, "King Janaka's Vow", 360, 180, 80, scale=k, shine_t=clamp((lt-1.3)/0.7))
        ribbon(c, 'String the bow, marry Sita', 360, 285, 32, back(clamp((lt-1.2)/0.4)))

def s_kings(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12+lt*0.025, 360, 870)
    court(c, F, gt)
    back_row(F, gt, [(40, COURT3, dict(look=(1, 0.5))), (250, Prince(WOOD, '#2FA05A', 70), dict(look=(0, 1))), (470, Prince(WOOD, '#E89A20', 75), dict(look=(0, 1))),
                     (680, COURT1, dict(look=(-1, 0.5)))], 990, 0.5)
    bow_at(F, 360, 1150, 600, ga=0.5)
    xs = (150, 360, 570); ks = (KING1, KING2, RAK)
    for k in range(3):
        tk = 0.2+k*0.5
        shk = math.sin(gt*40+k)*2.5 if lt > tk else 0
        hero(F, ks[k], xs[k]+shk, 1060, 0.7, dict(aL=0.4, eL=-0.9, aR=0.4, eR=-0.9, eyes='wide', mouth='open', look=(0, 1), tilt=0.05*math.sin(gt*8+k), bob=2),
             col=hx('#FF8A6A'), aura=0.25, stroke=0.6)
        if lt > tk+0.4:
            c.save(); c.translate(xs[k]-30, 1060-0.7*400+((lt-tk)*40) % 30); c.move_to(0, -10); c.curve_to(-8, 4, -6, 12, 0, 12); c.curve_to(6, 12, 8, 4, 0, -10)
            c.close_path(); c.set_source_rgba(*hx('#9FD4FF')); c.fill(); c.restore()
        xa = clamp((lt-tk-1.0)/0.25)
        if xa > 0: red_x(c, xs[k], 1060-0.7*560, back(xa)*0.9, 1.0)
    front_row(F, gt, (-20, 110, 240, 480, 610, 740), 1545, 0.78)
    particles(c, F, gt, 20)
    F.uncam()
    k = back(clamp((lt-0.1)/0.4))
    if k > 0:
        draw_text(c, 'All Failed', 360, 190, 100, scale=k, fill=hx('#FF5A4A'), grad=False, stroke=hx('#3A0A10'), sw=6)

def s_arrive(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.18-lt*0.03, 360, 900)
    sky(c, hx('#F2A65A'), hx('#FCE6C0'), 0, 900)
    sun(c, F, 360, 360, 120, gt, g=0.25)
    for x, w, h in ((80, 110, 160), (250, 140, 220), (470, 140, 220), (640, 110, 160)):
        c.set_source_rgba(*hx('#C86A3A')); c.rectangle(x-w/2, 760-h*0.3, w, 400); c.fill()
        onion_dome(c, x, 760-h*0.3, w, h*0.8)
    # gate arch
    c.move_to(150, 1000); c.line_to(150, 640); c.curve_to(150, 470, 570, 470, 570, 640); c.line_to(570, 1000); c.line_to(640, 1000); c.line_to(640, 600)
    c.curve_to(640, 400, 80, 400, 80, 600); c.line_to(80, 1000); c.close_path(); fill_stroke(c, hx('#B5532A'), 5)
    meander(c, 90, 560, 540, 26, GOLD)
    c.set_source_rgba(*hx('#C8A070')); c.rectangle(-300, 1000, W+600, 500); c.fill()
    back_row(F, gt, [(30, MAID1, dict(LAMP_POSE, look=(1, 0))), (100, TOWN1, dict(NAMASTE, look=(1, 0))), (620, TOWN2, dict(NAMASTE, look=(-1, 0))),
                     (690, MAID2, dict(LAMP_POSE, look=(-1, 0))), (200, GUARD, GUARD_POSE), (520, GUARD, dict(GUARD_POSE, aR=0.55))], 1080, 0.52,
             fogcol=hx('#E8A070'), fa=0.22)
    walk = eout(clamp(lt/1.6))
    yb = lerp(1300, 1210, walk)
    for (x, ch, s, ph, col, lab) in ((150, RAM, 0.7, 0, GOLD_L, 'Sri Ram'), (360, VIS, 0.78, 1, GOLD_L, 'Vishwamitra'), (570, LAK, 0.68, 2, hx('#FFB060'), 'Lakshmana')):
        stp = math.sin(gt*7+ph)*0.15*(1-walk)
        pose = dict(lL=0.08+stp, lR=0.08-stp, bob=breathe(gt, ph)-abs(math.sin(gt*7+ph))*4*(1-walk), eyes='open', look=(0, 0))
        if ch is VIS: pose.update(aR=lerp(0.3, 2.4, ease(clamp((lt-1.2)/0.6))), handR='palm', eyes='calm')
        if ch is RAM: pose.update(aL=1.0, eL=0.6, handL='grip', holdL=bow, eyes='calm', mouth='smile')
        if ch is LAK: pose.update(aR=1.0, eR=0.6, handR='grip', holdR=bow)
        hero(F, ch, x, yb, s, pose, col=col, aura=0.45)
        ribbon(c, lab, x, yb+40, 30, back(clamp((lt-0.6-ph*0.25)/0.4)))
    particles(c, F, gt, 20, hx('#FFE0A0'))
    F.uncam()
    name_card(c, F, 'Mithila', lt, 170, 100, "King Janaka's kingdom")

def s_chest(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.0+lt*0.015, lerp(400, 330, ease(lt/D)), 900)
    court(c, F, gt)
    c.set_source_rgba(*hx('#7A6A98')); c.rectangle(-500, 1000, W+1000, 600); c.fill()
    c.set_source_rgba(*hx('#6A5A88')); c.set_line_width(3)
    for k in range(-10, 20): c.move_to(k*60, 1000); c.line_to(k*60-80, 1500); c.stroke()
    back_row(F, gt, [(x, (COURT1, COURT2, KING1, COURT3, TOWN1)[k % 5], dict(look=(-1, 0.3), eyes='wide')) for k, x in enumerate(range(90, 760, 95))],
             985, 0.42)
    prog = lt*0.6
    cx = 500-prog*30
    # ropes + pullers
    for row, (yy, s) in enumerate(((1060, 0.9), (1110, 1.0), (1165, 1.1))):
        c.set_source_rgba(*hx('#C8A070')); c.set_line_width(4); c.move_to(cx-140, yy-40); c.line_to(-300, yy-55); c.stroke()
        for k in range(7):
            x = cx-220-k*58-row*22
            puller(c, x, yy, s, gt, k+row*3)
    iron_chest(c, F, cx+30, 1110, 0.5, gt, roll=prog*2)
    k2 = back(clamp((lt-1.0)/0.4))
    if k2 > 0:
        medallion(c, F, 600, 640, 70, '8 wheels', lambda cc: (cc.arc(0, 0, 40, 0, 2*PI), fill_stroke(cc, hx('#6B3415'), 4),
                  [cc.move_to(0, 0) or cc.line_to(math.cos(j*PI/4+gt)*36, math.sin(j*PI/4+gt)*36) for j in range(8)],
                  cc.set_source_rgba(*GOLD), cc.set_line_width(5), cc.stroke()), sc=k2)
    dust(c, cx-150, 1200, 0.6, gt)
    F.uncam()
    k1 = back(clamp((lt-0.2)/0.4))
    if k1 > 0:
        n = int(lerp(0, 5000, clamp((lt-0.2)/1.6)))
        F.glow(360, 230, 240, GOLD, 0.3)
        draw_text(c, f'{n}', 360, 220, 140, scale=k1)
        ribbon(c, 'strong men', 360, 325, 34, k1)

def s_break(F, lt, D, gt, subs):
    c = F.c
    snapT = (subs[-1] if len(subs) >= 2 else D*0.7)+0.9
    sn = clamp((lt-snapT)/0.7)
    lift = ease(clamp((lt-0.2)/1.2))
    pull = ease(clamp((lt-sub_t(subs, 2, D*0.5))/0.8)) if lt < snapT else 1.0
    sh = (math.sin(gt*90)*12*(1-clamp((lt-snapT)/0.45)), math.cos(gt*70)*8*(1-clamp((lt-snapT)/0.45))) if 0 < lt-snapT < 0.45 else (0, 0)
    z = 1.0+lt*0.03+(0.25*eout(clamp((lt-snapT+0.6)/0.6)) if lt < snapT else 0.25-0.25*ease(clamp((lt-snapT)/1.0)))
    F.cam(z+0.1, 360, 860, shake=sh)
    court(c, F, gt)
    back_row(F, gt, [(150, JAN, dict(eyes='wide', look=(1, -1))), (570, SITA, dict(NAMASTE, look=(-1, -1)))], 1050, 0.55, fa=0.25)
    hero(F, VIS, 70, 1170, 0.65, dict(eyes='open', aR=2.3, handR='palm', look=(1, -1), bob=breathe(gt)), aura=0.25, stroke=0.5)
    hero(F, LAK, 650, 1170, 0.62, dict(eyes='wide', mouth='O', look=(-1, -1), bob=breathe(gt, 2)), col=hx('#FFB060'), aura=0.25, stroke=0.5)
    by = lerp(1100, 1150-0.95*560, lift)
    ax = lerp(0.3, 2.75, lift)
    pose = dict(aL=ax, eL=lerp(0.6, 0.05+0.35*pull, lift), aR=ax, eR=lerp(0.6, 0.05+0.35*pull, lift), handL='fist', handR='fist',
                eyes='calm', mouth='smile', bob=breathe(gt))
    bow_at(F, 360, by, 760, snap=sn, ga=0.6+0.4*pull)
    if lt < snapT and lift > 0.9:  # string
        c.move_to(360-380*0.96, by+0.84*0); c.line_to(360, by+70+40*pull); c.line_to(360+380*0.96, by)
        c.set_source_rgba(*CREAM); c.set_line_width(3); c.stroke()
    hero(F, RAM, 360, 1150, 0.95, pose, aura=0.5+0.3*pull)
    front_row(F, gt, (-20, 120, 600, 740), 1545, 0.78)
    if sn > 0:
        q = lt-snapT
        for k in range(4):
            qq = q-k*0.1
            if 0 < qq < 1.0: ring(c, 360, by, 40+qq*800, 9, SHIVA_C, 1-qq)
        for k in range(3):
            if q < 0.6: lightning(c, F, 360, by, 60+k*300, by-400+k*90, k+3, 1-q/0.6)
    F.uncam()
    return 0.7 if 0 <= lt-snapT < 0.1 else 0.0

def s_thunder(F, lt, D, gt, subs):
    c = F.c
    sh = (math.sin(gt*60)*6*clamp(1-lt/1.2), 0)
    F.cam(1.1+lt*0.025, 360, 900, shake=sh)
    sky(c, hx('#0A0818'), hx('#262046'))
    for k in range(3):
        a = max(0, math.sin((lt*1.3+k*0.31)*PI*2))**10
        if a > 0.05: lightning(c, F, 100+k*260, -60, 160+k*220, 520, int(gt*9)+k, a)
    c.set_source_rgba(*hx('#1A1030')); c.rectangle(-300, 880, W+600, 700); c.fill()
    meander(c, -100, 880, W+200, 26, GOLD_D)
    xs = (60, 180, 540, 660)
    for k, x in enumerate(xs):
        f = ease(clamp((lt-0.4-k*0.25)/0.5))
        c.save(); c.translate(x, 1180); c.rotate((1 if x > 360 else -1)*f*PI/2)
        Sage().draw(c, 0, 0, 0.5, dict(eyes='closed'), mode='sil', rim=hx('#8A7AB8'))
        c.restore()
    hero(F, RAM, 300, 1090, 0.6, dict(eyes='open', mouth='smile', bob=breathe(gt, 3)), aura=0.4, stroke=0.6)
    hero(F, LAK, 420, 1090, 0.56, dict(eyes='open', bob=breathe(gt, 4)), col=hx('#FFB060'), aura=0.25, stroke=0.5)
    for k, x in enumerate((40, 120, 600, 690)):
        f = ease(clamp((lt-0.7-k*0.2)/0.5))
        c.save(); c.translate(x, 1390); c.rotate((1 if x > 360 else -1)*f*PI/2)
        (COURT1, TOWN2, COURT2, GUARD)[k].draw(c, 0, 0, 0.8, dict(eyes='closed'), mode='sil', rim=hx('#8A7AB8'))
        c.restore()
    hero(F, VIS, 120, 1170, 0.75, dict(eyes='calm', aR=2.4, handR='palm', bob=breathe(gt)), aura=0.45)
    hero(F, JAN, 600, 1170, 0.75, dict(eyes='wide', mouth='O', bob=breathe(gt, 1)), aura=0.35)
    F.uncam()
    k = back(clamp((lt-0.2)/0.4))
    if k > 0: draw_text(c, 'THUNDER!', 360, 230, 110, scale=k*(1+0.04*math.sin(gt*30)))

def couple_bust(m, f, s=0.36):
    def d(c):
        m.draw(c, -36, 150, s, dict(eyes='calm', mouth='smile')); f.draw(c, 36, 150, s, dict(eyes='calm', mouth='smile'))
    return d

def s_vivah(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.1+lt*0.02, 360, 880)
    mandap_bg(c, F, gt)
    back_row(F, gt, [(150, JAN, dict(NAMASTE, look=(1, 0))), (360, PRIEST, dict(aR=2.3, handR='palm', look=(0, 0.5))), (570, VIS, dict(aR=2.3, handR='palm', look=(-1, 0))),
                     (40, MAID1, dict(LAMP_POSE, look=(1, 0))), (690, MAID2, dict(LAMP_POSE, look=(-1, 0)))], 1050, 0.55, fogcol=hx('#5A1020'), fa=0.3)
    fire_kund(c, F, 360, 1230, gt, 0.8)
    split = sub_t(subs, 2, D*0.4)-0.25
    a1 = 1-clamp((lt-split-0.2)/0.5)
    if a1 > 0:
        g = ease(clamp((lt-0.5)/0.8))
        hero(F, RAM, 230, 1150, 0.9, dict(eyes='calm', mouth='smile', look=(1, 0), bob=breathe(gt)), aura=0.5*a1, alpha=a1)
        hero(F, SITA, 490, 1150, 0.88, dict(NAMASTE, eyes='calm', mouth='smile', look=(-1, 0), bob=breathe(gt, 1)), aura=0.5*a1, alpha=a1)
        for (x, sc) in ((230, 0.9), (490, 0.88)):
            c.save(); c.translate(x, 1150-sc*262); c.scale(1, 0.6)
            for j in range(20):
                a = -0.12*PI+j*1.24*PI/19
                c.arc(math.cos(a)*64*sc, math.sin(a)*95*sc+40*(1-g)*-3, 8, 0, 2*PI)
                c.set_source_rgba(*(hx('#F7A21B', a1*g) if j % 2 else hx('#F05A1A', a1*g))); c.fill()
            c.restore()
        k = back(clamp((lt-0.3)/0.45))
        if k > 0: draw_text(c, 'Ram • Sita', 360, 640, 96, scale=k, alpha=a1, shine_t=clamp((lt-0.8)/0.7))
    petals(c, F, gt, 45)
    F.uncam()
    pairs = ((LAK, URM, 'Lakshmana • Urmila'), (BHA, MAN, 'Bharata • Mandavi'), (SHA, SHR, 'Shatrughna • Shrutakirti'))
    for k, (m, f, lab) in enumerate(pairs):
        tk = sub_t(subs, 2+k, split+k*1.2)-0.15
        kk = back(clamp((lt-tk)/0.45))
        if kk <= 0: continue
        y = 420+k*270
        medallion(c, F, 200, y, 100, '', couple_bust(m, f, 0.4), sc=kk)
        ribbon(c, lab, 492, y, 25, kk)


def s_panchami(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.0+lt*0.03)
    mandap_bg(c, F, gt)
    k = back(clamp((lt-0.1)/0.45))
    if k > 0:
        c.save(); c.translate(360, 640); c.scale(k, k)
        rrect(c, -290, -230, 580, 460, 34); fill_stroke(c, GOLD, 6)
        rrect(c, -265, -205, 530, 410, 26); fill_stroke(c, hx('#F6E6BE'), 3, GOLD_D)
        meander(c, -250, -195, 500, 30, GOLD_D); meander(c, -250, 165, 500, 30, GOLD_D)
        c.restore()
        draw_text(c, 'Vivah Panchami', 360, 560, 86, scale=k, stroke=hx('#5A1A08'), shine_t=clamp((lt-0.6)/0.7))
        draw_text(c, '14 December', 360, 700, 92, scale=k, fill=hx('#A3182A'), grad=False, stroke=hx('#F6E6BE'), sw=3)
    ribbon(c, 'Margashirsha Shukla Panchami', 360, 950, 32, back(clamp((lt-0.6)/0.4)))
    for x in (150, 570):
        incense(c, x+40, 1200, gt, 0.9, 0.35); diya(c, F, x, 1220, gt, 1.3)
    lotus(c, 360, 1240, 1.2)
    hero(F, RAM, 105, 1250, 0.5, dict(eyes='open', mouth='smile', look=(1, 0), bob=breathe(gt)), aura=0.35, stroke=0.5)
    hero(F, SITA, 615, 1250, 0.48, dict(NAMASTE, eyes='open', mouth='smile', look=(-1, 0), bob=breathe(gt, 1)), aura=0.35, stroke=0.5)
    petals(c, F, gt, 35, seed=7)
    F.uncam()

def s_end(F, lt, D, gt, subs):
    c = F.c
    F.cam(1.12+lt*0.02, 360, 900)
    sky(c, hx('#2A0E30'), hx('#E06A3A'), -100, 1100)
    sun(c, F, 360, 720, 280, gt, g=0.15)
    c.set_source_rgba(*hx('#200814')); c.rectangle(-300, 1080, W+600, 600); c.fill()
    hero(F, RAM, 270, 1210, 0.85, dict(aR=0.35, eR=-0.4, bob=breathe(gt)), mode='sil', rim=GOLD_L, aura=0.0, stroke=0.8)
    hero(F, SITA, 450, 1210, 0.82, dict(aL=0.35, eL=-0.4, bob=breathe(gt, 1)), mode='sil', rim=GOLD_L, aura=0.0, stroke=0.8)
    for x, s in ((270, 0.85), (450, 0.82)):
        ey = 1210-s*366
        for d in (-21, 21):
            c.arc(x+d*s, ey, 6, 0, 2*PI); c.set_source_rgba(1, 0.95, 0.7, 1); c.fill(); F.glow(x+d*s, ey, 30, GOLD_L, 1)
    for k, x in enumerate((60, 150, 570, 660)):
        (COURT1, MAID1, TOWN2, MAID2)[k].draw(c, x, 1215, 0.55, dict(NAMASTE, bob=breathe(gt, k)), mode='sil', rim=GOLD_L)
    front_row(F, gt, (-20, 100, 230, 490, 620, 740), 1545, 0.78, rim=GOLD_L, raise_=ease(clamp((lt-1.0)/0.8)))
    petals(c, F, gt, 30, seed=9, a=0.9)
    F.uncam()
    k = back(clamp((lt-0.1)/0.45))
    if k > 0:
        draw_text(c, 'Did you know?', 360, 170, 78, scale=k, fill=WHITE, grad=False, stroke=hx('#2A0A20'), sw=5)
    ct = sub_t(subs, 1, D*0.4)
    k2 = back(clamp((lt-ct)/0.45))
    if k2 > 0:
        c.save(); c.translate(360, 300); c.scale(k2, k2)
        rrect(c, -170, -44, 340, 88, 44); fill_stroke(c, WHITE, 4, hx('#2A0A20'))
        c.move_to(-110, 40); c.line_to(-130, 74); c.line_to(-80, 44); c.close_path(); c.set_source_rgba(*WHITE); c.fill()
        c.restore()
        draw_text(c, 'Comment below', 360, 300, 46, scale=k2, fill=hx('#A3182A'), grad=False, stroke=WHITE, sw=2)
    jt = sub_t(subs, 2, D*0.65)
    k3 = back(clamp((lt-jt)/0.5))
    if k3 > 0:
        F.glow(360, 470, 300, GOLD, 0.4)
        draw_text(c, 'Jai Siya Ram', 360, 470, 110, scale=k3, shine_t=clamp((lt-jt-0.5)/0.8))

SCENES = dict(hook=s_hook, sita=s_sita, dhanush=s_dhanush, pran=s_pran, kings=s_kings, arrive=s_arrive, chest=s_chest,
              brk=s_break, thunder=s_thunder, vivah=s_vivah, panchami=s_panchami, end=s_end)
ORDER = ['hook', 'sita', 'dhanush', 'pran', 'kings', 'arrive', 'chest', 'brk', 'thunder', 'vivah', 'panchami', 'end']

def timeline():
    T = json.load(open('timing.json'))
    L = T['paras']; out = []
    for i, p in enumerate(L):
        st = 0.0 if i == 0 else p['start']-0.12
        en = T['total'] if i == len(L)-1 else L[i+1]['start']-0.12
        out.append((ORDER[i], st, en, [s-st for s in p['subs']]))
    return out, T['total']
