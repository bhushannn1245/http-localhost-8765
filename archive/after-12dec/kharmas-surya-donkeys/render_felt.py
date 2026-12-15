import sys, json, subprocess, cv2, numpy as np
sys.path.insert(0, '/home/claude/http-localhost-8765/engine')
from PIL import Image
import scenes as S
from scenes import *
from transitions import TRANSITIONS, DURATION
import trans2, felt
import chibi
felt.patch(chibi, S)
from captions_scroll import build_lines, caption_layer
FPS = 60
TL, TOTAL = S.timeline()
NF = int(TOTAL*FPS)
VIGN = make_vignette()
LAYER = felt.depth_layer(1920, 1080, seed=4)
# camera per scene: (move, anchor x, anchor y) in 1080x1920 px; anchors sit on the subject's head
CAM = dict(hook=('open', 250, 860), seven=('push', 540, 900), nonstop=('pull', 540, 700), tired=('push', 300, 880),
           thirst=('punch', 540, 900), pity=('push', 540, 760), lake=('pull', 540, 900), cantstop=('punch', 300, 900),
           donkeys=('pull', 700, 900), yoke=('push', 540, 880), struggle=('slow', 540, 900), dim=('pull', 540, 700),
           month=('push', 540, 950), rested=('push', 540, 900), kharmas=('punch', 560, 1000), lowsun=('slow', 540, 800),
           hold=('pull', 540, 1050), puja=('push', 540, 1050), end=('pull', 540, 900))
DIP = {'tired', 'thirst', 'lake', 'cantstop', 'yoke', 'struggle', 'dim', 'month', 'kharmas', 'lowsun', 'hold', 'puja'}
DIPD = 0.5
XF = 0.25
FA, FB = Frame(), Frame()
T = json.load(open('timing.json'))
EN = json.load(open('captions_en.json'))
NAMES = ['sun god', 'surya dev', 'sun', 'kharmas', 'khar', 'jai surya dev']
segs = [(p['start'], p['end'], EN[i]) for i, p in enumerate(T['paras'])]
LINES = build_lines(segs, NAMES)
CAP_SAFE = {}

def scene_at(t):
    for i, (sid, st, en, sb) in enumerate(TL):
        if st <= t < en: return i
    return len(TL)-1

def render_scene(F, i, t):
    import lib; lib.CLOCK[0] = t
    sid, st, en, sb = TL[i]
    F.reset()
    fl = SCENES[sid](F, t-st, en-st, t, sb) or 0.0
    return fl

def shot(F, i, t, fl):
    sid, st, en, sb = TL[i]
    mv, ax, ay = CAM.get(sid, ('slow', 540, 900))
    z = felt.move(mv, t-st, en-st)
    return felt.finish(F.to_bgr(VIGN, fl), z, (ax, ay), LAYER)

def frame(n):
    t = n/FPS
    import lib; lib.CLOCK[0] = t
    i = scene_at(t); sid, st, en, sb = TL[i]; lt = t-st
    fl = render_scene(FA, i, t)
    img = shot(FA, i, t, fl)
    tn = 'dip' if sid in DIP else TRANS_IN.get(sid); dur = DIPD if tn == 'dip' else (DURATION[tn] if tn else XF)
    if i > 0 and lt < dur:
        fb = render_scene(FB, i-1, t)
        prev = shot(FB, i-1, t, 0)
        img = felt.dip(prev, img, lt/dur) if tn == 'dip' else (TRANSITIONS[tn](prev, img, lt/dur, t) if tn else cv2.addWeighted(prev, 1-lt/XF, img, lt/XF, 0))
    ov = caption_layer(t, LINES, 1080, 1920, total=TOTAL, safe=CAP_SAFE.get(sid, 'top'))
    if ov is not None:
        a = np.asarray(ov)
        al = a[:, :, 3:4].astype(np.float32)/255
        rgb = a[:, :, 2::-1].astype(np.float32)
        img = (img.astype(np.float32)*(1-al)+rgb*al).astype(np.uint8)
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
