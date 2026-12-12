import numpy as np, soundfile as sf, json
from scenes2 import timeline
sr = 44100
TL, dur = timeline()
n = int(dur*sr); mix = np.zeros(n); rng = np.random.default_rng(5)
S = {sid: (st, en, sb) for sid, st, en, sb in TL}
def put(at, s, amp):
    a = int(max(0, at)*sr); b = min(n, a+len(s))
    if b > a: mix[a:b] += amp*s[:b-a]
def lp_noise(d, c0, c1):
    m = int(d*sr); x = rng.standard_normal(m); y = np.zeros(m); c = np.linspace(c0, c1, m); acc = 0.0
    for j in range(m): acc += c[j]*(x[j]-acc); y[j] = acc
    return y
def whoosh(d=0.5): return lp_noise(d, 0.015, 0.25)*np.sin(np.linspace(0, np.pi, int(d*sr)))**2*3
def boom(d=1.6):
    tt = np.arange(int(d*sr))/sr; return np.sin(2*np.pi*np.cumsum(42+70*np.exp(-tt*7))/sr)*np.exp(-tt*3)
def crack():
    tt = np.arange(int(0.6*sr))/sr
    return rng.standard_normal(len(tt))*np.exp(-tt*22)*1.2 + 0.8*np.sin(2*np.pi*np.cumsum(60+300*np.exp(-tt*30))/sr)*np.exp(-tt*6)
def thunder(d=2.4):
    y = lp_noise(d, 0.03, 0.01)*4; tt = np.arange(len(y))/sr
    return y*(np.exp(-tt*1.2)*(1+0.6*np.sin(tt*9)))
def rumble(d):
    y = lp_noise(d, 0.006, 0.006)*8; tt = np.arange(len(y))/sr
    return y*np.minimum(1, tt/0.5)*np.minimum(1, (d-tt)/0.5)
def chime(f0=880):
    tt = np.arange(int(1.8*sr))/sr; s = np.zeros_like(tt)
    for h, a in ((1, 1), (2.76, 0.5), (5.4, 0.25), (1.5, 0.4)): s += a*np.sin(2*np.pi*f0*h*tt)*np.exp(-tt*(2.5+h))
    return s*np.minimum(1, tt/0.003)
def sparkle():
    s = np.zeros(int(1.2*sr))
    for k in range(7):
        c = chime(1400+rng.random()*1600)[:len(s)]; o = int(k*0.07*sr); s[o:] += 0.35*c[:len(s)-o]
    return s
def bell(f0=660):
    tt = np.arange(int(2.5*sr))/sr; s = np.zeros_like(tt)
    for h, a in ((1, 1), (2.0, 0.6), (3.01, 0.35), (4.2, 0.2)): s += a*np.sin(2*np.pi*f0*h*tt)*np.exp(-tt*(1.2+h*0.6))
    return s
def pop():
    tt = np.arange(int(0.15*sr))/sr; return np.sin(2*np.pi*np.cumsum(300+900*np.exp(-tt*40))/sr)*np.exp(-tt*30)
def stamp():
    tt = np.arange(int(0.25*sr))/sr; return (np.sin(2*np.pi*120*tt)+0.5*rng.standard_normal(len(tt)))*np.exp(-tt*25)
def sub(sid, i, frac):
    st, en, sb = S[sid]; return st+(sb[i] if i < len(sb) else (en-st)*frac)

for sid, (st, en, sb) in S.items():
    if st > 0: put(st-0.3, whoosh(), 0.10)
# hook
t = sub('hook', 1, 0.55)+1.7
put(S['hook'][0]+0.3, pop(), 0.15); put(t, crack(), 0.40); put(t, boom(), 0.40)
for k in range(3): put(S['hook'][0]+0.35+k*0.59, thunder(1.4), 0.07)
# sita
put(S['sita'][0]+0.8, sparkle(), 0.12); put(S['sita'][0]+S['sita'][2][-1]-0.3, chime(523), 0.13)
# dhanush
t0 = sub('dhanush', 1, 0.3)
for k in range(3): put(t0+k*0.55-0.5, pop(), 0.12); put(t0+k*0.55+0.25, stamp(), 0.22)
# pran
put(S['pran'][0]+0.9, chime(660), 0.10)
# kings
for k in range(3): put(S['kings'][0]+0.2+k*0.5+1.0, stamp(), 0.22)
# arrive
put(S['arrive'][0]+0.3, bell(440), 0.07)
# chest
st, en, _ = S['chest']; put(st, rumble(en-st), 0.20)
# break
st, en, sb = S['brk']; snap = st+(sb[-1] if len(sb) >= 2 else (en-st)*0.7)+0.9
put(snap, crack(), 0.5); put(snap, boom(2.0), 0.5); put(snap+0.05, thunder(), 0.12)
# thunder
st, en, _ = S['thunder']
for k in range(3): put(st+0.1+k*0.77, thunder(), 0.16)
# vivah
st, en, sb = S['vivah']; put(st+0.4, bell(660), 0.12); put(st+0.9, bell(880), 0.08)
for k in range(3): put(sub('vivah', 2+k, 0.35+k*0.2)-0.15, chime(784), 0.10)
# panchami / end
put(S['panchami'][0]+0.1, chime(660), 0.11); put(S['panchami'][0]+0.15, sparkle(), 0.08)
st = S['end'][0]; put(st+0.1, pop(), 0.12); put(sub('end', 1, 0.4), pop(), 0.12); put(sub('end', 2, 0.65), sparkle(), 0.12); put(sub('end', 2, 0.65), bell(523), 0.1)
mix = np.tanh(mix)
sf.write('sfx.wav', np.stack([mix, mix], 1).astype(np.float32), sr); print('sfx', round(dur, 2))

# ---- transition SFX (matched to render2.TRANS_IN) ----
import render2
def rustle():
    m = int(0.5*sr); x = rng.standard_normal(m); env = np.zeros(m)
    for k in range(9):
        c0 = int(rng.random()*m*0.85); L = int(0.03*sr); env[c0:c0+L] += np.hanning(L)[:max(0, min(L, m-c0))]
    return np.diff(np.concatenate([[0], x]))*env*0.8
def whirr():
    tt = np.arange(int(0.6*sr))/sr; f = 300+900*tt/0.6
    return np.sin(2*np.pi*np.cumsum(f)/sr)*(0.5+0.5*np.sin(2*np.pi*38*tt))*np.sin(np.pi*tt/0.6)
def crackle():
    m = int(0.8*sr); s = np.zeros(m)
    for k in range(70):
        p = int(rng.random()*(m-200)); s[p:p+40] += rng.standard_normal(40)*np.exp(-np.arange(40)/6)*rng.random()
    return s*1.5
def pageflip():
    y = lp_noise(0.35, 0.08, 0.3); return y*np.sin(np.linspace(0, np.pi, len(y)))**3*3
SFXMAP = dict(scroll=(rustle, 0.18), chakra=(whirr, 0.10), burn=(crackle, 0.14), page=(pageflip, 0.16),
              bloom=(sparkle, 0.10), whip=(whoosh, 0.16), lightning=(thunder, 0.10), petals=(lambda: bell(784), 0.08))
for sid, tn in render2.TRANS_IN.items():
    fn, amp = SFXMAP[tn]; put(S[sid][0]-0.02, fn(), amp)
mix2 = np.tanh(mix*1.0)
sf.write('sfx.wav', np.stack([mix2, mix2], 1).astype(np.float32), sr); print('sfx+transitions written')
