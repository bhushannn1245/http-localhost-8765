"""YouTube thumbnail 1280x720 (rendered at 1920x1080, downscaled)."""
import os, sys, cv2
os.environ['PO_WIDE'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from scenes import *
lib.CLOCK[0] = 2.3
F = Frame(); F.reset(); V = make_vignette(); gt = 2.3
c = F.c
F.cam(1.0, 640, 360)
bg_yamaloka(c, F, gt, 1.0)
F.glow(900, 300, 420, hx('#FF4A2A'), 0.55)
yama_gate(c, F, 930, 700, 0.95, gt, 0.6)
yama(F, 930, 735, 1.45, gt, aura=0.8, col=hx('#FF5A3A'), look=(-1, 0.4), mouth='flat', eyes='open')
F.glow(390, 420, 260, GOLD_L, 0.6)
boy(F, 390, 715, 0.82, gt, aura=0.9, col=hx('#FFE8A0'), look=(1, -0.8), mouth='flat', aR=1.9, eR=-0.5, handR='palm')
three_orbs(c, F, gt, 640, 560, (1, 1, 1), 95, 20, active=2)
particles(c, F, gt, 40, hx('#FF9A5A'))
F.uncam()
F.glow(330, 120, 380, hx('#1A0610'), 0.0)
c.set_source_rgba(0.04, 0.01, 0.03, 0.45); c.rectangle(0, 0, 690, 230); c.fill()
draw_text(c, 'THE BOY WHO', 340, 70, 62, fill=WHITE, grad=False, stroke=hx('#2A0610'), sw=8)
draw_text(c, 'ASKED DEATH', 340, 158, 82, shine_t=0.55)
scroll_tag(c, F, 'Katha Upanishad', 340, 248, 30, 1.0, 1.0, True)
img = F.to_bgr(V)
img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
cv2.imwrite('/home/claude/work/thumbnail.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 92])
print(img.shape)
