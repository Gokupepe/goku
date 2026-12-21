"""Sợi chỉ đỏ · "Lần thứ 10" — cảnh SVG nét mực + hiệu ứng (caption-lon, katana, lap-lanh, light-leak, ken-burns, cta).
Áp dụng drama-skills: kể ngược (mở bằng kết cục), đếm lần 1→5→9→10, sợi chỉ có trạng thái (LÀNH/SỜN/MÒN/CĂNG/ĐỨT),
nhịp im lặng "diễn được thì đừng nói" (cảnh 3, 7), hồi tưởng tương phản XƯA/NAY, kết buông bỏ trong tử tế + móc tập sau.
Chạy: python3 scenes.py script.json out/vo_fast out/html"""
import json, os, random, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import CSS as BASE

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

from canh import scene  # cảnh v2: nhân vật màu, toàn thân (chars.py)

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
.sepia .frame svg.sc{filter:sepia(.35) saturate(1.05)}
.stamp{position:absolute;left:14px;top:12px;z-index:3;padding:4px 10px;border:2px solid #A0522D;color:#A0522D;font-weight:900;font-size:15px;letter-spacing:2px;border-radius:6px;transform:rotate(-6deg);background:rgba(246,239,230,.85)}
.rain{animation:rain linear infinite}@keyframes rain{from{transform:translate(0,0)}to{transform:translate(-14px,60px)}}
.darken{opacity:0;animation:darken .5s ease-out both}@keyframes darken{to{opacity:.62}}
.bolt{opacity:0;animation:bolt .5s linear both}@keyframes bolt{0%{opacity:0}10%{opacity:1}30%{opacity:.2}45%{opacity:1}100%{opacity:0}}
.flashw{opacity:0;animation:flashw .35s linear both}@keyframes flashw{0%{opacity:0}15%{opacity:.8}40%{opacity:.1}55%{opacity:.6}100%{opacity:0}}
.cloud{animation:cloud 12s linear both}@keyframes cloud{to{transform:translateX(-40px)}}
.popk{opacity:0;animation:popk .45s cubic-bezier(.3,1.7,.5,1) both}@keyframes popk{from{opacity:0;transform:scale(.2)}to{opacity:1;transform:scale(1)}}
.float0,.float1,.float2{animation:hf 3s ease-in-out infinite}.float1{animation-delay:-1s}.float2{animation-delay:-2s}
@keyframes hf{50%{transform:translateY(-8px)}}
.rainfade{animation:rainfade var(--d) linear both}@keyframes rainfade{60%{opacity:1}100%{opacity:.15}}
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
    if sc.get("badge"): extra += f'<div class="state"><i></i>{sc["badge"]}</div>'
    if sc.get("stamp"): extra += f'<div class="stamp">{sc["stamp"]}</div>'
    kat = ""
    if sc.get("katana"):
        ol, o, nl, n = sc["katana"]
        kat = ('<div class="kat"><div class="flash"></div>'
               f'<div class="half h1"><div class="kold"><span class="lb">{ol}</span>{o}</div></div>'
               f'<div class="half h2"><div class="kold"><span class="lb">{ol}</span>{o}</div></div>'
               f'<div class="blade"></div><div class="knew"><span class="lb">{nl}</span>{n}</div></div>')
    last = bool(sc.get("cta"))
    if last:
        q, btn, sm = sc["cta"]; ct = off + segs[-1][1] + 0.4
        bottom += (f'<div class="cta" style="--ct:{ct:.2f}s"><p>{q}</p>'
                   f'<div class="row">Comment <b>{btn}</b><span class="arrow">↓</span></div><div class="row sm">{sm}</div></div>')
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>{BASE}{CSS2}</style></head><body class="s{i}{' sepia' if sc.get('sepia') else ''}" style="--d:{dur}s">
<div class="bg"></div><div class="leak"></div>{dust}{sparks}
<div class="title"><h1>{sc["title"]}</h1><i></i></div>
<div class="frame">{extra}<svg class="sc" viewBox="0 0 400 400" font-family="Be Vietnam Pro">{defs}{scene(i, ctx)}</svg></div>
{kat}
{'' if last else '<div class="tag">#SợiChỉĐỏ</div><div class="wm">@kenhcuaban</div>'}
{bottom}
<div class="out"></div>
</body></html>'''

def vo_end(i, vodir):
    segs, _ = speech_segments(f"{vodir}/{i}.wav"); return lead(i) + segs[-1][1]

def durations(S, vodir):
    out = []
    for i, sc in enumerate(S):
        if sc["vo"]:
            _, d = speech_segments(f"{vodir}/{i}.wav")
            out.append(round(lead(i) + d + TAIL + (END_HOLD if sc.get("cta") else 0) + sc.get("hold", 0), 2))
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
    st = [sum(durs[:k]) for k in range(len(durs))]; ev = []
    for i, sc in enumerate(S):
        for kind, t, d in sc.get("sfx", []):
            t = vo_end(i, vodir) + 0.1 if t == "vo_end" else t
            ev.append([kind, st[i] + t, durs[i] - t if d == "all" else d])
    json.dump(ev, open(f"{outdir}/sfx.json", "w"))
