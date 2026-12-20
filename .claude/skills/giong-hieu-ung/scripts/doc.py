"""Đọc lời tiếng Việt bằng VieNeu-TTS.

Chạy:
  HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python doc.py "Lời đọc" out.wav [giọng] [tốc độ]
  ... doc.py --list            # liệt kê 25 giọng có sẵn
Lời đọc có thể là đường dẫn file .txt. Giọng mặc định: Hải Đăng. Tốc độ mặc định 1.0 (vd 1.05 nhanh hơn).
"""
import os, subprocess, sys
from pathlib import Path
from vieneu import Vieneu

tts = Vieneu()
if sys.argv[1:2] == ["--list"]:
    for label, _ in tts.list_preset_voices():
        print(label)
    sys.exit()

text, out = sys.argv[1], sys.argv[2]
voice = sys.argv[3] if len(sys.argv) > 3 else "Hải Đăng"
speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
if os.path.isfile(text):
    text = Path(text).read_text(encoding="utf-8").strip()

audio = tts.infer(text, voice=voice)
tmp = out + ".raw.wav"
tts.save(audio, tmp if speed != 1.0 else out)
if speed != 1.0:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", f"atempo={speed}", out], check=True)
    os.remove(tmp)
print(f"{out}  {len(audio)/48000/speed:.2f}s  giọng {voice}")
