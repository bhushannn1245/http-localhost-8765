"""Original background-music beds for PuranOjas (procedural, no samples, copyright-free).
python3 synth.py -> bgm_1_bhakti.wav, bgm_2_veer.wav, bgm_3_rahasya.wav (30 s loops, 44.1 kHz stereo)
"""
import numpy as np
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
import os
DUR = float(os.environ.get("BGM_DUR", "30"))
N = int(SR * DUR)
rng = np.random.default_rng(1)
SA = 138.59  # C#3 tonic


def t_arr(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.01, d=1.0, shape=3.0):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t * shape / d)
    return e


def add(buf, sig, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    s = sig[: len(buf) - i] * gain
    buf[i:i + len(s), 0] += s * np.sqrt(0.5 * (1 - pan))
    buf[i:i + len(s), 1] += s * np.sqrt(0.5 * (1 + pan))


def lp(x, f):
    return sosfilt(butter(2, f / (SR / 2), 'low', output='sos'), x)


def hp(x, f):
    return sosfilt(butter(2, f / (SR / 2), 'high', output='sos'), x)


def reverb(buf, secs=2.6, wet=0.32, damp=4500):
    n = int(SR * secs)
    ir = rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / SR * 6.9 / secs)[:, None]
    ir[:, 0] = lp(ir[:, 0], damp); ir[:, 1] = lp(ir[:, 1], damp)
    ir /= np.sqrt((ir ** 2).sum(0))
    out = np.stack([fftconvolve(buf[:, k], ir[:, k])[: len(buf)] for k in range(2)], 1)
    # loop tail: wrap reverb tail to the start so the file loops cleanly
    return buf * (1 - wet) + out * wet


# ---------------- instruments ----------------
def tanpura_pluck(f, d=3.2):
    t = t_arr(d)
    s = np.zeros_like(t)
    for h in range(1, 18):
        # jawari: upper harmonics bloom then fade
        bloom = (1 - np.exp(-t * 6)) * np.exp(-t * (0.6 + h * 0.08))
        s += np.sin(2 * np.pi * f * h * t * (1 + 0.0004 * h)) * bloom / h ** 0.9
    return s * env(len(t), 0.02, d, 2.2)


def tanpura(buf, gain, cycle=3.0, start=0.0, end=DUR):
    notes = [SA * 1.5 / 2, SA, SA, SA / 2]  # Pa(low), Sa', Sa', Sa(low)
    t = start
    k = 0
    while t < end:
        add(buf, tanpura_pluck(notes[k % 4]), t, gain, pan=-0.3 + 0.2 * (k % 2))
        t += cycle / 4
        k += 1


def flute(f0, f1, d, vib=5.2):
    t = t_arr(d)
    glide = np.clip(t / 0.18, 0, 1)
    f = f0 + (f1 - f0) * (glide * glide * (3 - 2 * glide))
    f = f * (1 + 0.006 * np.sin(2 * np.pi * vib * t) * np.clip(t / 0.4, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    breath = lp(rng.normal(0, 1, len(t)), 3000) * 0.05
    e = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25).clip(0, 1)
    return (s + breath) * e


def ks_pluck(f, d=2.0, bright=0.5):
    """Karplus-Strong string (santoor / sitar-like)."""
    n = int(SR * d); p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * (0.996 if bright > 0.4 else 0.992)
    return out * env(n, 0.002, d, 2.5)


def bell(f, d=4.0):
    t = t_arr(d)
    s = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * dec) for r, a, dec in
            ((1, 1, 0.9), (2.76, 0.5, 1.6), (5.4, 0.25, 2.8), (8.93, 0.12, 4.0)))
    return s * env(len(t), 0.001, d, 0.2)


def tabla_na(f=520):
    t = t_arr(0.6)
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.02 * t) + 0.25 * np.sin(2 * np.pi * f * 2.98 * t)
    click = hp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t * 160) * 0.22
    return (s * np.exp(-t * 9) + click) * 0.6


def tabla_ge(f=95):
    t = t_arr(0.9)
    fr = f * (1 + 0.7 * np.exp(-t * 18))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 4.5)
    return s


def big_drum(f=58, d=1.6):
    t = t_arr(d)
    fr = f * (1 + 1.6 * np.exp(-t * 30))
    s = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 2.8)
    s += lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t * 22) * 0.5
    return s


def taiko_hi(f=180):
    t = t_arr(0.5)
    fr = f * (1 + 0.8 * np.exp(-t * 40))
    return (np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 10) + hp(rng.normal(0, 1, len(t)), 1500) * np.exp(-t * 60) * 0.5)


def pad(freqs, d, bright=1200):
    t = t_arr(d)
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.004, 0, 0.0045):
            ph = 2 * np.pi * f * (1 + det) * t
            s += 2 / np.pi * np.arctan(3 * np.sin(ph))  # soft saw-ish
    s = lp(s, bright)
    e = np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.5).clip(0, 1)
    return s * e / len(freqs)


def shehnai(f0, d):
    t = t_arr(d)
    f = f0 * (1 + 0.009 * np.sin(2 * np.pi * 6 * t) * np.clip(t / 0.3, 0, 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(k * ph) / k ** 0.6 for k in range(1, 9))
    s = lp(hp(s, 300), 3800)
    e = np.minimum(1, t / 0.12) * np.minimum(1, (d - t) / 0.3).clip(0, 1)
    return s * e


def note(sw):  # swara offset (semitones) -> frequency in the middle octave
    return SA * 2 * 2 ** (sw / 12)


S, R, G, M, P, D, N_, S2 = 0, 2, 4, 6, 7, 9, 11, 12   # Yaman-ish (tivra Ma)


def finish(buf, name, lvl=-15.5):
    buf = reverb(buf)
    # gentle loop crossfade: fade first/last 1.2 s
    fade = int(SR * 1.2)
    w = np.linspace(0, 1, fade)[:, None]
    buf[:fade] *= w; buf[-fade:] *= w[::-1]
    rms = np.sqrt((buf ** 2).mean())
    buf *= 10 ** (lvl / 20) / max(rms, 1e-9)
    buf = np.tanh(buf * 1.1) / 1.1
    from scipy.io import wavfile
    wavfile.write(name, SR, (buf * 32767).clip(-32767, 32767).astype(np.int16))
    print(name, 'peak', round(float(np.abs(buf).max()), 3))


# ---------------- 1. Bhakti: tanpura + bansuri + soft tabla ----------------
def track1():
    b = np.zeros((N, 2))
    tanpura(b, 0.22)
    add(b, pad([SA, SA * 1.5], DUR, 700), 0, 0.10)
    phrase = [(G, 1.5), (R, 0.75), (S, 1.5), (N_ - 12, 0.75), (D - 12, 1.5), (N_ - 12, 0.75), (R, 0.75), (G, 2.0),
              (P, 1.0), (M, 0.75), (G, 0.75), (R, 1.0), (G, 2.25), (R, 0.75), (S, 2.5)]
    t = 2.0; prev = phrase[0][0]
    while t < DUR - 14:
        for sw, d in phrase:
            add(b, flute(note(prev) * 2, note(sw) * 2, d * 1.05), t, 0.16, pan=0.15)
            prev = sw; t += d
        t += 1.0
    beat = 0.5  # keherwa (8 beats): Dha Ge Na Ti Na Ka Dhi Na
    pat = ['dg', 'g', 'n', 't', 'n', 'k', 'dg', 'n']
    tt = 4.0
    while tt < DUR - 1:
        for k, p in enumerate(pat):
            when = tt + k * beat
            if 'g' in p: add(b, tabla_ge(), when, 0.20, -0.2)
            if p in ('n', 'dg'): add(b, tabla_na(), when, 0.10, 0.2)
            if p in ('t', 'k'): add(b, tabla_na(760), when, 0.06, 0.25)
        tt += 8 * beat
    for when in (0.2, 15.2):
        add(b, bell(note(S2) * 2), when, 0.10, 0.4)
    finish(b, 'bgm_1_bhakti.wav')


# ---------------- 2. Veer: heroic drums + shehnai + drone (power / battle) ----------------
def track2():
    b = np.zeros((N, 2))
    add(b, pad([SA / 2, SA * 0.75, SA], DUR, 900), 0, 0.22)
    tanpura(b, 0.12, cycle=2.4)
    bpm_beat = 60 / 92
    tt = 1.0; bar = 0
    while tt < DUR - 1.5:
        for k in range(8):
            when = tt + k * bpm_beat / 2
            if k in (0, 3, 6): add(b, big_drum(), when, 0.55 if k == 0 else 0.4, -0.1)
            if k in (2, 5, 7): add(b, taiko_hi(), when, 0.18 + 0.08 * (bar % 2), 0.25)
            if bar % 4 == 3 and k >= 4: add(b, taiko_hi(240), when + bpm_beat / 4, 0.14, -0.3)
        tt += 4 * bpm_beat; bar += 1
    mel = [(P, 1.4), (D, 0.7), (S2, 2.1), (N_, 0.7), (D, 0.7), (P, 1.4), (G, 0.7), (P, 2.8)]
    t = 6.2
    while t < DUR - 12:
        for sw, d in mel:
            add(b, shehnai(note(sw), d * 1.05), t, 0.10, 0.1)
            t += d
        t += 1.6
    for when in np.arange(1.0, DUR - 2, 4 * bpm_beat * 4):
        add(b, bell(note(S) * 2, 5), when, 0.08, -0.4)
    finish(b, 'bgm_2_veer.wav', lvl=-14.5)


# ---------------- 3. Rahasya: mystic temple (santoor plucks, bells, deep drone) ----------------
def track3():
    b = np.zeros((N, 2))
    add(b, pad([SA / 2, SA / 2 * 1.5], DUR, 500), 0, 0.30)
    seq = [S, G, P, S2, P, G, R, S, N_ - 12, R, G, M, P, M, G, R]   # rising/falling santoor arpeggio
    t = 0.6; k = 0
    while t < DUR - 1.5:
        sw = seq[k % len(seq)]
        add(b, ks_pluck(note(sw) * 2, 1.8), t, 0.16, pan=np.sin(k * 0.7) * 0.5)
        if k % 8 == 0: add(b, ks_pluck(note(sw), 2.4), t, 0.10, -0.2)
        t += 0.36 if (k % 4) != 3 else 0.72
        k += 1
    for when in np.arange(0.4, DUR - 3, 7.5):
        add(b, bell(note(S2) * 1.5, 6), when, 0.12, 0.5)
        add(b, bell(note(P) * 2, 6), when + 3.75, 0.08, -0.5)
    swell = lp(rng.normal(0, 1, N), 400) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(N) / SR / 7.5)) * 0.06
    b[:, 0] += swell; b[:, 1] += swell[::-1]
    finish(b, 'bgm_3_rahasya.wav', lvl=-17)


if __name__ == '__main__':
    import sys
    which = sys.argv[1:] or ['1', '2', '3']
    if '1' in which: track1()
    if '2' in which: track2()
    if '3' in which: track3()
