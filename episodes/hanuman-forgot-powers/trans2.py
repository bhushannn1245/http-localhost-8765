"""New transitions (Hanuman v2): golden ring reveal, white flash pop, whip pan, magic dissolve."""
import sys; sys.path.insert(0, '/home/claude/vivah')
import numpy as np, cv2, math
from transitions import TRANSITIONS, DURATION, _ease, _noise

def ring_reveal(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p); R = e*math.hypot(w, h)*0.6
    k = ('d', h, w)
    if k not in _cache2:
        yy, xx = np.mgrid[0:h, 0:w]; _cache2[k] = np.hypot(xx-w/2, yy-h*0.45).astype(np.float32)
    d = _cache2[k]
    m = np.clip((R-d)/12+0.5, 0, 1)
    out = (A*(1-m[..., None])+B*m[..., None]).astype(np.uint8)
    band = np.clip(1-np.abs(d-R)/26, 0, 1)*(1-e*0.6)
    gold = np.empty_like(out); gold[:] = (90, 200, 255)
    return (out*(1-band[..., None])+gold*band[..., None]).astype(np.uint8)
_cache2 = {}

def flash_pop(A, B, p, t=0):
    base = A if p < 0.45 else B
    k = max(0.0, 1-abs(p-0.45)/0.45)**1.5
    h, w = base.shape[:2]; z = 1+0.08*k
    M = cv2.getRotationMatrix2D((w/2, h*0.45), 0, z)
    base = cv2.warpAffine(base, M, (w, h), borderMode=cv2.BORDER_REFLECT)
    white = np.full_like(base, (230, 248, 255))
    return cv2.addWeighted(base, 1-0.9*k, white, 0.9*k, 0)

def whip_pan(A, B, p, t=0):
    h, w = A.shape[:2]; e = _ease(p)
    off = int(e*w)
    out = np.empty_like(A)
    out[:, :w-off] = A[:, off:]; out[:, w-off:] = B[:, :off]
    k = int(2+60*math.sin(math.pi*p))
    return cv2.blur(out, (k, 1))

def magic_dissolve(A, B, p, t=0, edge=(80, 210, 255)):
    h, w = A.shape[:2]; n = _noise(h, w, 11, 120)
    th = _ease(p)*1.15-0.075
    m = np.clip((th-n)/0.04, 0, 1)
    out = (A*(1-m[..., None])+B*m[..., None]).astype(np.uint8)
    band = np.clip(1-np.abs(n-th)/0.03, 0, 1)
    glow = np.zeros_like(out); glow[:] = edge
    out = (out*(1-band[..., None])+glow*band[..., None]).astype(np.uint8)
    return out

def violet_dissolve(A, B, p, t=0):
    return magic_dissolve(A, B, p, t, edge=(255, 140, 190))

TRANSITIONS.update(ring=ring_reveal, flash=flash_pop, pan=whip_pan, magic=magic_dissolve, violet=violet_dissolve)
DURATION.update(ring=0.6, flash=0.45, pan=0.4, magic=0.7, violet=0.7)
