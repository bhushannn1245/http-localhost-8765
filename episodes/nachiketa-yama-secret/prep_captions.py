"""Build caption lines (captions_lines.json) from timing.json + captions_en.json.
Words are spread over the actual SPEECH time of each paragraph (pauses skipped), so lines follow the voice."""
import sys, json, subprocess, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'engine'))
import captions
captions.MAX_CHARS = 38   # 16:9 frame is wide: keep 4-5 word lines whole
from captions import build_lines
NAMES = ['nachiketa', 'yamaraj', 'yama', 'vajashravas', 'gautama', 'auddalaki aruni', 'katha upanishad', 'brahman', 'krishna', 'arjuna',
         'bhagavad gita', 'shreya', 'preya', 'purusha', 'swami vivekananda', 'india', 'puranojas', 'om shanti', 'shanti', 'uttishthata',
         'jagrata', 'prapya', 'varan', 'nibodhata', 'self', 'yagya', 'nachiketa fire', 'brahmin']
wav = sys.argv[1]
T = json.load(open(os.path.join(HERE, 'timing.json'))); EN = json.load(open(os.path.join(HERE, 'captions_en.json')))
sr = 16000
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32)/32768
hop = 160; e = np.sqrt(np.convolve(x**2, np.ones(hop)/hop, 'valid')[::hop])
thr = max(0.008, np.percentile(e, 20)*1.8); speech = e >= thr
# close tiny holes (< 0.12 s) so words are not split by consonant gaps
from itertools import groupby
segs = []; t = 0
for v, g in groupby(speech):
    L = len(list(g)); segs.append((v, t, t+L)); t += L
sp = speech.copy()
for v, a, b in segs:
    if not v and b-a < 12: sp[a:b] = True
lines = []
for p, txt in zip(T['paras'], EN):
    a, b = int(p['start']*100), int(p['end']*100)
    m = sp[a:b]
    cum = np.cumsum(m)/max(1, m.sum())        # fraction of speech done at each 10 ms frame
    def warp(f):                               # speech fraction -> real time
        k = int(np.searchsorted(cum, f)); return p['start']+min(k, len(cum)-1)*0.01
    L = build_lines([(0.0, 1.0, txt)], NAMES)
    for ln in L:
        ln['t0'] = round(warp(ln['t0']), 3); ln['t1'] = round(max(warp(ln['t1']), ln['t0']+0.6), 3)
    lines += L
for i in range(len(lines)-1):             # no overlap
    lines[i]['t1'] = min(lines[i]['t1'], lines[i+1]['t0']-0.05)
json.dump(lines, open(os.path.join(HERE, 'captions_lines.json'), 'w'), indent=0)
print(len(lines), 'lines; longest words', max(len(l['words']) for l in lines), 'shortest', min(len(l['words']) for l in lines))
print(sum(1 for l in lines if len(l['words']) <= 2), 'lines with <=2 words')
