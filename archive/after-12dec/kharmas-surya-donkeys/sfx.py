import sys, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/http-localhost-8765/engine')
import scenes as SC
sr = 44100
TL, dur = SC.timeline()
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
def gallop(d):
    s = np.zeros(int(d*sr)); tt = np.arange(int(0.08*sr))/sr
    hit = np.sin(2*np.pi*90*tt)*np.exp(-tt*45)+0.3*rng.standard_normal(len(tt))*np.exp(-tt*60)
    k = 0.0
    while k < d-0.1:
        for off in (0, 0.09, 0.2):
            a = int((k+off)*sr); b = min(len(s), a+len(hit)); s[a:b] += hit[:b-a]
        k += 0.42
    return s
def clang():
    tt = np.arange(int(0.9*sr))/sr; s = np.zeros_like(tt)
    for f, a in ((1310, 1), (2210, 0.6), (3450, 0.4)): s += a*np.sin(2*np.pi*f*tt)*np.exp(-tt*7)
    return s*0.6 + rng.standard_normal(len(tt))*np.exp(-tt*40)*0.5
SFXMAP = dict(scroll=(rustle, 0.18), chakra=(whirr, 0.10), burn=(crackle, 0.14), page=(pageflip, 0.16),
              bloom=(sparkle, 0.10), whip=(whoosh, 0.16), lightning=(thunder, 0.10), petals=(lambda: bell(784), 0.08),
              flash=(whoosh, 0.14), pan=(whoosh, 0.16), ring=(sparkle, 0.10), magic=(sparkle, 0.09))


def bray():
    """cartoon donkey 'hee-haw' (two-tone sawtooth with vibrato)"""
    out = []
    for f0, d in ((520, 0.22), (230, 0.32), (500, 0.2), (220, 0.3)):
        tt = np.arange(int(d*sr))/sr; f = f0*(1+0.04*np.sin(2*np.pi*12*tt))
        ph = np.cumsum(f)/sr; saw = 2*(ph % 1)-1
        out.append(saw*np.sin(np.pi*tt/d)**0.6*0.5)
    return np.concatenate(out)
P = SC.P
st, en, _ = S['hook']; put(0.05, gallop(P(1)+3.0), 0.10); put(P(1)+3.05, pop(), 0.25); put(P(1)+3.05, whoosh(0.4), 0.25); put(P(1)+3.6, bray(), 0.12)
st, en, _ = S['seven']
for k in range(7): put(st+0.3+k*0.22, chime(1200+k*120), 0.05)
st, en, _ = S['nonstop']; put(st, gallop(en-st), 0.09); put(st, whoosh(0.6), 0.2)
st, en, _ = S['tired']; put(st, gallop(2.0), 0.07)
st, en, _ = S['pity']; put(st+0.6, chime(988), 0.08)
st, en, _ = S['lake']; put(P(9)+0.2, lp_noise(1.6, 0.04, 0.02)*1.5, 0.12)
st, en, _ = S['donkeys']; put(st+0.6, pop(), 0.22); put(st+1.0, pop(), 0.22); put(st+1.5, bray(), 0.14)
st, en, _ = S['yoke']; put(st+0.4, sparkle(), 0.1)
st, en, _ = S['struggle']; put(st+0.3, rumble(en-st-0.3), 0.08); put(st+1.2, bray(), 0.09)
st, en, _ = S['rested']; put(st+0.2, sparkle(), 0.1); put(P(19), gallop(en-P(19)), 0.10)
st, en, _ = S['kharmas']; put(st+0.2, sparkle(), 0.12); put(P(21)+0.1, bray(), 0.12)
st, en, _ = S['hold']; put(st+0.85, stamp(), 0.2)
st, en, _ = S['puja']; put(st+0.3, bell(660), 0.10); put(st+2.0, bell(523), 0.08)
st, en, _ = S['end']; put(st+0.2, bell(784), 0.1); put(P(27), sparkle(), 0.12)
for sid, tn in SC.TRANS_IN.items():
    if tn: fn, amp = SFXMAP[tn]; put(S[sid][0]-0.02, fn(), amp)
mix2 = np.tanh(mix)
sf.write('sfx.wav', np.stack([mix2, mix2], 1).astype(np.float32), sr); print('sfx', round(dur, 2))
