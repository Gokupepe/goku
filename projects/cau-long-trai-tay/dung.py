"""Chèn mốc lời dẫn (out/vo.json) vào scene.html (phân tích cầu lông) → index.html (trang để engine explainer-video dựng)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
vo = json.load(open(f"{H}/out/vo.json"))
open(f"{H}/index.html", "w").write(open(f"{H}/scene.html").read().replace("__VO__", json.dumps(vo, ensure_ascii=False)))
print("index.html", vo["total"], "giây")
