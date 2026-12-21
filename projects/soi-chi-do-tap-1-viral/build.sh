#!/usr/bin/env bash
# Dựng "Sợi chỉ đỏ · Tập 1 (bản viral)" từ script.json. Cần: VieNeu-TTS (bash .claude/skills/giong-hieu-ung/scripts/setup.sh),
# ffmpeg, node + playwright (Chromium). Kết quả: out/soi-chi-do-tap-1-viral.mp4 (~49 giây, 1080x1920).
set -e
cd "$(dirname "$0")"
VENV=/home/user/VieNeu-TTS/.venv/bin/python
mkdir -p out/vo out/vo_fast out/html out/fr
[ -f out/vo/7.wav ] || HF_HUB_DISABLE_XET=1 $VENV tts_haidang.py script.json out/vo
for f in out/vo/*.wav; do ffmpeg -v error -y -i "$f" -af atempo=1.07 "out/vo_fast/$(basename "$f")"; done
python3 piano.py out/piano.wav 90
ffmpeg -v error -y -i out/piano.wav -af "aecho=0.8:0.7:60|120:0.35|0.25,lowpass=f=5000" out/piano_rv.wav
python3 scenes_fx.py script.json out/vo_fast out/html
rm -f out/fr/*.jpg && node render.js out/html out/fr
python3 mix.py out out/soi-chi-do-tap-1-viral.mp4
