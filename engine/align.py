"""Map script paragraphs onto the voice-over using silence gaps (no ASR needed).
Writes timing.json: paragraph starts + sub-phrase starts (from '...' pauses)."""
import sys, json, subprocess, numpy as np, re
wav = sys.argv[1]
paras = [p.strip() for p in open('script.txt').read().strip().split('\n\n')]
sr = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32)/32768
total = len(x)/sr
hop = int(0.01*sr); e = np.array([np.sqrt(np.mean(x[i:i+hop]**2)) for i in range(0, len(x)-hop, hop)])
thr = max(0.008, np.percentile(e, 20)*1.8)
sil = e < thr
# speech segments
segs = []; i = 0; n = len(e)
while i < n:
    if not sil[i]:
        j = i
        while j < n and not (sil[j:j+18].all() if j+18 <= n else sil[j]): j += 1
        segs.append((i*0.01, j*0.01)); i = j
    else: i += 1
gaps = [(segs[k][1], segs[k+1][0]) for k in range(len(segs)-1)]
# choose paragraph boundaries among gaps: DP minimising mismatch with char-share
w = np.array([len(re.sub(r'\s', '', p)) for p in paras], float); w = w/w.sum()
sp_start, sp_end = segs[0][0], segs[-1][1]; span = sp_end-sp_start
target = np.cumsum(w)[:-1]*span+sp_start         # expected boundary times
G = len(gaps); P = len(paras)-1
gl = np.array([g[1]-g[0] for g in gaps]); gm = np.array([(g[0]+g[1])/2 for g in gaps])
INF = 1e18; dp = np.full((P+1, G+1), INF); bk = np.zeros((P+1, G+1), int); dp[0, :] = 0
for p in range(1, P+1):
    for g in range(p, G+1):
        cost = (gm[g-1]-target[p-1])**2 - 2.0*gl[g-1]   # prefer long pauses near the expected time
        best = np.argmin(dp[p-1, :g]); dp[p, g] = dp[p-1, best]+cost; bk[p, g] = best
g = int(np.argmin(dp[P, :])); chosen = []
for p in range(P, 0, -1):
    chosen.append(g-1); g = bk[p, g]
chosen = chosen[::-1]
starts = [sp_start]+[gaps[c][1] for c in chosen]
ends = [gaps[c][0] for c in chosen]+[sp_end]
out = []
for k in range(len(paras)):
    subs = [s for s, e2 in segs if starts[k]-0.01 <= s < ends[k]]
    # sub-phrases: merge segments separated by < 0.25s
    merged = []
    for s in subs:
        if not merged or s-prev_end > 0.25: merged.append(s)
        prev_end = [e2 for s2, e2 in segs if s2 == s][0]
    out.append(dict(start=round(starts[k], 3), end=round(ends[k], 3), subs=[round(m, 3) for m in merged], text=paras[k][:30]))
json.dump(dict(total=total, paras=out), open('timing.json', 'w'), ensure_ascii=False, indent=1)
for o in out: print(o['start'], o['end'], len(o['subs']), o['text'])
print('total', round(total, 2))
