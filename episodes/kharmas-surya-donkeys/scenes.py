"""Kharmas: when two donkeys pulled the Sun's chariot - 2D chibi cutout style (first chibi episode)."""
import sys, json
sys.path.insert(0, '/home/claude/http-localhost-8765/engine')
from chibi import *

SURYA = Chibi(skin=SKIN_SUN, crown='surya', dhoti=hx('#E8402A'), dhoti_d=hx('#B82A1E'), sash=hx('#FFB52E'), waist=hx('#F6C33A'),
              tilak='sun', hair=hx('#3A1E10'), hair_len='shoulder', halo=hx('#FFC85A'), seed=3, iris=hx('#8A4A12'))
GROOM = Chibi(seed=5, dhoti=hx('#F6E7C6'), dhoti_d=hx('#DCC9A0'), sash=hx('#D8323A'), waist=hx('#E89A2A'), tilak='dot')
BRIDE = Chibi(female=True, top='saree', dhoti=hx('#D8202E'), dhoti_d=hx('#A8141E'), sash=hx('#F6C33A'), tilak='dot',
              hair_len='long', lashes=True, seed=7, crown='gold')
PRIEST = Chibi(seed=9, crown='none', hair=hx('#EDEDED'), hair_len='short', beard=hx('#F4F4F4'), dhoti=hx('#F08A24'),
               dhoti_d=hx('#C86A14'), sash=hx('#F6E7C6'), waist=hx('#D8323A'), tilak='lines', earrings=False)
DEV1 = Chibi(female=True, top='saree', dhoti=hx('#2FA05A'), dhoti_d=hx('#1E7A40'), sash=hx('#F6C33A'), tilak='dot',
             hair_len='long', lashes=True, seed=11, crown='none')
DEV2 = Chibi(seed=13, crown='none', hair_len='short', dhoti=hx('#F6F0E0'), dhoti_d=hx('#DCCFB0'), sash=hx('#F08A24'),
             waist=hx('#F08A24'), tilak='U', earrings=False)
SAGE = Chibi(seed=15, crown='none', hair=hx('#DADADA'), hair_len='short', beard=hx('#E8E8E8'), dhoti=hx('#E8732A'),
             dhoti_d=hx('#B85A1E'), sash=hx('#C8202E'), waist=hx('#C8202E'), tilak='lines', earrings=False)
RAINBOW = ['#E8402A', '#F08A24', '#F6C33A', '#3FA84A', '#2F7FD8', '#4A4AB8', '#8E44C8']

T = json.load(open(__file__.replace('scenes.py', 'timing.json')))
PH = [(p['start'], p['end']) for p in T['paras']]

# scene list: (id, start phrase index) - scenes change on the first syllable of that phrase
ORDER = [('hook', 0), ('seven', 2), ('nonstop', 3), ('tired', 5), ('thirst', 6), ('pity', 7), ('lake', 8), ('cantstop', 10),
         ('donkeys', 11), ('yoke', 13), ('struggle', 14), ('dim', 15), ('month', 17), ('rested', 18), ('kharmas', 20),
         ('lowsun', 22), ('hold', 23), ('puja', 24), ('end', 25)]

def timeline():
    tot = T['total']
    st = [max(0.0, PH[i][0]-0.12) if k else 0.0 for k, (_, i) in enumerate(ORDER)]
    return [(sid, st[k], st[k+1] if k+1 < len(st) else tot, i) for k, (sid, i) in enumerate(ORDER)], tot

def P(i): return PH[i][0]

# ---------------------------------------------------------------- shared scenery
def day_sky(c, F, gt, top='#6EC6F2', bot='#FFE9B8', dim=0.0):
    sky(c, hx(top), hx(bot))
    for k, (x0, y0, sp, sc) in enumerate(((80, 210, 14, 0.9), (520, 140, 9, 1.1), (300, 330, 18, 0.7), (680, 300, 12, 0.8))):
        x = (x0+gt*sp) % (W+300)-150
        cartoon_cloud(c, x, y0, sc, a=0.95-dim*0.3)
    if dim > 0:
        c.set_source_rgba(0.35, 0.4, 0.55, 0.35*dim); c.paint()

def sunrise_sky(c, F, gt):
    sky(c, hx('#FF9E6A'), hx('#FFE7B0'), 0, 900)
    for k, (x0, y0, sp, sc) in enumerate(((60, 240, 10, 0.9), (560, 170, 7, 1.0), (360, 360, 13, 0.75))):
        cartoon_cloud(c, (x0+gt*sp) % (W+300)-150, y0, sc, col=hx('#FFE0D0'))

def big_sun(c, F, x, y, r, gt, power=1.0):
    rays(c, x, y, 16, r*1.05, r*2.6, gt*0.12, hx('#FFE08A'), 0.32*power, 0.08)
    F.glow(x, y, r*2.4, hx('#FFC24A'), 0.45*power)
    pat = cairo.RadialGradient(x-r*0.3, y-r*0.3, 0, x, y, r)
    a = 0.55+0.45*power
    pat.add_color_stop_rgba(0, 1, 0.97, 0.78, a); pat.add_color_stop_rgba(1, 1, 0.72, 0.2, a)
    c.arc(x, y, r, 0, 2*PI); c.set_source(pat); c.fill()

def land(c, gt, y=980, far='#9FD08A', mid='#6DBE5A', near='#4FA84A'):
    soft_hills(c, y-120, hx('#B8D8E8'), 60, 1.0)
    soft_hills(c, y-50, hx(far), 50, 2.0)
    soft_hills(c, y+20, hx(mid), 30, 3.0)
    c.rectangle(-400, y+60, W+800, H); c.set_source_rgba(*hx(near)); c.fill()

def lake_scene(c, F, gt, y=860):
    day_sky(c, F, gt)
    big_sun(c, F, 590, 170, 60, gt, 0.7)
    soft_hills(c, y-200, hx('#B9D9EE'), 80, 1.2)
    soft_hills(c, y-140, hx('#8CCB7A'), 50, 2.4)
    for k, (tx, ts) in enumerate(((40, 0.9), (150, 0.7), (600, 0.85), (700, 1.0))):
        tree(c, tx, y-60, ts)
    c.rectangle(-400, y-70, W+800, H); c.set_source_rgba(*hx('#6DBE5A')); c.fill()
    # lake
    ellipse(c, 360, y+80, 400, 120); fs(c, hx('#5CB8E8'), 3)
    c.save(); ellipse(c, 360, y+80, 400, 120); c.clip()
    for k in range(6):
        yy = y+30+k*22; ph = gt*0.8+k
        c.move_to(60+math.sin(ph)*20, yy); c.curve_to(200, yy-6, 300, yy+6, 420+math.sin(ph)*20, yy)
        c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(3); c.stroke()
    c.restore()
    for k, (lx, ly, s, fl) in enumerate(((120, y+100, 0.8, True), (250, y+150, 0.7, False), (470, y+140, 0.9, True), (600, y+90, 0.7, False), (380, y+180, 0.8, True))):
        lotus_pad(c, lx, ly, s, fl, gt)
    # reeds
    for k in range(9):
        rx = -10+k*14 if k < 5 else 640+k*10
        c.move_to(rx, y+40); c.curve_to(rx-4, y-10, rx+6, y-40, rx+2, y-70-(k % 3)*14)
        c.set_source_rgba(*hx('#3E8E48')); c.set_line_width(5); c.stroke()
    c.rectangle(-400, y+200, W+800, H); c.set_source_rgba(*hx('#5AB04E')); c.fill()

def team(c, F, x, y, s, gt, kind='horses', run=1.0, tired=0.0, happy=0.0, surya=None, spin=1.0, glow=1.0, drink=0.0, n=7, strain=0.0):
    """Surya's chariot (facing +x) with a compact team in front (about 820*s wide from x-130*s).
    surya = pose dict or None"""
    if surya is not None:
        SURYA.draw(c, F, x-14*s, y-150*s, 0.8*s, surya, t=gt)
    hx_, hy_ = surya_chariot(c, F, x, y, s, gt, spin, glow)
    if kind == 'horses':
        # back row of 4 (smaller, higher), front row of 3
        spots = [(60+k*118, -58, 0.74) for k in range(4)] + [(110+k*150, 0, 0.9) for k in range(3)]
        for k, (dx, dy, sc) in enumerate(spots[:n]):
            hxp = hx_ + dx*s
            c.move_to(hx_-8*s, hy_); c.line_to(hxp-50*s*sc, y+dy*s-110*s*sc); c.set_source_rgba(*GOLDC_D); c.set_line_width(2.5); c.stroke()
            chibi_horse(c, F, hxp, y+dy*s, s*sc, gt+k*0.11, saddle=hx(RAINBOW[k]), run=run, tired=tired, happy=happy, seed=k*1.7, drink=drink)
    else:
        for j in range(2):
            dx = hx_ + (70+j*190)*s
            c.move_to(hx_-8*s, hy_); c.line_to(dx-40*s, y-100*s); c.set_source_rgba(*GOLDC_D); c.set_line_width(3); c.stroke()
            chibi_donkey(c, F, dx, y-(j*6)*s, s*1.05, gt+j*0.3, run=run, seed=j*2.3, strain=strain, expr='open')
    return hx_, hy_

def cloud_sea(c, gt, y, speed=120, col=hx('#FFF1E6')):
    """a bank of big clouds under the flying chariot so the lower frame is never empty"""
    for j in range(5):
        cartoon_cloud(c, (j*210-gt*speed*0.6) % (W+420)-210, y+(j % 2)*30, 1.6, col=col)
    for j in range(5):
        cartoon_cloud(c, (j*230+90-gt*speed) % (W+460)-230, y+140+(j % 2)*40, 2.0, col=col)
    c.rectangle(-400, y+200, W+800, H); c.set_source_rgba(*col); c.fill()

def scroll_ground(c, gt, y, speed, col='#F2B48A', col2='#E89A6E'):
    """moving ground strips so a centred team still feels like it is racing"""
    soft_hills(c, y, hx(col), 60, 1.5+gt*speed*0.002)
    soft_hills(c, y+80, hx(col2), 40, 2.6+gt*speed*0.004)

# ---------------------------------------------------------------- scenes
def s_hook(F, lt, D, gt, sb):
    c = F.c
    sunrise_sky(c, F, gt)
    big_sun(c, F, 360, 330, 120, gt, 1.0)
    F.cam(1.0+0.05*lt/D, 360, 700)
    cloud_sea(c, gt, 1000, 160, hx('#FFE6D6'))
    sw = P(1)+3.1                     # 'ghode nahi...' - horses vanish
    x = 140
    if lt < sw+0.25:
        team(c, F, x-20, 900, 0.8, gt, 'horses', run=1.0, surya=dict(expr='smile', aR=0.5, eR=0.6, look=(1, 0)))
        speed_lines(c, 700, 920, gt, 0.35)
    if lt > sw-0.05:
        if lt > sw+0.2:
            team(c, F, x-20, 900, 0.8, gt, 'donkeys', run=0.6, surya=dict(expr='surprised', aR=0.9, eR=0.9, hR='palm', look=(1, 0)))
        smoke_puff(c, x+520*0.72, 820, 1.8, (lt-sw)/0.7)
        if lt > sw+0.9:
            k = back(clamp((lt-sw-0.9)/0.35))
            qmark2(c, 470, 600, 1.0*k, ch='?'); qmark2(c, 590, 640, 0.8*k, ch='?')
    particles(c, F, gt, 20, hx('#FFE7A0'), 2, 0.6)
    F.uncam()

def s_seven(F, lt, D, gt, sb):
    c = F.c
    sunrise_sky(c, F, gt)
    big_sun(c, F, 560, 250, 80, gt, 0.9)
    z = 1.25-0.25*ease(lt/D)                     # pull-back reveal
    F.cam(z, 360, 760)
    cloud_sea(c, gt, 1010, 60)
    team(c, F, 120, 900, 0.8, gt, 'horses', run=0.8, surya=dict(expr='happy', aR=1.2, eR=1.5, hR='palm'))
    # count pops 1..7 (sparkle above each horse)
    for k in range(7):
        tk = 0.3+k*0.22
        if lt > tk:
            sparkle(c, F, 300+(k % 4)*85, 640-(k//4)*60, 12, gt, a=clamp((lt-tk)/0.2)*(1-clamp((lt-tk-1.2)/0.5)))
    F.uncam()

def s_nonstop(F, lt, D, gt, sb):
    c = F.c
    day_sky(c, F, gt, '#5BB8F0', '#D8F0FF')
    t2 = P(4)-P(3)        # 'because if the sun stops...'
    k = ease(clamp((lt-t2+0.3)/1.2))
    F.cam(1.0-0.15*k, 360, 560+260*k)          # tilt down to show the world below
    for j in range(4):
        cartoon_cloud(c, (j*260+gt*-160) % (W+400)-200, 840+(j % 2)*60, 1.2)
    team(c, F, 170, 640, 0.62, gt, 'horses', run=1.0, surya=dict(expr='determined', aR=0.6, eR=0.7, look=(1, 0)), spin=2.0)
    speed_lines(c, 380, 640, gt, 0.5)
    # world below
    land(c, gt, 1180)
    for hxp in (120, 300, 520):
        c.save(); c.translate(hxp, 1230); rrect(c, -40, -50, 80, 50, 6); fs(c, hx('#F4D8A8'), 2.6)
        c.move_to(-50, -48); c.line_to(0, -86); c.line_to(50, -48); c.close_path(); fs(c, hx('#C85A32'), 2.6); c.restore()
    for k in range(4):
        tree(c, 60+k*190, 1300, 0.55)
    F.uncam()

def s_tired(F, lt, D, gt, sb):
    c = F.c
    day_sky(c, F, gt, '#6EC0EA', '#FFE2A8')
    big_sun(c, F, 600, 180, 60, gt, 0.8)
    tr = ease(clamp((lt-0.5)/2.0))
    F.cam(1.05, 360, 760)
    cloud_sea(c, gt, 1010, 90*(1-tr*0.8), hx('#FFFFFF'))
    team(c, F, 120, 900, 0.8, gt, 'horses', run=1-tr*0.7, tired=tr,
         surya=dict(expr='worried' if tr > 0.4 else 'smile', aR=0.5, eR=0.8, look=(1, 0.3)), spin=1-tr*0.6)
    F.uncam()

def s_thirst(F, lt, D, gt, sb):
    c = F.c
    sky(c, hx('#FFC07A'), hx('#FFE7B0'))
    big_sun(c, F, 560, 220, 90, gt, 1.0)
    # heat shimmer
    for k in range(5):
        y0 = 700+k*90
        c.move_to(0, y0)
        for x in range(0, W+40, 40): c.line_to(x, y0+math.sin(x*0.03+gt*4+k)*6)
        c.set_source_rgba(1, 1, 1, 0.18); c.set_line_width(3); c.stroke()
    z = 1.0+0.12*ease(lt/D)
    F.cam(z, 360, 860)
    soft_hills(c, 1000, hx('#E8B878'), 30, 1.0)
    c.rectangle(-400, 1060, W+800, H); c.set_source_rgba(*hx('#D9A066')); c.fill()
    for k in range(8):          # cracks in the dry earth
        x0 = 20+k*95; y0 = 1150+(k % 3)*40
        c.move_to(x0, y0); c.line_to(x0+30, y0+12); c.line_to(x0+44, y0-6); c.line_to(x0+70, y0+8)
        c.set_source_rgba(*hx('#A8703E')); c.set_line_width(3.5); c.stroke()
    chibi_horse(c, F, 230, 1040, 1.5, gt, saddle=hx(RAINBOW[0]), run=0.0, tired=1.0, seed=1)
    chibi_horse(c, F, 520, 1150, 1.25, gt+0.4, saddle=hx(RAINBOW[4]), run=0.0, tired=1.0, seed=4, face=-1)

    F.uncam()

def s_pity(F, lt, D, gt, sb):
    c = F.c
    sunrise_sky(c, F, gt)
    big_sun(c, F, 360, 520, 210, gt, 0.6)
    z = 1.0+0.08*ease(lt/D)
    F.cam(z, 360, 640)
    SURYA.draw(c, F, 360, 1180, 1.9, dict(expr='sad', aL=0.3, eL=0.3, aR=0.5, eR=2.2, hR='palm', look=(0, 0.6), tilt=0.06), t=gt)
    if lt > 0.6:
        k = back(clamp((lt-0.6)/0.4))
        heart(c, 490, 620-lt*12, 1.5*k)
    F.uncam()

def s_lake(F, lt, D, gt, sb):
    c = F.c
    lake_scene(c, F, gt)
    land_t = clamp((lt)/1.8)
    y = lerp(620, 900, ease(land_t))
    F.cam(1.05, 360, 720)
    dk = ease(clamp((lt-(P(9)-P(8)))/0.8))       # 'so the horses could drink'
    team(c, F, 130, y, 0.8, gt, 'horses', run=(1-land_t)*0.8, tired=(1-dk)*0.6, drink=dk,
         surya=dict(expr='smile', aR=0.4, eR=0.5, look=(1, 0.5)), spin=1-land_t)
    if dk > 0.5:
        for k in range(5):
            ph = (gt*1.5+k*0.2) % 1
            c.arc(260+k*90, 905-ph*20, 4+ph*6, 0, 2*PI); c.set_source_rgba(1, 1, 1, 0.7*(1-ph)); c.set_line_width(2.5); c.stroke()
    F.uncam()

def s_cantstop(F, lt, D, gt, sb):
    c = F.c
    lake_scene(c, F, gt)
    F.cam(1.25+0.1*ease(lt/D), 250, 700)
    shake = math.sin(gt*30)*3
    SURYA.draw(c, F, 160, 820+shake, 0.75, dict(expr='think', aR=0.9, eR=2.5, hR='mitten', aL=0.3, look=(0.6, -0.6)), t=gt)
    hx_, hy_ = surya_chariot(c, F, 170, 880+shake, 0.75, gt, spin=3.0)
    if lt > 0.4:
        qmark2(c, 300, 560, back(clamp((lt-0.4)/0.35))*1.0)
    F.uncam()

def s_donkeys(F, lt, D, gt, sb):
    c = F.c
    lake_scene(c, F, gt)
    F.cam(1.12, 420, 800)
    # bushes the donkeys pop out of
    for bx in (420, 610):
        for k in range(3): c.arc(bx-30+k*30, 880-(k == 1)*20, 40, 0, 2*PI); fs(c, hx('#3E9E48'), 3)
    pop1 = back(clamp((lt-0.6)/0.4)); pop2 = back(clamp((lt-1.0)/0.4))
    if pop1 > 0: chibi_donkey(c, F, 400, 960+(1-pop1)*120, 0.85, gt, seed=1, expr='surprised' if lt > 2.6 else 'open')
    if pop2 > 0: chibi_donkey(c, F, 600, 990+(1-pop2)*120, 0.8, gt+0.4, seed=2, face=-1, expr='surprised' if lt > 2.6 else 'open')
    if lt > 1.5:
        k = back(clamp((lt-1.5)/0.35))
        qmark2(c, 460, 650, 1.0*k, ch='!'); qmark2(c, 640, 680, 0.8*k, ch='!')
    SURYA.draw(c, F, 120, 1000, 0.8, dict(expr='surprised' if lt > 1.2 else 'smile', aR=0.9, eR=1.0, hR='palm', look=(1, 0)), t=gt)
    F.uncam()

def s_yoke(F, lt, D, gt, sb):
    c = F.c
    lake_scene(c, F, gt)
    F.cam(1.05, 360, 760)
    k = clamp((lt-0.4)/0.8)
    team(c, F, 130, 960, 0.75, gt, 'donkeys', run=0.0, surya=dict(expr='happy', aR=0.9, eR=1.2, hR='fist', look=(1, 0)), spin=0.0)
    if 0 < k < 1:
        for j in range(6):
            sparkle(c, F, 300+j*60, 860-math.sin(j)*40, 14, gt, a=1-k)
    F.uncam()

def s_struggle(F, lt, D, gt, sb):
    c = F.c
    day_sky(c, F, gt, '#7CC6EE', '#FFEFC8')
    big_sun(c, F, 560, 200, 70, gt, 0.7)
    F.cam(1.0, 360, 760)
    land(c, gt, 960)
    x = 110+lt*8
    team(c, F, x, 1010, 0.75, gt, 'donkeys', run=0.35, strain=1.0, surya=dict(expr='worried', aR=0.6, eR=0.6, look=(1, 0.3)), spin=0.25)
    dust_puff(c, x+300, 1010, 0.9, gt); dust_puff(c, x+440, 1010, 0.9, gt+0.3)
    for k in range(3):   # sweat drops on donkeys
        ph = (gt*1.2+k*0.33) % 1
        c.arc(x+360+k*60, 790+ph*40, 6, 0, 2*PI); c.set_source_rgba(0.55, 0.8, 1, 0.8*(1-ph)); c.fill()
    F.uncam()

def s_dim(F, lt, D, gt, sb):
    c = F.c
    dm = ease(clamp((lt-(P(16)-P(15)))/1.6))
    day_sky(c, F, gt, '#78C2EC', '#FFE9C0', dim=dm)
    big_sun(c, F, 360, 360, 110, gt, 1-dm*0.6)
    F.cam(1.0, 360, 700)
    cloud_sea(c, gt, 1040, 30, hx('#F2F2F6'))
    SURYA.halo = hx('#FFC85A') if dm < 0.5 else hx('#D8C4A0')
    team(c, F, 120, 960, 0.75, gt, 'donkeys', run=0.3, strain=0.8, surya=dict(expr='worried', aR=0.6, eR=0.6), spin=0.25, glow=1-dm*0.7)
    SURYA.halo = hx('#FFC85A')
    F.uncam()

def s_month(F, lt, D, gt, sb):
    c = F.c
    cyc = (lt/D)*2.0           # two quick day-night cycles
    ph = cyc % 1
    day = 0.5-0.5*math.cos(ph*2*PI)
    top = tuple(lerp(a, b, day) for a, b in zip(hx('#1A1A48'), hx('#6EC0EA')))
    bot = tuple(lerp(a, b, day) for a, b in zip(hx('#4A3A78'), hx('#FFE2B0')))
    sky(c, top, bot)
    if day < 0.5: stars(c, gt, (0.5-day)*2)
    ang = PI+ph*2*PI
    sx, sy = 360+math.cos(ang)*320, 700+math.sin(ang)*520
    if sy < 760:
        if day > 0.4: big_sun(c, F, sx, sy, 60, gt, 0.5)
        else: moon(c, F, sx, sy, 50)
    F.cam(1.0, 360, 700)
    land(c, gt, 1040, far='#8AB87A', mid='#5E9E52', near='#4A8A44')
    x = 100+lt*10
    team(c, F, x, 1080, 0.8, gt, 'donkeys', run=0.3, strain=0.6, surya=dict(expr='calm_closed'), spin=0.25, glow=0.4)
    F.uncam()

def s_rested(F, lt, D, gt, sb):
    c = F.c
    t2 = P(19)-P(18)
    if lt < t2:
        lake_scene(c, F, gt)
        F.cam(1.1, 360, 820)
        for k in range(4):
            chibi_horse(c, F, 120+k*150, 960+(k % 2)*40, 0.62, gt+k*0.2, saddle=hx(RAINBOW[k*2 % 7]), run=0.0, happy=1.0, seed=k)
            sparkle(c, F, 160+k*150, 760+(k % 2)*40, 12, gt+k)
        F.uncam()
    else:
        sunrise_sky(c, F, gt)
        big_sun(c, F, 540, 250, 90, gt, 1.0)
        F.cam(1.0, 360, 700)
        u = lt-t2
        x = 140+u*30
        cloud_sea(c, gt, 960, 160)
        team(c, F, x-20, 860, 0.8, gt, 'horses', run=1.0, happy=1.0, surya=dict(expr='happy', aR=2.6, eR=0.3, hR='palm'), spin=2.0)
        speed_lines(c, 680, 880, gt, 0.4)
        # donkeys left behind, waving goodbye happily
        chibi_donkey(c, F, 150, 1230, 0.8, gt, seed=1, expr='happy')
        chibi_donkey(c, F, 560, 1250, 0.8, gt+0.5, seed=2, face=-1, expr='happy')
        F.uncam()

def s_kharmas(F, lt, D, gt, sb):
    c = F.c
    sky(c, hx('#FFD48A'), hx('#FFF2D0'))
    rays(c, 360, 760, 20, 120, 900, gt*0.15, hx('#FFE9A0'), 0.4, 0.07)
    F.glow(360, 760, 420, hx('#FFC24A'), 0.4)
    z = 1.0+0.1*ease(lt/D)
    F.cam(z, 360, 760)
    soft_hills(c, 1160, hx('#E8C27A'), 40, 1.2)
    chibi_donkey(c, F, 300, 1130, 2.0, gt, seed=1, expr='happy' if lt > P(21)-P(20) else 'open')
    for k in range(6):
        sparkle(c, F, 120+k*100, 520+math.sin(k*1.7)*80, 14, gt+k)
    F.uncam()

def s_lowsun(F, lt, D, gt, sb):
    c = F.c
    sky(c, hx('#9EB4D0'), hx('#F2E2C8'))
    big_sun(c, F, 360, 380, 110, gt, 0.35)
    F.cam(1.0+0.06*ease(lt/D), 360, 760)
    land(c, gt, 1000, far='#A8C898', mid='#86B07A', near='#6E9E62')
    DEV2.draw(c, F, 200, 1200, 1.0, dict(expr='think', aR=0.9, eR=2.5, look=(0.4, -1)), t=gt)
    DEV1.draw(c, F, 520, 1210, 1.0, dict(expr='open', aL=0.3, aR=0.3, look=(-0.3, -1)), t=gt)
    F.uncam()

def s_hold(F, lt, D, gt, sb):
    c = F.c
    sky(c, hx('#F6D7A8'), hx('#FFF1D8'))
    F.cam(1.04, 360, 760)
    # mandap: 4 pillars, red canopy, marigold torans
    c.rectangle(-400, 1080, W+800, H); c.set_source_rgba(*hx('#E8C79A')); c.fill()
    for px in (90, 630):
        rrect(c, px-14, 560, 28, 540, 8); fs(c, hx('#F3BE3A'), 3)
    c.move_to(40, 580); c.line_to(680, 580); c.line_to(620, 470); c.line_to(100, 470); c.close_path(); fs(c, hx('#D8323A'), 3)
    for k in range(13):
        x = 70+k*48
        for j in range(4):
            c.arc(x, 600+j*20, 9, 0, 2*PI); fs(c, hx('#FF9A1E') if j % 2 == 0 else hx('#FFD23A'), 1.6)
    # havan kund fire
    rrect(c, 310, 1050, 100, 40, 6); fs(c, hx('#B8642A'), 3)
    for k in range(3):
        fl = 30+10*math.sin(gt*9+k)
        c.move_to(330+k*30, 1050); c.curve_to(320+k*30, 1050-fl, 345+k*30, 1050-fl*1.4, 340+k*30, 1050-fl*1.8)
        c.curve_to(355+k*30, 1050-fl, 360+k*30, 1050-fl*0.5, 350+k*30, 1050); c.close_path(); c.set_source_rgba(*hx('#FF8A1E')); c.fill()
    F.glow(360, 1010, 120, hx('#FF9A2E'), 0.4)
    stop = lt > 0.8
    GROOM.draw(c, F, 190, 1180, 0.95, dict(expr='surprised' if stop else 'happy', aR=0.6, eR=1.6, look=(1, 0)), t=gt)
    BRIDE.draw(c, F, 530, 1180, 0.95, dict(expr='surprised' if stop else 'happy', aL=0.6, eL=1.6, look=(-1, 0)), t=gt)
    if stop:
        k = back(clamp((lt-0.8)/0.4))
        PRIEST.draw(c, F, 360, 1290, 0.8*k, dict(expr='calm_closed', aR=2.5, eR=0.4, hR='palm', aL=0.3), t=gt)
        # pause symbol
        for dx in (-22, 22):
            rrect(c, 360+dx-14, 690, 28, 90*k, 9); fs(c, hx('#FFFFFF'), 4)
    F.uncam()

def s_puja(F, lt, D, gt, sb):
    c = F.c
    sunrise_sky(c, F, gt)
    big_sun(c, F, 360, 380, 90, gt, 0.8)
    F.cam(1.02+0.05*ease(lt/D), 360, 780)
    # temple (devalaya)
    c.save(); c.translate(560, 980)
    rrect(c, -110, -200, 220, 200, 8); fs(c, hx('#F6E2B8'), 3)
    c.move_to(-90, -200); c.curve_to(-80, -330, -20, -400, 0, -430); c.curve_to(20, -400, 80, -330, 90, -200); c.close_path(); fs(c, hx('#F3D08A'), 3)
    c.move_to(0, -430); c.line_to(0, -490); c.set_source_rgba(*OL); c.set_line_width(4); c.stroke()
    c.move_to(0, -490); c.line_to(50, -470); c.line_to(0, -452); c.close_path(); fs(c, hx('#FF8A1E'), 2.4)
    rrect(c, -40, -130, 80, 130, 30); fs(c, hx('#7A3A1A'), 3)
    c.restore()
    c.rectangle(-400, 980, W+800, H); c.set_source_rgba(*hx('#E8D0A0')); c.fill()
    for dx in (430, 690):
        c.save(); c.translate(dx, 990); rrect(c, -14, -60, 28, 60, 6); fs(c, GOLDC, 2.6); c.restore()
        diya(c, F, dx, 930, gt, 0.9)
    # devotee offering arghya (water to the sun)
    DEV1.draw(c, F, 170, 1170, 0.95, dict(expr='calm_closed', aL=2.6, eL=0.2, aR=2.6, eR=0.2, hL='mitten', hR='mitten'), t=gt)
    for k in range(10):     # water stream glittering in the sunlight
        ph = (gt*1.2+k*0.1) % 1
        c.arc(170+math.sin(k)*6, 640+ph*300, 5, 0, 2*PI); c.set_source_rgba(0.6, 0.85, 1, 0.8*(1-ph)); c.fill()
    # daan: giving food to a sage
    t2 = 1.6
    if lt > t2:
        k = back(clamp((lt-t2)/0.4))
        DEV2.draw(c, F, 380, 1260, 0.85*k, dict(expr='smile', aR=1.4, eR=1.0, hR='palm'), t=gt)
        SAGE.draw(c, F, 590, 1270, 0.85*k, dict(expr='happy', aL=1.4, eL=1.0, hL='palm'), t=gt)
        rrect(c, 455, 1060-60*k, 60, 18, 8); fs(c, GOLDC, 2.6)
        for j in range(4): c.arc(463+j*14, 1056-60*k, 7, 0, 2*PI); fs(c, hx('#F6E7C6'), 1.6)
    petals_fall(c, gt)
    F.uncam()

def petals_fall(c, gt, n=24):
    r = np.random.default_rng(4).random((n, 3))
    for px, py, ph in r:
        y = (py*H+gt*90) % (H+100)-50; x = px*W+math.sin(gt*1.5+ph*9)*30
        c.save(); c.translate(x, y); c.rotate(gt*2+ph*6); ellipse(c, 0, 0, 7, 4)
        c.set_source_rgba(*(hx('#FF7A9A') if ph > 0.5 else hx('#FFB02E'))); c.fill(); c.restore()

def s_end(F, lt, D, gt, sb):
    c = F.c
    sunrise_sky(c, F, gt)
    big_sun(c, F, 360, 320, 130, gt, 1.0)
    F.cam(1.12-0.1*ease(lt/D), 360, 760)
    cloud_sea(c, gt, 1010, 50, hx('#FFF4EA'))
    blessing = lt > P(27)-P(25)-0.2
    team(c, F, 120, 930, 0.8, gt, 'horses', run=0.5, happy=1.0,
         surya=dict(expr='happy' if blessing else 'smile', aR=2.6 if blessing else 1.0, eR=0.3 if blessing else 1.4, hR='palm', talk=0.0))
    chibi_donkey(c, F, 150, 1270, 0.78, gt, seed=1, expr='happy')
    chibi_donkey(c, F, 570, 1280, 0.78, gt+0.4, seed=2, face=-1, expr='happy')
    petals_fall(c, gt)
    particles(c, F, gt, 30, hx('#FFE7A0'), 5, 0.7)
    F.uncam()

SCENES = dict(hook=s_hook, seven=s_seven, nonstop=s_nonstop, tired=s_tired, thirst=s_thirst, pity=s_pity, lake=s_lake,
              cantstop=s_cantstop, donkeys=s_donkeys, yoke=s_yoke, struggle=s_struggle, dim=s_dim, month=s_month,
              rested=s_rested, kharmas=s_kharmas, lowsun=s_lowsun, hold=s_hold, puja=s_puja, end=s_end)
TRANS_IN = dict(seven='flash', nonstop='pan', tired=None, thirst='whip', pity='bloom', lake='scroll', cantstop=None, donkeys='ring',
                yoke='flash', struggle='pan', dim=None, month='magic', rested='bloom', kharmas='chakra', lowsun='page', hold='scroll',
                puja='bloom', end='petals')
