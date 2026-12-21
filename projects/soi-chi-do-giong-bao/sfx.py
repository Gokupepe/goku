"""Tự tổng hợp hiệu ứng âm thanh (mưa, chỉ đứt, vút kiếm, nhịp trống) theo out/html/sfx.json. Chạy: python3 sfx.py out/html out/sfx.wav"""
import json, sys, wave
import numpy as np
sr = 44100; rng = np.random.default_rng(7)
ev = json.load(open(f"{sys.argv[1]}/sfx.json")); T = sum(json.load(open(f"{sys.argv[1]}/durs.json")))
out = np.zeros(int(sr * (T + 1)))
def lp(x, a):  # lọc thông thấp 1 cực
    y = np.empty_like(x); acc = 0.0
    for k in range(len(x)): acc += a * (x[k] - acc); y[k] = acc
    return y
def add(t, x): i = int(t * sr); out[i:i + len(x)] += x[:len(out) - i]
for kind, t, d in ev:
    if kind == "rain":
        n = int(sr * d); x = rng.standard_normal(n); x = x - lp(x, .08); x = lp(x, .35) * .05
        drops = np.zeros(n); idx = rng.integers(0, n, int(d * 40)); drops[idx] = rng.uniform(.1, .35, len(idx)); x += lp(drops, .5) * .4
        f = int(sr * .4); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); add(t, x)
    if kind == "snap":
        n = int(sr * .5); tt = np.arange(n) / sr
        x = rng.standard_normal(n) * np.exp(-tt * 90) * .6 + np.sin(2 * np.pi * 880 * tt * (1 - tt * .6)) * np.exp(-tt * 14) * .25
        add(t, x)
    if kind == "whoosh":
        n = int(sr * .45); tt = np.arange(n) / sr; env = np.sin(np.pi * tt / tt[-1]) ** 2
        x = lp(rng.standard_normal(n), .25) * env * .5; add(t - .2, x)
    if kind == "thud":
        n = int(sr * .6); tt = np.arange(n) / sr
        x = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 7) * .7; add(t, x)
    if kind == "thunder":
        n = int(sr * 2.6); tt = np.arange(n) / sr
        env = np.exp(-tt * 1.6) * (1 - np.exp(-tt * 30)) * (1 + 0.5 * np.sin(2 * np.pi * 3 * tt))
        x = lp(lp(rng.standard_normal(n), .03), .05) * env * 6
        x[:int(sr * .12)] += rng.standard_normal(int(sr * .12)) * np.exp(-np.arange(int(sr * .12)) / sr * 40) * .35
        add(t, np.clip(x, -.9, .9))
    if kind == "creak":
        n = int(sr * 1.2); tt = np.arange(n) / sr
        f = 300 + 60 * np.sin(2 * np.pi * 9 * tt) - 80 * tt
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-tt * 1.5) * .12 * (1 - np.exp(-tt * 20)); add(t, x)
    if kind == "knot":
        n = int(sr * .4); tt = np.arange(n) / sr
        x = (np.sin(2 * np.pi * 660 * tt) + .5 * np.sin(2 * np.pi * 990 * tt)) * np.exp(-tt * 12) * .22; add(t, x)
    if kind == "chime":
        for k, f0 in enumerate([1047, 1319, 1568, 2093]):
            n = int(sr * 1.8); tt = np.arange(n) / sr
            add(t + k * .12, np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 3) * .09)
out = out[:int(sr * T)]; out = np.clip(out, -1, 1)
w = wave.open(sys.argv[2], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
