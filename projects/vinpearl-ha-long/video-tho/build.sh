#!/usr/bin/env bash
# Dựng video thô 2:59 (1080x1920, 30fps) từ ../kich-ban/canh.json + thoi-gian.json + loi-dan-hai-dang.m4a.
# Cần: python3 (numpy), node + playwright (Chromium), ffmpeg. Kết quả: out/vinpearl-video-tho.mp4
set -e
cd "$(dirname "$0")"
python3 dung.py
python3 am-thanh.py
rm -f out/fr/*.jpg && node render.js
T=$(python3 -c "import json;print(json.load(open('out/sfx.json'))['total'])")
ffmpeg -v error -y -i ../kich-ban/loi-dan-hai-dang.m4a -i out/nhac.wav -i out/sfx.wav -filter_complex \
 "[0:a]aresample=44100,aformat=channel_layouts=mono,apad[v];[1:a]volume=0.12,afade=t=in:d=0.5[m];[2:a]volume=0.35[s];[v][m][s]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-15:TP=-2:LRA=11,aresample=44100,atrim=0:$T[x]" \
 -map "[x]" -ar 44100 out/mix.wav
ffmpeg -v error -y -framerate 30 -i out/fr/%05d.jpg -i out/mix.wav -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
 -c:a aac -b:a 192k -t "$T" -movflags +faststart out/vinpearl-video-tho.mp4
echo "xong: out/vinpearl-video-tho.mp4 ($T giây)"
