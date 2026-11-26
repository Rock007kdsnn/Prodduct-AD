#!/usr/bin/env python3
"""VELOROSSI original cinematic score + SFX (procedural, royalty-free)."""
import numpy as np
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
import os

SR = 48000
OUT = "/workspace/velorossi/audio"
os.makedirs(OUT, exist_ok=True)

def env(t, a, r, sus=1.0):
    e = np.ones_like(t) * sus
    at = t < a
    e[at] = t[at] / a
    rt = t > (t[-1] - r)
    e[rt] = np.clip((t[-1] - t[rt]) / r, 0, 1) * sus
    return e

def lowpass(x, fc, order=4):
    sos = butter(order, fc / (SR / 2), btype="low", output="sos")
    return sosfilt(sos, x)

def highpass(x, fc, order=4):
    sos = butter(order, fc / (SR / 2), btype="high", output="sos")
    return sosfilt(sos, x)

def bandpass(x, lo, hi, order=4):
    sos = butter(order, [lo / (SR / 2), hi / (SR / 2)], btype="band", output="sos")
    return sosfilt(sos, x)

def pad_note(freq, dur, detune=0.15, vib=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    lfo = 1 + 0.004 * np.sin(2 * np.pi * vib * t)
    x = np.sin(2 * np.pi * freq * lfo * t + detune * np.random.rand())
    x += 0.55 * np.sin(2 * np.pi * freq * 2 * t + 0.3)
    x += 0.22 * np.sin(2 * np.pi * freq * 3 * t + 1.1)
    x += 0.1 * np.sin(2 * np.pi * freq * 0.5 * t + 0.5)
    return x / np.max(np.abs(x) + 1e-9)

def whoosh(dur=1.2, rise=True, tone=0.35):
    n = int(dur * SR)
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, n)
    x = bandpass(noise, 300, 3500)
    t = np.linspace(0, 1, n)
    sweep_f = np.geomspace(250, 2400, n) if rise else np.geomspace(2400, 250, n)
    ph = 2 * np.pi * np.cumsum(sweep_f) / SR
    x = 0.6 * x + 0.4 * lowpass(noise * 0.5, 900)
    e = np.sin(np.pi * t) ** 2.2
    return x * e * tone

def boom(dur=2.4, f0=52):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * np.exp(-t * 0.9) + 24
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * 2.4)
    x += 0.4 * np.sin(2 * np.pi * f0 * 2.02 * t) * np.exp(-t * 3.5)
    rng = np.random.default_rng(7)
    x += 0.18 * lowpass(rng.normal(0, 1, n), 220) * np.exp(-t * 5)
    return x

def ping(f=1568, dur=2.2, amp=0.16):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
    x += 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 4)
    x += 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6)
    return x * amp

def shimmer(dur, amp=0.05, seed=3):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = highpass(rng.normal(0, 1, n), 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.13 * t + 1))
    return x * amp

def sub_pulse(dur=1.0, f=55, amp=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 6) * amp

def pluck(f, dur=1.6, amp=0.2):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2 * t) + 0.15 * np.sin(2 * np.pi * f * 4.2 * t))
    x *= np.exp(-t * 3.2)
    return x * amp

def master(sig, gain=0.9):
    m = np.max(np.abs(sig)) + 1e-9
    return sig / m * gain

def write(name, sig, gain=0.9):
    sig = master(sig, gain)
    wavfile.write(os.path.join(OUT, name), SR, (sig * 32767).astype(np.int16))
    print(name, round(len(sig) / SR, 2), "s")

D = 20.5
t_axis = np.arange(int(D * SR)) / SR

# ================= V1 — The Art of Luxury (D minor, dark, warm) =================
mix = np.zeros(len(t_axis))
def place(x, at):
    i = int(at * SR)
    j = min(len(mix), i + len(x))
    if j > i: mix[i:j] += x[: j - i]

# evolving pad: D2 73.42, A2 110, D3 146.83, F3 174.61, C4 261.63
place(pad_note(73.42, D, 0.2) * env(t_axis, 3.5, 3.0) * 0.30, 0)
place(pad_note(110.0, D, 0.14) * env(t_axis, 4.5, 3.0) * 0.22, 0)
place(pad_note(146.83, D, 0.1) * env(t_axis, 6.0, 3.5) * 0.16, 2.0)
place(pad_note(174.61, D, 0.1) * env(t_axis, 6.5, 3.5) * 0.13, 4.0)
place(pad_note(261.63, D, 0.08) * env(t_axis, 7.0, 4.0) * 0.06, 8.0)
# air / shimmer
place(shimmer(D, 0.035, 5), 0)
place(shimmer(D, 0.05, 9), 8.0)
# heartbeat sub pulse building
for at, amp in [(1.0, .14), (3.0, .16), (5.0, .18), (7.0, .2), (9.0, .22), (11.0, .25), (13.0, .27)]:
    place(sub_pulse(1.2, 55, amp), at)
    place(sub_pulse(1.0, 55, amp * 0.55), at + 0.42)
# transition whooshes (scene cuts)
place(whoosh(1.4, True, 0.5), 2.6)
place(whoosh(1.4, False, 0.42), 7.5)
place(whoosh(1.5, True, 0.5), 11.2)
place(whoosh(1.6, True, 0.55), 15.6)
# metallic ping at cap macro + emblem
place(ping(1318.5, 2.4, 0.12), 5.5)
place(ping(1046.5, 2.6, 0.1), 13.0)
# reveal boom + bloom at hero (16.2)
place(boom(3.0, 48), 15.9)
place(ping(783.99, 3.0, 0.12), 16.3)
place(ping(1174.7, 2.8, 0.09), 16.75)
# warm final swell
place(pad_note(146.83, 4.2, 0.1) * env(np.arange(int(4.2 * SR)) / SR, 1.5, 2.2) * 0.14, 16.2)
write("v1_score.wav", mix, 0.88)

# ================= V2 — The Signature of Presence (E minor, architectural) =================
mix2 = np.zeros(len(t_axis))
def place2(x, at):
    i = int(at * SR)
    j = min(len(mix2), i + len(x))
    if j > i: mix2[i:j] += x[: j - i]

E2, B2, E3, G3, D4 = 82.41, 123.47, 164.81, 196.0, 293.66
place2(pad_note(E2, D, 0.18) * env(t_axis, 3.0, 3.0) * 0.30, 0)
place2(pad_note(B2, D, 0.12) * env(t_axis, 4.0, 3.0) * 0.2, 0.5)
place2(pad_note(E3, D, 0.1) * env(t_axis, 5.5, 3.5) * 0.15, 2.5)
place2(pad_note(G3, D, 0.09) * env(t_axis, 6.0, 4.0) * 0.11, 5.0)
# architectural pluck ostinato (E minor arp, restrained)
arp = [E3, B2, E3, G3, E3, B2, D4, G3]
for bar in range(4):
    for k in range(8):
        at = 4.0 + bar * 3.4 + k * 0.425
        if at < 17.5:
            place2(pluck(arp[k], 1.4, 0.10 + 0.012 * bar), at)
place2(shimmer(D, 0.04, 11), 0)
# metallic ping at emblem (3.9) + brand letters (5.2)
place2(ping(1648, 2.6, 0.14), 3.9)
place2(ping(1234, 2.4, 0.1), 5.2)
# whooshes
place2(whoosh(1.3, False, 0.45), 3.1)
place2(whoosh(1.4, True, 0.45), 6.6)
place2(whoosh(1.4, False, 0.42), 10.9)
place2(whoosh(1.5, True, 0.5), 15.0)
# sub pulses
for at, amp in [(2.0, .13), (6.0, .17), (9.0, .2), (12.0, .24)]:
    place2(sub_pulse(1.2, 62, amp), at)
# pedestal presentation boom (11.5)
place2(boom(2.6, 55), 11.3)
# final brand bloom (16.9)
place2(boom(3.0, 46), 16.6)
place2(ping(659.26, 3.2, 0.13), 16.95)
place2(ping(987.77, 2.8, 0.09), 17.4)
place2(pad_note(E3, 4.0, 0.1) * env(np.arange(int(4.0 * SR)) / SR, 1.4, 2.1) * 0.15, 16.2)
write("v2_score.wav", mix2, 0.88)
