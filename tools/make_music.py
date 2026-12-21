"""Generate an original royalty-free background track (upbeat, curious mood).
Usage: python3 make_music.py out.wav seconds [seed]"""
import sys, wave
import numpy as np

SR = 44100
out, dur = sys.argv[1], float(sys.argv[2])
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
rng = np.random.default_rng(seed)

bpm = [96, 100, 104, 108][seed % 4]
beat = 60 / bpm
n = int(SR * dur)
t = np.arange(n) / SR
mix = np.zeros(n)

def midi(m):
    return 440 * 2 ** ((m - 69) / 12)

progs = [
    [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]],   # Am F C G
    [[48, 52, 55], [55, 59, 62], [57, 60, 64], [53, 57, 60]],   # C G Am F
    [[50, 53, 57], [55, 59, 62], [48, 52, 55], [57, 60, 64]],   # Dm G C Am
]
prog = progs[seed % len(progs)]
bar = beat * 4

def env(length, a=0.01, r=0.3):
    L = int(length * SR)
    e = np.ones(L)
    ai = max(1, int(a * SR)); e[:ai] = np.linspace(0, 1, ai)
    e *= np.exp(-np.linspace(0, length / r, L))
    return e

def add(sig, start):
    s = int(start * SR)
    if s >= n: return
    e = min(n, s + len(sig))
    mix[s:e] += sig[: e - s]

# pad
for b in range(int(dur / bar) + 1):
    chord = prog[b % 4]
    L = int(bar * SR); tt = np.arange(L) / SR
    pad = sum(np.sin(2 * np.pi * midi(m) * tt) + 0.3 * np.sin(2 * np.pi * midi(m) * 2.003 * tt) for m in chord)
    fade = np.minimum(1, np.minimum(tt / 0.3, (bar - tt) / 0.3))
    add(0.045 * pad * fade, b * bar)
    # bass
    for q in range(4):
        L2 = beat * 0.9; tt2 = np.arange(int(L2 * SR)) / SR
        add(0.16 * np.sin(2 * np.pi * midi(chord[0] - 12) * tt2) * env(L2, 0.005, 0.35), b * bar + q * beat)
    # arpeggio (8th notes)
    for k in range(8):
        m = chord[[0, 1, 2, 1, 0, 2, 1, 2][k]] + 12
        L3 = beat * 0.5; tt3 = np.arange(int(L3 * SR)) / SR
        tone = np.sin(2 * np.pi * midi(m) * tt3) + 0.25 * np.sin(4 * np.pi * midi(m) * tt3)
        add(0.06 * tone * env(L3, 0.003, 0.12), b * bar + k * beat / 2)

# drums
for i in range(int(dur / beat) + 1):
    st = i * beat
    L = 0.25; tt = np.arange(int(L * SR)) / SR
    kick = np.sin(2 * np.pi * (50 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
    if i % 2 == 0: add(0.35 * kick, st)
    if i % 2 == 1:
        sn = rng.standard_normal(int(0.15 * SR)) * np.exp(-np.arange(int(0.15 * SR)) / SR * 25)
        add(0.08 * sn, st)
    for h in (0, 0.5):
        hh = rng.standard_normal(int(0.04 * SR)); hh = np.diff(hh, prepend=0) * np.exp(-np.arange(len(hh)) / SR * 90)
        add(0.03 * hh, st + h * beat)

# fades + normalize
f = int(1.0 * SR)
mix[:int(0.3 * SR)] *= np.linspace(0, 1, int(0.3 * SR))
mix[-f:] *= np.linspace(1, 0, f)
mix = mix / (np.abs(mix).max() + 1e-9) * 0.7
data = (mix * 32767).astype(np.int16)
st = np.stack([data, data], 1)
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
