#!/usr/bin/env bash
# Việt hoá video cầu lông: tách khung → OCR chữ Trung → xoá và viết chữ Việt → ghép lại với âm thanh gốc.
# Dùng: ./build.sh <video gốc.mp4> <thư mục làm việc> <thư mục font Be Vietnam Pro>
# Cần venv có rapidocr_onnxruntime, opencv-python-headless, pillow (PY).
set -euo pipefail
SRC=$1; WD=$2; FONTS=$3; : "${PY:=python3}"; HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$WD/full" "$WD/outvi"
ffmpeg -v error -y -i "$SRC" "$WD/full/%04d.png"
"$PY" -I - "$WD" <<'PY'
import sys, json, glob, cv2
from rapidocr_onnxruntime import RapidOCR
wd = sys.argv[1]; e = RapidOCR(); fs = sorted(glob.glob(wd + "/full/*.png")); out, tay = {}, {}
for i, f in enumerate(fs):
    img = cv2.imread(f); r, _ = e(img)
    out[i] = [[[list(map(float, p)) for p in b], t, float(s)] for b, t, s in (r or [])]
    if 375 <= i < 480:  # nhãn một chữ (vai/khuỷu/cổ tay) cần phóng to 2x mới đọc được
        big = cv2.resize(img[200:1000], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); r, _ = e(big, box_thresh=.3, text_score=.3)
        tay[i] = [[[[p[0] / 2, p[1] / 2 + 200] for p in b], t, float(s)] for b, t, s in (r or []) if t in ("肩", "肘", "腕")]
json.dump(out, open(wd + "/ocr.json", "w"), ensure_ascii=False); json.dump(tay, open(wd + "/ocr_tay.json", "w"), ensure_ascii=False)
PY
"$PY" -I "$HERE/viet-hoa.py" "$WD/full" "$WD/ocr.json" "$HERE/tu-dien.json" "$FONTS" "$WD/outvi" "$WD/ocr_tay.json"
ffmpeg -v error -y -framerate 30 -i "$WD/outvi/%04d.png" -i "$SRC" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a copy -shortest -movflags +faststart "$HERE/trai-tay-cheo-san-viet-hoa.mp4"
