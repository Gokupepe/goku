"""Video thô (animatic) "Một hòn đảo cho tất cả mọi người" — Vinpearl Resort & Spa Hạ Long.
Cảnh cần quay = khung giữ chỗ (số cảnh, loại, thời lượng, nội dung); đồ họa vẽ sẵn; phụ đề chạy theo từng chữ.
Toàn bộ video là MỘT trang HTML, render.js gọi tick(t) cho từng khung hình.
Chạy: python3 dung.py  →  out/video.html, out/sfx.json"""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
KB = os.path.join(HERE, "..", "kich-ban")
S = json.load(open(f"{KB}/canh.json"))
TL = json.load(open(f"{KB}/thoi-gian.json"))
os.makedirs(f"{HERE}/out", exist_ok=True)
E = html.escape

COL = {"Flycam": "#1f6fd1", "Gimbal": "#0f9e8e", "Cận cảnh": "#d48a12", "Timelapse": "#7b4bd6", "Đồ họa": "#c23b5a"}
ICON = {"Flycam": "✈", "Gimbal": "🎥", "Cận cảnh": "🔍", "Timelapse": "⏱", "Đồ họa": "✦"}

def el(tag, a, b, cls="", style="", inner="", extra=""):
    return f'<{tag} class="seg {cls}" data-a="{a:.3f}" data-b="{b:.3f}" style="{style}" {extra}>{inner}</{tag}>'

# ---------- phụ đề theo từng chữ (cách tính giống scenes.py của series Sợi chỉ đỏ) ----------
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
        if len(cur) >= 6 or item[0][-1] in ",.?!:":
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for c in out:
        if res and len(c) <= 2 and len(res[-1]) < 6: res[-1] += c
        else: res.append(c)
    return res

KEY = re.compile(r"^(vinpearl|đảo|rều|hạ|long|tổng|thống|president|suite|nghìn|trăm|mươi|ba|hai|bảy|sáu|năm|mười|một|tất|cả|mọi|người|tàu|cao|tốc|biển|vịnh)$", re.I)

def captions(text, segs, off, end):
    cs = chunks(word_times(text, segs)); h = ""
    for n, c in enumerate(cs):
        a = c[0][1] + off - 0.05
        b = (cs[n + 1][0][1] + off - 0.05) if n + 1 < len(cs) else min(c[-1][2] + off + 0.6, end)
        sp = "".join(f'<span class="w{" k" if KEY.match(wd.strip(":,.?!")) else ""}" data-w="{wa+off:.3f}">{E(wd)}</span> ' for wd, wa, wb in c)
        h += el("div", a, b, "cap", inner=sp)
    return h

# ---------- đồ họa ----------
def num_html(txt):
    """Bọc số đầu chữ (78.235, 376, 1.200, 30) thành bộ đếm chạy."""
    m = re.match(r"^([\d.]+)(.*)$", txt)
    if not m or "·" in txt: return f'<span>{E(txt)}</span>'
    v = int(m.group(1).replace(".", ""))
    return f'<span><span class="cnt" data-to="{v}">{m.group(1)}</span>{E(m.group(2))}</span>'

def g_map_bay(a, b):  # bản đồ vịnh Hạ Long cách điệu + ghim đảo Rều
    isl = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.7:.1f}" fill="#2f6b4f" opacity=".85"/>' for x, y, r in
                  [(80, 230, 9), (110, 260, 6), (330, 250, 11), (360, 210, 7), (400, 280, 8), (300, 310, 6), (150, 320, 10), (420, 330, 6), (60, 300, 7), (250, 360, 9)])
    svg = (f'<svg viewBox="0 0 480 420" width="480" height="420">'
           f'<rect width="480" height="420" rx="18" fill="#0e3d5c"/>'
           f'<path d="M0 0H480V120C420 140 380 100 320 125S200 160 150 130 40 150 0 130Z" fill="#c9b98f"/>'
           f'<text x="30" y="60" font-size="20" font-weight="800" fill="#5b4a2a">ĐẤT LIỀN · BÃI CHÁY</text>{isl}'
           f'<text x="270" y="400" font-size="16" fill="#9fd0ec" font-weight="700">VỊNH HẠ LONG</text>'
           f'<g class="drop" data-a="{a+.15:.3f}"><circle cx="230" cy="245" r="26" fill="#2f6b4f"/>'
           f'<path d="M230 238c-14 0-24-11-24-24s10-24 24-24 24 11 24 24-10 24-24 24z M230 238l-9-10h18z" fill="#e3342f"/>'
           f'<circle cx="230" cy="214" r="9" fill="#fff"/></g></svg>'
           f'<div class="gtag pop" data-a="{a+.45:.3f}">ĐẢO RỀU</div>')
    return el("div", a, b, "gfx", inner=svg)

def g_grid(a, b, items, gold=None, cols=2, sub=None):
    tiles = ""
    for k, t in enumerate(items):
        g = " gold" if gold == k else ""
        lc = f' style="--lc:{LCOL[k]}"' if cols == 1 else ""
        tiles += f'<div class="tile pop{g}"{lc} data-a="{a+.12*k:.3f}"><b>{E(t[0])}</b><i>{E(t[1])}</i></div>'
    return el("div", a, b, "gfx", inner=f'<div class="grid c{cols}">{tiles}</div>' + (f'<div class="gsub">{E(sub)}</div>' if sub else ""))

def g_points(a, b):
    pts = [("ĐẢO RỀU", 250, 300), ("BÃI CHÁY", 120, 140), ("SUN WORLD HẠ LONG", 330, 110), ("HANG ĐỘNG", 390, 250)]
    s = '<svg viewBox="0 0 480 420" width="480" height="420"><rect width="480" height="420" rx="18" fill="#0e3d5c"/>'
    for k, (n, x, y) in enumerate(pts[1:]):
        s += f'<line x1="250" y1="300" x2="{x}" y2="{y}" stroke="#ffd34d" stroke-width="3" stroke-dasharray="8 6" class="pop" data-a="{a+.4*k+.2:.3f}"/>'
    for k, (n, x, y) in enumerate(pts):
        c = "#e3342f" if k == 0 else "#ffd34d"
        s += (f'<g class="pop" data-a="{a+.4*max(k-1,0)+(.0 if k==0 else .35):.3f}"><circle cx="{x}" cy="{y}" r="11" fill="{c}" stroke="#fff" stroke-width="3"/>'
              f'<text x="{x}" y="{y+34}" text-anchor="middle" font-size="17" font-weight="800" fill="#fff">{n}</text></g>')
    return el("div", a, b, "gfx", inner=s + "</svg>")

def g_clock(a, b, hh):
    s = ('<svg viewBox="0 0 300 300" width="300" height="300"><circle cx="150" cy="150" r="130" fill="#fff8e6" stroke="#ffd34d" stroke-width="10"/>'
         + "".join(f'<line x1="150" y1="32" x2="150" y2="50" stroke="#333" stroke-width="5" transform="rotate({k*30} 150 150)"/>' for k in range(12))
         + f'<line class="rot" data-a="{a:.3f}" data-d="1.2" data-r0="0" data-r1="{hh*30}" x1="150" y1="150" x2="150" y2="80" stroke="#1a2b4a" stroke-width="9" stroke-linecap="round"/>'
         + f'<line class="rot" data-a="{a:.3f}" data-d="1.2" data-r0="0" data-r1="{hh*360}" x1="150" y1="150" x2="150" y2="45" stroke="#c23b5a" stroke-width="5" stroke-linecap="round"/>'
         + '<circle cx="150" cy="150" r="9" fill="#1a2b4a"/></svg>')
    return el("div", a, b, "gfx", inner=s + f'<div class="gtag pop" data-a="{a+1.1:.3f}">{hh:02d}:00</div>')

def g_stats(a, b):
    it = [("22+", "NĂM"), ("18+", "ĐIỂM ĐẾN"), ("34", "KHÁCH SẠN & KHU NGHỈ DƯỠNG"), ("9", "KHU VUI CHƠI"), ("6", "SÂN GOLF"), ("4", "CÔNG VIÊN CHỦ ĐỀ")]
    return g_grid(a, b, it, cols=2, sub="VINPEARL · HỆ THỐNG TOÀN QUỐC").replace('class="grid', 'class="grid st')

def g_logo(a, b):
    return el("div", a, b, "gfx", inner=f'<div class="logo pop" data-a="{a:.3f}"><small>[ LOGO CHÈN SAU ]</small><b>VINPEARL</b><i>RESORT &amp; SPA HA LONG</i></div>')

def g_cta(a, b):
    bt = "".join(f'<div class="btn pop" data-a="{a+.5+.35*k:.3f}">{t}</div>' for k, t in enumerate(["👨‍👩‍👧 GIA ĐÌNH", "💑 NGƯỜI YÊU", "🏢 CẢ CÔNG TY"]))
    return el("div", a, b, "gfx", inner=f'<div class="ctaq">BẠN SẼ ĐI CÙNG AI?</div>{bt}<div class="ctas pop" data-a="{a+1.8:.3f}">Bình luận cho mình biết nhé 👇</div>')

# 5 màu riêng cho 5 lớp: dùng ở lưới cảnh 16, thẻ chuyển lớp và nhãn hồi trong suốt lớp đó
LCOL = ["#1e88e5", "#f29f05", "#00a896", "#e8505b", "#8e5cf0"]
def lop(txt):
    m = re.search(r"LỚP (\d)", txt or ""); return LCOL[int(m.group(1)) - 1] if m else None
LAYERS5 = [("1", "VỊ TRÍ"), ("2", "CĂN PHÒNG"), ("3", "MẶT NƯỚC"), ("4", "ẨM THỰC"), ("5", "SỰ KIỆN & TIỆN ÍCH")]
ROOMS = [("DELUXE GARDEN", "117 phòng · 38 m²"), ("DELUXE OCEAN VIEW", "205 phòng · 38 m²"), ("DELUXE TERRACE", "20 phòng · 38 m²"),
         ("EXECUTIVE SUITE", "20 phòng · 72–76 m²"), ("FAMILY SUITE", "12 phòng · 76 m²"), ("PRESIDENT SUITE", "2 phòng · 350 m²")]

def graphic(i, a, b):
    if i == 3: return g_map_bay(a, b)
    if i == 6: return g_grid(a, b, [(f"LỚP {n}", t) for n, t in LAYERS5], cols=1)
    if i == 10: return g_points(a, b)
    if i == 11: return g_grid(a, b, [("?", "") for _ in range(6)], cols=2, sub="376 PHÒNG · 6 HẠNG")
    if i == 17: return g_grid(a, b, ROOMS, gold=5, cols=2)
    if i == 21: return g_clock(a, b, 6)
    if i == 27: return g_stats(a, b) if a < SCENE_START[27] + 0.01 else g_logo(a, b)
    if i == 29: return g_cta(a, b)
    return ""

def placeholder(no, kind, a, b, what, over):
    c = COL.get(kind, "#555")
    bg = el("div", a, b, "ph kb", f"--c:{c}", f'<div class="phbig">{ICON.get(kind,"")} {E(kind.upper())}</div>')
    card = (f'<div class="card" style="--c:{c}"><div class="ch"><span class="no">CẢNH {no}</span><span class="kd">{E(kind.upper())}</span>'
            f'<span class="du">{b-a:.1f}s</span></div><div class="what">{E(what)}</div>'
            + (f'<div class="over">CHỮ / ĐỒ HỌA: {E(over)}</div>' if over else "")
            + f'<div class="bar"><div class="fill prog" data-a="{a:.3f}" data-b="{b:.3f}"></div></div></div>')
    return bg + el("div", a, b, "cardw", inner=card)

# ---------- dựng trang ----------
body, sfx = [], []
SCENE_START = {it["idx"]: it["start"] for it in TL["timeline"] if it["kind"] == "scene"}
T = TL["total"]; shot_no = 0; hoi = ""
bounds = []  # (a, b, nhãn hồi) để vẽ nhãn
for it in TL["timeline"]:
    a0, d = it["start"], it["dur"]
    if it["kind"] == "beat":
        c = lop(it["chu"])
        body.append(el("div", a0, a0 + d, "beat", style=f"background:radial-gradient(90% 60% at 50% 50%,{c},#0c2340)" if c else "", inner=f'<div class="bt slam" data-a="{a0+.05:.3f}">{E(it["chu"])}</div>'))
        sfx.append(["whoosh", round(a0, 3)])
        continue
    i = it["idx"]; sc = S[i]
    if sc.get("hoi"): hoi = sc["hoi"]
    bounds.append((a0, a0 + d, hoi))
    t = a0
    for (kind, what, over), sd in zip(sc["shots"], it["shot_durs"]):
        shot_no += 1; b = min(t + sd, a0 + d)
        if kind == "Đồ họa":
            body.append(el("div", t, b, "gbg"))
            body.append(graphic(i, t, b))
            body.append(el("div", t, b, "gno", inner=f'CẢNH {shot_no} · ĐỒ HỌA (dựng sẵn) · {b-t:.1f}s'))
        else:
            body.append(placeholder(shot_no, kind, t, b, what, over))
        t = b
    # chữ lớn của cảnh (cảnh CTA và cảnh lưới đã có chữ trong đồ họa)
    if i not in (6, 29):
        big = num_html(sc["chu"])
        body.append(el("div", a0, a0 + d, "big slam" + (" sm" if len(sc["chu"]) > 22 else ""), extra=f'data-s="{a0:.3f}"', inner=big))
        if re.match(r"^[\d.]", sc["chu"]): sfx.append(["tick", round(a0, 3)])
    body.append(captions(sc["vo"], [tuple(x) for x in it["segs"]], it["vo_start"], a0 + d))

for a, b, h in bounds:
    c = lop(h)
    body.append(el("div", a, b, "hoi", style=f"background:{c};border-color:#fff" if c else "", inner=E(h)))

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@500;700;800;900&display=block');
*{box-sizing:border-box;margin:0;padding:0}
body{width:540px;height:960px;overflow:hidden;background:#0a1420;font-family:'Be Vietnam Pro',sans-serif;color:#fff;position:relative}
.seg{position:absolute;display:none}
.ph{inset:0;background:radial-gradient(120% 80% at 50% 35%,color-mix(in srgb,var(--c) 70%,#fff 0%),color-mix(in srgb,var(--c) 35%,#05070c) 75%);}
.ph::after{content:"";position:absolute;inset:0;background:repeating-linear-gradient(135deg,rgba(255,255,255,.05) 0 14px,transparent 14px 28px)}
.phbig{position:absolute;left:0;right:0;top:600px;text-align:center;font-size:44px;font-weight:900;letter-spacing:4px;opacity:.16}
.gbg{inset:0;background:radial-gradient(110% 70% at 50% 40%,#173b63,#060d18 80%)}
.gfx{left:0;right:0;top:250px;height:430px;align-items:center;justify-content:center;flex-direction:column;gap:12px}
.gno{left:0;right:0;top:692px;text-align:center;font-size:12px;font-weight:700;color:#ffb3c3;letter-spacing:1px}
.gtag{font-size:34px;font-weight:900;color:#ffd34d;text-shadow:0 3px 0 #000;letter-spacing:2px}
.gfx>svg{width:440px;height:auto}
.grid{display:grid;gap:10px;width:470px}.grid.c2{grid-template-columns:1fr 1fr}.grid.c1{grid-template-columns:1fr}
.tile{background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.35);border-radius:14px;padding:12px 14px;min-height:62px;display:flex;flex-direction:column;justify-content:center}
.tile b{font-size:20px;font-weight:900}.tile i{font-style:normal;font-size:15px;color:#cfe3ff;font-weight:600}
.grid.c1{gap:12px;width:440px}.grid.c1 .tile{flex-direction:row;justify-content:flex-start;gap:0;align-items:center;min-height:58px;padding:0;overflow:hidden;border:none;background:color-mix(in srgb,var(--lc) 30%,#0a1420);box-shadow:0 4px 0 color-mix(in srgb,var(--lc) 55%,#000)}
.grid.c1 .tile b{flex:0 0 112px;align-self:stretch;display:flex;align-items:center;justify-content:center;background:var(--lc);color:#fff;font-size:21px;text-shadow:0 2px 0 rgba(0,0,0,.25)}
.grid.c1 .tile i{flex:1;text-align:left;padding-left:20px;font-size:22px;color:#fff;font-weight:800}
.tile.gold{background:linear-gradient(135deg,#b8862b,#ffd86b);border-color:#fff3c4;color:#3a2600}.tile.gold i{color:#4a3300}
.grid.st .tile b{font-size:36px;color:#ffd34d;line-height:1}.grid.st .tile{min-height:84px}
.gsub{font-size:15px;font-weight:800;letter-spacing:2px;color:#9fc4ff}
.logo{display:flex;flex-direction:column;align-items:center;border:3px solid #ffd34d;border-radius:20px;padding:24px 36px}
.logo small{font-size:13px;color:#ffb3c3;font-weight:700;letter-spacing:2px}.logo b{font-size:58px;font-weight:900;letter-spacing:6px;color:#ffd34d}.logo i{font-style:normal;font-size:20px;letter-spacing:4px;font-weight:700}
.ctaq{font-size:38px;font-weight:900;color:#ffd34d;text-shadow:0 3px 0 #000;margin-bottom:8px}
.btn{width:330px;text-align:center;font-size:25px;font-weight:900;background:#fff;color:#0c2340;border-radius:40px;padding:12px 0;box-shadow:0 5px 0 #c23b5a}
.ctas{font-size:18px;font-weight:700;margin-top:6px}
.cardw{left:26px;right:26px;top:300px}
.card{background:rgba(5,10,20,.72);border:2px solid var(--c);border-radius:16px;padding:14px 16px;backdrop-filter:blur(2px)}
.ch{display:flex;gap:8px;align-items:center;font-size:14px;font-weight:900;letter-spacing:1px}
.no{background:#fff;color:#0a1420;padding:3px 8px;border-radius:6px}.kd{background:var(--c);padding:3px 8px;border-radius:6px}.du{margin-left:auto;color:#ffd34d;font-size:20px}
.what{font-size:20px;font-weight:700;line-height:1.35;margin-top:10px}
.over{font-size:14px;font-weight:700;color:#ffd34d;margin-top:8px}
.bar{height:6px;background:rgba(255,255,255,.2);border-radius:3px;margin-top:12px;overflow:hidden}.fill{position:static;display:block;height:100%;background:var(--c);width:0}
.big{left:20px;right:20px;top:120px;height:150px;align-items:center;justify-content:center;text-align:center;font-size:58px;line-height:1.08;font-weight:900;color:#fff;text-shadow:0 4px 0 #0a1420,0 0 24px rgba(0,0,0,.6);letter-spacing:1px}
.big.sm{font-size:38px}.big .cnt{color:#ffd34d}
.hoi{left:20px;top:58px;font-size:13px;font-weight:800;letter-spacing:1.5px;background:rgba(0,0,0,.45);padding:4px 10px;border-radius:20px;border:1px solid rgba(255,255,255,.3)}
.cap{left:16px;right:16px;top:716px;height:96px;align-items:center;justify-content:center;flex-wrap:wrap;gap:2px 8px;text-align:center}
.w{font-size:27px;font-weight:800;color:rgba(255,255,255,.55);text-shadow:0 2px 0 #000,0 0 8px #000}.w.on{color:#fff}.w.k.on{color:#ffd34d}
.beat{inset:0;background:#0c2340;align-items:center;justify-content:center}
.bt{position:static;display:block;font-size:46px;font-weight:900;text-align:center;padding:0 30px;color:#ffd34d;line-height:1.15;text-shadow:0 4px 0 #000}
#hd{position:absolute;left:0;right:0;top:0;height:44px;display:flex;align-items:center;justify-content:space-between;padding:0 16px;background:rgba(0,0,0,.55);font-size:12px;font-weight:800;letter-spacing:1.2px;z-index:9}
#hd b{color:#ffd34d}#tc{font-variant-numeric:tabular-nums;color:#ff9fb4}
#pb{position:absolute;left:0;bottom:0;height:5px;background:#ffd34d;z-index:9;width:0}
"""

JS = """
const fmt=v=>String(Math.round(v)).replace(/\\B(?=(\\d{3})+(?!\\d))/g,'.');
const ease=x=>1-Math.pow(1-Math.min(Math.max(x,0),1),3);
const T=%TOTAL%;
const segs=[...document.querySelectorAll('.seg')];
const disp=e=>e.classList.contains('gfx')||e.classList.contains('cap')||e.classList.contains('big')||e.classList.contains('beat')?'flex':'block';
window.tick=function(t){
  for(const e of segs){const on=t>=+e.dataset.a&&t<+e.dataset.b; e.style.display=on?disp(e):'none'; if(!on)continue;
    const p=t-e.dataset.a, L=e.dataset.b-e.dataset.a;
    if(e.classList.contains('kb')) e.style.transform=`scale(${1+0.06*p/L})`;
    if(e.classList.contains('slam')){const k=ease(p/0.22); e.style.transform=`scale(${1.35-0.35*k})`; e.style.opacity=Math.min(1,p/0.12);}
    e.querySelectorAll('.cnt').forEach(c=>{c.textContent=fmt(c.dataset.to*ease(p/1.1));});
    e.querySelectorAll('.prog').forEach(f=>{f.style.width=(100*Math.min(1,p/L))+'%';});
    e.querySelectorAll('.pop').forEach(q=>{const d=t-q.dataset.a; q.style.opacity=d<0?0:Math.min(1,d/0.15); q.style.transform=`scale(${d<0?.6:1.2-0.2*ease(d/0.25)})`; q.style.transformOrigin='center'; q.style.transformBox='fill-box';});
    e.querySelectorAll('.drop').forEach(q=>{const d=t-q.dataset.a; q.style.opacity=d<0?0:1; q.style.transform=`translateY(${d<0?-200:-200*(1-ease(d/0.35))}px)`;});
    e.querySelectorAll('.rot').forEach(q=>{const d=(t-q.dataset.a)/q.dataset.d; const r=+q.dataset.r0+(q.dataset.r1-q.dataset.r0)*ease(d); q.setAttribute('transform',`rotate(${r} 150 150)`);});
    e.querySelectorAll('.w').forEach(w=>w.classList.toggle('on',t>=+w.dataset.w));
  }
  const s=Math.floor(t); document.getElementById('tc').textContent=`${Math.floor(s/60)}:${String(s%60).padStart(2,'0')} / 2:59`;
  document.getElementById('pb').style.width=(100*t/T)+'%';
};
"""

page = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><style>{CSS}</style></head><body>'
        + "".join(body)
        + '<div id="hd"><span><b>VINPEARL</b> RESORT &amp; SPA HẠ LONG</span><span>BẢN DỰNG THÔ · <span id="tc">0:00</span></span></div><div id="pb"></div>'
        + f'<script>{JS.replace("%TOTAL%", str(T))}</script></body></html>')
open(f"{HERE}/out/video.html", "w").write(page)
json.dump({"total": T, "sfx": sfx}, open(f"{HERE}/out/sfx.json", "w"))
print("cảnh quay/đồ họa:", shot_no, "· tổng", T, "s · sfx", len(sfx))
