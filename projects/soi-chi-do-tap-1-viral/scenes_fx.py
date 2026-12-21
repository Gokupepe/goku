"""v2: Hải Đăng VO + effects from video-effects skill (#3 caption-lon, #27 katana, #11 lap-lanh, #12 light-leak, #10 ken-burns, #25 cta)."""
import json, os, random, re, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scenes import scene, CSS as BASE

LEAD, TAIL = 0.15, 0.15
def lead(i): return 0.05 if i == 0 else LEAD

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
    words = text.split()
    total = sum(e - s for s, e in segs)
    w = [len(x) + 2 for x in words]  # rough weight per syllable-word
    tot = sum(w); out = []; acc = 0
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
        if len(cur) >= 5 or item[0][-1] in ",.?!:" or (len(cur) >= 3 and False):
            out.append(cur); cur = []
    if cur: out.append(cur)
    # merge one-word chunks into neighbour when short
    res = []
    for c in out:
        if res and len(c) == 1 and len(res[-1]) < 5: res[-1] += c
        else: res.append(c)
    return res

KEY = re.compile(r"chia|tay|xin|lỗi|thương|mòn|dừng|khóc|buồn|thật|thử|thấu|hiểu", re.I)

def captions(text, segs, off):
    cs = chunks(word_times(text, segs)); html = ""
    for n, c in enumerate(cs):
        t0 = c[0][1] + off
        t1 = (cs[n + 1][0][1] + off) if n + 1 < len(cs) else c[-1][2] + off + 0.5
        spans = ""
        for (wd, a, b) in c:
            key = " key" if KEY.search(wd) else ""
            spans += f'<span class="w{key}" style="animation-delay:{a+off:.2f}s;animation-duration:{max(b-a,0.15):.2f}s">{wd.strip(':,.?!')}</span> '
        html += f'<div class="cap" style="animation-delay:{t0:.2f}s;animation-duration:{t1-t0:.2f}s">{spans}</div>'
    return html

CSS2 = """
.s0 .title,.s0 .frame{animation:none!important}
.frame{animation-duration:.25s}@keyframes fin{from{opacity:.45;transform:scale(.985)}to{opacity:1;transform:none}}@keyframes rise{from{opacity:.4;transform:translateY(8px)}to{opacity:1;transform:none}}@keyframes fout{from{opacity:0}to{opacity:.35}}
.out{animation-duration:.2s;animation-delay:calc(var(--d) - .2s)}
.pop1{animation-delay:.6s}.pop2{animation-delay:2.1s}.pop3{animation-delay:3.6s}
.title{top:118px;height:76px}
.frame{top:212px}
.tag{top:684px}.wm{top:684px}
.caps{position:absolute;left:16px;right:16px;top:708px;height:56px}
.cap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;flex-wrap:wrap;gap:0 9px;opacity:0;
 animation-name:cap;animation-timing-function:linear;animation-fill-mode:none;
 font-size:34px;font-weight:800;color:#fff;text-align:center;line-height:1.1;
 text-shadow:0 2px 0 #000,0 0 3px #000,0 0 14px rgba(0,0,0,.8);-webkit-text-stroke:1.5px #111;paint-order:stroke fill}
@keyframes cap{0%{opacity:0;transform:translateY(8px) scale(.96)}10%{opacity:1;transform:none}96%{opacity:1}100%{opacity:0}}
.w{display:inline-block;transform-origin:50% 80%;animation-name:hl;animation-fill-mode:none;animation-timing-function:ease-out}
.w.key{color:#FF6B57}
@keyframes hl{0%{transform:scale(1)}25%{transform:scale(1.1);color:#FFD66B}75%{transform:scale(1.1);color:#FFD66B}100%{transform:scale(1)}}
.leak{position:absolute;width:620px;height:620px;border-radius:50%;left:-200px;top:120px;mix-blend-mode:screen;opacity:.28;
 background:radial-gradient(circle,#FFB36B 0%,rgba(255,140,80,.35) 35%,rgba(255,120,60,0) 70%);animation:leak 14s ease-in-out infinite alternate}
@keyframes leak{to{transform:translate(260px,180px) scale(1.25)}}
.spark{position:absolute;border-radius:50%;background:#FFF3D6;filter:drop-shadow(0 0 4px #FFD58A) drop-shadow(0 0 9px #FFB96B);animation:tw ease-in-out infinite}
@keyframes tw{0%,100%{opacity:0;transform:scale(.4)}50%{opacity:var(--o);transform:scale(1)}}
/* #27 katana */
.kat{position:absolute;left:40px;top:212px;width:460px;height:460px;border-radius:22px;overflow:hidden;
 background:rgba(18,16,22,.62);backdrop-filter:blur(5px);animation:katbg 5.2s linear both}
@keyframes katbg{0%{opacity:0}5%{opacity:1}88%{opacity:1}100%{opacity:0}}
.kold,.knew{position:absolute;left:0;right:0;top:176px;text-align:center;font-weight:900;font-size:46px;letter-spacing:0;white-space:nowrap}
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
.cta{position:absolute;left:30px;right:30px;top:694px;display:flex;flex-direction:column;align-items:center;gap:8px;opacity:0;animation:ctain .5s ease-out var(--ct) both}
@keyframes ctain{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
.cta p{margin:0;color:#F6EFE3;font-size:21px;font-weight:800}
.cta .row{display:flex;gap:8px;align-items:center;color:#E6DED1;font-size:16px;font-weight:700}
.cta b{border:2px solid #FF6B57;color:#FFE2A8;padding:3px 12px;border-radius:8px;font-size:19px;animation:kb2 1s ease-in-out infinite}
@keyframes kb2{50%{box-shadow:0 0 14px #FF4D6D;border-color:#FFD66B}}
.arrow{color:#FF6B57;font-size:20px;animation:ar 1s ease-in-out infinite}@keyframes ar{50%{transform:translateY(5px)}}
"""

def page(i, title, vo_text, wav, dur, off=LEAD):
    rnd = random.Random(i * 11 + 5)
    segs, _ = speech_segments(wav)
    sparks = "".join(
        f'<div class="spark" style="left:{rnd.uniform(10,530):.0f}px;top:{rnd.uniform(60,900):.0f}px;width:{(s:=rnd.uniform(2,4.5)):.1f}px;height:{s:.1f}px;'
        f'--o:{rnd.uniform(.4,.9):.2f};animation-duration:{rnd.uniform(2.2,4.5):.1f}s;animation-delay:-{rnd.uniform(0,4):.1f}s"></div>'
        for _ in range(26))
    dust = "".join(
        f'<div class="dust" style="left:{rnd.uniform(0,540):.0f}px;top:{rnd.uniform(120,960):.0f}px;width:{(s:=rnd.uniform(1.5,3)):.1f}px;height:{s:.1f}px;'
        f'--o:{rnd.uniform(.2,.5):.2f};--dx:{rnd.uniform(-30,30):.0f}px;animation-duration:{rnd.uniform(6,12):.1f}s;animation-delay:-{rnd.uniform(0,12):.1f}s"></div>'
        for _ in range(22))
    defs = ('<defs><radialGradient id="warm"><stop offset="0" stop-color="#F6C98A" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="#F6C98A" stop-opacity="0"/></radialGradient></defs>')
    extra = ""
    if i == 6:
        extra = ('<div class="kat"><div class="flash"></div>'
                 '<div class="half h1"><div class="kold"><span class="lb">CÁCH CŨ</span>“CHIA TAY ĐI”</div></div>'
                 '<div class="half h2"><div class="kold"><span class="lb">CÁCH CŨ</span>“CHIA TAY ĐI”</div></div>'
                 '<div class="blade"></div>'
                 '<div class="knew"><span class="lb">CÁCH MỚI</span>“EM ĐANG BUỒN”</div></div>')
    caps = captions(vo_text, segs, off)
    bottom = f'<div class="caps">{caps}</div>'
    if i == 7:
        ct = off + segs[-1][1] + 0.5
        bottom += (f'<div class="cta" style="--ct:{ct:.2f}s"><p>Bạn là người NÓI hay người NGHE?</p>'
                   '<div class="row">Comment <b>NÓI</b> hoặc <b>NGHE</b> + kể lần gần nhất <span class="arrow">↓</span></div></div>')
    return f'''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>{BASE}{CSS2}</style></head><body class="s{i}" style="--d:{dur}s">
<div class="bg"></div><div class="leak"></div>{dust}{sparks}
<div class="title"><h1>{title}</h1><i></i></div>
<div class="frame"><svg class="sc" viewBox="0 0 400 400" font-family="Be Vietnam Pro">{defs}{scene(i)}</svg></div>
{extra}
{'' if i == 7 else '<div class="tag">#SợiChỉĐỏ</div><div class="wm">@kenhcuaban</div>'}
{bottom}
<div class="out"></div>
</body></html>'''

if __name__ == "__main__":
    S = json.load(open(sys.argv[1])); vodir, outdir = sys.argv[2], sys.argv[3]
    durs = []
    for i, (t, v) in enumerate(S):
        _, d = speech_segments(f"{vodir}/{i}.wav")
        dur = round(lead(i) + d + TAIL + (2.8 if i == 7 else 0), 2)
        durs.append(dur)
        open(f"{outdir}/s{i}.html", "w").write(page(i, t, v, f"{vodir}/{i}.wav", dur, lead(i)))
    json.dump(durs, open(f"{outdir}/durs.json", "w")); print(durs, sum(durs))
