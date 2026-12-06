#!/usr/bin/env python3
"""Muzik latar tenang (original, dijana sendiri, bebas hak cipta) untuk video ZZ Scent.
Pad lembut + arpeggio electric piano + bass, 72 BPM, progression Fmaj7-Em7-Dm7-Cmaj9.

Usage: music.py OUT.wav DURATION_SECONDS
"""
import sys, wave
import numpy as np

OUT, DUR = sys.argv[1], float(sys.argv[2])
SR = 48000
BPM = 72
BEAT = 60 / BPM
BAR = 4 * BEAT
N = int(DUR * SR) + SR * 4
rng = np.random.default_rng(7)

L = np.zeros(N)
R = np.zeros(N)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


CHORDS = [  # (bass, pad notes)
    (41, [53, 57, 60, 64]),      # Fmaj7
    (40, [52, 55, 59, 62]),      # Em7
    (38, [50, 53, 57, 60]),      # Dm7
    (36, [48, 52, 55, 59, 62]),  # Cmaj9
]


def add(sig, start, gl, gr):
    i = int(start * SR)
    j = min(N, i + len(sig))
    if i >= N:
        return
    L[i:j] += sig[: j - i] * gl
    R[i:j] += sig[: j - i] * gr


def pad_note(f, length, detune):
    t = np.arange(int((length + 2.0) * SR)) / SR
    s = np.zeros_like(t)
    for h in range(1, 7):
        s += np.sin(2 * np.pi * f * h * 2 ** (detune / 1200) * t + rng.uniform(0, 6.28)) / h ** 1.8
    env = np.minimum(1, t / 1.4) * np.where(t < length, 1, np.exp(-(t - length) / 0.8))
    lfo = 1 + 0.08 * np.sin(2 * np.pi * 0.2 * t + rng.uniform(0, 6.28))
    return s * env * lfo


def ep_note(f, vel):
    t = np.arange(int(3.0 * SR)) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t / 1.1)
         + 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.45)
         + 0.06 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t / 0.2))
    s *= np.minimum(1, t / 0.006)
    return s * vel


def bass_note(f, length):
    t = np.arange(int((length + 1.0) * SR)) / SR
    s = np.sin(2 * np.pi * f * t) + 0.15 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / 0.08) * np.where(t < length, np.exp(-t / 4), np.exp(-length / 4) * np.exp(-(t - length) / 0.3))
    return s * env


nbars = int(np.ceil(DUR / BAR)) + 1
ARP = [0, 2, 3, 1, 2, 3, 1, 2]
for b in range(nbars):
    t0 = b * BAR
    last = t0 + BAR >= DUR - 1.0
    bass, notes = CHORDS[3] if last else CHORDS[b % 4]
    plen = BAR * (2 if last else 1)
    for k, m in enumerate(notes):
        add(pad_note(hz(m), plen, -5), t0, 0.040, 0.025)
        add(pad_note(hz(m), plen, +5), t0, 0.025, 0.040)
    if b >= 1:
        add(bass_note(hz(bass), plen), t0, 0.10, 0.10)
    # arpeggio: masuk lepas 2 bar, lebih jarang di awal & akhir
    if 2 <= b and not last:
        step = 2 if (b < 6 or b % 8 == 7) else 1
        for e in range(0, 8, step):
            m = notes[ARP[e] % len(notes)] + 12
            vel = 0.22 * (1.0 if e % 2 == 0 else 0.7) * rng.uniform(0.85, 1.05)
            pan = 0.35 + 0.3 * (e % 2)
            tt = t0 + e * BEAT / 2 + rng.uniform(0, 0.012)
            add(ep_note(hz(m), vel), tt, 1 - pan, pan)
        # nota melodi lembut setiap 2 bar
        if b % 2 == 0:
            add(ep_note(hz(notes[-1] + 24), 0.10), t0 + BEAT * 2.5, 0.5, 0.5)
    if last:
        for e, m in enumerate([60, 64, 67, 71, 74]):
            add(ep_note(hz(m + 12), 0.14), t0 + e * BEAT / 2, 0.5, 0.5)
        break

# reverb: impuls eksponen (stereo)
irl = int(2.8 * SR)
ti = np.arange(irl) / SR
ir_l = rng.standard_normal(irl) * np.exp(-ti / 0.7)
ir_r = rng.standard_normal(irl) * np.exp(-ti / 0.7)
for ir in (ir_l, ir_r):
    ir[: int(0.02 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))


def conv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[: len(x)]


wl = conv(L, ir_l)
wr = conv(R, ir_r)
L2 = L * 0.75 + wl * 0.35
R2 = R * 0.75 + wr * 0.35

n_out = int(DUR * SR)
out = np.stack([L2[:n_out], R2[:n_out]], 1)
t = np.arange(n_out) / SR
fade = np.minimum(1, t / 1.5) * np.minimum(1, np.maximum(0, (DUR - t) / 3.0))
out *= fade[:, None]
out /= np.max(np.abs(out)) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print(f"{OUT}: {DUR:.2f}s")
