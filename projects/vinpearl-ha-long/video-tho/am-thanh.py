"""Nhạc nền tự tạo (C–G–Am–F, rải hợp âm tươi, không lo bản quyền) + tiếng vút ở nhịp chuyển lớp + tiếng tích khi đếm số.
Chạy: python3 am-thanh.py  →  out/nhac.wav, out/sfx.wav"""
import json, os, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sr = 44100
J = json.load(open(f"{HERE}/out/sfx.json")); L = J["total"]

def save(x, f):
    x = x / (np.abs(x).max() * 1.1 + 1e-9)
    w = wave.open(f, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()

# --- nhạc ---
out = np.zeros(int(sr * (L + 6)))
def note(m, t, dur=2.0, vel=.2, bright=1.0):
    f = 440 * 2 ** ((m - 69) / 12); n = int(sr * dur); x = np.arange(n) / sr
    env = np.exp(-x * 2.6) * (1 - np.exp(-x * 300))
    s = sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-x * k * .5) for k, a in [(1, 1), (2, .5 * bright), (3, .22 * bright), (5, .06)])
    i = int(t * sr); out[i:i + n] += vel * env * s[:len(out) - i]
prog = [(48, [64, 67, 72]), (55, [62, 67, 71]), (57, [64, 69, 72]), (53, [65, 69, 72])]
beat = 60 / 112; t, c = 0.0, 0
while t < L:
    root, ch = prog[c % 4]
    note(root - 12, t, 3.5, .32, .5); note(root, t + beat * 4, 2.5, .12, .5)
    pat = [ch[0], ch[2], ch[1] + 12, ch[2], ch[0] + 12, ch[2], ch[1] + 12, ch[2]]
    for k, m in enumerate(pat): note(m, t + k * beat, 1.6, .15 if k % 2 else .19)
    t += beat * 8; c += 1
out = out[:int(sr * L)]; fd = int(sr * 3); out[-fd:] *= np.linspace(1, 0, fd)
save(out, f"{HERE}/out/nhac.wav")

# --- hiệu ứng ---
sx = np.zeros(int(sr * (L + 2))); rng = np.random.default_rng(7)
def add(t, x): i = int(t * sr); sx[i:i + len(x)] += x[:len(sx) - i]
def whoosh(d=.55):
    n = int(sr * d); x = np.arange(n) / n; nz = rng.standard_normal(n)
    y = np.zeros(n); a = 0.0
    for k in range(n):  # lọc thông thấp có tần số cắt quét lên rồi xuống
        cut = .02 + .25 * np.sin(np.pi * x[k]) ** 2; a += cut * (nz[k] - a); y[k] = a
    return y * np.sin(np.pi * x) ** 1.5 * 2.2
def tick():
    n = int(sr * .9); x = np.arange(n) / sr; y = np.zeros(n)
    for k in range(9):  # chuỗi tiếng tích tăng dần như bộ đếm số
        tt = k * .1; i = int(tt * sr); m = int(sr * .03); xx = np.arange(m) / sr
        y[i:i + m] += np.sin(2 * np.pi * (1800 + 90 * k) * xx) * np.exp(-xx * 160) * .35
    return y
for kind, t in J["sfx"]:
    if kind == "whoosh": add(max(t - .2, 0), whoosh())
    if kind == "tick": add(t + .05, tick())
save(sx[:int(sr * L)], f"{HERE}/out/sfx.wav")
print("xong âm thanh", L)
