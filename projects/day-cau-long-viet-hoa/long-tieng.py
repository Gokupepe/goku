"""Lồng tiếng Hải Đăng khớp theo từng đoạn của video Việt hoá, rồi trộn với nhạc gốc (nhạc tự hạ khi có giọng).
Chạy: HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python long-tieng.py <video vào> <video ra> <thư mục tạm>"""
import json, os, subprocess, sys
from vieneu import Vieneu
H = os.path.dirname(os.path.abspath(__file__)); SRC, OUT, T = sys.argv[1:4]; os.makedirs(T, exist_ok=True)
L = json.load(open(f"{H}/loi-dan.json")); tts = Vieneu()
dur = lambda f: float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
trim = "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse"
parts, prev_end, log = [], 0, []
for i, (a, b, s) in enumerate(L):
    f = f"{T}/c{i}.wav"; tts.save(tts.infer(s, voice="Hải Đăng"), f)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-af", trim, f"{T}/r{i}.wav"], check=True)
    d0 = dur(f"{T}/r{i}.wav"); start = max(a, prev_end + .08); room = b - start - .05
    tempo = min(1.4, max(1.08, d0 / room))  # nhanh vừa đủ để nằm gọn trong đoạn hình
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{T}/r{i}.wav", "-af", f"atempo={tempo:.3f}", f"{T}/t{i}.wav"], check=True)
    d = dur(f"{T}/t{i}.wav"); parts.append((start, f"{T}/t{i}.wav")); prev_end = start + d
    log.append({"text": s, "start": round(start, 2), "end": round(prev_end, 2), "het_doan": b, "toc_do": round(tempo, 2)})
total = dur(SRC)
inp = sum([["-i", p] for _, p in parts], [])
flt = ";".join(f"[{k + 1}:a]aresample=48000,adelay={int(s * 1000)}|{int(s * 1000)}[a{k}]" for k, (s, _) in enumerate(parts))
flt += ";" + "".join(f"[a{k}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0,apad=whole_dur={total},volume=1.6,asplit=2[v1][v2]"
flt += ";[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.8[m];[m][v1]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[md]"
flt += ";[v2]aformat=channel_layouts=stereo[vs];[md][vs]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[out]"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, *inp, "-filter_complex", flt, "-map", "0:v", "-map", "[out]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", str(total), "-movflags", "+faststart", OUT], check=True)
json.dump(log, open(f"{T}/moc.json", "w"), ensure_ascii=False, indent=1)
for x in log: print(x)
