"""Aligner for long voice-overs (10+ min, 30-60 paragraphs). Same idea as align.py (silence gaps, no ASR),
but each paragraph is scored on its OWN duration vs its character count, so drift cannot accumulate,
and long pauses are strongly preferred as paragraph boundaries.
Usage: python3 align_long.py voice.wav  (reads script.txt, writes timing.json in the cwd)"""
import sys, json, subprocess, re
import numpy as np

wav = sys.argv[1]
paras = [p.strip() for p in open('script.txt').read().strip().split('\n\n')]
sr = 16000
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32)/32768
total = len(x)/sr
hop = int(0.01*sr)
e = np.sqrt(np.convolve(x**2, np.ones(hop)/hop, 'valid')[::hop])
thr = max(0.008, np.percentile(e, 20)*1.8)
sil = e < thr
segs = []; i = 0; n = len(e)
while i < n:
    if not sil[i]:
        j = i
        while j < n and not (sil[j:j+18].all() if j+18 <= n else sil[j]): j += 1
        segs.append((i*0.01, j*0.01)); i = j
    else: i += 1
gaps = [(segs[k][1], segs[k+1][0]) for k in range(len(segs)-1)]
chars = np.array([len(re.sub(r'[\s.,!?।]', '', p)) for p in paras], float)
sp_start, sp_end = segs[0][0], segs[-1][1]
# speaking rate (chars/s of speech, pauses inside paragraphs included)
P = len(paras); G = len(gaps)
pause_guess = 0.65*(P-1)
rate = chars.sum()/(sp_end-sp_start-pause_guess)
bounds = [sp_start]+[g[1] for g in gaps]          # possible paragraph start times
ends = [g[0] for g in gaps]+[sp_end]              # matching end times (end of paragraph before boundary)
glen = np.array([g[1]-g[0] for g in gaps]+[1.0])
INF = 1e18
# dp[p][j]: paragraphs 0..p-1 placed, paragraph p-1 ends at ends[j-1] (j = number of gaps consumed + 1)
dp = np.full((P+1, G+2), INF); bk = np.zeros((P+1, G+2), int)
dp[0][0] = 0.0
for p in range(1, P+1):
    exp = chars[p-1]/rate
    for j in range(p, G+2):          # paragraph p-1 ends at ends[j-1]
        if p == P and j != G+1: continue
        if p < P and j == G+1: continue
        best = INF; arg = 0
        endt = ends[j-1]
        for i0 in range(max(p-1, 0), j):      # starts at bounds[i0]
            if dp[p-1][i0] >= INF: continue
            if p == 1 and i0 != 0: continue
            dur = endt-bounds[i0]
            if dur <= 0.5: continue
            z = (dur-exp)/(0.12*exp+0.6)
            cost = dp[p-1][i0]+z*z
            if cost < best: best, arg = cost, i0
        if best < INF:
            gl = glen[j-1] if j-1 < G else 1.0
            dp[p][j] = best-(6.0*min(gl, 1.2) if p < P else 0)
            bk[p][j] = arg
j = G+1; chosen = []
for p in range(P, 0, -1):
    i0 = bk[p][j]; chosen.append((bounds[i0], ends[j-1])); j = i0
chosen = chosen[::-1]
out = []
for k, (st, en) in enumerate(chosen):
    subs = [s for s, e2 in segs if st-0.01 <= s < en]
    merged = []; prev_end = -9
    for s in subs:
        if not merged or s-prev_end > 0.25: merged.append(s)
        prev_end = [e2 for s2, e2 in segs if s2 == s][0]
    out.append(dict(start=round(st, 3), end=round(en, 3), subs=[round(m, 3) for m in merged], text=paras[k][:30]))
json.dump(dict(total=total, paras=out), open('timing.json', 'w'), ensure_ascii=False, indent=1)
for k, o in enumerate(out):
    d = o['end']-o['start']
    print(k, o['start'], o['end'], len(o['subs']), round(chars[k]/d, 1), o['text'])
print('total', round(total, 2), 'rate', round(rate, 2))
