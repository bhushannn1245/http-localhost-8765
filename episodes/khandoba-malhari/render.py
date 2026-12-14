import sys, json, subprocess, cv2, numpy as np
sys.path.insert(0, '/home/claude/vivah')
from PIL import Image
import scenes as S
from scenes import *
from transitions import TRANSITIONS, DURATION
from captions_scroll import build_lines, caption_layer
FPS = 60
TL, TOTAL = S.timeline()
NF = int(TOTAL*FPS)
VIGN = make_vignette()
XF = 0.25
FA, FB = Frame(), Frame()
T = json.load(open('timing.json'))
EN = json.load(open('captions_en.json'))
NAMES = ['shiva', 'mahadev', 'mani', 'malla', 'brahma', 'martanda bhairava', 'parvati', 'mhalsa', 'malhari', 'mallari', 'khandoba', 'champa shashti', 'shashti', 'jejuri', 'maharashtra', 'yelkot', 'jai malhar']
segs = [(p['start'], p['end'], EN[i]) for i, p in enumerate(T['paras'])]
LINES = build_lines(segs, NAMES)
CAP_SAFE = {}   # scene -> 'low' if top is busy

def scene_at(t):
    for i, (sid, st, en, sb) in enumerate(TL):
        if st <= t < en: return i
    return len(TL)-1

def render_scene(F, i, t):
    import lib; lib.CLOCK[0] = t
    sid, st, en, sb = TL[i]
    F.reset()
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
