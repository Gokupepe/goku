"""Đọc loi.json bằng giọng Hải Đăng. Chạy: HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python tts.py loi.json out/vo"""
import json, os, sys
from vieneu import Vieneu
L, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True); tts = Vieneu()
for k, t in L:
    if os.path.exists(f"{out}/{k}.wav"): continue
    a = tts.infer(t, voice="Hải Đăng"); tts.save(a, f"{out}/{k}.wav"); print(k, flush=True)
