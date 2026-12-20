"""Đọc lời bằng VieNeu-TTS (chạy bằng python của venv VieNeu-TTS).

Vào: file JSON [{"text":..., "out": ".../x.wav", "voice": "Hải Đăng"}].
Ra: x.wav (48 kHz, đã cắt lặng đầu/cuối) + x.json = [[từ, bắt đầu, kết thúc], ...].
VieNeu không trả mốc thời gian từng chữ, nên ước lượng: tìm các khoảng lặng thật trong
audio, khớp với dấu câu, rồi chia đều trong mỗi đoạn theo độ dài âm tiết.
"""
import json, re, sys
import numpy as np
import soundfile as sf
from vieneu import Vieneu

SR = 48000


def envelope(a, hop=0.01):
    n = int(SR * hop)
    m = len(a) // n
    rms = np.sqrt((a[: m * n].reshape(m, n) ** 2).mean(1) + 1e-12)
    return 20 * np.log10(rms), hop


def voiced_segments(a, min_gap=0.13):
    db, hop = envelope(a)
    thr = max(db.max() - 38, -55)
    on = db > thr
    idx = np.where(on)[0]
    if not len(idx):
        return [(0, len(a) / SR)]
    segs, s, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if (i - prev) * hop > min_gap:
            segs.append((s * hop, (prev + 1) * hop))
            s = i
        prev = i
    segs.append((s * hop, (prev + 1) * hop))
    return segs


def weight(w):
    return 1.0 + 0.12 * len(re.sub(r"\W", "", w))


def spread(words, t0, t1):
    ws = [weight(w) for w in words]
    tot, acc, out = sum(ws), t0, []
    for w, k in zip(words, ws):
        d = (t1 - t0) * k / tot
        out.append([w, round(acc, 3), round(acc + d * 0.92, 3)])
        acc += d
    return out


def align(text, a):
    words = text.split()
    phrases, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r"[.,:;?!…]$", w):
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    segs = voiced_segments(a)
    # gộp các đoạn lặng ngắn nhất cho tới khi số đoạn <= số cụm câu
    while len(segs) > len(phrases):
        gaps = [segs[i + 1][0] - segs[i][1] for i in range(len(segs) - 1)]
        i = int(np.argmin(gaps))
        segs[i : i + 2] = [(segs[i][0], segs[i + 1][1])]
    if len(segs) == len(phrases):
        out = []
        for ph, (s, e) in zip(phrases, segs):
            out += spread(ph, s, e)
        return out
    return spread(words, segs[0][0], segs[-1][1])


def main(job_file):
    jobs = json.load(open(job_file))
    tts = Vieneu()
    for j in jobs:
        a = np.asarray(tts.infer(j["text"], voice=j.get("voice", "Hải Đăng")), dtype=np.float32)
        segs = voiced_segments(a)
        s0 = max(int((segs[0][0] - 0.04) * SR), 0)
        s1 = min(int((segs[-1][1] + 0.08) * SR), len(a))
        a = a[s0:s1]
        sf.write(j["out"], a, SR)
        words = align(j["text"], a)
        json.dump(words, open(j["out"].rsplit(".", 1)[0] + ".json", "w"), ensure_ascii=False)
        print(f"{len(a)/SR:5.2f}s  {j['text'][:60]}")


if __name__ == "__main__":
    main(sys.argv[1])
