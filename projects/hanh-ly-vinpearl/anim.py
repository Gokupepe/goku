"""Hoạt hình 2D "Vali của bạn đi đường nào?" (1080x1920, 30fps), vẽ bằng pycairo.
Chạy: python3 anim.py <loi.json> <thư mục giọng đã tăng tốc> <thư mục ra>
Ra: <ra>/hinh.mp4 (không tiếng) và <ra>/moc.json (mốc cảnh, lời, hiệu ứng âm thanh)."""
import sys, os, json, math, wave, subprocess
from multiprocessing import Pool
import cairo

W, H, FPS = 1080, 1920, 30
LOI, VO, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
pi = math.pi

# ---------- thời lượng ----------
def wav_dur(p):
    w = wave.open(p); return w.getnframes() / w.getframerate()
LINES = dict(json.load(open(LOI)))
LEAD = {"0a": .1, "6": 1.0}
MIND = {"0b": 1.7, "6": 3.4}
SCENES = ["0a", "0b", "1", "2", "3", "4", "5a", "5b", "6", "7", "8"]
TL, t = [], 0.0
for k in SCENES:
    v = wav_dur(f"{VO}/{k}.wav"); lead = LEAD.get(k, .25)
    d = max(MIND.get(k, 0), lead + v + (.45 if k != "8" else 2.6))
    TL.append(dict(k=k, t0=t, d=d, lead=lead, v=v, text=LINES[k])); t += d
TOTAL = t
SC = {s["k"]: s for s in TL}
XF = .28  # thời gian trượt chuyển cảnh

def word_time(k, word):
    """Ước lượng thời điểm (giây, tính từ đầu cảnh) đọc tới một chữ, theo tỉ lệ ký tự."""
    s = SC[k]; i = s["text"].find(word)
    return s["lead"] + s["v"] * (i / len(s["text"])) if i >= 0 else s["lead"]

# ---------- tiện ích vẽ ----------
def hx(c, h, a=1.0):
    h = h.lstrip("#"); c.set_source_rgba(int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, pi / 2)
    c.arc(x + r, y + h - r, r, pi / 2, pi); c.arc(x + r, y + r, r, pi, 3 * pi / 2); c.close_path()
def box(c, x, y, w, h, r, col, a=1):
    rr(c, x, y, w, h, r); hx(c, col, a); c.fill()
def circ(c, x, y, r, col, a=1):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * pi); hx(c, col, a); c.fill()
def ell(c, x, y, rx, ry, col, a=1):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.new_sub_path(); c.arc(0, 0, 1, 0, 2 * pi); c.restore(); hx(c, col, a); c.fill()
def line(c, x0, y0, x1, y1, wdt, col, a=1, cap=cairo.LINE_CAP_ROUND):
    c.set_line_cap(cap); c.set_line_width(wdt); hx(c, col, a); c.move_to(x0, y0); c.line_to(x1, y1); c.stroke()
def grad(c, y0, y1, cols, x0=0, x1=0):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for i, col in enumerate(cols):
        h = col.lstrip("#"); g.add_color_stop_rgb(i / (len(cols) - 1), *(int(h[j:j + 2], 16) / 255 for j in (0, 2, 4)))
    return g
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def back(x):  # bật nảy khi xuất hiện
    x = min(1, max(0, x)); s = 1.9; x -= 1; return max(.001, x * x * ((s + 1) * x + s) + 1)
FONT = {"b": "Be Vietnam Pro ExtraBold", "k": "Be Vietnam Pro Black", "m": "Be Vietnam Pro SemiBold"}
def text(c, s, x, y, size, col, f="b", outline=None, ow=10, anchor="c"):
    c.select_font_face(FONT[f], cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size)
    e = c.text_extents(s); tx = x - (e.width / 2 + e.x_bearing if anchor == "c" else (0 if anchor == "l" else e.width))
    ty = y - (e.height / 2 + e.y_bearing)
    c.move_to(tx, ty); c.text_path(s)
    if outline: hx(c, outline); c.set_line_width(ow); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    hx(c, col); c.fill()
    return e.width
def twidth(c, s, size, f="b"):
    c.select_font_face(FONT[f], cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL); c.set_font_size(size); return c.text_extents(s).x_advance

# ---------- bối cảnh ----------
def sky(c, top="#5EC8F2", bot="#D9F4FF", y1=1100):
    c.set_source(grad(c, 0, y1, [top, bot])); c.rectangle(0, 0, W, y1 + 2); c.fill()
def sun(c, x, y, t, r=90):
    for i in range(12):
        a = t * .3 + i * pi / 6; line(c, x + math.cos(a) * (r + 25), y + math.sin(a) * (r + 25), x + math.cos(a) * (r + 70), y + math.sin(a) * (r + 70), 14, "#FFE27A", .8)
    circ(c, x, y, r + 18, "#FFF3B0", .6); circ(c, x, y, r, "#FFD84D")
def cloud(c, x, y, s=1.0, a=.95):
    for dx, dy, r in [(0, 0, 60), (60, -25, 70), (130, 0, 58), (65, 15, 55)]: circ(c, x + dx * s, y + dy * s, r * s, "#FFFFFF", a)
def clouds(c, t, y=260, sp=18):
    for i, (x0, yy, s) in enumerate([(100, y, 1), (620, y + 120, .8), (980, y - 40, .7), (1500, y + 60, .9)]):
        x = (x0 + t * sp * (1 + i * .2)) % 1700 - 300; cloud(c, x, yy, s)
def karst(c, x, base, w, h, col, dark):
    c.move_to(x - w / 2, base)
    c.curve_to(x - w / 2, base - h * .6, x - w * .38, base - h, x - w * .1, base - h)
    c.curve_to(x + w * .14, base - h * 1.03, x + w * .3, base - h * .8, x + w * .34, base - h * .56)
    c.curve_to(x + w * .44, base - h * .3, x + w / 2, base - h * .25, x + w / 2, base); c.close_path(); hx(c, col); c.fill()
    for fx, fy in [(-.25, .75), (.05, .9), (.22, .55), (-.32, .4)]: circ(c, x + fx * w, base - fy * h, w * .07, dark, .7)
def bay(c, horizon, t, karsts=True, shift=0):
    if karsts:
        for x, w, h, col, dk in [(140, 300, 330, "#8DBBA6", "#78A893"), (430, 220, 230, "#9CC5B2", "#86B39F"),
                                 (760, 340, 380, "#86B6A0", "#6FA28B"), (1010, 220, 260, "#9CC5B2", "#86B39F")]:
            karst(c, (x + shift) % 1500 - 100 if shift else x, horizon + 6, w, h, col, dk)
    c.set_source(grad(c, horizon, H, ["#3CC3E8", "#1E9CD0"])); c.rectangle(0, horizon, W, H - horizon); c.fill()
    for i in range(14):
        y = horizon + 40 + i * 70; x = (i * 197 + t * 40) % 1200 - 100
        line(c, x, y, x + 90, y, 7, "#FFFFFF", .45)
def palm(c, x, base, s=1.0, sway=0.0):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_width(28 * s); hx(c, "#9B6B43")
    c.move_to(x, base); c.curve_to(x + 10 * s, base - 150 * s, x + 30 * s, base - 260 * s, x + 50 * s, base - 330 * s); c.stroke()
    tx, ty = x + 50 * s, base - 330 * s
    for i in range(7):
        a = -pi + i * pi / 6 + sway * .15
        c.save(); c.translate(tx, ty); c.rotate(a + .2); c.scale(1, .32)
        c.new_sub_path(); c.arc(95 * s, 0, 95 * s, 0, 2 * pi); c.restore(); hx(c, "#3FB56B" if i % 2 else "#2E9E58"); c.fill()
    circ(c, tx, ty + 5, 16 * s, "#7A4E2D")
def planks(c, y0, y1, col="#D4A46A", gap="#B98547"):
    hx(c, col); c.rectangle(0, y0, W, y1 - y0); c.fill()
    y, hgt = y0, 24
    while y < y1:
        line(c, 0, y, W, y, 4, gap, .8, cairo.LINE_CAP_BUTT); y += hgt; hgt *= 1.12

# ---------- nhân vật ----------
OUTFIT = {
    "bell": dict(top="#1E57A6", trim="#F4B731", pants="#173F78", shoe="#1B1B1B", hair="#2B1D14", skin="#F3C9A2"),
    "dad": dict(top="#38B6E8", trim="#FFFFFF", pants="#E9D3A0", shoe="#6B4A2E", hair="#2B1D14", skin="#E8B48A"),
    "mom": dict(top="#FF9F43", trim="#FFFFFF", pants="#FF9F43", shoe="#C0504D", hair="#4A2C1C", skin="#F6CDA8"),
    "kid": dict(top="#FF5C5C", trim="#FFFFFF", pants="#3B6FD8", shoe="#FFFFFF", hair="#2B1D14", skin="#F3C9A2"),
}
def arm_end(side, a, L=185):
    r = math.radians(a); return (side * (72 + L * math.sin(r)), -385 + L * math.cos(r))
def person(c, x, y, s, kind, walk=0.0, armL=12, armR=12, face="smile", facing=1, bow=0.0, legs=True, cap=True):
    o = OUTFIT[kind]; c.save(); c.translate(x, y); c.scale(s * facing, s)
    if legs:
        for side in (-1, 1):
            a = side * walk * 24
            c.save(); c.translate(side * 30, -205); c.rotate(math.radians(a))
            box(c, -24, 0, 48, 200, 22, o["pants"]); ell(c, 10, 200, 40, 20, o["shoe"]); c.restore()
    c.save(); c.translate(0, -200); c.rotate(bow); c.translate(0, 200)
    # thân
    if kind == "mom":
        c.move_to(-70, -410); c.line_to(70, -410); c.line_to(105, -150); c.line_to(-105, -150); c.close_path(); hx(c, o["top"]); c.fill()
    else:
        box(c, -76, -415, 152, 235, 42, o["top"])
    if kind == "bell":
        c.move_to(-30, -415); c.line_to(0, -360); c.line_to(30, -415); c.close_path(); hx(c, "#FFFFFF"); c.fill()
        c.move_to(-16, -392); c.line_to(16, -392); c.line_to(0, -372); c.close_path(); hx(c, "#C0392B"); c.fill()
        for by in (-330, -280, -230): circ(c, 0, by, 8, o["trim"])
        line(c, -76, -200, 76, -200, 10, o["trim"], 1, cairo.LINE_CAP_BUTT)
    if kind == "dad":
        for px, py in [(-40, -380), (30, -340), (-20, -280), (45, -250), (-50, -220)]: circ(c, px, py, 11, "#FFFFFF", .8)
    if kind == "kid":
        circ(c, 0, -320, 26, "#FFE066")
    # tay
    for side, a in ((-1, armL), (1, armR)):
        ex, ey = arm_end(side, a); sx = side * 72
        line(c, sx, -385, ex, ey, 40, o["top"] if kind != "mom" else o["skin"]); circ(c, ex, ey, 23, o["skin"])
        if kind == "bell": line(c, sx + (ex - sx) * .82, -385 + (ey + 385) * .82, sx + (ex - sx) * .9, -385 + (ey + 385) * .9, 42, "#FFFFFF", 1, cairo.LINE_CAP_BUTT)
    # đầu
    box(c, -20, -440, 40, 40, 10, o["skin"])
    circ(c, 0, -505, 84, o["skin"])
    if kind == "mom":
        c.new_sub_path(); c.arc(0, -510, 88, pi, 2 * pi); hx(c, o["hair"]); c.fill(); box(c, -95, -520, 40, 110, 20, o["hair"]); box(c, 55, -520, 40, 110, 20, o["hair"])
    else:
        c.new_sub_path(); c.arc(0, -515, 86, pi * 1.02, pi * 1.98); hx(c, o["hair"]); c.fill()
    # mặt
    circ(c, -50, -478, 15, "#FF8FA3", .45); circ(c, 50, -478, 15, "#FF8FA3", .45)
    circ(c, -30, -508, 10, "#2B1D14")
    if face == "wink":
        c.set_line_width(7); hx(c, "#2B1D14"); c.set_line_cap(cairo.LINE_CAP_ROUND); c.new_sub_path(); c.arc(30, -502, 13, pi * 1.1, pi * 1.9); c.stroke()
    else: circ(c, 30, -508, 10, "#2B1D14")
    if face in ("o", "woa"):
        ell(c, 0, -465, 18, 24 if face == "woa" else 14, "#8E2B2B")
    else:
        c.set_line_width(7); hx(c, "#8E2B2B"); c.new_sub_path(); c.arc(0, -482, 26, pi * .15, pi * .85); c.stroke()
    if kind == "dad":
        box(c, -58, -522, 50, 28, 10, "#1E1E1E"); box(c, 8, -522, 50, 28, 10, "#1E1E1E"); line(c, -8, -510, 8, -510, 6, "#1E1E1E")
    if kind == "mom":
        ell(c, 0, -585, 150, 32, "#F7E3B5"); box(c, -70, -650, 140, 70, 35, "#F7E3B5"); box(c, -70, -605, 140, 16, 4, "#FF6F61")
    if kind == "bell" and cap:
        box(c, -66, -640, 132, 66, 16, o["top"]); box(c, -66, -594, 132, 14, 4, o["trim"]); ell(c, 22, -580, 70, 13, "#123A70")
    c.restore(); c.restore()

def suitcase(c, x, y, w, h, col, handle=0.0, tag=True, s=1.0):
    """(x, y) = đáy giữa vali."""
    c.save(); c.translate(x, y); c.scale(s, s)
    if handle > 0:
        line(c, -w * .18, -h, -w * .18, -h - handle, 10, "#555555", 1, cairo.LINE_CAP_BUTT); line(c, w * .18, -h, w * .18, -h - handle, 10, "#555555", 1, cairo.LINE_CAP_BUTT)
        line(c, -w * .22, -h - handle, w * .22, -h - handle, 16, "#333333")
    else:
        rr(c, -w * .2, -h - 26, w * .4, 34, 14); c.set_line_width(10); hx(c, "#444444"); c.stroke()
    box(c, -w / 2, -h, w, h, 22, col)
    for f in (-.25, 0, .25): line(c, w * f, -h + 16, w * f, -16, 6, "#000000", .12)
    circ(c, -w * .32, 4, 11, "#333333"); circ(c, w * .32, 4, 11, "#333333")
    if tag:
        line(c, w * .3, -h + 10, w * .46, -h + 46, 4, "#8D6E63"); c.save(); c.translate(w * .46, -h + 46); c.rotate(.25)
        box(c, -18, 0, 36, 54, 6, "#FFF6D5"); circ(c, 0, 10, 5, "#8D6E63"); c.restore()
    c.restore()

def buggy(c, x, y, s, t, riders=(), bags=0, driver=True, wheel=0.0, facing=1):
    c.save(); c.translate(x, y); c.scale(s * facing, s)
    for px in (-215, 215): box(c, px - 8, -440, 16, 300, 6, "#D9D9D9")
    box(c, -270, -460, 540, 34, 14, "#FFFFFF")
    for i in range(9): c.new_sub_path(); c.arc(-240 + i * 60, -426, 30, 0, pi); hx(c, "#14B3A6"); c.fill()
    box(c, 50, -300, 32, 160, 14, "#14B3A6"); box(c, -170, -300, 32, 160, 14, "#14B3A6")
    for i, (kind, armR) in enumerate(riders):
        person(c, 140 - i * 210, -95, .45, kind, armR=armR, legs=False)
    if driver: person(c, 140 if not riders else 140, -95, .45, "bell", armL=60, armR=60, legs=False) if not riders else None
    for i in range(bags):
        suitcase(c, -300 + 0 * i, -150 - i * 62, 120, 60, ["#FFC93C", "#FF6B6B", "#7ED957", "#A97CF8"][i % 4], tag=False)
    c.move_to(-300, -60); c.line_to(-300, -170); c.line_to(150, -170); c.curve_to(240, -170, 300, -140, 300, -60); c.close_path(); hx(c, "#FFFFFF"); c.fill()
    line(c, -300, -120, 300, -120, 12, "#14B3A6", 1, cairo.LINE_CAP_BUTT)
    line(c, 200, -170, 240, -230, 10, "#555555"); ell(c, 240, -232, 34, 10, "#333333")
    box(c, 270, -140, 30, 22, 8, "#FFE066")
    for wx in (-180, 180):
        circ(c, wx, -50, 52, "#222222"); circ(c, wx, -50, 24, "#BDBDBD")
        for k in range(3):
            a = wheel + k * 2 * pi / 3; line(c, wx, -50, wx + math.cos(a) * 22, -50 + math.sin(a) * 22, 6, "#777777")
    c.restore()

def boat(c, x, y, s, t):
    c.save(); c.translate(x, y + math.sin(t * 2.4) * 6); c.scale(s, s)
    c.move_to(-330, -90); c.line_to(300, -90); c.curve_to(360, -90, 380, -60, 330, 0); c.line_to(-300, 0); c.close_path(); hx(c, "#FFFFFF"); c.fill()
    line(c, -320, -45, 345, -45, 16, "#1E57A6", 1, cairo.LINE_CAP_BUTT)
    box(c, -200, -200, 330, 115, 30, "#F4F7FB")
    for i in range(4): box(c, -175 + i * 75, -175, 55, 45, 12, "#4FC3F7")
    box(c, -20, -240, 14, 45, 4, "#C62828")
    for i in range(6): circ(c, -340 - i * 30, -10 + math.sin(t * 6 + i) * 5, 24 - i * 3, "#FFFFFF", .8)
    c.restore()

def burst(c, cx, cy, t, cols=("#FFE066", "#FFD23F"), n=16, R=1400):
    for i in range(n):
        a0 = t * .25 + i * 2 * pi / n; c.move_to(cx, cy)
        c.arc(cx, cy, R, a0, a0 + pi / n); c.close_path(); hx(c, cols[i % 2]); c.fill()
def sparkle(c, x, y, r, col="#FFFFFF", a=1):
    c.move_to(x, y - r); c.curve_to(x, y, x, y, x + r, y); c.curve_to(x, y, x, y, x, y + r); c.curve_to(x, y, x, y, x - r, y)
    c.curve_to(x, y, x, y, x, y - r); hx(c, col, a); c.fill()

# ---------- lớp phủ chung ----------
def chip(c, s, t, y=300, col="#14B3A6"):
    sc = back(t / .4); w = twidth(c, s, 46) + 80
    c.save(); c.translate(W / 2, y); c.scale(sc, sc)
    box(c, -w / 2 + 6, -38, w, 84, 42, "#0B6F67"); box(c, -w / 2, -44, w, 84, 42, col)
    text(c, s, 0, -2, 46, "#FFFFFF"); c.restore()
def pov_badge(c, t):
    box(c, 60, 1545, 230, 70, 35, "#000000", .55); circ(c, 100, 1580, 14, "#FF3B30", .5 + .5 * (math.sin(t * 6) > 0))
    text(c, "POV", 190, 1580, 38, "#FFFFFF")
def wrap(c, s, size, maxw):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        tr = (cur + " " + wd).strip()
        if twidth(c, tr, size) > maxw and cur: lines.append(cur); cur = wd
        else: cur = tr
    return lines + ([cur] if cur else [])
def chunks(s):
    out, cur = [], ""
    for ch in s:
        cur += ch
        if ch in ".!?" and len(cur.strip()) > 3: out.append(cur.strip()); cur = ""
    if cur.strip(): out.append(cur.strip())
    return out
def caption(c, k, tl):
    s = SC[k]; tt = tl - s["lead"]
    if tt < -0.05 or tt > s["v"] + .3: return
    cs = chunks(s["text"]); tot = sum(len(x) for x in cs); acc = 0
    for ch in cs:
        if tt <= s["v"] * (acc + len(ch)) / tot or ch is cs[-1]: break
        acc += len(ch)
    lines = wrap(c, ch, 54, 900); lh = 72; hgt = len(lines) * lh + 40
    y0 = 1500 - hgt
    box(c, 70, y0 + 8, 940, hgt, 34, "#0B3D66", .9); box(c, 70, y0, 940, hgt, 34, "#FFFFFF", .97)
    for i, ln in enumerate(lines): text(c, ln, W / 2, y0 + 20 + lh / 2 + i * lh, 54, "#0B3D66")

# ---------- cảnh ----------
SFX = []  # (giây tuyệt đối, loại)
def ev(k, tl, kind): SFX.append((round(SC[k]["t0"] + tl, 3), kind))

def s0a(c, t, d):
    sh = math.sin(t * 30) * 3 * max(0, 1 - abs(t - 1.25) * 4)
    c.translate(sh, 0)
    sky(c, y1=900); sun(c, 880, 210, t, 70); clouds(c, t, 180); bay(c, 760, t)
    boat(c, 330, 860, .8, t)
    c.set_source(grad(c, 960, H, ["#D8A86E", "#B98245"])); c.move_to(0, 960); c.line_to(W, 960); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.fill()
    for i in range(12):
        y = 960 + (i ** 1.6) * 14; line(c, 0, y, W, y, 3 + i * .4, "#9E6B36", .6, cairo.LINE_CAP_BUTT)
    suitcase(c, 560, 1620, 360, 420, "#FFC93C", handle=260)
    g = ease(t / 1.2); hxp, hyp = 560 + 30, 1620 - 420 - 260
    ex, ey = 1150 + (hxp - 1150) * g, 2250 + (hyp + 40 - 2250) * g
    line(c, 1250, 2300, ex, ey + 60, 170, "#1E57A6"); line(c, ex + (1250 - ex) * .08, ey + 60 + (2300 - ey) * .08, ex + (1250 - ex) * .13, ey + 60 + (2300 - ey) * .13, 176, "#FFFFFF", 1, cairo.LINE_CAP_BUTT)
    if t < 1.2:
        circ(c, ex, ey + 30, 70, "#F3C9A2")
        for i in range(4): line(c, ex - 50 + i * 33, ey + 10, ex - 60 + i * 38, ey - 60, 30, "#F3C9A2")
    else:
        box(c, ex - 90, ey - 40, 180, 110, 50, "#F3C9A2")
        for i in range(4): line(c, ex - 62 + i * 41, ey - 30, ex - 62 + i * 41, ey + 30, 3, "#D9A47F")
        for i in range(5):
            a = i * pi / 2.5 + .3; r = 150 + (t - 1.2) * 300
            line(c, ex + math.cos(a) * r * .7, ey + math.sin(a) * r * .7, ex + math.cos(a) * r, ey + math.sin(a) * r, 10, "#FFFFFF", max(0, 1 - (t - 1.2) * 2))
    c.translate(-sh, 0)
    wob = math.sin(t * 3) * .02
    c.save(); c.translate(W / 2, 330); c.rotate(wob - .03)
    box(c, -470, -150, 940, 300, 40, "#0B3D66", .25)
    text(c, "VALI CỦA BẠN", 0, -62, 104, "#FFE066", "k", "#0B3D66", 18)
    text(c, "ĐI ĐƯỜNG NÀO?", 0, 62, 104, "#FFFFFF", "k", "#0B3D66", 18); c.restore()
    pov_badge(c, t)
def s0b(c, t, d):
    burst(c, W / 2, 900, t, ("#FFE066", "#FFF1A8"))
    up = back(t / .35)
    person(c, W / 2, 2350 - 120 * up, 2.6, "bell", armR=150 + 10 * math.sin(t * 8), armL=10, face="wink" if t > .25 else "smile")
    sc = back((t - .15) / .35)
    c.save(); c.translate(W / 2, 330); c.scale(sc, sc); c.rotate(-.05)
    text(c, "TAY MÌNH NÈ!", 0, 0, 120, "#FFFFFF", "k", "#E8505B", 22); c.restore()
    for i in range(6): sparkle(c, 200 + i * 140, 520 + 60 * math.sin(i * 2 + t * 5), 22 + 10 * math.sin(t * 7 + i), "#FFFFFF")
def s1(c, t, d):
    sky(c, y1=1000); sun(c, 860, 230, t); clouds(c, t, 200); bay(c, 900, t)
    bx = -500 + 830 * ease(t / 3.0); boat(c, bx, 1240, 1.0, t)
    hx(c, "#C98F55"); c.rectangle(560, 1240, 520, 60); c.fill(); planks(c, 1300, 1420)
    for px in range(600, 1100, 110): box(c, px, 1240, 26, 260, 6, "#8D5B30")
    hx(c, "#C98F55"); c.rectangle(0, 1300, W, 120); c.fill()
    planks(c, 1300, H)
    person(c, 820, 1330, .9, "bell", armR=150 + 22 * math.sin(t * 9), armL=10, face="o" if 1.0 < t < 1.6 else "smile")
    if t > 3.2:
        for i, kind in enumerate(("dad", "mom", "kid")):
            p = ease((t - 3.2 - i * .3) / 1.6); x = 330 + 90 * i + 160 * p
            person(c, x, 1330 if kind != "kid" else 1330, .62 if kind != "kid" else .42, kind, walk=math.sin(t * 9 + i) * (1 - p), armR=20 + 130 * (p > .95))
    chip(c, "CẦU TÀU", t)
def s2(c, t, d):
    sky(c, y1=900); clouds(c, t, 180); bay(c, 800, t)
    hx(c, "#C98F55"); c.rectangle(0, 1100, W, H); c.fill(); planks(c, 1100, H)
    n = sum(1 for tt in (1.1, 1.7, 2.3, 2.9) if t > tt)
    riders = (("dad", 20), ("mom", 20)) if t > 3.6 else ()
    buggy(c, 640, 1420, 1.15, t, riders=riders, bags=n, driver=False)
    for i, tt in enumerate((1.1, 1.7, 2.3, 2.9)):
        if 0 < t - tt < .35:
            sc = back((t - tt) / .3); c.save(); c.translate(640 - 300 * 1.15, 1420 - (150 + i * 62) * 1.15); c.scale(sc, sc)
            sparkle(c, 70, -40, 40, "#FFFFFF"); c.restore()
    person(c, 190, 1500, .78, "bell", armL=10, armR=70 + 30 * math.sin(t * 6), face="smile")
    if t <= 3.0: suitcase(c, 330, 1500, 150, 170, ["#FFC93C", "#FF6B6B", "#7ED957", "#A97CF8"][min(n, 3)])
    if t > 3.6: person(c, 840, 1500, .4, "kid", armR=150 + 20 * math.sin(t * 10))
    a = math.sin(t * 3) * .18
    c.save(); c.translate(820, 520); c.rotate(a); line(c, 0, -120, 0, 0, 6, "#8D6E63")
    sc = back((t - .3) / .4); c.scale(sc, sc)
    box(c, -130, 0, 260, 330, 26, "#FFF6D5"); circ(c, 0, 40, 18, "#8D6E63", 1)
    text(c, "THẺ HÀNH LÝ", 0, 110, 32, "#0B3D66"); line(c, -90, 170, 90, 170, 5, "#0B3D66", .4); line(c, -90, 230, 90, 230, 5, "#0B3D66", .4)
    text(c, "Tên khách", 0, 150, 26, "#0B3D66", "m"); text(c, "Phòng", 0, 210, 26, "#0B3D66", "m"); c.restore()
    chip(c, "BƯỚC 1 · GẮN THẺ, XẾP XE", t)
def s3(c, t, d):
    cut = d * .62
    if t < cut:  # POV lái buggy
        vp = 540 + 80 * math.sin(t * .8); hz = 900
        sky(c, y1=hz); sun(c, 250, 230, t, 70); clouds(c, t, 200, 10)
        c.set_source(grad(c, hz, H, ["#3CC3E8", "#1E9CD0"])); c.rectangle(0, hz, W, H - hz); c.fill()
        for x, w, h, col, dk in [(120, 260, 260, "#8DBBA6", "#78A893"), (380, 180, 170, "#9CC5B2", "#86B39F")]: karst(c, x + (vp - 540) * .3, hz + 4, w, h, col, dk)
        for i in range(10):
            y = hz + 30 + i * i * 9; x = (i * 150 - t * 60 * (1 + i * .2)) % 700 - 100; line(c, x, y, x + 60 + i * 10, y, 4 + i, "#FFFFFF", .4)
        c.move_to(vp + 10, hz); c.line_to(W, hz); c.line_to(W, H); c.line_to(vp + 520, H); c.close_path(); hx(c, "#7CCB5E"); c.fill()
        c.move_to(vp - 25, hz); c.line_to(vp + 25, hz); c.line_to(vp + 560, H); c.line_to(vp - 640, H); c.close_path(); hx(c, "#9AA3AD"); c.fill()
        c.move_to(vp - 25, hz); c.line_to(vp - 33, hz); c.line_to(vp - 680, H); c.line_to(vp - 640, H); c.close_path(); hx(c, "#FFFFFF"); c.fill()
        for i in range(12):
            z = ((i / 12) - t * .35) % 1.0; z2 = z + .035
            def P(zz): yy = hz + (H - hz) * zz ** 2.2; return yy
            line(c, vp + (P(z) - hz) * .0, P(z), vp, P(z2), 6 + 30 * z, "#FFFFFF", .9, cairo.LINE_CAP_BUTT)
        for i in range(5):
            z = ((i / 5) - t * .3) % 1.0; zz = z ** 2.2; y = hz + (H - hz) * zz
            palm(c, vp + 120 + 1100 * zz, y, .2 + 2.2 * zz, math.sin(t * 2 + i))
        box(c, -50, 1640, W + 100, 400, 80, "#F2F2F2"); box(c, -50, 1640, W + 100, 30, 15, "#14B3A6")
        rot = math.sin(t * .8) * .18
        c.save(); c.translate(540, 1820); c.rotate(rot)
        c.set_line_width(46); hx(c, "#2A2A2A"); c.new_sub_path(); c.arc(0, 0, 300, pi, 2 * pi); c.stroke()
        line(c, -290, -20, 290, -20, 30, "#2A2A2A"); circ(c, 0, -20, 60, "#3A3A3A")
        for side in (-1, 1):
            hx_ = side * 260; line(c, hx_, -60, hx_ + side * 220, 220, 130, "#1E57A6"); circ(c, hx_, -70, 62, "#F3C9A2")
            line(c, hx_ + side * 50, -10, hx_ + side * 80, 50, 134, "#FFFFFF", 1, cairo.LINE_CAP_BUTT)
        c.restore()
        for i in range(4):
            y = 700 + i * 160; x = (i * 260 + t * 900) % 1400 - 200; line(c, x, y, x + 180, y, 6, "#FFFFFF", .55)
        pov_badge(c, t)
    else:
        tt = t - cut
        sky(c, y1=1000); sun(c, 880, 220, t); clouds(c, t, 200, 25)
        bay(c, 950, t, shift=-tt * 60 + 400)
        hx(c, "#9AA3AD"); c.rectangle(0, 1380, W, 120); c.fill(); hx(c, "#7CCB5E"); c.rectangle(0, 1500, W, H); c.fill()
        for i in range(8): x = (i * 160 - tt * 500) % 1300 - 100; line(c, x, 1440, x + 70, 1440, 8, "#FFFFFF")
        for i in range(4): palm(c, (i * 420 - tt * 500) % 1700 - 200, 1520, .9, math.sin(t * 2 + i))
        buggy(c, 540, 1400 + math.sin(t * 14) * 3, 1.05, t, riders=(("bell", 60), ("dad", 150 + 15 * math.sin(t * 9)), ("mom", 20)), bags=2, wheel=t * 8)
        person(c, 540 - 1.05 * 240, 1400 - 95 * 1.05, .47, "kid", armR=150 + 20 * math.sin(t * 11), legs=False)
    chip(c, "BƯỚC 2 · BUGGY LÊN SẢNH", t)
def lobby_bg(c, t):
    sky(c, y1=1100); clouds(c, t, 200, 12)
    hx(c, "#F7F3EA"); c.rectangle(90, 640, 900, 680); c.fill()
    c.move_to(60, 650); c.line_to(540, 470); c.line_to(1020, 650); c.close_path(); hx(c, "#FFFFFF"); c.fill()
    c.move_to(60, 650); c.line_to(540, 470); c.line_to(1020, 650); c.set_line_width(10); hx(c, "#D8B45C"); c.stroke()
    for i in range(6):
        x = 160 + i * 152
        box(c, x - 18, 700, 36, 600, 10, "#FFFFFF"); box(c, x - 26, 690, 52, 22, 6, "#E8DCC0")
        if i < 5:
            c.new_sub_path(); c.arc(x + 76, 860, 52, pi, 2 * pi); c.line_to(x + 128, 1080); c.line_to(x + 24, 1080); c.close_path(); hx(c, "#9ED8F0"); c.fill()
    box(c, 420, 1020, 240, 300, 120, "#7A5230"); box(c, 380, 760, 320, 70, 18, "#0B3D66"); text(c, "SẢNH", 540, 795, 42, "#F4D27A")
    hx(c, "#E3D9C6"); c.rectangle(0, 1300, W, 40); c.fill()
    hx(c, "#CFC6B3"); c.rectangle(0, 1340, W, H); c.fill()
    palm(c, 60, 1330, 1.1, math.sin(t * 2)); palm(c, 1010, 1330, 1.0, math.sin(t * 2 + 1))
def trolley(c, x, y, s, bags):
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(bags): suitcase(c, 0, -40 - i * 95, 180, 90, ["#FFC93C", "#FF6B6B", "#7ED957"][i % 3], tag=False)
    line(c, -130, -40, 130, -40, 18, "#D4A62A", 1, cairo.LINE_CAP_BUTT)
    for px in (-120, 120): line(c, px, -40, px, -420, 14, "#D4A62A")
    c.set_line_width(14); hx(c, "#D4A62A"); c.new_sub_path(); c.arc(0, -420, 120, pi, 2 * pi); c.stroke()
    circ(c, -100, 0, 22, "#333333"); circ(c, 100, 0, 22, "#333333"); c.restore()
def s4(c, t, d):
    lobby_bg(c, t)
    bx = -400 + 760 * ease(t / 1.6)
    buggy(c, bx, 1480, .9, t, riders=() if t > 2.2 else (("bell", 60), ("dad", 20), ("mom", 20)), bags=0 if t > 2.4 else 2, wheel=bx / 50)
    if t > 2.2:
        for i, kind in enumerate(("dad", "mom", "kid")):
            p = ease((t - 2.2 - i * .15) / 2.2); x = 300 + i * 80 + 160 * p; y = 1480 - 160 * p; sc = (.5 if kind != "kid" else .34) * (1 - .3 * p)
            person(c, x, y, sc, kind, walk=math.sin(t * 9 + i) * .8, facing=-1 if p > .1 else 1)
        person(c, 690, 1520, .62, "bell", armL=40, armR=95, face="smile")
        trolley(c, 880, 1520, .8, sum(1 for tt in (2.4, 2.8, 3.2) if t > tt))
    chip(c, "BƯỚC 3 · SẢNH ĐẢO", t)
def corridor(c, t, speed=.5):
    vx, vy = 540, 900
    c.set_source(grad(c, 0, H, ["#FBEFD8", "#F3E1BF"])); c.rectangle(0, 0, W, H); c.fill()
    c.move_to(vx - 120, vy + 150); c.line_to(vx + 120, vy + 150); c.line_to(W + 300, H); c.line_to(-300, H); c.close_path(); hx(c, "#B84A4A"); c.fill()
    c.move_to(vx - 120, vy - 150); c.line_to(vx + 120, vy - 150); c.line_to(W + 300, 0); c.line_to(-300, 0); c.close_path(); hx(c, "#FFFFFF"); c.fill()
    box(c, vx - 120, vy - 150, 240, 300, 6, "#F6E6C8")
    for i in range(8):
        z = ((i / 8) + t * speed) % 1.0; k = z ** 2.4; sc = .1 + 3 * k
        for side in (-1, 1):
            x = vx + side * (130 + 900 * k); y0, y1 = vy - 120 * sc * .9, vy + 150 * sc
            box(c, x - (0 if side > 0 else 70 * sc), y0, 70 * sc, y1 - y0, 6 * sc, "#8B5E3C")
        circ(c, vx, vy - 150 - 700 * k, 10 + 40 * k, "#FFF6C4", .9)
        for j in range(3): line(c, vx - 300 * k * 2 + j * 300 * k * 2, vy + 150 + 900 * k, vx - 300 * k * 2 + j * 300 * k * 2 + 60 * k, vy + 150 + 900 * k, 8 * k, "#E0A33A", .7, cairo.LINE_CAP_BUTT)
def room(c, t, opened=1.0, light=0.0):
    hx(c, "#FFF4E0"); c.rectangle(0, 0, W, H); c.fill()
    c.set_source(grad(c, 380, 1250, ["#7FD6F7", "#D9F4FF"])); c.rectangle(110, 380, 860, 820); c.fill()
    sun(c, 760, 560, t, 60); bay(c, 900, t) if False else None
    c.save(); c.rectangle(110, 380, 860, 820); c.clip()
    for x, w, h, col, dk in [(250, 260, 280, "#86B6A0", "#6FA28B"), (520, 180, 180, "#9CC5B2", "#86B39F"), (820, 300, 330, "#86B6A0", "#6FA28B")]: karst(c, x, 905, w, h, col, dk)
    c.set_source(grad(c, 900, 1200, ["#3CC3E8", "#1E9CD0"])); c.rectangle(110, 900, 860, 300); c.fill()
    for i in range(5): x = 150 + (i * 190 + t * 40) % 800; line(c, x, 960 + i * 45, x + 80, 960 + i * 45, 6, "#FFFFFF", .5)
    c.restore()
    c.set_line_width(26); hx(c, "#FFFFFF"); c.rectangle(110, 380, 860, 820); c.stroke(); line(c, 540, 380, 540, 1200, 18, "#FFFFFF")
    cw = 440 * (1 - opened) + 70
    for side in (-1, 1):
        x0 = 90 if side < 0 else W - 90 - cw
        box(c, x0, 340, cw, 920, 20, "#2FB3A8")
        for j in range(int(cw // 60) + 1): line(c, x0 + 30 + j * 60, 360, x0 + 30 + j * 60, 1240, 6, "#1E8F86", .6)
    box(c, 60, 320, 960, 40, 16, "#C9A15A")
    hx(c, "#E7D3B1"); c.rectangle(0, 1300, W, H); c.fill()
    if light > 0:
        c.set_source_rgba(1, 1, .85, .18 * light); c.rectangle(0, 0, W, H); c.fill()
def s5a(c, t, d):
    a, b = d * .22, d * .5
    if t < a:
        c.set_source(grad(c, 0, H, ["#E9C46A", "#C9A227"])); c.rectangle(0, 0, W, H); c.fill()
        box(c, 140, 260, 800, 1300, 30, "#DDEEF5"); box(c, 160, 280, 760, 1260, 24, "#BFDCEA")
        for i in range(3): line(c, 250 + i * 220, 320, 160 + i * 220, 1500, 30, "#FFFFFF", .35)
        person(c, 540, 1900, 2.0, "bell", armL=10, armR=150 + 12 * math.sin(t * 10), face="wink" if t > a * .5 else "smile")
        sparkle(c, 540, 1135, 40 + 15 * math.sin(t * 12), "#FFFFFF")
        box(c, 760, 1420, 190, 90, 40, "#000000", .5); text(c, "8 ▲", 855, 1465, 44, "#FFE066")
    elif t < b:
        tt = t - a; corridor(c, tt, .55)
        for i in range(3): suitcase(c, 540, 1560 - i * 140, 330 - i * 30, 140, ["#FFC93C", "#FF6B6B", "#7ED957"][i], tag=False)
        line(c, 110, 1720, 970, 1720, 40, "#D4A62A"); line(c, 140, 1720, 170, 1440, 26, "#D4A62A"); line(c, 940, 1720, 910, 1440, 26, "#D4A62A")
        for side in (-1, 1):
            hxp = 540 + side * 260; line(c, hxp + side * 120, 2050, hxp, 1745, 150, "#1E57A6"); box(c, hxp - 75, 1680, 150, 100, 45, "#F3C9A2")
            line(c, hxp + side * 30, 1800, hxp + side * 50, 1860, 156, "#FFFFFF", 1, cairo.LINE_CAP_BUTT)
        pov_badge(c, t)
    else:
        tt = t - b
        room(c, t, 0.0, light=ease((tt - .5) / .3))
        box(c, 130, 1300, 300, 30, 8, "#8B5E3C"); line(c, 160, 1330, 160, 1430, 14, "#8B5E3C"); line(c, 400, 1330, 400, 1430, 14, "#8B5E3C")
        suitcase(c, 280, 1300, 220, 260, "#FFC93C")
        person(c, 660, 1600, .85, "bell", armL=15, armR=95 if tt > .4 else 20, face="smile")
        if tt > .5:
            sc = back((tt - .5) / .35); c.save(); c.translate(870, 600); c.scale(sc, sc)
            circ(c, 0, 0, 70, "#FFE066"); text(c, "ĐÈN", 0, 110, 36, "#0B3D66"); c.restore()
        if tt > 1.0:
            sc = back((tt - 1.0) / .35); c.save(); c.translate(870, 900); c.scale(sc, sc)
            box(c, -110, -45, 220, 90, 20, "#FFFFFF"); line(c, -80, 0, 80, 0, 6, "#9AA3AD")
            for i in range(3): line(c, -60 + i * 60, 60, -70 + i * 60, 110 + 10 * math.sin(t * 8 + i), 7, "#7FD6F7")
            text(c, "ĐIỀU HOÀ", 0, 160, 36, "#0B3D66"); c.restore()
    chip(c, "BƯỚC 4 · LÊN TẬN PHÒNG", t if t < a else t)
def s5b(c, t, d):
    t3, t2, t1, to = (word_time("5b", w) for w in ("Ba,", "hai,", "một,", "mở rèm"))
    op = ease((t - to) / .9)
    room(c, t, op)
    for side in (-1, 1):
        x = 540 + side * (40 + 420 * op)
        line(c, x + side * 160, 2100, x + side * 20, 1300, 150, "#1E57A6"); box(c, x - 60, 1180, 120, 160, 50, "#F3C9A2")
        line(c, x + side * 60, 1420, x + side * 90, 1500, 156, "#FFFFFF", 1, cairo.LINE_CAP_BUTT)
    for tt, s in ((t3, "3"), (t2, "2"), (t1, "1")):
        if 0 < t - tt < .55:
            sc = back((t - tt) / .3); c.save(); c.translate(W / 2, 760); c.scale(sc, sc)
            circ(c, 0, 0, 150, "#E8505B"); text(c, s, 0, 0, 200, "#FFFFFF", "k"); c.restore()
    if t > to:
        fl = max(0, 1 - (t - to) / .7); c.set_source_rgba(1, 1, 1, .85 * fl); c.rectangle(0, 0, W, H); c.fill()
        for i in range(8):
            sparkle(c, 200 + (i * 137) % 700, 450 + (i * 211) % 650, (20 + 18 * math.sin(t * 6 + i)) * op, "#FFFFFF")
    pov_badge(c, t)
    chip(c, "BƯỚC 4 · LÊN TẬN PHÒNG", 1)
def s6(c, t, d):
    room(c, t, 1.0)
    person(c, 260, 1330, .8, "dad", armL=150, armR=150, face="woa")
    person(c, 470, 1330, .78, "mom", armL=140, armR=20, face="woa")
    hf = ease((t - .7) / .35)
    person(c, 640, 1330, .55, "kid", armR=40 + 125 * hf, face="woa" if t < 1.3 else "smile")
    bow = .25 * max(0, math.sin(min(1, max(0, (t - 2.0) / .8)) * pi))
    person(c, 860, 1330, .82, "bell", armL=10, armR=30 + 130 * hf * (t < 1.9), face="smile", facing=-1, bow=-bow)
    if 1.0 < t < 1.6:
        p = (t - 1.0) / .6
        for i in range(10):
            a = i * pi / 5; r = 60 + 160 * p; sparkle(c, 745 + math.cos(a) * r, 760 + math.sin(a) * r, 30 * (1 - p), "#FFE066")
    sc = back(t / .3) if t < 1.3 else 1
    if t < 1.5:
        c.save(); c.translate(W / 2, 560); c.scale(sc, sc); c.rotate(-.08)
        text(c, "WOA!", 0, 0, 220, "#FFE066", "k", "#E8505B", 26); c.restore()
def s7(c, t, d):
    hx(c, "#FFF4E0"); c.rectangle(0, 0, W, H); c.fill()
    hx(c, "#F3E1BF"); c.rectangle(0, 0, W, 240); c.fill()
    hx(c, "#B84A4A"); c.rectangle(0, 1560, W, H); c.fill()
    tts = [word_time("7", w) for w in ("giấy tờ", "Buộc", "Cần gì")]
    nf = sum(1 for x in tts if t > x)
    person(c, 220, 1640, .95, "bell", armL=10, armR=150 if nf else 20, face="smile")
    if nf:
        hxp, hyp = arm_end(1, 150); hxp = 220 + hxp * .95; hyp = 1640 + hyp * .95
        for i in range(nf): line(c, hxp - 20 + i * 18, hyp - 20, hxp - 24 + i * 18, hyp - 70, 14, "#F3C9A2")
    cards = [("1", "Giấy tờ, đồ quý", "mang theo người", "#FF9F43"), ("2", "Buộc ruy băng", "dễ nhận vali", "#14B3A6"), ("3", "Cần gì cứ gọi", "lễ tân", "#E8505B")]
    for i, (n, a, b, col) in enumerate(cards):
        if t <= tts[i]: continue
        sc = back((t - tts[i]) / .35); y = 600 + i * 270
        c.save(); c.translate(690, y); c.scale(sc, sc)
        box(c, -330, -105, 660, 210, 36, "#0B3D66", .2); box(c, -340, -115, 660, 210, 36, "#FFFFFF")
        circ(c, -250, -10, 62, col); text(c, n, -250, -10, 70, "#FFFFFF", "k")
        text(c, a, -165, -40, 44, "#0B3D66", "b", anchor="l"); text(c, b, -165, 25, 40, "#5B6B7A", "m", anchor="l"); c.restore()
    chip(c, "3 MẸO NHỎ KHI RA ĐẢO", t, col="#FF9F43")
def s8(c, t, d):
    sky(c, y1=1000); sun(c, 860, 230, t); clouds(c, t, 200); bay(c, 900, t)
    hx(c, "#C98F55"); c.rectangle(0, 1300, W, H); c.fill(); planks(c, 1300, H)
    boat(c, 220, 1240, .8, t)
    go = ease((t - 1.0) / 2.0)
    bx = 520 + 900 * go
    if t < 1.0:
        jp = ease(t / .8); person(c, 820 - 200 * jp, 1420 - 180 * math.sin(jp * pi) , .7, "bell", armR=150, face="smile")
        buggy(c, 520, 1430, 1.0, t, riders=(), bags=0)
    else:
        buggy(c, bx, 1430, 1.0, t, riders=(("bell", 150 + 20 * math.sin(t * 9)),), bags=0, wheel=bx / 50)
    if t > 2.0:
        sc = back((t - 2.0) / .45); c.save(); c.translate(W / 2, 760); c.scale(sc, sc)
        box(c, -470, -260, 940, 560, 50, "#0B3D66", .3); box(c, -480, -270, 940, 560, 50, "#FFFFFF")
        text(c, "ĐI BIỂN BẠN", 0, -170, 84, "#0B3D66", "k"); text(c, "MANG MẤY VALI?", 0, -70, 84, "#E8505B", "k")
        for i, col in enumerate(("#FFC93C", "#FF6B6B", "#7ED957")):
            yb = 120 + 18 * math.sin(t * 6 + i)
            suitcase(c, -220 + i * 220, yb, 120, 130, col, tag=False); text(c, str(i + 1), -220 + i * 220, yb - 65, 60, "#FFFFFF", "k", "#0B3D66", 8)
        text(c, "Bình luận 1 con số", 0, 225, 50, "#14B3A6", "b"); c.restore()
        ay = 1120 + 20 * math.sin(t * 6)
        c.move_to(W / 2 - 50, ay); c.line_to(W / 2 + 50, ay); c.line_to(W / 2, ay + 60); c.close_path(); hx(c, "#FFE066"); c.fill()

FN = {"0a": s0a, "0b": s0b, "1": s1, "2": s2, "3": s3, "4": s4, "5a": s5a, "5b": s5b, "6": s6, "7": s7, "8": s8}

def draw_scene(c, i, tl):
    s = TL[i]; c.save(); FN[s["k"]](c, tl, s["d"]); c.restore()
def frame(fi):
    tg = fi / FPS
    i = max(j for j, s in enumerate(TL) if s["t0"] <= tg + 1e-9)
    s = TL[i]; tl = tg - s["t0"]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    if i > 0 and tl < XF:
        p = ease(tl / XF); prev = TL[i - 1]
        c.save(); c.translate(-W * p, 0); draw_scene(c, i - 1, prev["d"] - 1e-3); c.restore()
        c.save(); c.translate(W * (1 - p), 0); draw_scene(c, i, tl); c.restore()
    else:
        draw_scene(c, i, tl)
    caption(c, s["k"], tl)
    if i == len(TL) - 1 and tl > s["d"] - .5:  # mờ dần ở khung cuối
        c.set_source_rgba(1, 1, 1, ease((tl - (s["d"] - .5)) / .5) * .0); c.paint()
    surf.flush(); return bytes(surf.get_data())

def render_chunk(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(a, b): p.stdin.write(frame(fi))
    p.stdin.close(); p.wait(); return path

if __name__ == "__main__":
    NF = int(round(TOTAL * FPS))
    only = os.environ.get("KHUNG")  # KHUNG=12.5,30 -> chỉ xuất ảnh PNG ở các giây này để xem thử
    if only:
        for x in only.split(","):
            fi = int(float(x) * FPS); surf = cairo.ImageSurface.create_for_data(bytearray(frame(fi)), cairo.FORMAT_ARGB32, W, H)
            surf.write_to_png(f"{OUT}/khung_{x}.png")
        sys.exit()
    # mốc hiệu ứng âm thanh
    for s in TL[1:]: SFX.append((round(s["t0"], 3), "whoosh"))
    ev("0a", 1.2, "grab"); ev("0b", .2, "ting"); ev("1", 2.6, "horn")
    for tt in (1.1, 1.7, 2.3, 2.9): ev("2", tt, "pop")
    ev("2", .3, "ting"); ev("3", 0, "engine"); ev("4", 0, "ting")
    for tt in (2.4, 2.8, 3.2): ev("4", tt, "pop")
    ev("5a", 0, "ding"); ev("5a", SC["5a"]["d"] * .5 + .5, "ting"); ev("5a", SC["5a"]["d"] * .5 + 1.0, "ting")
    for w in ("Ba,", "hai,", "một,"): ev("5b", word_time("5b", w), "beep")
    ev("5b", word_time("5b", "mở rèm"), "sparkle"); ev("6", .05, "sparkle"); ev("6", 1.0, "clap")
    for w in ("giấy tờ", "Buộc", "Cần gì"): ev("7", word_time("7", w), "pop")
    ev("8", 1.0, "engine"); ev("8", 2.0, "ting")
    json.dump({"tong": TOTAL, "canh": TL, "sfx": sorted(SFX)}, open(f"{OUT}/moc.json", "w"), ensure_ascii=False, indent=1)
    n = 4; step = (NF + n - 1) // n
    parts = Pool(n).map(render_chunk, [(k * step, min(NF, (k + 1) * step), f"{OUT}/phan{k}.mp4") for k in range(n)])
    open(f"{OUT}/ds.txt", "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUT}/ds.txt", "-c", "copy", f"{OUT}/hinh.mp4"], check=True)
    print("xong", round(TOTAL, 2), "giây,", NF, "khung")
