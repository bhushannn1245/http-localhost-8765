"""SFX bed for the long video (no music): whooshes on scene changes, chimes on boons, boom/thunder on the curse,
fire crackle in the yagya hall, bells at the end. Writes sfx.wav (same length as the video)."""
import os, sys, numpy as np, soundfile as sf
os.environ['PO_WIDE'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import scenes as S
sr = 44100
TL, dur = S.timeline(); dur += 1.0
n = int(dur*sr); mix = np.zeros(n); rng = np.random.default_rng(5)
src = open(os.path.join(HERE, '..', '..', 'engine', 'sfx2.py')).read()
exec(src[src.index('def put('):src.index('def sub(')], globals())
PLAN = {sid: (key, chap, tr) for sid, key, chap, tr in S.plan()}
def at(sid, i, frac):
    st, en, sb = [x for x in TL if x[0] == sid][0][1:]
    return st+(sb[i] if i < len(sb) else (en-st)*frac)
def crackle(d):
    m = int(d*sr); y = np.zeros(m)
    for k in range(int(d*14)):
        o = rng.integers(0, m-2000); L = rng.integers(200, 1500)
        y[o:o+L] += rng.standard_normal(L)*np.exp(-np.arange(L)/(L/5))*rng.random()
    return y
W = whoosh(0.55); W2 = whoosh(0.9)
for i, (sid, st, en, sb) in enumerate(TL):
    key, chap, tr = PLAN[sid]
    if i > 0:
        if tr == 'lightning': put(st-0.1, thunder(2.0), 0.35)
        elif tr in ('bloom', 'chakra'): put(st-0.05, sparkle(), 0.22)
        elif tr == 'petals': put(st, bell(880), 0.12)
        elif tr in ('page', 'scroll'): put(st-0.15, W2, 0.25)
        else: put(st-0.15, W, 0.22)
    if key in ('yagya', 'cows', 'think', 'think2', 'ask', 'ask2', 'silence', 'fire', 'fire2'):
        put(st+0.2, crackle(en-st-0.4), 0.05)
    if key == 'anger':
        h = at(sid, 1, 0.35); put(h-0.2, crack(), 0.4); put(h, boom(), 0.55)
    if key == 'hook':
        put(st+0.3, rumble(en-st-0.6), 0.18); put(at(sid, 2, 0.7), chime(660), 0.2)
    if key in ('door', 'yama_arrive'):
        put(st+0.4, rumble(2.5), 0.25)
    if key == 'yama_bow':
        tb = at(sid, max(1, len(sb)-2), 0.6)
        for k in range(3): put(tb+k*0.35, chime(660*(1+k*0.25)), 0.18)
    if key in ('boon1', 'heaven2', 'boon3'): put(st+0.5, chime(880), 0.18)
    if key == 'boon1c': put(st+0.3, sparkle(), 0.25)
    if key == 'fire2': put(at(sid, max(1, len(sb)-1), 0.7), sparkle(), 0.3)
    if key == 'wait':
        for k in range(3): put(st+0.3+(en-st-0.8)*k/3+0.5, bell(440), 0.08)
    if key == 'boy_refuse': put(at(sid, 1, 0.3)+0.5, rumble(3.0), 0.15)
    if key in ('secret', 'moksha', 'arise'): put(st+0.4, sparkle(), 0.25)
    if key == 'tempt3': put(st+0.2, bell(990), 0.08)
    if key == 'end': put(st+0.3, bell(523), 0.18); put(en-4.0, bell(392), 0.14)
mix = mix/max(1e-6, np.abs(mix).max())*0.9
sf.write(os.path.join('/home/claude/work', 'sfx.wav'), mix.astype(np.float32), sr)
print('ok', dur)
