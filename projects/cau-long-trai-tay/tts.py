"""Lời dẫn Hải Đăng cho video phân tích cầu lông: mỗi câu một file, ghép với khoảng nghỉ, ghi mốc vào out/vo.json.
Chạy: HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python tts.py"""
import json, os, subprocess, re
from vieneu import Vieneu
H = os.path.dirname(os.path.abspath(__file__)); O = f"{H}/out"
L = json.load(open(f"{H}/loi.json")); tts = Vieneu()
GAP, t, parts, marks = 0.35, 0.3, [], []
for i, s in enumerate(L):
    f = f"{O}/c{i}.wav"; tts.save(tts.infer(s, voice="Hải Đăng"), f)
    log = subprocess.run(["ffmpeg", "-i", f, "-af", "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse,atempo=1.12", "-y", f"{O}/t{i}.wav"], capture_output=True, text=True)
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{O}/t{i}.wav"], capture_output=True, text=True).stdout)
    marks.append({"text": s, "start": round(t, 3), "end": round(t + d, 3)}); parts.append((t, f"{O}/t{i}.wav")); t += d + GAP
total = round(t + 1.6, 2)
inp = sum([["-i", p] for _, p in parts], [])
flt = ";".join(f"[{k}:a]aresample=48000,adelay={int(s*1000)}|{int(s*1000)}[a{k}]" for k, (s, _) in enumerate(parts))
flt += ";" + "".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={total}[v]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", flt, "-map", "[v]", "-ac", "1", f"{O}/voice.wav"], check=True)
json.dump({"total": total, "lines": marks}, open(f"{O}/vo.json", "w"), ensure_ascii=False, indent=1)
print(total, marks)
