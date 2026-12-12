import sys, cv2, numpy as np
sys.path.insert(0, '/home/claude/vivah')
import lib
from lib import *
import scenes as S
TL, TOT = S.timeline()
V = make_vignette()
def scene_img(sid, frac, F=None):
    st, en, sb = [x for x in TL if x[0] == sid][0][1:]
    F = F or Frame(); lt = (en-st)*frac; lib.CLOCK[0] = st+lt; F.reset()
    S.SCENES[sid](F, lt, en-st, st+lt, sb); return F
# Shorts cover: Ram drawing Vishnu's bow, Parashurama watching
F = scene_img('string', 0.45)
c = F.c
F.glow(360, 170, 300, GOLD, 0.4)
draw_text(c, 'PARASHURAMA', 360, 120, 70, shine_t=0.5)
draw_text(c, 'VS SRI RAM', 360, 205, 74, fill=WHITE, grad=False, stroke=hx('#3A0A10'), sw=7)
scroll_tag(c, F, "The bow of Vishnu", 360, 1225, 36, 1.0, 1.0)
cv2.imwrite('cover.jpg', F.to_bgr(V), [cv2.IMWRITE_JPEG_QUALITY, 92])

# Achievement poster: 1K views on YouTube
lib.CLOCK[0] = 2.0
F = Frame(); F.reset(); c = F.c; gt = 2.0
sky(c, hx('#2A0E30'), hx('#E06A3A'), -100, 1150)
stars(c, gt, 0.5)
sun(c, F, 360, 820, 230, gt, g=0.25)
c.set_source_rgba(*hx('#200814')); c.rectangle(-300, 1100, W+600, 600); c.fill()
from base import hero, NAMASTE
from scenes2 import RAM, SITA, petals, front_row
from lib import Hanuman
HN = Hanuman()
hero(F, HN, 170, 1200, 0.62, dict(NAMASTE, eyes='open', mouth='smile', look=(1, -0.3)), col=hx('#FFB347'), aura=0.35)
hero(F, RAM, 360, 1180, 0.8, dict(aR=2.3, eR=0.2, handR='palm', eyes='open', mouth='smile', look=(0, 0.3)), aura=0.6)
hero(F, SITA, 545, 1200, 0.7, dict(NAMASTE, eyes='open', mouth='smile', look=(-1, -0.3)), aura=0.4)
front_row(F, gt, (-20, 100, 230, 490, 620, 740), 1540, 0.74, rim=GOLD_L, raise_=1.0)
petals(c, F, gt, 40, seed=5)
F.glow(360, 330, 340, GOLD, 0.45)
draw_text(c, 'THANK YOU!', 360, 170, 84, shine_t=0.4)
draw_text(c, '1,000+', 360, 300, 120, fill=WHITE, grad=False, stroke=hx('#3A0A10'), sw=8)
draw_text(c, 'VIEWS ON YOUTUBE', 360, 400, 50, fill=CREAM, grad=False, stroke=hx('#3A0A10'), sw=5)
scroll_tag(c, F, 'Jai Shri Ram  -  PuranOjas', 360, 1260, 34, 1.0, 1.0)
cv2.imwrite('poster_1k_views.jpg', F.to_bgr(V), [cv2.IMWRITE_JPEG_QUALITY, 92])
print('ok')
