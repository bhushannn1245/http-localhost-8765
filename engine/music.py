"""Background music by mood (user rule 2026-12-12): every Short and long video gets a music bed
under the voice, changing with the story. Beds are original procedural music (engine/music_beds.py),
so there are no copyright claims.

Moods:  'r' Rahasya - mystic (hooks, secrets, curses, night, questions)
        'v' Veer    - heroic drums + shehnai (power, battle, flight, growth, divine weapons)
        'b' Bhakti  - tanpura + bansuri + soft tabla (devotion, lessons, blessings, endings)

Use:
    python3 engine/music.py timing.json r,r,v,v,v,b,r,v,v,v,b,b music.wav
      (one mood letter per paragraph in timing.json; consecutive equal moods merge; 1.5 s crossfades)
Then mix (voice unchanged):
    ffmpeg -i video.mp4 -i voice.wav -i sfx.wav -i music.wav -filter_complex
      "[1:a]volume=2.5dB,asplit=2[v][vk];[2:a]volume=0.42[s];[3:a]volume=0.22[m];
       [m][vk]sidechaincompress=threshold=0.04:ratio=5:attack=25:release=450[md];
       [v][s][md]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]"
      -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k out.mp4
Music sits ~10 dB under the voice and ducks further while Viraj speaks. Long videos: same, 0.20 level.
"""
import os, sys, json, subprocess
import numpy as np
from scipy.io import wavfile

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
FILES = {'b': 'bgm_1_bhakti.wav', 'v': 'bgm_2_veer.wav', 'r': 'bgm_3_rahasya.wav'}
GAIN = {'b': 1.0, 'v': 0.8, 'r': 1.15}


def make_beds(dur, outdir):
    os.makedirs(outdir, exist_ok=True)
    env = dict(os.environ, BGM_DUR=str(int(dur) + 4))
    subprocess.run([sys.executable, os.path.join(HERE, 'music_beds.py')], cwd=outdir, env=env, check=True)


def build(timing_path, moods, out='music.wav', workdir='bgm'):
    T = json.load(open(timing_path)); P = [p['start'] for p in T['paras']]; TOT = T['total']
    assert len(moods) == len(P), f'{len(moods)} moods for {len(P)} paragraphs'
    if not all(os.path.exists(os.path.join(workdir, f)) for f in FILES.values()):
        make_beds(TOT, workdir)
    beds = {k: wavfile.read(os.path.join(workdir, f))[1].astype(np.float32) / 32767 for k, f in FILES.items()}
    n = int((TOT + 0.5) * SR); t = np.arange(n) / SR; outb = np.zeros((n, 2), np.float32)
    segs = []
    for i, m in enumerate(moods):
        st = P[i]; en = P[i + 1] if i + 1 < len(P) else TOT + 0.5
        if segs and segs[-1][0] == m: segs[-1][2] = en
        else: segs.append([m, st, en])
    X = 1.5
    for m, st, en in segs:
        g = np.clip((t - (st - X / 2)) / X, 0, 1) * np.clip(((en + X / 2) - t) / X, 0, 1)
        if st <= 0.05: g = np.clip(t / 0.6, 0, 1) * np.clip(((en + X / 2) - t) / X, 0, 1)
        b = beds[m]
        if len(b) < n: b = np.tile(b, (n // len(b) + 1, 1))
        outb += b[:n] * g[:, None] * GAIN[m]
    outb *= np.clip((TOT + 0.5 - t) / 1.5, 0, 1)[:, None]
    wavfile.write(out, SR, (outb * 32767).clip(-32767, 32767).astype(np.int16))
    return segs


if __name__ == '__main__':
    print(build(sys.argv[1], sys.argv[2].split(','), sys.argv[3] if len(sys.argv) > 3 else 'music.wav'))
