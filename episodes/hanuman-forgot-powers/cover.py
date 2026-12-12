import sys, cv2, numpy as np
sys.path.insert(0,'/home/claude/vivah')
import lib
from lib import *
import scenes as S
TL, TOT = S.timeline()
F = Frame(); V = make_vignette()
st,en,sb = [x for x in TL if x[0]=='grow'][0][1:]
lib.CLOCK[0]=st+3.0; F.reset()
S.s_grow(F, en-st-0.2, en-st, st+3.0, sb)
c = F.c
F.glow(360, 150, 260, GOLD, 0.35)
draw_text(c, 'WHY HANUMAN', 360, 118, 74, shine_t=0.5)
draw_text(c, 'FORGOT HIS POWERS', 360, 200, 60, shine_t=0.5)
scroll_tag(c, F, 'Valmiki Ramayana', 360, 1205, 34, 1.0, 1.0, 0.5)
img = F.to_bgr(V)
cv2.imwrite('cover.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 92])
print(img.shape)
