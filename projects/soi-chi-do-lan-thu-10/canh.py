"""Cảnh v2 (400x400) dùng nhân vật chars.py. Quy ước bố cục: sàn ở y≈394, nhân vật s=0.8 (cao ≈314), dải trên cùng
y<40 bên phải để trống cho nhãn trạng thái; sợi chỉ luôn nối đúng toạ độ bàn tay lấy từ neo của nhân vật."""
import random
from chars import boy, girl, place, hand, tube, OL, B_TOP, G_TOP

RED = "#D2453A"
TH = f'stroke="{RED}" stroke-width="3.2" fill="none" stroke-linecap="round"'


def knot(p, r=4.2): return f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{RED}"/>'


def frayed(x, y, dx):
    return "".join(f'<path d="M{x} {y} q{dx*0.5} {o} {dx} {o*1.6}" stroke="{RED}" stroke-width="1.4" fill="none"/>' for o in (-3, 0, 3))


def sag(p, q, depth=18):
    mx, my = (p[0] + q[0]) / 2, max(p[1], q[1]) + depth
    return f"M{p[0]} {p[1]} Q{mx} {my} {q[0]} {q[1]}"


def bubble(x, y, w, text, cls="pop1", tail="left", h=38, style=""):
    tx = x + 24 if tail == "left" else x + w - 24
    return (f'<g class="{cls}" style="transform-origin:{x + w/2}px {y + h}px;{style}">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="17" fill="#fff" stroke="{OL}" stroke-width="2"/>'
            f'<path d="M{tx-6} {y+h-1} l2 12 l12 -12" fill="#fff" stroke="{OL}" stroke-width="2" stroke-linejoin="round"/>'
            f'<rect x="{tx-7}" y="{y+h-3}" width="16" height="4" fill="#fff"/>'
            f'<text x="{x + w/2}" y="{y + h/2 + 5.5}" text-anchor="middle" font-size="16" font-weight="700" fill="{OL}">{text}</text></g>')


# ---------- nền ----------
def bg_room(wall="#F3ECE2", floor="#E3D5C3"):
    return (f'<rect width="400" height="400" fill="{wall}"/>'
            f'<rect y="318" width="400" height="82" fill="{floor}"/><rect y="314" width="400" height="6" fill="#D8C7B2"/>'
            f'<path d="M0 250 L400 250" stroke="#000" stroke-opacity=".04" stroke-width="2"/>')


def bg_night():
    return ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#26304A"/><stop offset="1" stop-color="#3B4562"/></linearGradient>'
            '<radialGradient id="lamp"><stop offset="0" stop-color="#FFD9A0" stop-opacity=".75"/><stop offset="1" stop-color="#FFD9A0" stop-opacity="0"/></radialGradient></defs>'
            '<rect width="400" height="400" fill="url(#sky)"/>'
            '<rect x="0" y="40" width="190" height="290" fill="#4A4F66"/><rect x="0" y="36" width="196" height="10" fill="#3A3F55"/>'
            '<rect y="330" width="400" height="70" fill="#2F3447"/><path d="M0 330 L400 330" stroke="#566080" stroke-width="3"/>'
            '<ellipse cx="300" cy="372" rx="70" ry="8" fill="#FFD9A0" opacity=".18"/>')


def bg_cafe():
    return (f'<rect width="400" height="400" fill="#F2E6D6"/>'
            f'<rect y="318" width="400" height="82" fill="#D9C2A5"/><rect y="314" width="400" height="6" fill="#C4A988"/>'
            f'<path d="M0 230 L400 230" stroke="#E6D3BC" stroke-width="2"/>'
            )


def rain(x0=0, x1=400, y1=400, n=40, seed=1):
    r = random.Random(seed)
    return "".join(f'<path class="rain" style="animation-delay:-{r.uniform(0,.8):.2f}s;animation-duration:{r.uniform(.55,.8):.2f}s" '
                   f'd="M{r.uniform(x0,x1+40):.0f} {r.uniform(-60,y1):.0f} l-6 18" stroke="#A9C3E0" stroke-width="1.6" stroke-linecap="round" opacity=".6"/>' for _ in range(n))


S = 0.8
Y = 394 - 392 * S   # đặt chân chạm sàn


def scene(i, ctx):
    d = ctx["dur"]
    if i == 0:   # kết cục: cô khóc lau nước mắt, anh quay lưng; số 10
        g, ga = place(girl("cry", "wipe"), 0, Y, S, flip=True)
        b, ba = place(boy(back=True), 214, Y, S, cls="walk")
        p, q = ga["hr"], ba["hl"]
        return (bg_room("#EFE4D8", "#DCCBB6") + g + b +
                f'<path class="sway" d="M{p[0]} {p[1]} Q{p[0]+22} {p[1]+10} {p[0]+34} {p[1]+28}" {TH}/>{knot(p)}{frayed(p[0]+34, p[1]+28, 6)}'
                f'<g class="walk"><path d="M{q[0]} {q[1]} Q{q[0]-18} {q[1]+12} {q[0]-26} {q[1]+28}" {TH}/>{frayed(q[0]-26, q[1]+28, -6)}{knot(q)}</g>'
                f'<text x="200" y="72" text-anchor="middle" font-size="74" font-weight="900" fill="{RED}" class="thump" style="transform-origin:200px 48px">10</text>'
                f'<text x="200" y="96" text-anchor="middle" font-size="15" font-weight="800" fill="#7A6A5E">lần nói chia tay</text>')
    if i == 1:   # hồi tưởng: đứng dưới mưa trước cửa sổ nhà cô
        b, ba = place(boy("plead", "reach_l", look=-1), 196, Y, S)
        gw, _ = place(girl("hope", look=1), 42, 96, 0.42)
        win = (f'<rect x="36" y="96" width="118" height="104" rx="4" fill="#FFD9A0"/>'
               f'<g clip-path="url(#win)">{gw}</g>'
               f'<rect x="36" y="96" width="118" height="104" rx="4" fill="none" stroke="#2A2F42" stroke-width="5"/>'
               f'<path d="M95 96 L95 200" stroke="#2A2F42" stroke-width="4"/><rect x="30" y="198" width="130" height="8" fill="#2A2F42"/>'
               f'<defs><clipPath id="win"><rect x="36" y="96" width="118" height="104"/></clipPath></defs>')
        p, q = (120, 204), ba["hl"]
        return (bg_night() + win + f'<circle cx="300" cy="200" r="150" fill="url(#lamp)"/>' + b +
                f'<path class="sway" d="{sag(p, q, 26)}" {TH} style="filter:drop-shadow(0 0 3px #FF8A6B)"/>{knot(p)}{knot(q)}'
                + rain(0, 400, 400, 46, 3) + bubble(196, 52, 190, "Anh xin lỗi… em ơi", "pop1", "right"))
    if i == 2:   # muộn 10 phút: chỉ bắt đầu sờn
        g, ga = place(girl("pout", look=-1), -6, Y, S)
        b, ba = place(boy("plead", look=-1), 206, Y, S)
        p, q = ga["hr"], ba["hl"]; mx, my = (p[0]+q[0])/2, max(p[1], q[1]) + 14
        clock = (f'<g class="pop1" style="transform-origin:78px 70px"><circle cx="78" cy="70" r="34" fill="#fff" stroke="{OL}" stroke-width="3"/>'
                 f'<path d="M78 70 L78 48 M78 70 L94 78" stroke="{OL}" stroke-width="3" stroke-linecap="round"/>'
                 f'<text x="132" y="78" font-size="20" font-weight="900" fill="{RED}">+10 phút</text></g>')
        return (bg_cafe() + clock + g + b +
                f'<path d="{sag(p, q, 18)}" {TH}/>{knot(p)}{knot(q)}'
                f'<path d="M{mx-7} {my-6} q7 -8 14 0" stroke="{RED}" stroke-width="1.4" fill="none"/>'
                + bubble(236, 50, 122, "Xin lỗi em", "pop2", "left"))
    if i == 3:   # nhịp im lặng: cận cảnh hai bàn tay kéo sợi chỉ
        TT = f'stroke="{RED}" stroke-width="5" fill="none" stroke-linecap="round"'
        strands = "".join(f'<path class="fray{k}" d="M170 200 Q200 {200+o} 230 200" stroke="{RED}" stroke-width="1.8" fill="none"/>' for k, o in enumerate([-20, -8, 8, 20]))
        return ('<rect width="400" height="400" fill="#EFE4D8"/><circle cx="200" cy="200" r="150" fill="#F7EFE4"/>'
                f'<g class="pull-l">{tube([(-30, 250), (60, 214)], G_TOP, 46)}{hand(84, 204, 22)}<path d="M100 202 L170 200" {TT}/></g>'
                f'<g class="pull-r">{tube([(430, 250), (340, 214)], B_TOP, 46)}{hand(316, 204, 22)}<path d="M230 200 L300 202" {TT}/></g>{strands}')
    if i == 4:   # màn hình chat: xin lỗi ngắn dần
        msgs = [("g", "Chia tay đi."), ("b", "Anh xin lỗi em mà"), ("g", "Chia tay đi."), ("b", "Anh xin lỗi"),
                ("g", "Chia tay đi."), ("b", "Xin lỗi"), ("g", "…")]
        n = len(msgs); t0, t1 = 0.4, max(d - 1.2, 3); rows = ""
        for k, (who, t) in enumerate(msgs):
            y = 116 + k * 38; w = 26 + len(t) * 7.6
            x = 278 - w if who == "g" else 122
            fill, col = (RED, "#fff") if who == "g" else ("#ECE6DC", OL)
            dl = t0 + (t1 - t0) * k / (n - 1)
            rows += (f'<g class="msg" style="animation-delay:{dl:.2f}s;transform-origin:{x + w/2}px {y}px">'
                     f'<rect x="{x}" y="{y-15}" width="{w}" height="30" rx="15" fill="{fill}"/>'
                     f'<text x="{x + w/2}" y="{y+5}" text-anchor="middle" font-size="14" font-weight="600" fill="{col}">{t}</text></g>')
        return ('<rect width="400" height="400" fill="#E9E0D4"/>'
                f'<rect x="104" y="40" width="192" height="372" rx="30" fill="#2A2A33"/>'
                f'<rect x="110" y="46" width="180" height="360" rx="25" fill="#fff"/>'
                f'<rect x="170" y="54" width="60" height="9" rx="4.5" fill="#2A2A33"/>'
                f'<path d="M110 94 L290 94" stroke="#EEE" stroke-width="1.5"/>'
                f'<circle cx="134" cy="79" r="10" fill="#E3B8A6"/><text x="152" y="84" font-size="14" font-weight="800" fill="{OL}">Em</text>{rows}')
    if i == 5:   # câu cô muốn nghe
        g, ga = place(girl("hope", "chest", look=1), 10, Y, S)
        cloud = (f'<g class="pop1" style="transform-origin:250px 170px;animation-delay:{max(d-3.4,0.8):.2f}s">'
                 f'<circle cx="214" cy="176" r="5" fill="#fff" stroke="{OL}" stroke-width="2"/><circle cx="230" cy="156" r="8" fill="#fff" stroke="{OL}" stroke-width="2"/>'
                 f'<path d="M226 132 Q204 104 236 88 Q248 54 296 62 Q336 46 364 76 Q398 90 384 120 Q392 150 352 150 L262 150 Q222 152 226 132 Z" fill="#fff" stroke="{OL}" stroke-width="2"/>'
                 f'<text x="304" y="100" text-anchor="middle" font-size="15" font-weight="800" fill="{RED}">Anh không cho em</text>'
                 f'<text x="304" y="122" text-anchor="middle" font-size="15" font-weight="800" fill="{RED}">đi đâu cả.</text></g>')
        p = ga["hl"]
        return (bg_room() + g + f'<path class="sway" d="M{p[0]} {p[1]} Q{p[0]+40} {p[1]+40} {p[0]+90} {p[1]+50}" {TH}/>{knot(p)}' + cloud)
    if i == 6:   # chỉ căng → đứt đúng lúc "dừng lại đi"
        g, ga = place(girl("sad", look=1), -6, Y, S)
        b, ba = place(boy("calm", look=-1), 206, Y, S)
        p, q = ga["hr"], ba["hl"]; s = ctx["snap"]
        return (bg_room("#E9E2DA", "#D6CCC0") + g + b +
                f'<g class="whole" style="animation-delay:{s:.2f}s"><path class="taut" d="M{p[0]} {p[1]} L{q[0]} {q[1]}" stroke="{RED}" stroke-width="2.6" fill="none"/></g>'
                f'<g class="brk drop-l" style="transform-origin:{p[0]}px {p[1]}px;animation-delay:{s:.2f}s"><path d="M{p[0]} {p[1]} L{p[0]+48} {p[1]}" {TH}/>{frayed(p[0]+48, p[1], 7)}</g>'
                f'<g class="brk drop-r" style="transform-origin:{q[0]}px {q[1]}px;animation-delay:{s:.2f}s"><path d="M{q[0]} {q[1]} L{q[0]-48} {q[1]}" {TH}/>{frayed(q[0]-48, q[1], -7)}</g>'
                f'{knot(p)}{knot(q)}<rect class="snapfl" style="animation-delay:{s:.2f}s" width="400" height="400" fill="#fff"/>')
    if i == 7:   # XƯA ấm, mưa / NAY lạnh, quay lưng
        bt, _ = place(boy("plead", look=-1), 110, 14, 0.56)
        bb, _ = place(boy(back=True), 110, 214, 0.56, cls="walk2")
        return ('<defs><clipPath id="top"><rect width="400" height="198"/></clipPath><clipPath id="bot"><rect y="202" width="400" height="198"/></clipPath></defs>'
                f'<g clip-path="url(#top)"><rect width="400" height="198" fill="#F1D9B5"/>{bt}{rain(0, 400, 198, 26, 9)}'
                f'<text x="20" y="38" font-size="22" font-weight="900" fill="#A0522D">XƯA</text></g>'
                f'<g clip-path="url(#bot)"><rect y="202" width="400" height="198" fill="#CDD6E2"/>{bb}'
                f'<text x="20" y="238" font-size="22" font-weight="900" fill="#3F5A7A">NAY</text></g>'
                f'<rect y="197" width="400" height="6" fill="{RED}"/>')
    if i == 8:   # 10 lần và 1 lần
        g, ga = place(girl("cry", "wipe"), 112, 394 - 392 * 0.72, 0.72, flip=True)
        p = ga["hr"]
        tally = lambda x, y, n, col: "".join(
            f'<path d="M{x + k*13} {y} l0 32" stroke="{col}" stroke-width="3.6" stroke-linecap="round" class="tl" style="animation-delay:{0.3 + k*0.12:.2f}s"/>' for k in range(n))
        return (bg_room("#EEE6DD", "#DDD0C2") +
                f'<text x="24" y="62" font-size="15" font-weight="800" fill="{OL}">Cô nói chia tay</text>{tally(28, 74, 10, RED)}'
                f'<text x="376" y="62" text-anchor="end" font-size="15" font-weight="800" fill="{OL}">Anh nói</text>{tally(362, 74, 1, "#3F5A7A")}'
                + g + f'<path class="sway" d="M{p[0]} {p[1]} Q{p[0]+20} {p[1]+8} {p[0]+30} {p[1]+24}" {TH}/>{knot(p)}{frayed(p[0]+30, p[1]+24, 6)}')
    if i == 9:   # nền katana: hai người cười, chỉ thắt nơ
        g, ga = place(girl("smile"), -6, Y, S)
        b, ba = place(boy("smile"), 206, Y, S)
        p, q = ga["hr"], ba["hl"]; m = ((p[0]+q[0])/2, max(p[1], q[1]) + 12)
        bow = (f'<path d="M{m[0]} {m[1]} q-16 -16 -22 -2 q6 12 22 2 q16 -16 22 -2 q-6 12 -22 2" stroke="{RED}" stroke-width="2.8" fill="none"/>')
        return bg_room("#F5E9DA") + g + b + f'<path d="M{p[0]} {p[1]} Q{m[0]} {m[1]+4} {q[0]} {q[1]}" {TH}/>{knot(p)}{knot(q)}' + bow
    if i == 10:  # buông bỏ trong tử tế
        s2 = 0.72; yy = 394 - 392 * s2
        g, ga = place(girl("sad", look=1), -10, yy, s2)
        b, ba = place(boy("calm", look=-1), 266, yy, s2)
        p, q = ga["hr"], ba["hl"]
        return (bg_room("#EFE6DC", "#DDD0C2") + g + b +
                f'<path d="M{p[0]} {p[1]} Q{p[0]+16} {p[1]+10} {p[0]+24} {p[1]+26}" {TH}/>{frayed(p[0]+24, p[1]+26, 6)}{knot(p)}'
                f'<path d="M{q[0]} {q[1]} Q{q[0]-16} {q[1]+10} {q[0]-24} {q[1]+26}" {TH}/>{frayed(q[0]-24, q[1]+26, -6)}{knot(q)}'
                f'<text x="200" y="62" text-anchor="middle" font-size="22" font-weight="800" fill="{OL}">Anh không hết thương.</text>'
                f'<text x="200" y="94" text-anchor="middle" font-size="22" font-weight="900" fill="{RED}" class="fadein" style="animation-delay:1.4s">Anh chỉ hết sức.</text>'
                f'<text x="200" y="124" text-anchor="middle" font-size="13" fill="#7A6A5E" class="fadein" style="animation-delay:{max(d-3.4,2):.2f}s">Tập sau: nếu được nói lại lần thứ mười…</text>')
    return ""
