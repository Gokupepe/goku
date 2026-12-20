#!/usr/bin/env bash
# Cài giọng đọc VieNeu-TTS (bản CPU). Chạy nhiều lần cũng an toàn.
set -e
export PATH="$HOME/.local/bin:$PATH"
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
command -v uv >/dev/null || pip install -q uv
[ -d /home/user/VieNeu-TTS ] || git clone --depth 1 https://github.com/pnnbao97/VieNeu-TTS.git /home/user/VieNeu-TTS
(cd /home/user/VieNeu-TTS && uv sync -q)
HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python -c "from vieneu import Vieneu; Vieneu()" >/dev/null 2>&1 \
  && echo "VieNeu OK" || echo "VieNeu: tải model lỗi, chạy lại sau"
