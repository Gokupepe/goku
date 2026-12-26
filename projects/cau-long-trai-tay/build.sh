#!/usr/bin/env bash
# Dựng video phân tích 3D cú trái tay chéo sân: giọng Hải Đăng → trang → kiểm tra chữ → trộn âm → MP4.
# Cần: REPO = bản clone doorlessai/explainer-video (đã npm install), CHROME_PATH, venv có scipy (PY).
set -euo pipefail
cd "$(dirname "$0")"
: "${REPO:?đặt REPO=đường dẫn explainer-video}"; : "${PY:=python3}"
HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python tts.py
python3 dung.py
D=$(python3 -c 'import json;print(json.load(open("out/vo.json"))["total"])')
(cd "$REPO" && node core/render/readcheck.mjs "$OLDPWD/index.html" --aspect 9:16)
node -e '
const vo=JSON.parse(require("fs").readFileSync("out/vo.json","utf8")),L=vo.lines,D=vo.total;
const B=L.map((l,i)=>[i?l.start-.15:0,i+1<L.length?L[i+1].start-.15:D]);
const ev=[...B.slice(1).map(([a])=>({t:a,sfx:"whoosh",gain:.45})),{t:B[3][0]+.1,sfx:"pop",gain:.6},{t:B[7][0]+.05,sfx:"click",gain:.8},{t:B[9][0]+.4,sfx:"data_tick",gain:.6},{t:B[10][0]+.3,sfx:"chime",gain:.6},{t:B[12][0]+.1,sfx:"pop",gain:.6}];
require("fs").writeFileSync("out/events.json",JSON.stringify(ev))'
"$PY" "$REPO/core/audio/mix_master.py" --duration "$D" --bgm cyber_grid --events-json out/events.json --voice out/voice.wav --out out/mix.wav
(cd "$REPO" && node core/render/render-video.mjs "$OLDPWD/index.html" --aspect 9:16 --fps 30 --out "$OLDPWD/cau-long-trai-tay-3d.mp4" --audio "$OLDPWD/out/mix.wav")
