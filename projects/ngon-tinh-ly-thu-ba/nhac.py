"""Nhạc nền ngôn tình tự soạn (piano + dàn dây + reverb), không vướng bản quyền.
Hợp âm F–G–Em–Am, 72 bpm. Chạy: python3 nhac.py out.wav"""
import sys, wave
import numpy as np
SR, BPM = 44100, 72
B = 60 / BPM; BAR = 4 * B; NBAR = 16; L = NBAR * BAR + 4
rng = np.random.default_rng(7)
mix = np.zeros((int(SR * L), 2))
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def put(sig, t, pan=0.0, g=1.0):
    i = int(t * SR); n = min(len(sig), len(mix) - i)
    mix[i:i + n, 0] += sig[:n] * g * np.sqrt((1 - pan) / 2); mix[i:i + n, 1] += sig[:n] * g * np.sqrt((1 + pan) / 2)
def piano(m, t, dur, vel, pan=0.0):
    f = hz(m); n = int(SR * (dur + 1.5)); x = np.arange(n) / SR
    dec = 1.4 + (m - 60) * 0.03
    s = sum(a * np.sin(2 * np.pi * f * k * np.sqrt(1 + 0.0004 * k * k) * x) * np.exp(-x * dec * (0.7 + 0.5 * k))
            for k, a in [(1, 1), (2, .5), (3, .22), (4, .12), (5, .05)])
    env = (1 - np.exp(-x * 300)) * np.where(x < dur, 1, np.exp(-(x - dur) * 6))
    put(s * env * vel, t, pan)
def strings(ms, t, dur, vel):
    n = int(SR * dur); x = np.arange(n) / SR
    env = np.minimum(1, x / 1.2) * np.minimum(1, (dur - x) / 1.0).clip(0)
    for j, m in enumerate(ms):
        for d, pan in [(-6, -.6), (0, 0), (6, .6)]:
            f = hz(m) * 2 ** (d / 1200); vib = 1 + .004 * np.sin(2 * np.pi * 5.2 * x + j + d)
            ph = 2 * np.cumsum(np.pi * f * vib / SR)
            s = sum(np.sin(k * ph) / k ** 1.6 for k in range(1, 7))
            put(s * env * vel / len(ms), t, pan)
CH = [(41, [53, 57, 60, 65], [65, 60, 69, 72, 69, 60, 65, 60]),  # F
      (43, [55, 59, 62, 67], [67, 62, 71, 74, 71, 62, 67, 62]),  # G
      (40, [52, 59, 64, 67], [64, 59, 67, 71, 67, 59, 64, 59]),  # Em
      (45, [57, 60, 64, 69], [69, 64, 72, 76, 72, 64, 69, 64])]  # Am
A = [[(0, 69, 1.5), (1.5, 67, .5), (2, 69, 1), (3, 72, 1)], [(0, 71, 2), (2, 74, 1), (3, 72, 1)],
     [(0, 71, 1.5), (1.5, 67, .5), (2, 64, 2)], [(0, 69, 3), (3, 64, 1)]]
Bm = [[(0, 72, 1.5), (1.5, 74, .5), (2, 76, 1), (3, 77, 1)], [(0, 76, 2), (2, 74, 1), (3, 72, 1)],
      [(0, 71, 1.5), (1.5, 72, .5), (2, 74, 1), (3, 76, 1)], [(0, 76, 4)]]
for b in range(NBAR):
    t0 = b * BAR; bass, pad, arp = CH[b % 4]
    climax = 10 <= b <= 13; outro = b >= 14
    lv = .55 if b < 2 else (.5 if outro else (.85 if climax else .7))
    piano(bass - 12 if climax else bass, t0, BAR, .30 * lv, -.2); piano(bass, t0, BAR * .9, .14 * lv, -.2)
    step = 1 if b < 2 or outro else .5
    for k in range(int(4 / step)):
        piano(arp[int(k * step * 2) % 8], t0 + k * step * B, 1.6, (.12 if k % 2 else .15) * lv, .25)
    mel = A[b % 4] if 2 <= b <= 5 or outro else (Bm[b % 4] if 6 <= b <= 13 else None)
    if mel:
        for o, m, d in mel:
            v = (.34 if climax else .28) * (.75 if outro else 1)
            piano(m, t0 + o * B, d * B, v, .05)
            if climax: piano(m - 12, t0 + o * B, d * B, v * .45, .05)
    if b >= 7 and b <= 14:
        strings(pad if not climax else [p + 12 for p in pad[1:]] + pad[:1], t0 - .2, BAR + .6, .07 if b < 10 else (.12 if climax else .05))
# reverb: IR nhiễu tắt dần 2,8 giây, mỗi kênh một IR
n = int(SR * 2.8); x = np.arange(n) / SR
out = np.zeros_like(mix)
for c in range(2):
    ir = rng.standard_normal(n) * np.exp(-x * 2.6); ir[:int(SR * .02)] = 0; ir /= np.abs(ir).sum() ** .5 * 6
    N = 1 << int(np.ceil(np.log2(len(mix) + n)))
    wet = np.fft.irfft(np.fft.rfft(mix[:, c], N) * np.fft.rfft(ir, N), N)[:len(mix)]
    out[:, c] = mix[:, c] * .8 + wet * .55
out = out[:int(SR * (NBAR * BAR + 2.5))]
f = int(SR * 3); out[-f:] *= np.linspace(1, 0, f)[:, None]; out[:int(SR * .05)] *= np.linspace(0, 1, int(SR * .05))[:, None]
out /= np.abs(out).max() * 1.12
w = wave.open(sys.argv[1], "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print(len(out) / SR, "giây")
