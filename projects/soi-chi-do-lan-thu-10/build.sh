#!/usr/bin/env bash
# Dựng "Sợi chỉ đỏ · Lần thứ 10" từ script.json. Cần: VieNeu-TTS (bash .claude/skills/giong-hieu-ung/scripts/setup.sh),
# ffmpeg, node + playwright (Chromium). Kết quả: out/soi-chi-do-lan-thu-10.mp4 (~1 phút, 1080x1920).
set -e
cd "$(dirname "$0")"
VENV=/home/user/VieNeu-TTS/.venv/bin/python
mkdir -p out/vo out/vo_fast out/html out/fr
HF_HUB_DISABLE_XET=1 $VENV tts_haidang.py script.json out/vo
for f in out/vo/*.wav; do ffmpeg -v error -y -i "$f" -af atempo=1.04 "out/vo_fast/$(basename "$f")"; done
python3 piano.py out/piano.wav 100
ffmpeg -v error -y -i out/piano.wav -af "aecho=0.8:0.7:60|120:0.35|0.25,lowpass=f=5000" out/piano_rv.wav
python3 scenes.py script.json out/vo_fast out/html
python3 sfx.py out/html out/sfx.wav
rm -f out/fr/*.jpg && node render.js out/html out/fr
python3 mix.py out out/soi-chi-do-lan-thu-10.mp4
