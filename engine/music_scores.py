"""PuranOjas background scores with real-instrument sounds (FluidR3 GM soundfont via fluidsynth).
Original compositions - no samples or downloaded music, so no copyright claims. No ElevenLabs.

python3 compose.py [seconds] -> score_bhakti.wav, score_veer.wav, score_rahasya.wav
"""
import os, sys, subprocess
import numpy as np
import mido
from scipy.io import wavfile

SF2 = '/usr/share/sounds/sf2/FluidR3_GM.sf2'
SR = 44100
TPB = 480
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 96.0
D = 62  # D4 tonic


class Score:
    def __init__(self, bpm):
        self.bpm = bpm; self.ev = []; self.prog = {}
        self.beats = DUR * bpm / 60

    def inst(self, ch, program, vol=100, pan=64, rev=70, cho=20):
        self.prog[ch] = (program, vol, pan, rev, cho)

    def n(self, ch, pitch, beat, dur, vel=80):
        if beat >= self.beats or pitch < 0:
            return
        self.ev.append((beat, 1, ch, pitch, vel))
        self.ev.append((min(beat + dur, self.beats), 0, ch, pitch, 0))

    def chord(self, ch, pitches, beat, dur, vel=70):
        for p in pitches:
            self.n(ch, p, beat, dur, vel)

    def save(self, path):
        mid = mido.MidiFile(ticks_per_beat=TPB); tr = mido.MidiTrack(); mid.tracks.append(tr)
        tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(self.bpm)))
        for ch, (pg, vol, pan, rev, cho) in self.prog.items():
            if ch != 9:
                tr.append(mido.Message('program_change', channel=ch, program=pg, time=0))
            for cc, v in ((7, vol), (10, pan), (91, rev), (93, cho)):
                tr.append(mido.Message('control_change', channel=ch, control=cc, value=v, time=0))
        last = 0
        for beat, on, ch, p, v in sorted(self.ev, key=lambda e: (e[0], e[1])):
            tk = int(round(beat * TPB))
            tr.append(mido.Message('note_on' if on else 'note_off', channel=ch, note=p, velocity=v, time=tk - last))
            last = tk
        mid.save(path)


def render(score, name, lufs_gain=1.0):
    mid = name.replace('.wav', '.mid'); raw = name.replace('.wav', '_raw.wav')
    score.save(mid)
    subprocess.run(['fluidsynth', '-ni', '-g', '0.55', '-r', str(SR), '-R', '1', '-C', '1', '-F', raw, SF2, mid],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sr, a = wavfile.read(raw); a = a.astype(np.float32) / 32767
    n = int(DUR * SR); a = a[:n] if len(a) >= n else np.pad(a, ((0, n - len(a)), (0, 0)))
    f = int(SR * 1.0); w = np.linspace(0, 1, f)[:, None]
    a[:f] *= w; a[-f:] *= w[::-1]
    rms = np.sqrt((a ** 2).mean()); a *= (10 ** (-16 / 20)) / max(rms, 1e-9) * lufs_gain
    a = np.tanh(a * 1.05) / 1.05
    wavfile.write(name, SR, (a * 32767).clip(-32767, 32767).astype(np.int16))
    os.remove(raw)
    print(name, round(float(np.abs(a).max()), 3))


# GM programs
SITAR, FLUTE, SHAKU, PANFL = 104, 73, 77, 75
STR1, STR2, TREM, PIZZ, CELLO = 48, 49, 44, 45, 42
CHOIR, OOHS, HARP, TIMP, TAIKO = 52, 53, 46, 47, 116
HORN, BRASS, TUBBELL, DULC, WARMPAD, SWEEP = 60, 61, 14, 15, 89, 95
# GM drum keys
CONGA_HI, CONGA_LO, BONGO_HI, TAMB, SHAKER, TRI_OPEN, TRI_MUTE, CRASH, BASS_DRUM = 62, 64, 60, 54, 70, 81, 80, 49, 35


def bhakti():
    """Devotional, warm and pleasant: harp + strings + bansuri-like flute + sitar + soft hand drums."""
    s = Score(78)
    s.inst(0, HARP, 92, 50); s.inst(1, STR2, 78, 64, 90); s.inst(2, SHAKU, 96, 72, 80); s.inst(3, SITAR, 84, 40, 70)
    s.inst(4, OOHS, 60, 64, 100); s.inst(5, TUBBELL, 60, 90, 100); s.inst(6, WARMPAD, 58, 64, 90); s.inst(9, 0, 80, 64, 50)
    # D major pentatonic (Bhupali): D E F# A B
    prog = [[D - 12, D - 5, D + 4], [D - 14 + 7 - 7, D - 7, D + 2], [D - 12, D - 3, D + 4], [D - 10, D - 5, D + 2]]  # D, G/D-ish, D(add6), Em7-ish
    chords = [(38, [50, 57, 62, 66]), (43, [50, 55, 59, 62]), (45, [49, 52, 57, 61]), (38, [50, 57, 62, 66]),
              (47, [50, 54, 59, 62]), (43, [50, 55, 59, 62]), (45, [49, 52, 57, 64]), (38, [50, 57, 62, 66])]
    bar = 0; b = 0.0
    while b < s.beats:
        root, ch = chords[bar % 8]
        s.n(6, root, b, 4, 50); s.chord(1, ch, b, 4, 52 + (8 if bar >= 8 else 0))
        arp = [ch[0], ch[1], ch[2], ch[3], ch[2] + 12, ch[3], ch[2], ch[1]]
        for k, p in enumerate(arp):
            s.n(0, p + 12, b + k * 0.5, 1.2, 62 + (6 if k == 0 else 0))
        if bar >= 4:  # soft hand drums: dha . na dhin | dha . na tin
            for off, key, v in ((0, CONGA_LO, 58), (1, CONGA_HI, 42), (1.5, BONGO_HI, 34), (2, CONGA_LO, 50), (3, CONGA_HI, 40), (3.5, BONGO_HI, 30)):
                s.n(9, key, b + off, 0.3, v)
            for k in range(8): s.n(9, SHAKER, b + k * 0.5, 0.2, 22 + (8 if k % 2 == 0 else 0))
        if bar % 8 == 0: s.n(5, 74, b, 4, 52); s.n(9, TRI_OPEN, b, 2, 40)
        if bar >= 8 and bar % 2 == 0: s.chord(4, [62, 66, 69], b, 8, 40)
        bar += 1; b += 4
    # flute melody (Bhupali phrases with long notes), from bar 2, repeating with variation
    mel = [(74, 1.5), (76, 0.5), (78, 2), (76, 1), (74, 1), (71, 2), (69, 2),
           (71, 1), (74, 1), (76, 2), (78, 1), (81, 1), (78, 4),
           (81, 1.5), (83, 0.5), (81, 1), (78, 1), (76, 2), (74, 2),
           (71, 1), (69, 1), (71, 1), (74, 1), (74, 4)]
    b = 8.0; rep = 0
    while b < s.beats - 6:
        for p, d in mel:
            s.n(2, p + (0 if rep % 2 == 0 else -12 + 12), b, d * 0.98, 78)
            b += d
        # sitar answer phrase
        for p, d in ((62, 0.5), (64, 0.5), (66, 1), (69, 1), (66, 0.5), (64, 0.5), (62, 2)):
            s.n(3, p, b, d, 76); b += d
        b += 2; rep += 1
    render(s, 'score_bhakti.wav')


def veer():
    """Heroic, cinematic: taiko + timpani, string ostinato, horns, choir, sitar riff."""
    s = Score(96)
    s.inst(0, STR1, 96, 54, 60); s.inst(1, CELLO, 92, 70, 60); s.inst(2, HORN, 88, 60, 80); s.inst(3, CHOIR, 70, 64, 100)
    s.inst(4, TIMP, 100, 64, 60); s.inst(5, TAIKO, 110, 64, 60); s.inst(6, SITAR, 82, 34, 60); s.inst(7, BRASS, 70, 80, 70)
    s.inst(9, 0, 80, 64, 40)
    # D minor: i - VI - VII - i  (Dm - Bb - C - Dm), with a v (Am) turnaround
    roots = [38, 34, 36, 38, 38, 34, 36, 33]
    triads = [[50, 53, 57], [46, 50, 53], [48, 52, 55], [50, 53, 57], [50, 53, 57], [46, 50, 53], [48, 52, 55], [45, 49, 52]]
    bar = 0; b = 0.0
    while b < s.beats:
        i = bar % 8; r = roots[i]; tri = triads[i]; sect = bar // 8
        # string ostinato in 8ths
        pat = [0, 0, 12, 0, 7, 0, 12, 10] if i % 2 == 0 else [0, 0, 12, 0, 5, 7, 12, 7]
        for k, o in enumerate(pat):
            s.n(0, r + 24 + o, b + k * 0.5, 0.45, 70 + (12 if k in (0, 4) else 0))
        s.n(1, r + 12, b, 4, 72)
        # drums: taiko pulse + timpani on 1 and 3
        for off, v in ((0, 100), (1.5, 70), (2, 90), (3, 60), (3.5, 74)):
            s.n(5, 45, b + off, 0.5, v)
        s.n(4, r + 12, b, 1, 90); s.n(4, r + 12, b + 2, 1, 70)
        if i == 7:
            for k in range(8): s.n(5, 48, b + k * 0.5, 0.3, 60 + k * 6)
        if i == 0: s.n(9, CRASH, b, 4, 58 if sect else 40)
        if sect >= 1: s.chord(3, [p + 12 for p in tri], b, 4, 46)
        if sect >= 2 and i % 2 == 0: s.chord(7, tri, b, 2, 50)
        bar += 1; b += 4
    # horn theme (heroic, rising): plays from bar 4 onward
    theme = [(62, 1.5), (69, 0.5), (69, 2), (70, 1), (69, 1), (67, 2), (65, 1.5), (67, 0.5), (69, 4),
             (62, 1.5), (69, 0.5), (72, 2), (70, 1), (69, 1), (67, 2), (65, 1), (64, 1), (62, 4)]
    b = 16.0
    while b < s.beats - 8:
        for p, d in theme:
            s.n(2, p, b, d * 0.96, 86); b += d
        for p, d in ((74, 0.25), (72, 0.25), (70, 0.25), (69, 0.25), (67, 0.5), (69, 0.5), (62, 2)):
            s.n(6, p, b, d, 80); b += d
        b += 4
    render(s, 'score_veer.wav', 0.95)


def rahasya():
    """Mystic: dulcimer (santoor-like) arpeggios, low drone, choir swells, bells, slow heartbeat drum."""
    s = Score(72)
    s.inst(0, DULC, 88, 50, 100); s.inst(1, STR2, 70, 64, 100); s.inst(2, OOHS, 64, 64, 110); s.inst(3, TUBBELL, 58, 90, 110)
    s.inst(4, TAIKO, 84, 64, 80); s.inst(5, SITAR, 80, 36, 90); s.inst(6, SWEEP, 52, 64, 100); s.inst(9, 0, 70, 64, 80)
    # D phrygian-ish (Bhairavi colour): D Eb F G A Bb C
    seqs = [[62, 63, 65, 69, 70, 69, 65, 63], [62, 65, 67, 70, 72, 70, 67, 65], [60, 63, 67, 70, 72, 70, 67, 63], [62, 63, 65, 69, 74, 69, 65, 63]]
    pads = [[38, 50, 57], [39, 51, 58], [36, 48, 55], [38, 50, 57]]
    bar = 0; b = 0.0
    while b < s.beats:
        i = bar % 4
        s.chord(1, pads[i], b, 4, 50); s.n(6, pads[i][0] + 12, b, 4, 40)
        for k, p in enumerate(seqs[i]):
            s.n(0, p + 12, b + k * 0.5, 0.9, 56 + (10 if k == 0 else 0))
        s.n(4, 41, b, 0.6, 62); s.n(4, 41, b + 0.5, 0.5, 40)   # heartbeat
        if bar % 4 == 0: s.n(3, 74, b, 6, 44); s.n(9, TRI_OPEN, b + 2, 2, 26)
        if bar % 8 == 4: s.chord(2, [62, 65, 69], b, 8, 46)
        if bar % 8 == 6:  # sitar meend-ish phrase
            for p, d in ((69, 1), (70, 0.5), (69, 0.5), (65, 1), (63, 0.5), (62, 2.5)):
                s.n(5, p, b, d, 72); b += d
            b -= 6
        bar += 1; b += 4
    render(s, 'score_rahasya.wav', 0.9)


if __name__ == '__main__':
    os.makedirs('scores', exist_ok=True); os.chdir('scores')
    for f in (bhakti, veer, rahasya):
        f()
