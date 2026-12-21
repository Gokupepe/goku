"""Sợi chỉ đỏ · "Lần thứ 10" — cảnh SVG nét mực + hiệu ứng (caption-lon, katana, lap-lanh, light-leak, ken-burns, cta).
Áp dụng drama-skills: kể ngược (mở bằng kết cục), đếm lần 1→5→9→10, sợi chỉ có trạng thái (LÀNH/SỜN/MÒN/CĂNG/ĐỨT),
nhịp im lặng "diễn được thì đừng nói" (cảnh 3, 7), hồi tưởng tương phản XƯA/NAY, kết buông bỏ trong tử tế + móc tập sau.
Chạy: python3 scenes.py script.json out/vo_fast out/html"""
import json, os, random, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink import boy, girl, nest, INK, RED, PAPER
from base import bubble, knot, hand, L, R, TH, CSS as BASE

LEAD, TAIL = 0.15, 0.15
def lead(i): return 0.05 if i == 0 else LEAD
END_HOLD = 3.4   # giữ CTA ở cảnh cuối
SNAP_HOLD = 0.8  # giữ cảnh 6 sau tiếng đứt chỉ để kịp thấy

# ---------- âm thanh → mốc chữ ----------
def speech_segments(wav):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True).stdout)
    log = subprocess.run(["ffmpeg", "-i", wav, "-af", "silencedetect=n=-38dB:d=0.18", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    segs, cur = [], 0.0
    for s, e in zip(st, en):
        if s > cur: segs.append((cur, s))
        cur = e
    if cur < dur: segs.append((cur, dur))
    return segs, dur

def word_times(text, segs):
    words = text.split(); total = sum(e - s for s, e in segs)
    w = [len(x) + 2 for x in words]; tot = sum(w); out = []; acc = 0
    def at(frac):
        t = frac * total
        for s, e in segs:
            if t <= e - s: return s + t
            t -= e - s
        return segs[-1][1]
    for x, k in zip(words, w):
        out.append((x, at(acc / tot), at((acc + k * 0.92) / tot))); acc += k
    return out

def chunks(wt):
    out, cur = [], []
    for item in wt:
        cur.append(item)
        if len(cur) >= 5 or item[0][-1] in ",.?!:":
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for c in out:
        if res and len(c) == 1 and len(res[-1]) < 5: res[-1] += c
        else: res.append(c)
    return res

KEY = re.compile(r"chia|tay|xin|lỗi|thương|mòn|dừng|khóc|buồn|mười|chín|năm|nhất|đau|sức|níu", re.I)

def captions(text, segs, off):
    cs = chunks(word_times(text, segs)); html = ""
    for n, c in enumerate(cs):
        t0 = c[0][1] + off
        t1 = (cs[n + 1][0][1] + off) if n + 1 < len(cs) else c[-1][2] + off + 0.5
        spans = "".join(f'<span class="w{" key" if KEY.search(wd) else ""}" style="animation-delay:{a+off:.2f}s;animation-duration:{max(b-a,0.15):.2f}s">{wd.strip(":,.?!")}</span> '
                        for wd, a, b in c)
        html += f'<div class="cap" style="animation-delay:{t0:.2f}s;animation-duration:{t1-t0:.2f}s">{spans}</div>'
    return html

def static_caps(lines, dur):
    step = dur / len(lines); html = ""
    for n, t in enumerate(lines):
        html += f'<div class="cap sil" style="animation-delay:{n*step:.2f}s;animation-duration:{step+0.05:.2f}s">{t}</div>'
    return html

# ---------- cảnh ----------
def rain(x0=0, x1=400, y1=400, n=34, seed=1):
    r = random.Random(seed)
    return "".join(f'<path class="rain" style="animation-delay:-{r.uniform(0,.8):.2f}s;animation-duration:{r.uniform(.55,.8):.2f}s" '
                   f'd="M{r.uniform(x0,x1):.0f} {r.uniform(-60,y1):.0f} l-6 18" stroke="#8FA6BF" stroke-width="1.6" stroke-linecap="round" opacity=".55"/>' for _ in range(n))

def frayed(x, y, dx):  # đầu chỉ đứt, tua ra
    return "".join(f'<path d="M{x} {y} q{dx*0.5} {o} {dx} {o*1.6}" stroke="{RED}" stroke-width="1.4" fill="none"/>' for o in (-3, 0, 3))

def scene(i, ctx):
    d = ctx["dur"]
    if i == 0:   # kết cục trước: cô khóc cầm đầu chỉ đứt, anh quay lưng đi
        p = R(-4)
        return (f'<g class="walk">{nest(boy("back"), 228)}</g>{nest(girl("cry"), -4)}'
                f'<path class="sway" d="M{p[0]} {p[1]} Q{p[0]+26} {p[1]-6} {p[0]+40} {p[1]+10}" {TH}/>{knot(*p)}{frayed(p[0]+40, p[1]+10, 10)}'
                f'<text x="200" y="104" text-anchor="middle" font-size="96" font-weight="900" fill="{RED}" class="thump" style="transform-origin:200px 70px">10</text>'
                f'<text x="200" y="132" text-anchor="middle" font-size="16" font-weight="800" fill="#6b625a">lần nói chia tay</text>')
    if i == 1:   # hồi tưởng: đứng dưới mưa trước cửa sổ
        q = L(196)
        return (f'<rect x="22" y="40" width="150" height="130" rx="6" fill="#F6C98A" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M97 40 L97 170 M22 105 L172 105" stroke="{INK}" stroke-width="2"/>'
                f'<path d="M22 40 Q50 90 34 170 M172 40 Q146 90 160 170" fill="none" stroke="{INK}" stroke-width="1.6" opacity=".6"/>'
                f'<g class="glow"><circle cx="97" cy="105" r="70" fill="url(#warm)"/></g>'
                f'{nest(boy("plead"), 196)}'
                f'<path class="sway" d="M150 170 C 170 280 180 360 {q[0]} {q[1]}" {TH} style="filter:drop-shadow(0 0 3px #FF8A6B)"/>{knot(150,170)}{knot(*q)}'
                + rain(0, 400, 400, 40, 3)
                + bubble(200, 40, 150, "Anh xin lỗi…", "pop1") + bubble(186, 96, 190, "Em mở cửa đi mà", "pop2"))
    if i == 2:   # muộn 10 phút, chỉ bắt đầu sờn
        p, q = R(-14), L(204); mx = (p[0]+q[0])/2
        clock = (f'<g class="pop1" style="transform-origin:330px 70px"><circle cx="330" cy="70" r="36" fill="#fff" stroke="{INK}" stroke-width="2.4"/>'
                 f'<path d="M330 70 L330 46 M330 70 L348 78" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
                 f'<text x="330" y="132" text-anchor="middle" font-size="17" font-weight="800" fill="{RED}">+10 phút</text></g>')
        return (f'{nest(girl("pout"), -14)}{nest(boy("plead"), 204)}{clock}'
                f'<path d="M{p[0]} {p[1]} Q{mx} {p[1]-14} {q[0]} {q[1]}" {TH}/>{knot(*p)}{knot(*q)}'
                f'<path d="M{mx-8} {p[1]-8} q8 -9 16 0" stroke="{RED}" stroke-width="1.3" fill="none"/>'
                + bubble(60, 40, 130, "Xin lỗi em", "pop2"))
    if i == 3:   # nhịp im lặng: hai tay kéo, chỉ tua ra
        TT = f'stroke="{RED}" stroke-width="4" fill="none" stroke-linecap="round"'
        strands = "".join(f'<path class="fray{k}" d="M165 210 Q200 {210+o} 235 210" stroke="{RED}" stroke-width="1.6" fill="none"/>' for k, o in enumerate([-18, -7, 7, 18]))
        return (f'<g class="pull-l"><g transform="translate(70 210) scale(1.4) translate(-70 -210)">{hand(70, 210)}</g><path d="M70 210 L165 210" {TT}/></g>'
                f'<g class="pull-r"><g transform="translate(330 210) scale(1.4) translate(-330 -210)">{hand(330, 210, True)}</g><path d="M235 210 L330 210" {TT}/></g>{strands}')
    if i == 4:   # màn hình chat: xin lỗi ngắn dần
        msgs = [("g", "Chia tay đi."), ("b", "Anh xin lỗi em nhiều lắm"), ("g", "Chia tay đi."), ("b", "Anh xin lỗi"),
                ("g", "Chia tay đi."), ("b", "Xin lỗi"), ("g", "…")]
        n = len(msgs); t0, t1 = 0.4, max(d - 1.2, 3)
        rows = ""
        for k, (who, t) in enumerate(msgs):
            y = 76 + k * 42; w = 22 + len(t) * 8.6
            x = 272 - w if who == "g" else 128
            fill, col = ("#C8402F", "#fff") if who == "g" else ("#E8E2D8", INK)
            dl = t0 + (t1 - t0) * k / (n - 1)
            rows += (f'<g class="msg" style="animation-delay:{dl:.2f}s;transform-origin:{x + w/2}px {y}px">'
                     f'<rect x="{x}" y="{y-16}" width="{w}" height="30" rx="14" fill="{fill}"/>'
                     f'<text x="{x + w/2}" y="{y+4}" text-anchor="middle" font-size="14" font-weight="600" fill="{col}">{t}</text></g>')
        return (f'<rect x="112" y="18" width="176" height="370" rx="26" fill="#fff" stroke="{INK}" stroke-width="2.6"/>'
                f'<rect x="170" y="28" width="60" height="8" rx="4" fill="{INK}" opacity=".7"/>'
                f'<text x="200" y="56" text-anchor="middle" font-size="12" fill="#8a8278">Em ♥</text>{rows}')
    if i == 5:   # câu cô muốn nghe
        p = R(40)
        return (f'{nest(girl("hope"), 40)}'
                f'<path class="sway" d="M{p[0]} {p[1]} C 250 370 330 400 410 372" {TH}/>{knot(*p)}'
                f'<g class="pop1" style="transform-origin:250px 150px;animation-delay:{max(d-3.4,0.8):.2f}s">'
                f'<circle cx="222" cy="170" r="5" fill="#fff" stroke="{INK}" stroke-width="2"/>'
                f'<circle cx="238" cy="150" r="8" fill="#fff" stroke="{INK}" stroke-width="2"/>'
                f'<path d="M226 126 Q204 96 236 80 Q248 44 296 52 Q336 36 364 66 Q398 80 384 112 Q392 142 352 142 L262 142 Q222 144 226 126 Z" fill="#fff" stroke="{INK}" stroke-width="2"/>'
                f'<text x="304" y="92" text-anchor="middle" font-size="15" font-weight="700" fill="{RED}">Anh không cho em</text>'
                f'<text x="304" y="114" text-anchor="middle" font-size="15" font-weight="700" fill="{RED}">đi đâu cả.</text></g>')
    if i == 6:   # chỉ căng → đứt đúng lúc "dừng lại đi"
        p, q = R(-14), L(204); s = ctx["snap"]
        return (f'{nest(girl("back"), -14)}{nest(boy("calm"), 204)}'
                f'<g class="whole" style="animation-delay:{s:.2f}s"><path d="M{p[0]} {p[1]} L{q[0]} {q[1]}" stroke="{RED}" stroke-width="2.2" fill="none" class="taut"/></g>'
                f'<g class="brk drop-l" style="transform-origin:{p[0]}px {p[1]}px;animation-delay:{s:.2f}s"><path d="M{p[0]} {p[1]} Q{p[0]+30} {p[1]-8} {p[0]+50} {p[1]-4}" {TH}/>{frayed(p[0]+50, p[1]-4, 8)}</g>'
                f'<g class="brk drop-r" style="transform-origin:{q[0]}px {q[1]}px;animation-delay:{s:.2f}s"><path d="M{q[0]} {q[1]} Q{q[0]-30} {q[1]-8} {q[0]-50} {q[1]-4}" {TH}/>{frayed(q[0]-50, q[1]-4, -8)}</g>'
                f'{knot(*p)}{knot(*q)}<rect class="snapfl" style="animation-delay:{s:.2f}s" x="0" y="0" width="400" height="400" fill="#fff"/>')
    if i == 7:   # XƯA (ấm, mưa) / NAY (lạnh, quay lưng)
        q = L(140)
        top = (f'<g clip-path="url(#top)"><rect width="400" height="198" fill="#F3E2C4"/>'
               f'<g transform="translate(0 -122) scale(1)">{nest(boy("plead"), 110, 148, 180)}</g>'
               f'{rain(0, 400, 198, 22, 9)}<text x="22" y="34" font-size="20" font-weight="900" fill="#A0522D">XƯA</text></g>')
        bot = (f'<g clip-path="url(#bot)"><rect y="202" width="400" height="198" fill="#D9DEE6"/>'
               f'<g class="walk2">{nest(boy("back"), 110, 236, 180)}</g>'
               f'<text x="22" y="236" font-size="20" font-weight="900" fill="#3F5A7A">NAY</text></g>')
        return (f'<defs><clipPath id="top"><rect width="400" height="198"/></clipPath><clipPath id="bot"><rect y="202" width="400" height="198"/></clipPath></defs>'
                f'{top}{bot}<rect y="198" width="400" height="4" fill="{RED}"/>')
    if i == 8:   # 10 lần vs 1 lần
        p = R(96)
        tally = lambda x, y, n, col: "".join(
            f'<path d="M{x + k*14} {y} l0 34" stroke="{col}" stroke-width="3.2" stroke-linecap="round" class="tl" style="animation-delay:{0.3 + k*0.12:.2f}s"/>' for k in range(n))
        return (f'<text x="30" y="76" font-size="15" font-weight="800" fill="{INK}">Cô nói chia tay</text>{tally(30, 88, 10, RED)}'
                f'<text x="370" y="76" text-anchor="end" font-size="15" font-weight="800" fill="{INK}">Anh nói</text>{tally(356, 88, 1, "#3F5A7A")}'
                f'{nest(girl("cry"), 96)}'
                f'<path class="sway" d="M{p[0]} {p[1]} Q{p[0]+20} {p[1]-6} {p[0]+30} {p[1]+10}" {TH}/>{knot(*p)}{frayed(p[0]+30, p[1]+10, 8)}')
    if i == 9:   # nền cho katana: hai người, chỉ được nối lại thành nơ
        p, q = R(-10), L(200); m = ((p[0]+q[0])/2, p[1]-4)
        return (f'<circle class="glow" cx="200" cy="230" r="170" fill="url(#warm)"/>{nest(girl("smile"), -10)}{nest(boy("smile"), 200)}'
                f'<path d="M{p[0]} {p[1]} Q{m[0]-14} {m[1]-6} {m[0]} {m[1]} Q{m[0]+14} {m[1]-6} {q[0]} {q[1]}" {TH}/>{knot(*p)}{knot(*q)}')
    if i == 10:  # buông bỏ trong tử tế: mỗi người giữ một đầu chỉ, đứng xa nhau
        p, q = R(-40), L(236)
        return (f'{nest(girl("neutral"), -40)}{nest(boy("calm"), 236)}'
                f'<path d="M{p[0]} {p[1]} Q{p[0]+20} {p[1]+6} {p[0]+30} {p[1]+18}" {TH}/>{frayed(p[0]+30, p[1]+18, 6)}{knot(*p)}'
                f'<path d="M{q[0]} {q[1]} Q{q[0]-20} {q[1]+6} {q[0]-30} {q[1]+18}" {TH}/>{frayed(q[0]-30, q[1]+18, -6)}{knot(*q)}'
                f'<text x="200" y="64" text-anchor="middle" font-size="22" font-weight="800" fill="{INK}">Anh không hết thương.</text>'
                f'<text x="200" y="96" text-anchor="middle" font-size="22" font-weight="800" fill="{RED}" class="fadein" style="animation-delay:1.4s">Anh chỉ hết sức.</text>'
                f'<text x="200" y="140" text-anchor="middle" font-size="13" fill="#6b625a" class="fadein" style="animation-delay:{max(d-END_HOLD,2):.2f}s">Tập sau: nếu được nói lại lần thứ mười…</text>')
    return ""

CSS2 = """
.s0 .title,.s0 .frame{animation:none!important}
.frame{animation-duration:.25s}@keyframes fin{from{opacity:.45;transform:scale(.985)}to{opacity:1;transform:none}}@keyframes rise{from{opacity:.4;transform:translateY(8px)}to{opacity:1;transform:none}}@keyframes fout{from{opacity:0}to{opacity:.35}}
.out{animation-duration:.2s;animation-delay:calc(var(--d) - .2s)}
.pop1{animation-delay:.6s}.pop2{animation-delay:2.4s}
.title{top:118px;height:76px}.frame{top:212px}.tag{top:684px}.wm{top:684px}
.caps{position:absolute;left:16px;right:16px;top:708px;height:56px}
.cap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:0 9px;opacity:0;
 animation-name:cap;animation-timing-function:linear;animation-fill-mode:none;
 font-size:34px;font-weight:800;color:#fff;text-align:center;line-height:1.1;
 text-shadow:0 2px 0 #000,0 0 3px #000,0 0 14px rgba(0,0,0,.8);-webkit-text-stroke:1.5px #111;paint-order:stroke fill}
.cap.sil{font-size:28px;color:#FFE2A8;font-style:italic}
@keyframes cap{0%{opacity:0;transform:translateY(8px) scale(.96)}10%{opacity:1;transform:none}96%{opacity:1}100%{opacity:0}}
.w{display:inline-block;transform-origin:50% 80%;animation-name:hl;animation-fill-mode:none;animation-timing-function:ease-out}
.w.key{color:#FF6B57}
@keyframes hl{0%{transform:scale(1)}25%{transform:scale(1.1);color:#FFD66B}75%{transform:scale(1.1);color:#FFD66B}100%{transform:scale(1)}}
.leak{position:absolute;width:620px;height:620px;border-radius:50%;left:-200px;top:120px;mix-blend-mode:screen;opacity:.28;
 background:radial-gradient(circle,#FFB36B 0%,rgba(255,140,80,.35) 35%,rgba(255,120,60,0) 70%);animation:leak 14s ease-in-out infinite alternate}
@keyframes leak{to{transform:translate(260px,180px) scale(1.25)}}
.spark{position:absolute;border-radius:50%;background:#FFF3D6;filter:drop-shadow(0 0 4px #FFD58A) drop-shadow(0 0 9px #FFB96B);animation:tw ease-in-out infinite}
@keyframes tw{0%,100%{opacity:0;transform:scale(.4)}50%{opacity:var(--o);transform:scale(1)}}
/* trạng thái sợi chỉ */
.state{position:absolute;right:12px;top:12px;z-index:3;padding:5px 11px;border-radius:999px;background:rgba(21,19,26,.82);color:#F6EFE3;
 font-size:13px;font-weight:700;letter-spacing:.5px;display:flex;gap:6px;align-items:center}
.state b{color:#FF6B57;font-weight:900}.state i{width:16px;height:3px;border-radius:2px;background:#C8402F;display:block}
/* hồi tưởng */
.s1 .frame svg.sc{filter:sepia(.55) saturate(1.1)}
.stamp{position:absolute;left:14px;top:12px;z-index:3;padding:4px 10px;border:2px solid #A0522D;color:#A0522D;font-weight:900;font-size:15px;letter-spacing:2px;border-radius:6px;transform:rotate(-6deg);background:rgba(246,239,230,.85)}
.rain{animation:rain linear infinite}@keyframes rain{from{transform:translate(0,0)}to{transform:translate(-14px,60px)}}
/* chat */
.msg{opacity:0;animation:pop .35s cubic-bezier(.3,1.6,.5,1) both}
/* đứt chỉ */
.whole{animation:gone .08s linear both}@keyframes gone{to{opacity:0}}
.taut{animation:taut .12s linear infinite}@keyframes taut{50%{transform:translateY(-1px)}}
.brk{opacity:0}.brk.drop-l{animation:brkl 1.6s ease-in both}.brk.drop-r{animation:brkr 1.6s ease-in both}
@keyframes brkl{0%{opacity:1;transform:rotate(0)}100%{opacity:1;transform:rotate(34deg)}}
@keyframes brkr{0%{opacity:1;transform:rotate(0)}100%{opacity:1;transform:rotate(-34deg)}}
.snapfl{opacity:0;animation:snapfl .18s linear both}@keyframes snapfl{50%{opacity:.75}100%{opacity:0}}
.walk2{animation:walk2 3s ease-in both}@keyframes walk2{to{transform:translate(60px,6px) scale(.94);opacity:.6}}
.tl{stroke-dasharray:40;stroke-dashoffset:40;animation:tl .2s ease-out both}@keyframes tl{to{stroke-dashoffset:0}}
.fadein{opacity:0;animation:fadein .6s ease-out both}@keyframes fadein{to{opacity:1}}
/* #27 katana */
.kat{position:absolute;left:40px;top:212px;width:460px;height:460px;border-radius:22px;overflow:hidden;z-index:4;
 background:rgba(18,16,22,.62);backdrop-filter:blur(5px);animation:katbg 5.6s linear both}
@keyframes katbg{0%{opacity:0}5%{opacity:1}88%{opacity:1}100%{opacity:0}}
.kold,.knew{position:absolute;left:0;right:0;top:176px;text-align:center;font-weight:900;font-size:46px;white-space:nowrap}
.kold .lb,.knew .lb{display:block;font-size:14px;letter-spacing:3px;font-weight:800;margin-bottom:10px}
.kold{color:#C9C3BA}.kold .lb{color:#9A948B}
.half{position:absolute;inset:0}
.h1{clip-path:polygon(0 0,100% 0,100% 38%,0 62%);animation:fly1 .7s ease-in 1.75s both}
.h2{clip-path:polygon(0 62%,100% 38%,100% 100%,0 100%);animation:fly2 .7s ease-in 1.75s both}
@keyframes fly1{to{transform:translate(-60px,-70px) rotate(-8deg);opacity:0}}
@keyframes fly2{to{transform:translate(60px,70px) rotate(7deg);opacity:0}}
.kold{animation:kin .35s ease-out .15s both}@keyframes kin{from{opacity:0;transform:scale(1.1)}}
.blade{position:absolute;left:-40px;top:226px;width:560px;height:5px;border-radius:3px;background:#fff;
 box-shadow:0 0 10px #fff,0 0 22px #FF4D6D,0 0 40px #FF4D6D;transform:rotate(-13deg) scaleX(0);transform-origin:0 50%;animation:blade .25s ease-out 1.5s both}
@keyframes blade{0%{transform:rotate(-13deg) scaleX(0);opacity:1}70%{transform:rotate(-13deg) scaleX(1);opacity:1}100%{transform:rotate(-13deg) scaleX(1);opacity:0}}
.flash{position:absolute;inset:0;background:#fff;opacity:0;animation:flash .1s linear 1.72s both}
@keyframes flash{0%,100%{opacity:0}50%{opacity:.7}}
.knew{color:#FFE2A8;opacity:0;animation:knew .5s cubic-bezier(.3,1.4,.5,1) 2.25s both}.knew .lb{color:#FF6B57}
@keyframes knew{from{opacity:0;transform:translateY(24px)}to{opacity:1;transform:none}}
/* #25 cta */
.cta{position:absolute;left:24px;right:24px;top:694px;display:flex;flex-direction:column;align-items:center;gap:8px;opacity:0;animation:ctain .5s ease-out var(--ct) both}
@keyframes ctain{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.cta p{margin:0;color:#F6EFE3;font-size:23px;font-weight:800}
.cta .row{display:flex;gap:8px;align-items:center;color:#E6DED1;font-size:17px;font-weight:700}
.cta b{border:2px solid #FF6B57;color:#FFE2A8;padding:3px 12px;border-radius:8px;font-size:19px;animation:kb2 1s ease-in-out infinite}
@keyframes kb2{50%{box-shadow:0 0 14px #FF4D6D;border-color:#FFD66B}}
.cta .sm{font-size:14px;color:#B9B1A4;font-weight:600}
.sw{position:relative;display:inline-block;width:40px;height:1em}.sw b{position:absolute;left:0;top:-1px}
.swap1{animation:sw1 .05s linear both}@keyframes sw1{to{opacity:0}}
.swap2{opacity:0;animation:sw2 .05s linear both}@keyframes sw2{to{opacity:1}}
.thump{animation:thump .9s ease-out both}@keyframes thump{0%{transform:scale(1.25)}25%{transform:scale(1)}40%{transform:scale(1.06)}60%{transform:scale(1)}}
.arrow{color:#FF6B57;font-size:20px;animation:ar 1s ease-in-out infinite}@keyframes ar{50%{transform:translateY(5px)}}
"""

def page(i, sc, wav, dur):
    rnd = random.Random(i * 11 + 5)
    sparks = "".join(
        f'<div class="spark" style="left:{rnd.uniform(10,530):.0f}px;top:{rnd.uniform(60,900):.0f}px;width:{(s:=rnd.uniform(2,4.5)):.1f}px;height:{s:.1f}px;'
        f'--o:{rnd.uniform(.4,.9):.2f};animation-duration:{rnd.uniform(2.2,4.5):.1f}s;animation-delay:-{rnd.uniform(0,4):.1f}s"></div>' for _ in range(26))
    dust = "".join(
        f'<div class="dust" style="left:{rnd.uniform(0,540):.0f}px;top:{rnd.uniform(120,960):.0f}px;width:{(s:=rnd.uniform(1.5,3)):.1f}px;height:{s:.1f}px;'
        f'--o:{rnd.uniform(.2,.5):.2f};--dx:{rnd.uniform(-30,30):.0f}px;animation-duration:{rnd.uniform(6,12):.1f}s;animation-delay:-{rnd.uniform(0,12):.1f}s"></div>' for _ in range(22))
    defs = ('<defs><radialGradient id="warm"><stop offset="0" stop-color="#F6C98A" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#F6C98A" stop-opacity="0"/></radialGradient></defs>')
    off = lead(i); ctx = {"dur": dur}
    if sc["vo"]:
        segs, _ = speech_segments(wav)
        ctx["snap"] = off + segs[-1][1] + 0.15
        bottom = f'<div class="caps">{captions(sc["vo"], segs, off)}</div>'
    else:
        segs = None; bottom = f'<div class="caps">{static_caps(sc["caps"], dur)}</div>'
    extra = ""
    if i == 6:
        extra += (f'<div class="state"><i></i>Sợi chỉ: <span class="sw"><b class="swap1" style="animation-delay:{ctx["snap"]:.2f}s">CĂNG</b>'
                  f'<b class="swap2" style="animation-delay:{ctx["snap"]:.2f}s">ĐỨT</b></span></div>')
    elif sc["state"]: extra += f'<div class="state"><i></i>Sợi chỉ: <b>{sc["state"]}</b></div>'
    if i == 1: extra += '<div class="stamp">XƯA</div>'
    kat = ""
    if i == 9:
        kat = ('<div class="kat"><div class="flash"></div>'
               '<div class="half h1"><div class="kold"><span class="lb">ĐỪNG NÓI</span>“CHIA TAY ĐI”</div></div>'
               '<div class="half h2"><div class="kold"><span class="lb">ĐỪNG NÓI</span>“CHIA TAY ĐI”</div></div>'
               '<div class="blade"></div><div class="knew"><span class="lb">HÃY NÓI</span>“EM ĐANG BUỒN”</div></div>')
    last = i == ctx.get("last", 10)
    if last:
        ct = off + segs[-1][1] + 0.4
        bottom += (f'<div class="cta" style="--ct:{ct:.2f}s"><p>Bạn từng nói chia tay mấy lần?</p>'
                   '<div class="row">Comment <b>1 con số</b><span class="arrow">↓</span></div><div class="row sm">(0 nếu bạn luôn là người nghe)</div></div>')
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>{BASE}{CSS2}</style></head><body class="s{i}" style="--d:{dur}s">
<div class="bg"></div><div class="leak"></div>{dust}{sparks}
<div class="title"><h1>{sc["title"]}</h1><i></i></div>
<div class="frame">{extra}<svg class="sc" viewBox="0 0 400 400" font-family="Be Vietnam Pro">{defs}{scene(i, ctx)}</svg></div>
{kat}
{'' if last else '<div class="tag">#SợiChỉĐỏ</div><div class="wm">@kenhcuaban</div>'}
{bottom}
<div class="out"></div>
</body></html>'''

def durations(S, vodir):
    out = []
    for i, sc in enumerate(S):
        if sc["vo"]:
            _, d = speech_segments(f"{vodir}/{i}.wav")
            out.append(round(lead(i) + d + TAIL + (END_HOLD if i == len(S) - 1 else 0) + (SNAP_HOLD if i == 6 else 0), 2))
        else:
            out.append(sc["silent"])
    return out

if __name__ == "__main__":
    S = json.load(open(sys.argv[1])); vodir, outdir = sys.argv[2], sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    durs = durations(S, vodir)
    for i, sc in enumerate(S):
        open(f"{outdir}/s{i}.html", "w").write(page(i, sc, f"{vodir}/{i}.wav", durs[i]))
    json.dump(durs, open(f"{outdir}/durs.json", "w")); print(durs, round(sum(durs), 2))
    st = [sum(durs[:k]) for k in range(len(durs))]
    segs6, _ = speech_segments(f"{vodir}/6.wav")
    ev = [["rain", st[1], durs[1]], ["rain", st[7], durs[7] * 0.5], ["snap", st[6] + lead(6) + segs6[-1][1] + 0.15, 0],
          ["whoosh", st[9] + 1.45, 0], ["thud", st[0] + 0.25, 0]]
    json.dump(ev, open(f"{outdir}/sfx.json", "w"))
