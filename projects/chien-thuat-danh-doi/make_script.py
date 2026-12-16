"""Sinh script.json cho video chiến thuật đánh đôi (toạ độ theo mét trên sân đôi 6,1 × 13,4)."""
import json, math
S = 125
P = lambda v: f"{v*S:.0f}"


def line(a, b, word, color="#ff7a1a", dash=False, anim="draw", w=10):
    d = " stroke-dasharray='22 18'" if dash else ""
    cls = "" if dash else " class='dl'"
    return (f"<line{cls} data-word='{word}' data-anim='{anim if not dash else 'fade'}' x1='{P(a[0])}' y1='{P(a[1])}' "
            f"x2='{P(b[0])}' y2='{P(b[1])}' stroke='{color}' stroke-width='{w}' stroke-linecap='round'{d}/>")


def arrow(a, b, word, color="#ff7a1a"):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    tip = (b[0] * S, b[1] * S)
    pts = [tip] + [(tip[0] - 46 * math.cos(ang + s), tip[1] - 46 * math.sin(ang + s)) for s in (0.5, -0.5)]
    poly = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    return line(a, b, word, color, w=12) + f"<polygon data-word='{word}' data-anim='fade' points='{poly}' fill='{color}'/>"


def zone(x0, y0, x1, y1, word, fill, stroke):
    return (f"<rect data-word='{word}' data-anim='fade' x='{P(x0)}' y='{P(y0)}' width='{P(x1-x0)}' height='{P(y1-y0)}' "
            f"fill='{fill}' stroke='{stroke}' stroke-width='6'/>")


def hl(l1, l2="", l2word="", cls=""):
    a = f"<div class='l1'>{l1}</div>" if l1 else ""
    b = f"<div class='l2 {cls}' data-word='{l2word}' data-anim='pop'>{l2}</div>" if l2 else ""
    return f"<div class='hl'>{a}{b}</div>"


F0, B0, O1, O2 = (3.3, 8.0), (2.4, 11.8), (2.0, 1.6), (3.6, 4.6)
F1, B1 = (4.5, 10.3), (1.6, 10.3)
RED = "#ff4d5e"

cfg = {
    "slug": "chien-thuat-danh-doi",
    "voice": "vi-VN-NamMinhNeural", "rate": "+12%", "pitch": "+2Hz",
    "tag": "CHIẾN THUẬT ĐÁNH ĐÔI", "brand": "ACM TUẤN QUANG",
    "grid": {"scene": "danger", "word": "9"},
    "players": {"#uF": F0, "#uB": B0, "#o1": O1, "#o2": O2, "#sh": B0},
    "scenes": [
        {"id": "hook", "label": "",
         "vo": "Đồng đội vừa lốp cầu cao, sao bạn vẫn đứng trên lưới?",
         "html": hl("Đồng đội vừa lốp cầu...", "Sao bạn vẫn ở đây?", "sao"),
         "plane": line(B0, O1, "lốp", "#f4f1ec", dash=True)
                  + f"<ellipse data-word='lưới' data-anim='pop' cx='{P(F0[0])}' cy='{P(F0[1])}' rx='95' ry='95' fill='none' stroke='#ffd23f' stroke-width='10'/>",
         "moves": [["lốp", "#sh", 2.0, 1.4, 1.1, 0, "lift"], ["cao", "#o1", 2.0, 1.4, 0.6]]},
        {"id": "danger", "label": "", "gray": True,
         "vo": "Quả lốp đó cho đối thủ cơ hội đập. Chia nửa sân thành 9 ô sẽ thấy: bạn đứng lưới chỉ giữ 3 ô, đồng đội phải gánh 6 ô phía sau.",
         "html": hl("Lưới 9 ô: 1 người", "Gánh 6 ô", "gánh", "bad"),
         "plane": arrow(O1, (5.1, 12.4), "đập", RED)
                  + zone(0.05, 6.75, 6.05, 8.9, "3", "rgba(255,122,26,0.30)", "#ff7a1a")
                  + zone(0.05, 8.96, 6.05, 13.35, "6", "url(#hatch)", RED),
         "moves": [["đập", "#sh", 5.1, 12.4, 0.35], ["gánh", "#uB", 3.4, 12.2, 0.6]]},
        {"id": "rewind", "label": "",
         "vo": "Tua lại nào.",
         "html": hl("Tua lại", "", ""),
         "moves": [["@0", "#sh", *B0, 0.5], ["@0", "#uB", *B0, 0.5], ["@0", "#o1", *O1, 0.5]]},
        {"id": "fix", "label": "",
         "vo": "Đồng đội lốp cao phòng thủ? Lùi ngay về, dàn hàng ngang hai bên.",
         "html": hl("Lốp cao phòng thủ?", "Dàn hàng ngang", "ngang", "ok"),
         "plane": line(B0, O1, "lốp", "#f4f1ec", dash=True) + arrow(F0, F1, "Lùi") + arrow(B0, B1, "ngang")
                  + line(B1, F1, "bên", "#ff7a1a", dash=True),
         "moves": [["lốp", "#sh", 2.0, 1.4, 1.1, 0, "lift"], ["cao", "#o1", 2.0, 1.4, 0.6],
                   ["Lùi", "#uF", *F1, 0.8], ["ngang", "#uB", *B1, 0.7]]},
        {"id": "split", "label": "",
         "vo": "Giờ mỗi người giữ một bên, cột giữa chia đôi. Không ai phải gánh 6 ô nữa.",
         "html": hl("Mỗi người một bên", "Hết cảnh gánh 6 ô", "Không", "ok"),
         "plane": zone(0.05, 6.75, 3.03, 13.35, "một", "rgba(255,122,26,0.28)", "#ff7a1a")
                  + zone(3.07, 6.75, 6.05, 13.35, "bên", "rgba(255,210,63,0.22)", "#ffd23f")
                  + line((3.05, 6.7), (3.05, 13.4), "chia", "#f4f1ec", w=12)},
        {"id": "ready", "label": "",
         "vo": "Giơ vợt sẵn sàng, đối thủ đập là đỡ được ngay.",
         "html": hl("", "Giơ vợt sẵn sàng", "Giơ", "ok"),
         "plane": arrow((2.0, 1.4), (4.4, 10.0), "đập", RED) + arrow((4.4, 10.0), (3.4, 4.2), "đỡ"),
         "moves": [["đập", "#sh", 4.4, 10.0, 0.35], ["đỡ", "#sh", 3.4, 4.2, 0.8, 0, "lift"], ["đỡ", "#o2", 3.4, 4.4, 0.6]]},
        {"id": "rule", "label": "",
         "vo": "Nhớ nhé, đừng bao giờ để đồng đội phòng thủ một mình.",
         "html": hl("Đừng để đồng đội", "Thủ một mình", "một"),
         "plane": zone(0.06, 7.6, 3.0, 13.34, "phòng", "rgba(255,122,26,0.18)", "#ff7a1a")
                  + zone(3.1, 7.6, 6.04, 13.34, "phòng", "rgba(255,122,26,0.18)", "#ff7a1a"),
         "moves": [["Nhớ", "#sh", 3.0, 2.0, 0.6]]},
        {"id": "outro", "label": "", "tail": 1.0,
         "vo": "Gửi ngay video này cho bạn đánh đôi của bạn, và theo dõi ACM Tuấn Quang để học thêm chiến thuật nhé!",
         "html": hl("Gửi ngay cho", "Bạn đánh đôi", "đánh")
                 + "<div class='follow' data-word='theo' data-anim='pop'>THEO DÕI <b>ACM TUẤN QUANG</b></div>"},
    ],
}
open("script.json", "w").write(json.dumps(cfg, ensure_ascii=False, indent=2))
