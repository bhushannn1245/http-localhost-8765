import sys, numpy as np, soundfile as sf
sys.path.insert(0, '/home/claude/vivah')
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
SFXMAP = dict(scroll=(rustle, 0.18), chakra=(whirr, 0.10), burn=(crackle, 0.14), page=(pageflip, 0.16),
              bloom=(sparkle, 0.10), whip=(whoosh, 0.16), lightning=(thunder, 0.10), petals=(lambda: bell(784), 0.08))

st, en, sb = S['hook']; put(st+0.1, crack(), 0.35); put(st+0.1, boom(), 0.35)
for k in range(2): put(st+1.5+k*2.2, thunder(1.4), 0.08)
put(sub('hook', 2, 0.7), boom(1.2), 0.25)
st, en, sb = S['journey']; put(sub('journey', 1, 0.55), rumble(en-sub('journey', 1, 0.55)), 0.18)
st, en, sb = S['appear']; put(st, rumble(en-st), 0.22); put(st+0.6, boom(), 0.35)
put(sub('twobows', len(S['twobows'][2])-2, 0.35)+0.6, crack(), 0.35)
put(sub('twobows', len(S['twobows'][2])-1, 0.6), sparkle(), 0.14)
st, en, sb = S['challenge']; put(st+0.1, stamp(), 0.25); put(st+0.1, boom(1.0), 0.25)
st, en, sb = S['string']; put(st+1.2, whirr(), 0.10); put(st+2.6, pop(), 0.15); put(sub('string', 1, 0.6), chime(660), 0.12)
put(sub('choice', len(S['choice'][2])-1, 0.6)-0.2, chime(523), 0.12)
rel = sub('arrow', 1, 0.45); put(rel, whoosh(0.6), 0.3); put(rel+0.55, crack(), 0.4); put(rel+0.55, boom(2.0), 0.45)
put(sub('vishnu', 1, 0.35), sparkle(), 0.15); put(sub('vishnu', 1, 0.35)+0.2, bell(523), 0.12)
st, en, sb = S['varuna']; put(st+0.3, lp_noise(2.0, 0.02, 0.02)*2, 0.12); put(sub('varuna', 1, 0.45), bell(440), 0.1)
st, en, sb = S['end']; put(st+0.2, bell(523), 0.12); put(sub('end', 2, 0.65), sparkle(), 0.12)
for sid, tn in SC.TRANS_IN.items():
    fn, amp = SFXMAP[tn]; put(S[sid][0]-0.02, fn(), amp)
mix2 = np.tanh(mix)
sf.write('sfx.wav', np.stack([mix2, mix2], 1).astype(np.float32), sr); print('sfx', round(dur, 2))

