"""Đọc từng cảnh có lời (trường "vo") bằng giọng Hải Đăng (VieNeu-TTS); cảnh im lặng bỏ qua.
Chạy: HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python tts_haidang.py script.json out/vo"""
import json, os, sys
from vieneu import Vieneu
S, out = json.load(open(sys.argv[1])), sys.argv[2]
os.makedirs(out, exist_ok=True)
tts = Vieneu()
for i, sc in enumerate(S):
    if not sc["vo"] or os.path.exists(f"{out}/{i}.wav"): continue
    a = tts.infer(sc["vo"], voice="Hải Đăng")
    tts.save(a, f"{out}/{i}.wav")
    print(i, round(len(a) / 48000, 2), flush=True)
