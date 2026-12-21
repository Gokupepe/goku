"""Cảnh "Giông bão" (400x400). Bố cục: sàn y≈394, nhân vật s=0.8, dải y<40 bên phải để trống cho nhãn.
Sợi chỉ nối đúng neo bàn tay; nút thắt = mỗi lần cùng qua bão; chiếc ô che chung."""
import random
from chars import boy, girl, place, hand, tube, OL, B_TOP, G_TOP

RED = "#D2453A"
TH = f'stroke="{RED}" stroke-width="3.2" fill="none" stroke-linecap="round"'
S = 0.8
Y = 394 - 392 * S


def knot(p, r=4.2): return f'<circle cx="{p[0]}" cy="{p[1]}" r="{r}" fill="{RED}"/>'


def tknot(x, y, cls="", delay=None, r=6.5):
    st = f' style="transform-origin:{x}px {y}px;animation-delay:{delay:.2f}s"' if delay is not None else f' style="transform-origin:{x}px {y}px"'
    return (f'<g class="{cls}"{st}><circle cx="{x}" cy="{y}" r="{r+5}" fill="#FFB38A" opacity=".35"/>'
            f'<path d="M{x-r} {y} q{r} {-r*1.6} {r*2} 0 q{-r} {r*1.6} {-r*2} 0 M{x-r*0.4} {y-r*0.5} l{r*0.8} {r}" stroke="{RED}" stroke-width="3" fill="{RED}" fill-opacity=".25" stroke-linejoin="round"/></g>')


def sag(p, q, depth=18):
    mx, my = (p[0] + q[0]) / 2, max(p[1], q[1]) + depth
    return f"M{p[0]} {p[1]} Q{mx} {my} {q[0]} {q[1]}", (mx, (p[1] + q[1]) / 4 + my / 2)


def bubble(x, y, w, text, cls="pop1", tail="left", h=38, delay=None):
    tx = x + 24 if tail == "left" else x + w - 24
    dl = f"animation-delay:{delay:.2f}s;" if delay is not None else ""
    return (f'<g class="{cls}" style="transform-origin:{x + w/2}px {y + h}px;{dl}">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="17" fill="#fff" stroke="{OL}" stroke-width="2"/>'
            f'<path d="M{tx-6} {y+h-1} l2 12 l12 -12" fill="#fff" stroke="{OL}" stroke-width="2" stroke-linejoin="round"/>'
            f'<rect x="{tx-7}" y="{y+h-3}" width="16" height="4" fill="#fff"/>'
            f'<text x="{x + w/2}" y="{y + h/2 + 5.5}" text-anchor="middle" font-size="15" font-weight="700" fill="{OL}">{text}</text></g>')


def tag(x, y, text, delay, col="#5B6C8F"):
    w = 16 + len(text) * 7.4
    return (f'<g class="pop1" style="transform-origin:{x}px {y}px;animation-delay:{delay:.2f}s">'
            f'<rect x="{x - w/2}" y="{y-14}" width="{w}" height="26" rx="13" fill="#fff" stroke="{col}" stroke-width="2" stroke-dasharray="4 3"/>'
            f'<text x="{x}" y="{y+4}" text-anchor="middle" font-size="13" font-weight="800" fill="{col}">{text}</text></g>')


# ---------- nền ----------
def bg_sunny(darken=None):
    d = (f'<rect class="darken" style="animation-delay:{darken:.2f}s" width="400" height="400" fill="#2B3247"/>'
         f'<path class="bolt" style="animation-delay:{darken + .1:.2f}s" d="M352 44 L332 96 L348 98 L322 160 L364 90 L346 88 L364 44 Z" fill="#FFF3B0"/>'
         f'<rect class="flashw" style="animation-delay:{darken + .1:.2f}s" width="400" height="400" fill="#fff"/>') if darken is not None else ""
    return ('<defs><linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFE0F4"/><stop offset="1" stop-color="#F4EFE4"/></linearGradient></defs>'
            '<rect width="400" height="400" fill="url(#sun)"/><circle cx="58" cy="62" r="26" fill="#FFE29A"/><circle cx="58" cy="62" r="40" fill="#FFE29A" opacity=".3"/>'
            '<g class="cloud"><ellipse cx="300" cy="120" rx="44" ry="14" fill="#fff" opacity=".9"/><ellipse cx="320" cy="110" rx="24" ry="14" fill="#fff" opacity=".9"/></g>'
            '<path d="M0 300 Q120 280 220 296 T400 290 L400 400 L0 400 Z" fill="#BFD9A8"/><path d="M0 340 Q200 324 400 340 L400 400 L0 400 Z" fill="#A9CB8E"/>'), d


def bg_storm(bolt_at=None):
    b = (f'<rect class="flashw" style="animation-delay:{bolt_at:.2f}s" width="400" height="400" fill="#fff"/>'
         f'<path class="bolt" style="animation-delay:{bolt_at:.2f}s" d="M300 0 L276 70 L296 72 L262 150 L314 62 L290 60 L312 0 Z" fill="#FFF3B0"/>') if bolt_at is not None else ""
    return ('<defs><linearGradient id="st" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B4459"/><stop offset="1" stop-color="#5E6880"/></linearGradient></defs>'
            '<rect width="400" height="400" fill="url(#st)"/>'
            '<g opacity=".55"><ellipse cx="90" cy="40" rx="110" ry="34" fill="#2C3345"/><ellipse cx="300" cy="30" rx="130" ry="40" fill="#2C3345"/></g>'
            '<rect y="318" width="400" height="82" fill="#3A4152"/><path d="M0 318 L400 318" stroke="#6C7895" stroke-width="2"/>'
            '<ellipse cx="90" cy="372" rx="54" ry="6" fill="#7E8BA8" opacity=".35"/><ellipse cx="320" cy="384" rx="46" ry="5" fill="#7E8BA8" opacity=".35"/>'), b


def bg_after():
    return ('<defs><linearGradient id="af" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F6D3C2"/><stop offset=".6" stop-color="#FBE9DA"/><stop offset="1" stop-color="#F4EFE4"/></linearGradient></defs>'
            '<rect width="400" height="400" fill="url(#af)"/>'
            '<g class="fadein" style="animation-delay:.3s" fill="none" stroke-width="9" opacity=".55">'
            '<path d="M20 300 A180 180 0 0 1 380 300" stroke="#F28C8C"/><path d="M38 300 A162 162 0 0 1 362 300" stroke="#F7C77A"/>'
            '<path d="M56 300 A144 144 0 0 1 344 300" stroke="#9ED39A"/><path d="M74 300 A126 126 0 0 1 326 300" stroke="#8EC3EA"/></g>'
            '<rect y="318" width="400" height="82" fill="#E3D5C3"/><ellipse cx="200" cy="360" rx="120" ry="8" fill="#fff" opacity=".35"/>')


def rain(x0=0, x1=400, y1=400, n=50, seed=1, op=.6):
    r = random.Random(seed)
    return "".join(f'<path class="rain" style="animation-delay:-{r.uniform(0,.8):.2f}s;animation-duration:{r.uniform(.5,.75):.2f}s" '
                   f'd="M{r.uniform(x0,x1+40):.0f} {r.uniform(-60,y1):.0f} l-6 18" stroke="#B8CDE6" stroke-width="1.6" stroke-linecap="round" opacity="{op}"/>' for _ in range(n))


def umbrella(h, tilt=0, r=96, H=100, col="#D2453A", col2="#B8362D"):
    """Ô cầm ở tay h; tilt độ (dương = nghiêng sang phải)."""
    x, y = h
    can = (f'M{-r} 0 Q{-r} {-r*0.78} 0 {-r*0.8} Q{r} {-r*0.78} {r} 0 '
           f'Q{r*0.75} -13 {r*0.5} 0 Q{r*0.25} -13 0 0 Q{-r*0.25} -13 {-r*0.5} 0 Q{-r*0.75} -13 {-r} 0 Z')
    ribs = "".join(f'<path d="M0 {-r*0.8} Q{k*r*0.4} {-r*0.5} {k*r*0.5} 0" stroke="{col2}" stroke-width="2" fill="none"/>' for k in (-1, 1))
    return (f'<g transform="translate({x} {y}) rotate({tilt})">'
            f'<path d="M0 6 L0 {-H}" stroke="{OL}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M0 6 L0 14 Q0 22 -8 22" stroke="{OL}" stroke-width="3.4" fill="none" stroke-linecap="round"/>'
            f'<g transform="translate(0 {-H})"><path d="{can}" fill="{col}" stroke="{OL}" stroke-width="2.4" stroke-linejoin="round"/>{ribs}'
            f'<path d="M0 {-r*0.8} l0 -10" stroke="{OL}" stroke-width="3" stroke-linecap="round"/></g></g>')


def hands_pull(TT, strands, extra=""):
    return (f'<g class="pull-l">{tube([(-30, 250), (60, 214)], G_TOP, 46)}{hand(84, 204, 22)}<path d="M100 202 L170 200" {TT}/></g>'
            f'<g class="pull-r">{tube([(430, 250), (340, 214)], B_TOP, 46)}{hand(316, 204, 22)}<path d="M230 200 L300 202" {TT}/></g>{strands}{extra}')


def scene(i, ctx):
    d, ve = ctx["dur"], ctx.get("snap", 1.0)
    if i == 0:   # trời quang, ngọt ngào → sét đánh đúng lúc "cơn bão đầu tiên"
        bg, dk = bg_sunny(darken=ve - 0.25)
        g, ga = place(girl("smile"), 14, Y, S); b, ba = place(boy("smile"), 186, Y, S)
        p, q = ga["hr"], ba["hl"]; path, _ = sag(p, q, 10)
        return (bg + g + b + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}' +
                f'<text x="200" y="72" text-anchor="middle" font-size="40" font-weight="900" fill="#3A5A86">3 NĂM</text>'
                f'<text x="200" y="98" text-anchor="middle" font-size="16" font-weight="800" fill="#5A6F8F">0 lần cãi nhau</text>' + dk)
    if i == 1:   # lúc trời quang: hẹn hò, chụp ảnh… nhưng chưa biết nhau sợ gì
        bg, _ = bg_sunny()
        g, ga = place(girl("smile", "phone"), 14, Y, S); b, ba = place(boy("smile", "reach_l"), 186, Y, S)
        p, q = ga["hr"], ba["hl"]; path, _ = sag(p, q, 14)
        hearts = "".join(f'<path class="float{k}" d="M{x} {y} c-6 -8 -16 -2 -10 6 l10 10 l10 -10 c6 -8 -4 -14 -10 -6z" fill="#F07C7C" opacity=".85"/>'
                         for k, (x, y) in enumerate([(140, 120), (200, 104), (262, 128)]))
        q0 = d * 0.55
        return (bg + hearts + g + b + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}' +
                tag(80, 88, "Sợ gì?", q0) + tag(336, 62, "Đau ở đâu?", q0 + .6) + tag(196, 62, "Gục ngã ra sao?", q0 + 1.2))
    if i == 2:   # giông đầu tiên: anh mất việc (ôm thùng đồ), cô trách
        bg, bolt = bg_storm(bolt_at=0.25)
        g, ga = place(girl("pout", look=1), 2, Y, S); b, ba = place(boy("sad", "chest"), 206, Y, S)
        box = (f'<g><rect x="{ba["hl"][0]-36}" y="{ba["hl"][1]-8}" width="72" height="50" rx="4" fill="#C9A47A" stroke="{OL}" stroke-width="2.4"/>'
               f'<path d="M{ba["hl"][0]-36} {ba["hl"][1]+6} l72 0" stroke="#A88458" stroke-width="2"/>'
               f'<rect x="{ba["hl"][0]-26}" y="{ba["hl"][1]-22}" width="18" height="16" fill="#8EC3EA" stroke="{OL}" stroke-width="1.8"/>'
               f'<path d="M{ba["hl"][0]+4} {ba["hl"][1]-8} l6 -22 l6 22" fill="#7FB069" stroke="{OL}" stroke-width="1.8"/></g>')
        p, q = ga["hr"], (ba["hl"][0] - 36, ba["hl"][1] + 18)
        path, _ = sag(p, q, 6)
        return (bg + rain(n=40, seed=2) + g + b + box + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}' + rain(n=14, seed=5, op=.35)
                + bubble(12, 50, 290, "Sao chuyện gì anh cũng giấu em?", "pop1", "left", delay=max(d - 3.0, 1.0)) + bolt)
    if i == 3:   # im lặng: hai tay kéo, chỉ còn một sợi
        TT = f'stroke="{RED}" stroke-width="5" fill="none" stroke-linecap="round"'
        strands = (f'<path class="fray0" d="M170 200 Q200 182 230 200" stroke="{RED}" stroke-width="1.6" fill="none"/>'
                   f'<path d="M170 200 L230 200" stroke="{RED}" stroke-width="1.2" fill="none" class="taut"/>')
        bg, bolt = bg_storm(bolt_at=0.9)
        return bg + rain(n=40, seed=7) + hands_pull(TT, strands) + bolt
    if i == 4:   # cô ở lại: nghiêng ô về phía anh, nút thắt đầu tiên
        bg, _ = bg_storm()
        g, ga = place(girl("sad", "hold", look=1), 34, Y, S); b, ba = place(boy("sad", look=-1), 178, Y, S)
        p, q = ga["hl"], ba["hr"]
        um = umbrella(ga["hr"], tilt=16)
        path = f"M{p[0]} {p[1]} Q{(p[0]+q[0])/2} {max(p[1], q[1]) + 40} {q[0]} {q[1]}"
        kx, ky = (p[0]+q[0])/2, max(p[1], q[1]) + 20
        return (bg + rain(n=46, seed=3) + g + b + um + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}'
                + tknot(kx, ky, "popk", ve) + rain(0, 60, 400, 10, seed=9, op=.5))
    if i == 5:   # đến lượt anh che mưa cho cô
        bg, _ = bg_storm()
        g, ga = place(girl("cry", "wipe"), 30, Y, S, flip=True)
        b, ba = place(boy("calm", "hold", look=-1), 174, Y, S, flip=True)
        um = umbrella(ba["hl"], tilt=-16)
        p, q = ga["hr"], ba["hr"]
        path = f"M{p[0]} {p[1]} Q{(p[0]+q[0])/2} {max(p[1], q[1]) + 34} {q[0]} {q[1]}"
        kx = (p[0]+q[0])/2; ky = max(p[1], q[1]) + 16
        return (bg + rain(n=46, seed=4) + g + b + um + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}'
                + tknot(kx - 20, ky - 2) + tknot(kx + 18, ky - 2, "popk", ve) + rain(340, 400, 400, 10, seed=8, op=.5))
    if i == 6:   # cận cảnh: sợi chỉ có 3 nút thắt
        TT = f'stroke="{RED}" stroke-width="5" fill="none" stroke-linecap="round"'
        ks = "".join(tknot(x, 202, "popk", 0.4 + k * (d - 1.5) / 3, 9) for k, x in enumerate((150, 200, 250)))
        return ('<rect width="400" height="400" fill="#F3E6D6"/><circle cx="200" cy="200" r="160" fill="#FBF3E8"/>'
                f'<g>{tube([(-30, 250), (60, 214)], G_TOP, 46)}{hand(84, 204, 22)}</g><g>{tube([(430, 250), (340, 214)], B_TOP, 46)}{hand(316, 204, 22)}</g>'
                f'<path d="M100 202 L300 202" {TT}/>{ks}'
                f'<text x="200" y="300" text-anchor="middle" font-size="16" font-weight="800" fill="#8A6A55" class="fadein" style="animation-delay:{d-2.2:.2f}s">mỗi nút thắt = một lần không buông tay</text>')
    if i == 7:   # chưa qua bão / đã qua bão
        gt, gta = place(girl("smile"), 96, 18, 0.5); bt, bta = place(boy("smile"), 204, 18, 0.5)
        gb, gba = place(girl("hope", look=1), 96, 218, 0.5); bb, bba = place(boy("calm", "hold", look=-1), 204, 218, 0.5, flip=True)
        top_sun, _ = bg_sunny()
        st, _ = bg_storm()
        p1, q1 = gta["hr"], bta["hl"]; p2, q2 = gba["hr"], bba["hr"]
        return ('<defs><clipPath id="top"><rect width="400" height="198"/></clipPath><clipPath id="bot"><rect y="202" width="400" height="198"/></clipPath></defs>'
                f'<g clip-path="url(#top)"><g transform="translate(0 -150)">{top_sun}</g>{gt}{bt}<path d="M{p1[0]} {p1[1]} L{q1[0]} {q1[1]}" {TH}/>'
                f'<text x="18" y="34" font-size="17" font-weight="900" fill="#3A5A86">CHƯA QUA BÃO</text></g>'
                f'<g clip-path="url(#bot)"><g transform="translate(0 52)">{st}</g>{rain(0, 400, 400, 26, 11)}{gb}{bb}{umbrella(bba["hl"], -10, 64, 70)}'
                f'<path d="M{p2[0]} {p2[1]} L{q2[0]} {q2[1]}" {TH}/>{tknot((p2[0]+q2[0])/2 - 10, p2[1] + 1, r=4.5)}{tknot((p2[0]+q2[0])/2 + 10, p2[1] + 1, r=4.5)}'
                f'<text x="18" y="234" font-size="17" font-weight="900" fill="#F3E6D6">ĐÃ QUA BÃO</text></g>'
                f'<rect y="197" width="400" height="6" fill="{RED}"/>')
    if i == 8:   # mưa tạnh dần, hai người dưới một chiếc ô
        bg, _ = bg_storm()
        g, ga = place(girl("hope", look=1), 54, Y, S); b, ba = place(boy("neutral", "hold", look=-1), 166, Y, S, flip=True)
        um = umbrella(ba["hl"], tilt=-4, r=106, H=92)
        p, q = ga["hr"], ba["hr"]
        path = f"M{p[0]} {p[1]} Q{(p[0]+q[0])/2} {max(p[1], q[1]) + 22} {q[0]} {q[1]}"
        kx = (p[0]+q[0])/2; ky = max(p[1], q[1]) + 11
        return (bg + f'<g class="rainfade">{rain(n=40, seed=12)}</g>' + g + b + um + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}'
                + tknot(kx - 16, ky - 1, r=5) + tknot(kx + 16, ky - 1, r=5))
    if i == 9:   # nền katana
        bg, _ = bg_sunny()
        g, ga = place(girl("smile"), 14, Y, S); b, ba = place(boy("smile"), 186, Y, S)
        p, q = ga["hr"], ba["hl"]; path, _ = sag(p, q, 10)
        return bg + g + b + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}'
    if i == 10:  # sau bão: cầu vồng, ô gấp, sợi chỉ 3 nút
        g, ga = place(girl("smile", look=1), 24, Y, S); b, ba = place(boy("smile", look=-1), 176, Y, S)
        p, q = ga["hr"], ba["hl"]
        path = f"M{p[0]} {p[1]} Q{(p[0]+q[0])/2} {max(p[1], q[1]) + 16} {q[0]} {q[1]}"
        kx = (p[0]+q[0])/2; ky = max(p[1], q[1]) + 8
        closed = (f'<g transform="translate({ba["hr"][0]+6} {ba["hr"][1]-4}) rotate(14)"><path d="M0 0 L0 70" stroke="{OL}" stroke-width="3" stroke-linecap="round"/>'
                  f'<path d="M-7 8 L0 64 L7 8 Q0 2 -7 8 Z" fill="{RED}" stroke="{OL}" stroke-width="2" stroke-linejoin="round"/></g>')
        return (bg_after() + closed + g + b + f'<path d="{path}" {TH}/>{knot(p)}{knot(q)}'
                + tknot(kx - 18, ky - 1, r=5) + tknot(kx, ky + 1, r=5) + tknot(kx + 18, ky - 1, r=5)
                + f'<text x="200" y="66" text-anchor="middle" font-size="19" font-weight="800" fill="{OL}">Sợi chỉ có nút thắt</text>'
                  f'<text x="200" y="94" text-anchor="middle" font-size="19" font-weight="900" fill="{RED}" class="fadein" style="animation-delay:1.2s">là sợi chỉ chưa từng bị buông.</text>')
    return ""
