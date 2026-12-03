#!/usr/bin/env python3
"""Cama musical para el video de fondo (96 bpm = grilla de build.py, La menor): pad + arpegio + bajo + pulso suave. Uso: music.py <segundos> <salida.wav>"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile

SR = 48000
DUR = float(sys.argv[1])
OUT = sys.argv[2]
BPM = 96
B = 60 / BPM
N = int(SR * (DUR + 3))
L, R = np.zeros(N), np.zeros(N)
rng = np.random.default_rng(7)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)
lp = lambda x, f: sosfilt(butter(2, f, "low", fs=SR, output="sos"), x)

# acordes (midi) por compás: Am9, Fmaj7, Cmaj7, G6
CH = [[57, 60, 64, 67, 71], [53, 57, 60, 64, 67], [48, 55, 59, 64, 67], [55, 59, 62, 64, 71]]


def add(sig, t, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    sig = sig[: N - i]
    L[i : i + len(sig)] += sig * (1 - max(pan, 0))
    R[i : i + len(sig)] += sig * (1 + min(pan, 0))


def pad(notes, n):
    t = np.arange(n) / SR
    s = np.zeros(n)
    for k, m in enumerate(notes):
        for det in (-0.12, 0.12):
            s += np.sin(2 * np.pi * hz(m) * (1 + det / 100) * t + k)
    a = np.minimum(t / 1.2, 1) * np.minimum((t[-1] - t) / 1.5, 1)
    return lp(s * a, 1800) * 0.05


def pluck(m, d=0.9):
    n = int(d * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * hz(m) * t) + 0.3 * np.sin(2 * np.pi * hz(m) * 2 * t)
    return s * np.exp(-t / 0.28) * np.minimum(t / 0.004, 1) * 0.09


bars = int(DUR / (4 * B)) + 2
for bar in range(bars):
    ch = CH[bar % 4]
    t0 = bar * 4 * B
    add(pad(ch, int(4 * B * SR)), t0)
    # bajo
    n = int(2 * B * SR)
    t = np.arange(n) / SR
    add(np.sin(2 * np.pi * hz(ch[0] - 12) * t) * np.exp(-t / 1.2) * 0.16, t0)
    # arpegio en corcheas, con silencios para que respire
    pat = [0, 2, 3, 4, 3, 2, 1, 2]
    for j, p in enumerate(pat):
        if bar % 2 == 1 and j % 2 == 1:
            continue
        add(pluck(ch[p] + 12), t0 + j * B / 2, pan=(-0.3 if j % 2 else 0.3))

# pulso suave: bombo en cada beat y charles en contratiempo (entra desde el compás 1)
def kick():
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.2) * 0.22


def hat():
    n = int(0.06 * SR)
    s = sosfilt(butter(2, 7000, "high", fs=SR, output="sos"), rng.standard_normal(n))
    return s * np.exp(-np.arange(n) / (0.012 * SR)) * 0.025


for k in range(4, int(DUR / B) + 1):
    add(kick(), k * B)
    add(hat(), k * B + B / 2, pan=0.2)

# reverb simple
n = int(1.8 * SR)
ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.5 * SR))
for ch_ in (L, R):
    wet = fftconvolve(ch_, ir)[: len(ch_)] * 0.04
    ch_ += wet

out = np.stack([L, R], 1)[: int(SR * DUR)]
fade = np.minimum(np.arange(len(out)) / (0.3 * SR), 1) * np.minimum((len(out) - np.arange(len(out))) / (1.2 * SR), 1)  # fundidos cortos: el video corre en loop
out = out * fade[:, None]
out = out / np.abs(out).max() * 0.7
wavfile.write(OUT, SR, (out * 32767).astype(np.int16))
print("ok", DUR, OUT)
