"""Đọc từng cảnh trong script.json bằng giọng Hải Đăng (VieNeu-TTS).
Chạy: HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python tts_haidang.py script.json out/vo"""
import json, os, sys
from vieneu import Vieneu
S, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True)
tts = Vieneu()
for i, (_title, vo) in enumerate(S):
    a = tts.infer(vo, voice="Hải Đăng")
    tts.save(a, f"{out}/{i}.wav")
    print(i, round(len(a) / 48000, 2), flush=True)
