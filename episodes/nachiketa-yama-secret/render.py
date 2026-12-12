"""Render the 16:9 long video (1920x1080, 60 fps). Usage:
   python3 render.py A B out.mp4      frames [A, B)  (or out.jpg/png for a single frame A)
Captions (captions_lines.json) are composited last, in screen space, in the low-third band."""
import os, sys, json, subprocess
os.environ['PO_WIDE'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cv2, numpy as np
import scenes as S
from scenes import *
from transitions import TRANSITIONS, DURATION
from captions_scroll import caption_layer   # v11 scroll captions
FPS = 60
OW, OH = int(W*SS), int(H*SS)            # 1920x1080
TL, TOTAL = S.timeline()
NF = int(TOTAL*FPS)+int(1.0*FPS)          # 1 s tail after the last word (stays bright, no fade to black)
VIGN = make_vignette()
XF = 0.3
FA, FB = Frame(), Frame()
LINES = json.load(open(os.path.join(HERE, 'captions_lines.json')))
PLAN = {sid: (key, chap, tr) for sid, key, chap, tr in S.plan()}
END = TOTAL+1.0

def scene_at(t):
    for i, (sid, st, en, sb) in enumerate(TL):
        if st <= t < en: return i
    return len(TL)-1

def render_scene(F, i, t):
    lib.CLOCK[0] = t
    sid, st, en, sb = TL[i]
    if i == len(TL)-1: en = END
    F.reset()
    import scenes2; scenes2._FCUR[0] = F
    return S.SCENES[PLAN[sid][0]](F, t-st, en-st, t, sb) or 0.0

def frame(n):
    t = n/FPS
    lib.CLOCK[0] = t
    i = scene_at(t); sid, st, en, sb = TL[i]; lt = t-st
    fl = render_scene(FA, i, t)
    img = FA.to_bgr(VIGN, fl)
    tn = PLAN[sid][2]; dur = DURATION[tn] if tn else XF
    if i > 0 and lt < dur:
        render_scene(FB, i-1, t)
        prev = FB.to_bgr(VIGN)
        img = TRANSITIONS[tn](prev, img, lt/dur, t) if tn else cv2.addWeighted(prev, 1-lt/XF, img, lt/XF, 0)
    ov = caption_layer(t, LINES, OW, OH, total=END-0.1, safe='wide')
    if ov is not None:
        bb = ov.getbbox()
        if bb:
            x0, y0, x1, y1 = bb
            a = np.asarray(ov.crop(bb))
            al = a[:, :, 3:4].astype(np.float32)/255
            rgb = a[:, :, 2::-1].astype(np.float32)
            reg = img[y0:y1, x0:x1].astype(np.float32)
            img[y0:y1, x0:x1] = (reg*(1-al)+rgb*al).astype(np.uint8)
    if t < 0.5:
        img = cv2.multiply(img, np.full_like(img, int(255*t/0.5)), scale=1/255)
    return img

if __name__ == '__main__':
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    if out.endswith('.png') or out.endswith('.jpg'):
        cv2.imwrite(out, frame(a)); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for n in range(a, min(b, NF)):
        p.stdin.write(frame(n).tobytes())
    p.stdin.close(); p.wait()
