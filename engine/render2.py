import sys, subprocess, cv2, numpy as np
from scenes2 import *
from transitions import TRANSITIONS, DURATION
# incoming transition per scene (story-beat matched); missing = 0.25 s dissolve
TRANS_IN = dict(sita='bloom', dhanush='lightning', pran='page', kings='whip', arrive='scroll', chest='page',
                brk='whip', thunder='lightning', vivah='petals', panchami='chakra', end='burn')
FPS = 60
TL, TOTAL = timeline()
NF = int(TOTAL*FPS)
VIGN = make_vignette()
XF = 0.25
FA, FB = Frame(), Frame()

def scene_at(t):
    for i, (sid, st, en, sb) in enumerate(TL):
        if st <= t < en: return i
    return len(TL)-1

def render_scene(F, i, t):
    import lib; lib.CLOCK[0] = t
    sid, st, en, sb = TL[i]
    F.reset()
    import scenes2; scenes2._FCUR[0] = F
    return SCENES[sid](F, t-st, en-st, t, sb) or 0.0

def frame(n):
    t = n/FPS
    import lib; lib.CLOCK[0] = t
    i = scene_at(t); sid, st, en, sb = TL[i]; lt = t-st
    fl = render_scene(FA, i, t)
    img = FA.to_bgr(VIGN, fl)
    tn = TRANS_IN.get(sid); dur = DURATION[tn] if tn else XF
    if i > 0 and lt < dur:
        render_scene(FB, i-1, t)
        prev = FB.to_bgr(VIGN)
        img = TRANSITIONS[tn](prev, img, lt/dur, t) if tn else cv2.addWeighted(prev, 1-lt/XF, img, lt/XF, 0)
    if t > TOTAL-0.8:
        img = cv2.multiply(img, np.full_like(img, int(255*max(0, (TOTAL-t)/0.8))), scale=1/255)
    return img

if __name__ == '__main__':
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if out.endswith('.png') or out.endswith('.jpg'):
        cv2.imwrite(out, frame(a)); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(a, min(b, NF)):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
