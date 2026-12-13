#!/usr/bin/env python3
"""Muzik original untuk edit 'Alcohol Or Cigarette' ZZ Scent.

Gelap, bass berat, 102 BPM (hentakan setiap 2 beat = 1.176 s, sama rasa dengan
video rujukan). Muzik potong mati pada CUT, senyap, lepas tu satu 'boom' pada BOOM.

Usage: music.py OUT.wav TOTAL CUT BOOM [INTRO]
  INTRO = saat pertama yang bunyi tenggelam (low-pass) sebelum beat masuk.
"""
import sys, wave
import numpy as np

SR = 44100
out, total, cut, boom = sys.argv[1], *map(float, sys.argv[2:5])
intro = float(sys.argv[5]) if len(sys.argv) > 5 else 1.5
BPM = 102.0
BEAT = 60.0 / BPM
N = int(total * SR)
rng = np.random.default_rng(7)
t_all = np.arange(N) / SR


def lowpass(x, fc):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def add(buf, sig, at):
    i = int(at * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i]


def kick(dur=0.45):
    t = np.arange(int(dur * SR)) / SR
    f = 45 + 85 * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 7.5) + 0.3 * np.exp(-t * 300) * rng.standard_normal(len(t))


def clap(dur=0.3):
    t = np.arange(int(dur * SR)) / SR
    n = rng.standard_normal(len(t))
    env = np.exp(-t * 22) + 0.6 * np.exp(-((t - 0.012) * 400) ** 2)
    return lowpass(n * env, 3500) * 0.9


def hat(dur=0.06):
    t = np.arange(int(dur * SR)) / SR
    n = rng.standard_normal(len(t))
    n = n - lowpass(n, 7000)
    return n * np.exp(-t * 90) * 0.35


def sub(freq, dur):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
    return np.tanh(1.6 * s) * np.exp(-t * 1.1) * np.minimum(1, t / 0.01)


def pad(freqs, dur):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for fr in freqs:
        for d in (-0.12, 0.0, 0.13):  # detune
            ph = rng.uniform(0, 2 * np.pi)
            s += ((t * fr * (1 + d / 100) + ph / (2 * np.pi)) % 1.0) * 2 - 1
    env = np.minimum(1, t / 0.35) * np.minimum(1, (dur - t) / 0.35)
    return lowpass(s * env, 900) / (len(freqs) * 3)


# progression Am - F - C - G (satu chord setiap bar = 4 beat)
BAR = 4 * BEAT
chords = [(110.0, 130.81, 164.81), (87.31, 110.0, 130.81), (130.81, 164.81, 196.0), (98.0, 123.47, 146.83)]
roots = [55.0, 43.65, 65.41, 49.0]

music = np.zeros(N)
drums = np.zeros(N)
# pad + sub dari 0 sampai cut
k = 0
t0 = 0.0
while t0 < cut:
    d = min(BAR, cut - t0 + 0.4)
    add(music, pad(chords[k % 4], d) * 0.55, t0)
    k += 1
    t0 += BAR

# beat masuk pada intro, hentakan setiap 2 beat
t = intro
step = 0
while t < cut - 0.05:
    add(drums, kick() * 0.95, t)
    add(music, sub(roots[int((t - intro) // BAR) % 4], 2 * BEAT) * 0.55, t)
    if step % 2 == 1:
        add(drums, clap() * 0.45, t)
    for h in range(4):  # hi-hat setiap 1/2 beat
        add(drums, hat() * (0.9 if h % 2 else 0.5), t + h * BEAT / 2)
    t += 2 * BEAT
    step += 1

mix = music + drums
# intro tenggelam (low-pass) sebelum beat masuk
if intro > 0:
    i = int(intro * SR)
    mix[:i] = lowpass(mix[:i], 700) * 0.8
    fade = int(0.08 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
# potong mati pada cut
ci = int(cut * SR)
mix[ci - 300:ci] *= np.linspace(1, 0, 300)
mix[ci:] = 0

# boom end card: sub 38 Hz + hentakan + ekor reverb
bt = np.arange(int(2.6 * SR)) / SR
fb = 38 + 70 * np.exp(-bt * 20)
b = np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(fb) / SR)) * np.exp(-bt * 1.6)
tail = lowpass(rng.standard_normal(len(bt)), 1800) * np.exp(-bt * 2.2) * 0.25
b = (b + tail) * np.minimum(1, bt / 0.004)
add(mix, b * 1.1, boom)

mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.89
st = np.stack([mix, np.roll(mix, 9) * 0.97], axis=1)  # sedikit lebar stereo
pcm = (np.clip(st, -1, 1) * 32767).astype(np.int16)
with wave.open(out, "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("music", out, total)
