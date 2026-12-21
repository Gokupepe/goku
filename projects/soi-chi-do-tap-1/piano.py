"""Nhạc nền piano tự tạo (Am–F–C–G, rải hợp âm), không lo bản quyền. Chạy: python3 piano.py out.wav [giây]"""
import sys, wave
import numpy as np
sr, L = 44100, float(sys.argv[2]) if len(sys.argv) > 2 else 90
out = np.zeros(int(sr * (L + 10)))
def note(midi, t, dur=3.0, vel=.3):
    f = 440 * 2 ** ((midi - 69) / 12); n = int(sr * dur); x = np.arange(n) / sr
    env = np.exp(-x * 2.2) * (1 - np.exp(-x * 200))
    s = sum(a * np.sin(2 * np.pi * f * k * x) * np.exp(-x * k * 0.6) for k, a in [(1, 1), (2, .45), (3, .18), (4, .08)])
    i = int(t * sr); out[i:i + n] += vel * env * s
prog = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (55, [67, 71, 74])]
t, c = 0.0, 0
while t < L:
    root, ch = prog[c % 4]
    note(root - 12, t, 4.5, .35); note(root, t, 4, .15)
    pat = [ch[0], ch[1], ch[2], ch[1] + 12 if c % 2 else ch[2] + 5, ch[2], ch[1], ch[0], ch[1]]
    for k, m in enumerate(pat): note(m, t + k * 0.5, 2.5, .16 if k % 2 else .2)
    t += 4; c += 1
out = out[:int(sr * L)]; fade = int(sr * 3); out[-fade:] *= np.linspace(1, 0, fade)
out /= np.abs(out).max() * 1.1
w = wave.open(sys.argv[1], "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
