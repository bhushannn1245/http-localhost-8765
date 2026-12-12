from scenes2 import *
import cv2
V = make_vignette()
def save(fn, draw):
    import lib, scenes2; lib.CLOCK[0] = 1.7
    F = Frame(); F.reset(); scenes2._FCUR[0] = F; draw(F); cv2.imwrite(fn, F.to_bgr(V), [cv2.IMWRITE_JPEG_QUALITY, 95])

def cover(F):
    c = F.c; gt = 1.3
    F.cam(1.0, 360, 680)
    sky(c, hx('#0E0820'), hx('#3A1A50')); stars(c, gt)
    moon(c, F, 360, 600, 300, hx('#9A86B8'))
    lightning(c, F, 120, -40, 220, 420, 3, 0.9); lightning(c, F, 600, -40, 520, 380, 8, 0.8)
    c.set_source_rgba(*hx('#0B0614')); c.rectangle(-300, 1100, W+600, 600); c.fill()
    by = 1180-1.05*560
    bow_at(F, 360, by, 820, snap=0.22, ga=0.9)
    for k in range(3): ring(c, 360, by, 90+k*120, 7, SHIVA_C, 0.8-k*0.22)
    hero(F, RAM, 360, 1180, 1.05, dict(aL=2.75, eL=0.05, aR=2.75, eR=0.05, eyes='calm', mouth='smile'), aura=0.7)
    F.uncam()
    F.glow(360, 200, 320, GOLD, 0.45)
    draw_text(c, 'How Did Sri Ram', 360, 140, 74)
    draw_text(c, "Break Shiva's Bow?", 360, 240, 74, fill=WHITE, grad=False, stroke=hx('#3A0A10'), sw=7)
    ribbon(c, '5000 men could barely pull it', 360, 1215, 36, 1.0)

def story1(F):
    c = F.c; gt = 2.0
    sky(c, hx('#3A0E2A'), hx('#F0904A'), -100, 1200)
    sun(c, F, 360, 760, 300, gt, g=0.2)
    c.set_source_rgba(*hx('#2A0A18')); c.rectangle(-300, 1120, W+600, 600); c.fill()
    hero(F, RAM, 270, 1220, 0.85, dict(aR=0.35, eR=-0.4), mode='sil', rim=GOLD_L, aura=0, stroke=0.8)
    hero(F, SITA, 450, 1220, 0.82, dict(aL=0.35, eL=-0.4), mode='sil', rim=GOLD_L, aura=0, stroke=0.8)
    petals(c, F, gt, 40, seed=4)
    marigold_strings(c, -20, 8, gt)
    draw_text(c, 'Happy', 360, 250, 70); draw_text(c, 'Vivah Panchami', 360, 345, 82)
    draw_text(c, 'The divine wedding of Ram and Sita', 360, 440, 40, fill=CREAM, grad=False, stroke=hx('#3A0A18'), sw=4)
    ribbon(c, '14 December • Jai Siya Ram', 360, 1250, 34)

def story2(F):
    c = F.c; gt = 0.7
    mandap_bg(c, F, gt)
    fire_kund(c, F, 360, 1250, gt, 0.8)
    hero(F, RAM, 240, 1170, 0.95, dict(eyes='calm', mouth='smile', look=(1, 0)), aura=0.55)
    hero(F, SITA, 480, 1170, 0.92, dict(NAMASTE, eyes='calm', mouth='smile', look=(-1, 0)), aura=0.55)
    for (x, sc) in ((240, 0.95), (480, 0.92)):
        c.save(); c.translate(x, 1170-sc*262); c.scale(1, 0.6)
        for j in range(20):
            a = -0.12*PI+j*1.24*PI/19; c.arc(math.cos(a)*64*sc, math.sin(a)*95*sc, 8, 0, 2*PI)
            c.set_source_rgba(*(hx('#F7A21B') if j % 2 else hx('#F05A1A'))); c.fill()
        c.restore()
    petals(c, F, gt, 45, seed=12)
    F.glow(360, 520, 260, GOLD, 0.3)
    draw_text(c, 'Siya Ram', 360, 500, 120)
    ribbon(c, 'One bow. One vow. One eternal union.', 360, 625, 30)

save('Cover_Shiva_Bow_Short_EN.jpg', cover); save('Story_Happy_Vivah_Panchami_EN.jpg', story1); save('Story_Siya_Ram_EN.jpg', story2)
