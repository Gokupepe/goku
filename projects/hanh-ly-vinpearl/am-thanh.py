"""Nhạc nền ukulele vui tươi + hiệu ứng âm thanh tự tạo (không bản quyền) + giọng đọc, theo moc.json.
Chạy: python3 am-thanh.py <moc.json> <thư mục giọng> <thư mục ra>  -> nhac.wav, sfx.wav, giong.wav"""
import sys, json, wave
import numpy as np
M = json.load(open(sys.argv[1])); VO, OUT = sys.argv[2], sys.argv[3]
SR = 44100; L = M["tong"] + 1.0; N = int(SR * L)
rng = np.random.default_rng(3)
def save(x, p):
    x = np.clip(x, -1, 1); w = wave.open(p, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
def add(buf, sig, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    n = min(len(sig), len(buf) - i); buf[i:i + n] += sig[:n] * g
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def ks(f, dur, bright=.5):  # dây gảy Karplus-Strong
    n = int(SR * dur); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .996 * (bright * buf[i % p] + (1 - bright) * buf[(i + 1) % p])
    return out
cache = {}
def pluck(m, dur=1.2):
    if m not in cache: cache[m] = ks(hz(m), dur, .5)
    return cache[m]
# ---------- nhạc ----------
mus = np.zeros(N); BPM = 116; B = 60 / BPM
CH = [[60, 64, 67, 72], [59, 62, 67, 71], [60, 64, 69, 72], [60, 65, 69, 72]]  # C G Am F (ukulele)
BASS = [48, 43, 45, 41]
MEL = [76, 79, 81, 79, 76, 74, 76, None, 74, 72, 74, 76, 79, None, 76, 74]
t, bar = 0.0, 0
while t < L:
    ch = CH[bar % 4]
    for k, (o, down) in enumerate([(0, 1), (1, 1), (1.5, 0), (2.5, 0), (3, 1), (3.5, 0)]):
        notes = ch if down else ch[::-1]
        for j, m in enumerate(notes): add(mus, pluck(m), t + o * B + j * .012, .16 if down else .1)
    bf = hz(BASS[bar % 4]); x = np.arange(int(SR * B * 1.8)) / SR
    for o in (0, 2): add(mus, np.sin(2 * np.pi * bf * x) * np.exp(-x * 3) * (1 - np.exp(-x * 80)), t + o * B, .35)
    for o in (1, 3):  # vỗ tay
        n = int(SR * .12); cl = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 40); cl = np.diff(cl, prepend=0)
        add(mus, cl, t + o * B, .12)
    for k in range(8):  # lắc
        n = int(SR * .05); sh = np.diff(rng.standard_normal(n), prepend=0) * np.exp(-np.arange(n) / SR * 90); add(mus, sh, t + k * B / 2, .03 + .02 * (k % 2))
    if bar >= 2:
        for k in range(4):
            m = MEL[(bar * 4 + k) % 16]
            if m:
                x = np.arange(int(SR * .8)) / SR; g = (np.sin(2 * np.pi * hz(m) * x) + .3 * np.sin(2 * np.pi * hz(m) * 3 * x)) * np.exp(-x * 5)
                add(mus, g, t + k * B, .07)
    t += 4 * B; bar += 1
mus = mus[:N]; f = int(SR * 2.5); mus[-f:] *= np.linspace(1, 0, f); mus /= np.abs(mus).max() * 1.15
save(mus, f"{OUT}/nhac.wav")
# ---------- hiệu ứng ----------
def env(n, k): return np.exp(-np.arange(n) / SR * k)
def tone(f, d, k=6, h=((1, 1),)):
    x = np.arange(int(SR * d)) / SR; return sum(a * np.sin(2 * np.pi * f * m * x) for m, a in h) * np.exp(-x * k)
def whoosh():
    n = int(SR * .35); nz = rng.standard_normal(n); out = np.zeros(n); y = 0
    for i in range(n):
        a = .02 + .25 * np.sin(np.pi * i / n); y += a * (nz[i] - y); out[i] = y
    return out * np.sin(np.pi * np.arange(n) / n) * 2.2
def pop():
    x = np.arange(int(SR * .1)) / SR; f = 900 - 6000 * x; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 40)
def sparkle():
    out = np.zeros(int(SR * .9))
    for i in range(9): add(out, tone(rng.uniform(2200, 4800), .4, 12), i * .07, .35)
    return out
S = {"whoosh": (whoosh(), .5), "pop": (pop(), .6), "ting": (tone(1760, .7, 6, ((1, 1), (1.5, .4))), .35),
     "ding": (np.concatenate([tone(1318, .45, 5), tone(1046, .7, 5)]), .3), "beep": (tone(880, .18, 10, ((1, 1), (3, .3))), .4),
     "sparkle": (sparkle(), .5), "clap": (np.diff(rng.standard_normal(int(SR * .08)), prepend=0) * env(int(SR * .08), 35), .7),
     "horn": (sum(np.sign(np.sin(2 * np.pi * f * np.arange(int(SR * .8)) / SR)) for f in (220, 277)) * .25 * np.minimum(1, np.arange(int(SR * .8)) / 2000) * np.minimum(1, (int(SR * .8) - np.arange(int(SR * .8))) / 4000), .35),
     "grab": (tone(110, .25, 18) + np.diff(rng.standard_normal(int(SR * .25)), prepend=0) * env(int(SR * .25), 60) * .3, .8),
     "engine": (np.sin(2 * np.pi * 70 * np.arange(int(SR * 1.6)) / SR) * (1 + .3 * np.sin(2 * np.pi * 9 * np.arange(int(SR * 1.6)) / SR)) * np.sin(np.pi * np.arange(int(SR * 1.6)) / int(SR * 1.6)), .25)}
fx = np.zeros(N)
for t, k in M["sfx"]: sig, g = S[k]; add(fx, sig / (np.abs(sig).max() + 1e-9), t, g)
save(fx * .9, f"{OUT}/sfx.wav")
# ---------- giọng ----------
vo = np.zeros(N)
for s in M["canh"]:
    w = wave.open(f"{VO}/{s['k']}.wav"); sr = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768.0
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    if sr != SR: a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)
    add(vo, a, s["t0"] + s["lead"])
save(vo / (np.abs(vo).max() + 1e-9) * .9, f"{OUT}/giong.wav")
print("ok", round(L, 2))
