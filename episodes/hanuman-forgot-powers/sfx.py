import sys, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/vivah')
import scenes as S
sr=44100
TL,dur=S.timeline()
exec(open('/home/claude/vivah/sfx2.py').read().split('S = {sid')[0].split('TL, dur = timeline()')[1].replace('n = int(dur*sr); mix = np.zeros(n); rng = np.random.default_rng(5)',''), globals()) if False else None
n=int(dur*sr); mix=np.zeros(n); rng=np.random.default_rng(5)
src=open('/home/claude/vivah/sfx2.py').read()
start=src.index('def put('); end=src.index('def pop')
exec(src[start:end]+src[end:src.index('\n\n',end)], globals())
St={sid:(st,en,sb) for sid,st,en,sb in TL}
for sid,(st,en,sb) in St.items():
    if sid!='hook': put(st-0.15, whoosh(0.55), 0.35)
put(St['hook'][2][1]+St['hook'][0] if len(St['hook'][2])>1 else 3, chime(660), 0.25)
st,en,sb=St['sun']; put(st+0.5, whoosh(0.9), 0.45)
st,en,sb=St['indra']; hit=st+(min((en-st)*0.45, sb[1]-0.3) if len(sb)>1 else (en-st)*0.4); put(hit-0.4, crack(), 0.55); put(hit, boom(), 0.6)
st,en,sb=St['vayu']; put(st+0.3, rumble(2.5), 0.25); bt=st+(sb[1] if len(sb)>1 else (en-st)*0.5); put(bt, sparkle(), 0.35)
st,en,sb=St['mischief']; [put(st+0.6+k*0.9, pop(), 0.3) for k in range(5)]
st,en,sb=St['curse']; put(st+0.2, chime(440), 0.3)
st,en,sb=St['grow']; put(st+0.2, rumble(en-st), 0.4); put(st+0.4, boom(2.0), 0.45)
st,en,sb=St['leap']; put(st, whoosh(1.4), 0.6)
st,en,sb=St['end']; put(st+0.3, bell(523), 0.3)
mix=mix/ max(1e-6,np.abs(mix).max())*0.9
sf.write('sfx.wav', mix.astype(np.float32), sr)
print('ok', dur)
