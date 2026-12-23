#!/usr/bin/env bash
# Bản đồ 3D đảo Rều (22s, 1080x1920) dựng bằng engine doorlessai/explainer-video.
# Cần: bản clone repo đó (EV=...) đã `npm install --ignore-scripts`, scipy cho mix_master.py, VieNeu-TTS (giọng Hải Đăng).
set -e
cd "$(dirname "$0")"
EV=${EV:-$HOME/explainer-video}; PY=${PY:-python3}
export CHROME_PATH=${CHROME_PATH:-$(ls -d /opt/pw-browsers/chromium*/chrome-linux*/chrome | head -1)}
mkdir -p out
HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python tts.py      # out/voice.wav + out/vo.json
python3 dung.py                                                          # scene.html + mốc lời → index.html
node "$EV/core/render/readcheck.mjs" "$PWD/index.html" --aspect 9:16     # kiểm tra chữ tràn/đè
T=$(python3 -c "import json;print(json.load(open('out/vo.json'))['total'])")
node -e 'const s=require("fs").readFileSync("index.html","utf8");const L=JSON.parse(s.match(/const VO = (\{.*?\});/s)[1]).lines,A=i=>L[i].start-.15;
require("fs").writeFileSync("out/events.json",JSON.stringify([{t:1.75,sfx:"sub_drop",gain:.7},{t:A(1),sfx:"whoosh",gain:.7},{t:L[1].start+2.2,sfx:"pop",gain:.65},{t:A(2),sfx:"whoosh",gain:.7},{t:L[2].start+2.4,sfx:"data_tick",gain:.6},{t:L[2].start+4,sfx:"data_tick",gain:.6},{t:A(3),sfx:"riser",gain:.55},{t:A(4),sfx:"whoosh",gain:.7},{t:L[4].start+1,sfx:"radar_ping",gain:.6},{t:L[4].start+1.9,sfx:"radar_ping",gain:.6},{t:L[4].start+3.1,sfx:"radar_ping",gain:.6},{t:L[4].end+.4,sfx:"chime",gain:.7}]))'
$PY "$EV/core/audio/mix_master.py" --duration "$T" --bgm minimal_pad --events-json out/events.json --voice out/voice.wav --out out/mix.wav
node "$EV/core/render/render-video.mjs" "$PWD/index.html" --aspect 9:16 --fps 30 --out out/dao-reu-ban-do-3d.mp4 --audio out/mix.wav
