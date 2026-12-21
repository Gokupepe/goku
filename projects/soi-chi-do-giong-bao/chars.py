"""Nhân vật v2 (minh họa phẳng có màu, toàn thân, có tay): anh (hoodie xanh than) và cô (áo len kem, tóc nâu dài).
Mỗi hàm trả về (svg, neo) — neo là toạ độ cục bộ trong hộp 200x400 (chân chạm y=392), gồm 'hl'/'hr' (bàn tay trái/phải theo
phía người xem) để buộc sợi chỉ. place() đặt nhân vật vào cảnh và trả về neo đã đổi sang toạ độ cảnh."""

OL = "#3A2C28"          # nét viền
SKIN, SKIN_SH = "#F7DCC9", "#EBC2AA"
BLUSH = "#F09A8E"
B_HAIR, B_HAIR_HI = "#2B2421", "#4A3D37"
B_TOP, B_TOP_SH = "#34466B", "#2A3956"
B_PANT, SHOE = "#3E3B45", "#F2EEE8"
G_HAIR, G_HAIR_HI = "#6B4433", "#8C5D47"
G_TOP, G_TOP_SH = "#F3E4CF", "#E2CDB2"
G_SKIRT, G_SKIRT_SH = "#C9726A", "#B4615A"
IRIS = "#4A2E24"
W = 'stroke-linecap="round" stroke-linejoin="round"'


def tube(pts, color, w=19):
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    return (f'<path d="{d}" stroke="{OL}" stroke-width="{w + 4.4}" fill="none" {W}/>'
            f'<path d="{d}" stroke="{color}" stroke-width="{w}" fill="none" {W}/>')


def hand(x, y, r=8.5):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{SKIN}" stroke="{OL}" stroke-width="2.2"/>'


def arms(pose, sh_l, sh_r, sleeve):
    """pose: down | reach_r | reach_l | wipe | phone | chest. Trả về (svg phía sau thân, svg phía trước, hl, hr)."""
    (lx, ly), (rx, ry) = sh_l, sh_r
    L_down = [(lx, ly), (lx - 7, ly + 56), (lx - 6, ly + 106)]
    R_down = [(rx, ry), (rx + 7, ry + 56), (rx + 6, ry + 106)]
    back, front = "", ""
    if pose == "reach_r":
        R = [(rx, ry), (rx + 22, ry + 44), (rx + 44, ry + 78)]
        L = L_down
    elif pose == "reach_l":
        L = [(lx, ly), (lx - 22, ly + 44), (lx - 44, ly + 78)]
        R = R_down
    elif pose == "wipe":   # tay phải đưa lên lau mắt
        L = L_down
        R = [(rx, ry), (rx + 10, ry + 52), (rx - 26, ry - 34)]
    elif pose == "hold":   # tay phải (phía người xem) cầm cán ô trước ngực
        L = L_down
        R = [(rx, ry), (rx + 14, ry + 50), (rx - 2, ry + 26)]
    elif pose == "phone":
        L = [(lx, ly), (lx - 4, ly + 50), (100 - 10, ly + 46)]
        R = [(rx, ry), (rx + 4, ry + 50), (100 + 10, ly + 46)]
    elif pose == "chest":  # hai tay ôm trước ngực
        L = [(lx, ly), (lx - 4, ly + 52), (100 + 4, ly + 40)]
        R = [(rx, ry), (rx + 4, ry + 52), (100 - 4, ly + 44)]
    else:
        L, R = L_down, R_down
    hl, hr = L[-1], R[-1]
    s = tube(L, sleeve) + hand(*hl) + tube(R, sleeve) + hand(*hr)
    if pose in ("phone", "chest", "wipe", "hold"):
        front = s
        if pose == "phone":
            front = (tube(L, sleeve) + tube(R, sleeve) +
                     f'<rect x="{100-15}" y="{ly+22}" width="30" height="48" rx="6" fill="#2A2A33" stroke="{OL}" stroke-width="2"/>'
                     f'<rect x="{100-11}" y="{ly+27}" width="22" height="36" rx="3" fill="#BFD7F2"/>' + hand(*hl) + hand(*hr))
    else:
        front = s
    return back, front, hl, hr


def eyes(expr, cx_l, cx_r, y, look=0, girl=False):
    o = ""
    big = 7.2 if girl else 6.4
    if expr in ("smile",):
        for cx in (cx_l, cx_r):
            o += f'<path d="M{cx-8} {y+2} Q{cx} {y-7} {cx+8} {y+2}" stroke="{OL}" stroke-width="2.8" fill="none" {W}/>'
        return o
    if expr == "cry":
        for cx in (cx_l, cx_r):
            o += f'<path d="M{cx-8} {y-1} Q{cx} {y+5} {cx+8} {y-1}" stroke="{OL}" stroke-width="2.8" fill="none" {W}/>'
        return o
    for k, cx in enumerate((cx_l, cx_r)):
        ix = cx + look * 2.4
        o += (f'<ellipse cx="{cx}" cy="{y}" rx="{big+1.6}" ry="{big+2.2}" fill="#fff"/>'
              f'<circle cx="{ix}" cy="{y+1}" r="{big}" fill="{IRIS}"/>'
              f'<circle cx="{ix}" cy="{y+1.5}" r="{big*0.45}" fill="#1B110D"/>'
              f'<circle cx="{ix-2.4}" cy="{y-2.2}" r="{2.3 if expr in ("hope", "plead") else 1.8}" fill="#fff"/>'
              f'<circle cx="{ix+2.6}" cy="{y+3.5}" r="1" fill="#fff" opacity=".8"/>')
        # mí trên
        if expr == "calm":
            o += f'<path d="M{cx-big-3} {y-1} Q{cx} {y-5} {cx+big+3} {y-1} L{cx+big+3} {y-big-5} L{cx-big-3} {y-big-5} Z" fill="{SKIN}"/>'
            o += f'<path d="M{cx-big-3} {y-1} Q{cx} {y-5} {cx+big+3} {y-1}" stroke="{OL}" stroke-width="2.6" fill="none" {W}/>'
        else:
            o += f'<path d="M{cx-big-3} {y-big+1} Q{cx} {y-big-6} {cx+big+3} {y-big+1}" stroke="{OL}" stroke-width="2.8" fill="none" {W}/>'
            if girl:
                side = -1 if k == 0 else 1
                o += f'<path d="M{cx+side*(big+3)} {y-big+1} l{side*3} -3" stroke="{OL}" stroke-width="2" {W}/>'
    return o


def brows(expr, cx_l, cx_r, y):
    if expr in ("sad", "plead", "cry", "hope"):
        a, b = (y - 2, y - 7) if expr != "hope" else (y - 6, y - 8)
        return (f'<path d="M{cx_l-8} {a} Q{cx_l-2} {b-1} {cx_l+7} {b}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>'
                f'<path d="M{cx_r+8} {a} Q{cx_r+2} {b-1} {cx_r-7} {b}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>')
    if expr == "pout":
        return (f'<path d="M{cx_l-8} {y-7} L{cx_l+7} {y-3}" stroke="{OL}" stroke-width="2.4" {W}/>'
                f'<path d="M{cx_r+8} {y-7} L{cx_r-7} {y-3}" stroke="{OL}" stroke-width="2.4" {W}/>')
    return (f'<path d="M{cx_l-8} {y-5} Q{cx_l} {y-8} {cx_l+7} {y-6}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>'
            f'<path d="M{cx_r+8} {y-5} Q{cx_r} {y-8} {cx_r-7} {y-6}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>')


def mouth(expr, y):
    m = {
        "neutral": f'<path d="M95 {y} Q100 {y+3} 105 {y}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>',
        "smile": f'<path d="M93 {y-1} Q100 {y+8} 107 {y-1} Z" fill="#C8574F" stroke="{OL}" stroke-width="2" {W}/>',
        "sad": f'<path d="M95 {y+2} Q100 {y-2} 105 {y+2}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>',
        "cry": f'<path d="M93 {y+3} Q96 {y-2} 100 {y+1} Q104 {y-2} 107 {y+3}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>',
        "plead": f'<ellipse cx="100" cy="{y+1}" rx="3.2" ry="2.6" fill="#B5524B" stroke="{OL}" stroke-width="1.8"/>',
        "calm": f'<path d="M95 {y+1} L105 {y+1}" stroke="{OL}" stroke-width="2.2" {W}/>',
        "hope": f'<path d="M95 {y} Q100 {y+4} 105 {y}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>',
        "pout": f'<path d="M96 {y+2} Q100 {y-1} 104 {y+2}" stroke="{OL}" stroke-width="2.2" fill="none" {W}/>',
    }
    return m[expr]


def tears(cx_l, cx_r, y):
    return (f'<path d="M{cx_l-2} {y+5} Q{cx_l-4} {y+18} {cx_l-2} {y+30}" stroke="#8EC3EA" stroke-width="3" fill="none" opacity=".9" {W}/>'
            f'<path d="M{cx_r+2} {y+5} Q{cx_r+4} {y+18} {cx_r+2} {y+30}" stroke="#8EC3EA" stroke-width="3" fill="none" opacity=".9" {W}/>'
            f'<g class="tear"><path d="M{cx_l-2} {y+31} q-3 5 0 8 q3 -3 0 -8z" fill="#8EC3EA"/></g>'
            f'<g class="tear2"><path d="M{cx_r+2} {y+31} q-3 5 0 8 q3 -3 0 -8z" fill="#8EC3EA"/></g>')


def face(expr, look, girl, hy):
    ey = hy + 10
    o = eyes(expr, 84, 116, ey, look, girl) + brows(expr, 84, 116, ey - 9)
    o += (f'<ellipse cx="78" cy="{ey+15}" rx="7" ry="4" fill="{BLUSH}" opacity="{.5 if expr in ("cry", "smile", "hope", "pout") else .3}"/>'
          f'<ellipse cx="122" cy="{ey+15}" rx="7" ry="4" fill="{BLUSH}" opacity="{.5 if expr in ("cry", "smile", "hope", "pout") else .3}"/>')
    o += f'<path d="M100 {ey+11} l-1.5 4" stroke="{SKIN_SH}" stroke-width="2.2" {W}/>'
    o += mouth(expr, ey + 24)
    if expr == "cry": o += tears(84, 116, ey)
    return o


def boy(expr="neutral", pose="down", look=0, back=False):
    hy = 78  # tâm đầu
    legs = (tube([(86, 246), (84, 300), (85, 372)], B_PANT, 21) + tube([(114, 246), (116, 300), (115, 372)], B_PANT, 21)
            + f'<path d="M70 372 Q70 360 85 362 Q98 362 98 376 Q98 384 86 384 L72 384 Q68 382 70 372 Z" fill="{SHOE}" stroke="{OL}" stroke-width="2.2"/>'
            + f'<path d="M130 372 Q130 360 115 362 Q102 362 102 376 Q102 384 114 384 L128 384 Q132 382 130 372 Z" fill="{SHOE}" stroke="{OL}" stroke-width="2.2"/>')
    torso = (f'<path d="M62 146 Q64 130 84 126 L116 126 Q136 130 138 146 L142 238 Q142 252 128 252 L72 252 Q58 252 58 238 Z" fill="{B_TOP}" stroke="{OL}" stroke-width="2.4" {W}/>'
             f'<path d="M118 132 Q134 136 136 150 L140 238 Q140 248 130 250 L118 250 Z" fill="{B_TOP_SH}" opacity=".9"/>'
             f'<path d="M72 216 L128 216 L126 240 L74 240 Z" fill="{B_TOP_SH}" stroke="{OL}" stroke-width="1.6" opacity=".9"/>')
    neck = f'<path d="M90 112 L90 132 Q100 138 110 132 L110 112 Z" fill="{SKIN_SH}" stroke="{OL}" stroke-width="2.2"/>'
    if back:
        hood = f'<path d="M70 132 Q100 120 130 132 Q126 168 100 170 Q74 168 70 132 Z" fill="{B_TOP_SH}" stroke="{OL}" stroke-width="2.2"/>'
        head = (f'<path d="M62 84 Q58 38 100 32 Q142 38 138 84 Q138 112 120 120 L80 120 Q62 112 62 84 Z" fill="{B_HAIR}" stroke="{OL}" stroke-width="2.4"/>'
                f'<path d="M84 46 Q96 70 92 104 M108 42 Q114 72 110 110" stroke="{B_HAIR_HI}" stroke-width="3" fill="none" {W}/>'
                f'<path d="M62 92 Q56 94 58 102 Q60 108 64 106 M138 92 Q144 94 142 102 Q140 108 136 106" fill="{SKIN}" stroke="{OL}" stroke-width="2"/>')
        _, ar, hl, hr = arms("down", (66, 142), (134, 142), B_TOP)
        return legs + torso + ar + neck + hood + head, {"hl": hl, "hr": hr, "head": (100, hy)}
    head = (f'<path d="M66 76 Q66 116 100 124 Q134 116 134 76 Q134 50 100 48 Q66 50 66 76 Z" fill="{SKIN}" stroke="{OL}" stroke-width="2.4"/>'
            f'<path d="M66 86 Q58 84 59 94 Q60 104 68 102 M134 86 Q142 84 141 94 Q140 104 132 102" fill="{SKIN}" stroke="{OL}" stroke-width="2.2"/>')
    hair = (f'<path d="M60 92 Q50 38 98 28 Q148 24 142 80 L140 96 L135 72 Q128 64 120 62 L121 72 Q112 62 104 60 L100 72 Q94 62 86 62 L82 72 Q76 64 68 70 L64 96 Z" fill="{B_HAIR}" stroke="{OL}" stroke-width="2.4" {W}/>'
            f'<path d="M78 40 Q98 32 120 40" stroke="{B_HAIR_HI}" stroke-width="3.5" fill="none" {W}/>')
    collar = f'<path d="M84 128 Q100 146 116 128" fill="none" stroke="{OL}" stroke-width="2"/><path d="M94 140 L93 164 M106 140 L107 164" stroke="#E9E4DA" stroke-width="2.4" {W}/>'
    bk, ar, hl, hr = arms(pose, (66, 142), (134, 142), B_TOP)
    body = legs + bk + torso + collar
    if pose not in ("phone", "chest", "wipe", "hold"): body += ar
    out = body + neck + head + face(expr, look, False, hy - 6) + hair
    if pose in ("phone", "chest", "wipe", "hold"): out += ar
    return out, {"hl": hl, "hr": hr, "head": (100, hy)}


def girl(expr="neutral", pose="down", look=0, back=False):
    hy = 84
    legs = (tube([(88, 296), (88, 372)], SKIN, 15) + tube([(112, 296), (112, 372)], SKIN, 15)
            + f'<path d="M74 374 Q74 364 88 366 Q98 366 98 378 Q98 385 88 385 L76 385 Q72 383 74 374 Z" fill="#7A4A3E" stroke="{OL}" stroke-width="2.2"/>'
            + f'<path d="M126 374 Q126 364 112 366 Q102 366 102 378 Q102 385 112 385 L124 385 Q128 383 126 374 Z" fill="#7A4A3E" stroke="{OL}" stroke-width="2.2"/>')
    skirt = (f'<path d="M72 226 L128 226 L146 304 Q100 316 54 304 Z" fill="{G_SKIRT}" stroke="{OL}" stroke-width="2.4" {W}/>'
             f'<path d="M100 228 L100 310 M84 228 L76 306 M116 228 L124 306" stroke="{G_SKIRT_SH}" stroke-width="2"/>')
    torso = (f'<path d="M66 150 Q68 134 86 130 L114 130 Q132 134 134 150 L132 232 L68 232 Z" fill="{G_TOP}" stroke="{OL}" stroke-width="2.4" {W}/>'
             f'<path d="M116 134 Q130 138 132 152 L130 230 L118 230 Z" fill="{G_TOP_SH}"/>'
             f'<path d="M70 224 L130 224" stroke="{G_TOP_SH}" stroke-width="5"/>')
    neck = f'<path d="M92 116 L92 134 Q100 140 108 134 L108 116 Z" fill="{SKIN_SH}" stroke="{OL}" stroke-width="2.2"/>'
    hair_back = (f'<path d="M58 92 Q50 36 100 32 Q150 36 142 92 Q150 160 146 214 Q124 226 100 220 Q76 226 54 214 Q50 160 58 92 Z" fill="{G_HAIR}" stroke="{OL}" stroke-width="2.4" {W}/>')
    if back:
        _, ar, hl, hr = arms("down", (70, 146), (130, 146), G_TOP)
        head = (hair_back + f'<path d="M80 60 Q76 140 80 210 M100 40 Q98 140 100 216 M120 60 Q124 140 120 210" stroke="{G_HAIR_HI}" stroke-width="3" fill="none" {W}/>'
                f'<path d="M84 44 Q100 38 116 44" stroke="{G_HAIR_HI}" stroke-width="4" fill="none" {W}/>')
        return legs + skirt + torso + ar + neck + head, {"hl": hl, "hr": hr, "head": (100, hy)}
    head = f'<path d="M68 80 Q68 120 100 128 Q132 120 132 80 Q132 54 100 52 Q68 54 68 80 Z" fill="{SKIN}" stroke="{OL}" stroke-width="2.4"/>'
    bangs = (f'<path d="M64 100 Q56 44 100 40 Q144 44 136 100 Q134 80 128 70 Q124 78 116 76 Q112 68 108 64 Q104 76 94 76 Q92 68 90 64 Q84 76 74 74 Q70 82 64 100 Z" fill="{G_HAIR}" stroke="{OL}" stroke-width="2.4" {W}/>'
             f'<path d="M66 86 Q60 120 66 150 Q72 128 74 96 Z" fill="{G_HAIR}" stroke="{OL}" stroke-width="2" {W}/>'
             f'<path d="M134 86 Q140 120 134 150 Q128 128 126 96 Z" fill="{G_HAIR}" stroke="{OL}" stroke-width="2" {W}/>'
             f'<path d="M80 50 Q100 42 120 50" stroke="{G_HAIR_HI}" stroke-width="4" fill="none" {W}/>'
             f'<circle cx="128" cy="62" r="5" fill="{G_SKIRT}" stroke="{OL}" stroke-width="1.8"/>')
    collar = f'<path d="M86 132 Q100 146 114 132" fill="none" stroke="{OL}" stroke-width="2"/>'
    bk, ar, hl, hr = arms(pose, (70, 146), (130, 146), G_TOP)
    body = hair_back + legs + skirt + torso + collar
    if pose not in ("phone", "chest", "wipe", "hold"): body += ar
    out = body + neck + head + face(expr, look, True, hy - 4) + bangs
    if pose in ("phone", "chest", "wipe", "hold"): out += ar
    return out, {"hl": hl, "hr": hr, "head": (100, hy)}


def place(ch, x, y=0, s=1.0, cls="", flip=False):
    """Đặt nhân vật (svg, neo) ở (x, y) với tỉ lệ s. Trả về (svg, neo theo toạ độ cảnh)."""
    svg, a = ch
    if flip:
        tr = f"translate({x + 200*s} {y}) scale({-s} {s})"
        f = lambda p: (round(x + (200 - p[0]) * s, 1), round(y + p[1] * s, 1))
        a = {"hl": a["hr"], "hr": a["hl"], "head": a["head"]}
    else:
        tr = f"translate({x} {y}) scale({s})"
        f = lambda p: (round(x + p[0] * s, 1), round(y + p[1] * s, 1))
    g = f'<g transform="{tr}"><g class="{cls}">{svg}</g></g>'
    return g, {k: f(v) for k, v in a.items()}
