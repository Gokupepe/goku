#!/usr/bin/env python3
"""Video giải thích luật cầu lông 3x15 (tiếng Việt, 1080x1920 cho TikTok).

- Giọng đọc edge-tts, có mốc thời gian từng từ.
- Đồ hoạ HyperFrames: phần tử có data-word="x" hiện đúng lúc từ x được đọc.
- Phụ đề karaoke trong vùng an toàn TikTok, nhạc nền nhịp nhẹ + SFX tự tạo bằng ffmpeg.

Chạy: python3 build.py && cd hf && hyperframes render -o ../out.mp4
"""
import asyncio, html, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

D = Path(__file__).resolve().parent
HF, CACHE = D / "hf", D / "cache"
FPS, SR = 30, 48000
BPM = 112


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAIL {' '.join(map(str, cmd[:8]))}\n{r.stderr[-2000:]}")
    return r.stdout


def norm(w):
    return re.sub(r"[^\wÀ-ỹ]", "", w.lower())


def tts(text, cfg, out):
    js = out.with_suffix(".json")
    if out.exists() and js.exists():
        return json.loads(js.read_text())
    import edge_tts

    async def go():
        c = edge_tts.Communicate(text, cfg["voice"], rate=cfg["rate"], pitch=cfg.get("pitch", "+0Hz"),
                                 boundary="WordBoundary", proxy=os.environ.get("HTTPS_PROXY"))
        words = []
        with open(out, "wb") as f:
            async for ch in c.stream():
                if ch["type"] == "audio":
                    f.write(ch["data"])
                elif ch["type"] == "WordBoundary":
                    s = ch["offset"] / 1e7
                    words.append([ch["text"], s, s + ch["duration"] / 1e7])
        return words
    for attempt in range(6):
        try:
            words = asyncio.run(go())
            break
        except Exception as e:
            print("tts retry", attempt, e)
            time.sleep(3 * (attempt + 1))
    else:
        sys.exit("TTS failed: " + text)
    js.write_text(json.dumps(words, ensure_ascii=False))
    return words


SFX = {
    "whoosh": "anoisesrc=d=0.5:c=pink:a=0.9,highpass=f=400,lowpass=f=6000,afade=t=in:d=0.3:curve=exp,afade=t=out:st=0.3:d=0.2,volume=0.45",
    "pop": "aevalsrc='0.5*sin(2*PI*(500+1800*exp(-t*35))*t)*exp(-t*28)':d=0.18:s=48000",
    "tick": "aevalsrc='0.4*sin(2*PI*2400*t)*exp(-t*60)':d=0.08:s=48000",
    "strike": "anoisesrc=d=0.22:c=white:a=0.6,bandpass=f=2500:width_type=o:w=1.5,afade=t=out:st=0.05:d=0.17,volume=0.5",
    "ding": "aevalsrc='0.3*(sin(2*PI*1568*t)+0.6*sin(2*PI*2093*t))*exp(-t*3.5)':d=1.2:s=48000",
    "kick": "aevalsrc='0.9*sin(2*PI*(50+110*exp(-t*30))*t)*exp(-t*12)':d=0.3:s=48000",
    "hat": "anoisesrc=d=0.05:c=white:a=0.5,highpass=f=7000,afade=t=out:d=0.05",
}


def make_sfx():
    for k, f in SFX.items():
        p = CACHE / f"sfx_{k}.wav"
        if not p.exists():
            run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f, "-ac", "2", "-ar", SR, p])


def make_bgm(total):
    """Nhịp nền tối giản: kick mỗi phách, hi-hat nửa phách, pad trầm."""
    out = CACHE / f"bgm_{total:.2f}.wav"
    if out.exists():
        return out
    beat = 60 / BPM
    bar = CACHE / "beat.wav"
    # kick mỗi phách (mạnh ở phách 1-3), hi-hat nửa phách: viết thẳng bằng biểu thức
    k = f"if(lt(mod(t,{2*beat:.5f}),{beat:.5f}),0.9,0.45)*sin(2*PI*(50+110*exp(-mod(t,{beat:.5f})*30))*mod(t,{beat:.5f}))*exp(-mod(t,{beat:.5f})*12)"
    h = f"0.18*(random(0)*2-1)*exp(-mod(t+{beat/2:.5f},{beat:.5f})*90)"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{k}+{h}':d={total+1:.2f}:s=48000",
         "-af", "highpass=f=35", "-ac", 2, bar])
    pad = CACHE / "pad.wav"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
         f"aevalsrc='0.06*(sin(2*PI*110*t)+0.7*sin(2*PI*164.8*t)+0.5*sin(2*PI*220*t))*(0.75+0.25*sin(2*PI*t/{8*beat:.4f}))':d={total+1}:s=48000",
         "-ac", 2, pad])
    run(["ffmpeg", "-v", "error", "-y", "-i", bar, "-i", pad, "-filter_complex",
         f"[0]atrim=0:{total}[l];[1]atrim=0:{total}[p];[l][p]amix=inputs=2:normalize=0,lowpass=f=9000,"
         f"afade=t=in:d=0.5,afade=t=out:st={max(total-1.5, 0)}:d=1.5", "-ar", SR, "-ac", 2, out])
    return out


def resolve_words(fragment, words, base):
    """Gán thời điểm cho từng phần tử data-word theo thứ tự đọc. Trả về (html, [(id, anim, t)])."""
    events = []
    counter = [0]

    def sub(m):
        attrs = m.group(1)
        w = re.search(r"data-word='([^']+)'", attrs).group(1)
        a = re.search(r"data-anim='([^']+)'", attrs)
        anim = a.group(1) if a else "fade"
        w, _, nth = w.partition("#")  # "8#2" = lần đọc thứ 2 của từ "8"
        hits = [i for i in range(len(words)) if norm(w) in [norm(x) for x in words[i][0].split()]]
        if not hits:
            print(f"  ! từ '{w}' không khớp lời đọc, dùng từ đầu câu")
            hits = [0]
        idx = hits[min(int(nth or 1), len(hits)) - 1]
        t = base + words[idx][1]
        counter[0] += 1
        eid = f"w{base:.2f}_{counter[0]}".replace(".", "_")
        events.append((eid, anim, round(t, 3)))
        return f"<{m.group(0)[1:].split(' ',1)[0]} id='{eid}' {attrs}"
    # gắn id cho mọi thẻ có data-word
    out = re.sub(r"<[a-zA-Z]+ ((?:[^<>])*data-word='[^']+'(?:[^<>])*)", sub, fragment)
    return out, events


def chunk_words(words, max_words=6, max_gap=0.45):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w[1] - cur[-1][2] > max_gap or re.search(r"[.,:?!]$", cur[-1][0])):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        if len(cur) == 1 and chunks and len(chunks[-1]) < max_words + 2:
            chunks[-1].extend(cur)  # không để 1 chữ lẻ đứng riêng
        else:
            chunks.append(cur)
    return chunks


def main():
    cfg = json.loads((D / "script.json").read_text())
    CACHE.mkdir(exist_ok=True)
    HF.mkdir(exist_ok=True)
    shutil.copytree(D / "fonts", HF / "assets" / "fonts", dirs_exist_ok=True)
    make_sfx()

    t, scenes = 0.0, []
    for s in cfg["scenes"]:
        import hashlib
        key = hashlib.md5(f"{cfg['voice']}|{cfg['rate']}|{cfg.get('pitch')}|{s['vo']}".encode()).hexdigest()[:10]
        mp3 = CACHE / f"vo_{s['id']}_{key}.mp3"
        words = tts(s["vo"], cfg, mp3)
        dur = round((words[-1][2] + 0.3 + s.get("tail", 0)) * FPS) / FPS
        scenes.append(dict(s, start=round(t, 4), dur=dur, words=words, mp3=mp3))
        t += dur
    total = round(t, 4)

    # ---- âm thanh ----
    inputs, filt, labels = [], [], []

    def add(path, at, vol):
        k = len(labels)
        inputs.extend(["-i", path])
        ms = int(max(at, 0) * 1000)
        filt.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{k}]")
        labels.append(f"[a{k}]")

    body, anim, caps = [], [], []
    for i, s in enumerate(scenes):
        add(s["mp3"], s["start"], 1.0)
        if i:
            add(CACHE / "sfx_whoosh.wav", s["start"] - 0.25, 0.7)
        frag, events = resolve_words(s["html"], s["words"], s["start"])
        for eid, a, et in events:
            if a in ("pop", "check"):
                add(CACHE / "sfx_pop.wav", et, 0.45)
            elif a == "strike":
                add(CACHE / "sfx_strike.wav", et, 0.6)
        if s["id"] == "outro":
            add(CACHE / "sfx_ding.wav", s["start"] + s["dur"] - 1.6, 0.6)
        st, du = s["start"], s["dur"]
        label = ""
        if s.get("title"):
            label = (f"<div class='head'><div class='kicker'>{html.escape(s['label'])}</div>"
                     f"<div class='title'>{s['title']}</div></div>")
        elif s["label"]:
            label = f"<div class='label'>{html.escape(s['label'])}</div>"
        if s.get("wipe"):
            body.append(f"<div id='wp{i}' class='wipe clip' data-start='{max(st-0.3,0):.3f}' data-duration='0.6'><div class='wpanel'></div><div class='wpanel w2'></div></div>")
            anim.append(f"tl.fromTo('#wp{i} .wpanel',{{x:-1700}},{{x:1700,duration:0.6,stagger:0.06,ease:'power2.inOut'}},{max(st-0.3,0):.3f});")
        body.append(f"<div id='sc{i}' class='scene clip' data-start='{st}' data-duration='{du}'>{label}{frag}</div>")
        anim.append(f"tl.fromTo('#sc{i} .center',{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.25,ease:'power3.out'}},{st});")
        if s.get("title"):
            anim.append(f"tl.fromTo('#sc{i} .kicker',{{y:-20,opacity:0}},{{y:0,opacity:1,duration:0.22}},{st});")
            anim.append(f"tl.fromTo('#sc{i} .title',{{scale:0.85,opacity:0}},{{scale:1,opacity:1,duration:0.28,ease:'back.out(2)'}},{st+0.05});")
        elif s["label"]:
            anim.append(f"tl.fromTo('#sc{i} .label',{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:'power3.out'}},{st});")
        for eid, a, et in events:
            sel = f"'#{eid}'"
            if a == "pop":
                anim.append(f"tl.fromTo({sel},{{scale:0.5,opacity:0}},{{scale:1,opacity:1,duration:0.28,ease:'back.out(2.2)'}},{et});")
            elif a == "fade":
                anim.append(f"tl.fromTo({sel},{{y:26,opacity:0}},{{y:0,opacity:1,duration:0.22,ease:'power2.out'}},{et});")
            elif a == "strike":
                anim.append(f"tl.fromTo({sel},{{scaleX:0}},{{scaleX:1,duration:0.22,ease:'power2.out'}},{et});")
            elif a == "check":
                anim.append(f"tl.fromTo({sel},{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:'back.out(3)'}},{et});")
            elif a == "draw":
                anim.append(f"tl.fromTo({sel},{{strokeDashoffset:1300,opacity:1}},{{strokeDashoffset:0,duration:0.6,ease:'power2.inOut'}},{et});")
            elif a == "wipe":
                anim.append(f"tl.fromTo({sel},{{scaleX:0,opacity:1,transformOrigin:'left center'}},{{scaleX:1,duration:0.45,ease:'power2.out'}},{et});")
            elif a == "tint":
                anim.append(f"tl.fromTo({sel},{{color:'#f4f1ec'}},{{color:'#ff7a1a',duration:0.1}},{et});")
        # phụ đề karaoke
        for ci, ch in enumerate(chunk_words(s["words"])):
            c0 = st + ch[0][1]
            c1 = st + (s["words"][s["words"].index(ch[-1]) + 1][1] if ch[-1] is not s["words"][-1] else s["dur"] - 0.05)
            c1 = min(c1, st + s["dur"])
            cid = f"cap{i}_{ci}"
            spans = "".join(f"<span id='{cid}_{wi}'>{html.escape(w[0])}</span> " for wi, w in enumerate(ch))
            caps.append(f"<div id='{cid}' class='sub clip' data-start='{c0:.3f}' data-duration='{c1 - c0:.3f}'>{spans}</div>")
            for wi, w in enumerate(ch):
                anim.append(f"tl.fromTo('#{cid}_{wi}',{{color:'rgba(244,241,236,0.45)'}},{{color:'#ff7a1a',duration:0.05}},{st + w[1]:.3f});")
                anim.append(f"tl.to('#{cid}_{wi}',{{color:'#f4f1ec',duration:0.1}},{st + w[2]:.3f});")

    bgm = make_bgm(total)
    add(bgm, 0, 0.55)
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{total},"
                f"loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt),
         "-map", "[out]", "-ar", SR, "-ac", 2, HF / "mix.wav"])

    (HF / "index.html").write_text(page(cfg, body, caps, anim, total), encoding="utf-8")
    (D / "timeline.json").write_text(json.dumps(
        [{"id": s["id"], "start": s["start"], "dur": s["dur"], "vo": s["vo"]} for s in scenes],
        ensure_ascii=False, indent=2))
    print(f"total {total:.2f}s")
    for s in scenes:
        print(f"{s['start']:6.2f} {s['dur']:5.2f}  {s['vo']}")


COURT = """<svg id='court' width='1080' height='1920' viewBox='0 0 1080 1920' fill='none' stroke='#2a3a3a' stroke-width='5'>
  <rect x='160' y='160' width='760' height='1600'/><line x1='210' y1='160' x2='210' y2='1760'/><line x1='870' y1='160' x2='870' y2='1760'/>
  <line x1='160' y1='960' x2='920' y2='960' stroke='#3a4d4d' stroke-width='9'/><line x1='160' y1='722' x2='920' y2='722'/><line x1='160' y1='1198' x2='920' y2='1198'/>
  <line x1='160' y1='250' x2='920' y2='250'/><line x1='160' y1='1670' x2='920' y2='1670'/><line x1='540' y1='160' x2='540' y2='722'/><line x1='540' y1='1198' x2='540' y2='1760'/></svg>"""


def page(cfg, body, caps, anim, total):
    ff = "\n".join(
        f'@font-face {{ font-family:"BC"; font-weight:{w}; src:url(assets/fonts/barlow-condensed-{sub}-{w}-normal.woff2) format("woff2"); unicode-range:{rng}; }}'
        for w in (500, 700, 800)
        for sub, rng in (("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB"),
                         ("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2122,U+2190-2193,U+2212")))
    return f"""<!doctype html>
<html lang="vi" data-resolution="portrait">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{ff}
:root {{ --ground:#0d1214; --ink:#f4f1ec; --muted:#a7a39c; --accent:#ff7a1a; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
#root {{ position:relative; width:1080px; height:1920px; font-family:"BC",sans-serif; color:var(--ink);
  background:radial-gradient(ellipse 80% 60% at 50% 42%, #16211f 0%, #0d1214 70%); }}
#root > .clip {{ position:absolute; }}
#court {{ position:absolute; inset:0; opacity:0.55; }}
#brand {{ position:absolute; top:120px; right:64px; font-weight:700; font-size:30px; letter-spacing:0.12em; color:var(--muted); }}
#brand b {{ color:var(--accent); }}
.scene {{ inset:0; }}
.label {{ position:absolute; top:190px; left:64px; font-weight:700; font-size:40px; letter-spacing:0.06em; color:var(--accent);
  border-left:8px solid var(--accent); padding-left:18px; }}
/* vùng nội dung: tránh 160px trên, 420px dưới, 150px phải (UI TikTok) */
.center {{ position:absolute; left:64px; right:150px; top:300px; height:1080px; display:flex; flex-direction:column;
  align-items:center; justify-content:center; gap:34px; text-align:center; }}
.accent {{ color:var(--accent); }}
.t-xl {{ font-weight:800; font-size:190px; line-height:0.95; }}
.t-lg {{ font-weight:800; font-size:112px; line-height:0.95; }}
.t-mid {{ font-weight:700; font-size:64px; line-height:1; }}
.t-sm {{ font-weight:500; font-size:48px; color:var(--muted); }}
.pill {{ background:var(--accent); color:#0d1214; font-weight:800; font-size:54px; padding:14px 40px; border-radius:999px; }}
.pill.ghost {{ background:transparent; color:var(--accent); border:5px solid var(--accent); }}
.num {{ font-weight:800; font-size:220px; line-height:0.85; color:var(--accent); }}
.games {{ display:flex; gap:28px; }}
.game {{ position:relative; width:230px; height:170px; border:5px solid var(--ink); border-radius:24px; display:flex; align-items:center;
  justify-content:center; font-weight:800; font-size:56px; }}
.game.dim {{ border-color:#4a5555; color:#6f7a7a; }}
.ck {{ position:absolute; right:-18px; top:-18px; width:62px; height:62px; border-radius:50%; background:var(--accent); }}
.ck::after {{ content:''; position:absolute; left:20px; top:12px; width:16px; height:30px; border:solid #0d1214; border-width:0 8px 8px 0; transform:rotate(45deg); }}
.ex .ck {{ position:relative; display:inline-block; right:auto; top:8px; width:52px; height:52px; margin-left:18px; }}
.ex .ck::after {{ left:16px; top:8px; width:14px; height:26px; border-width:0 7px 7px 0; }}
.swap {{ display:flex; align-items:center; gap:40px; font-weight:800; font-size:260px; line-height:1; }}
.swap.sm {{ font-size:150px; gap:30px; }}
.old {{ position:relative; color:#6f7a7a; }}
.arrow {{ font-size:0.5em; color:var(--muted); }}
.line {{ position:absolute; left:-6%; right:-6%; top:52%; height:14px; background:#e0493a; transform-origin:left center; border-radius:7px; }}
.score {{ font-weight:800; font-size:230px; line-height:1; }}
.score b {{ color:var(--accent); margin:0 14px; }}
.ex {{ font-weight:800; font-size:96px; line-height:1.15; }}
.q {{ font-weight:800; font-size:96px; line-height:1.15; }}
.q > div {{ position:relative; }}
.stamp {{ font-weight:800; font-size:110px; color:#e0493a; border:10px solid #e0493a; padding:4px 40px; border-radius:18px; transform:rotate(-6deg); }}
.chart .axis {{ stroke-dasharray:1300; }}
.head {{ position:absolute; top:230px; left:64px; right:150px; text-align:center; }}
.kicker {{ display:inline-block; font-weight:700; font-size:34px; letter-spacing:0.1em; color:#0d1214; background:var(--accent); padding:6px 22px; border-radius:8px; }}
.title {{ font-weight:800; font-size:110px; line-height:1; margin-top:16px; }}
.title em {{ font-style:normal; color:var(--accent); }}
.scene .head ~ .center {{ top:470px; height:900px; }}
.wipe {{ inset:0; overflow:hidden; z-index:50; }}
.wpanel {{ position:absolute; top:-300px; left:0; width:900px; height:2600px; background:var(--accent); transform:skewX(-18deg); }}
.wpanel.w2 {{ background:#f4f1ec; width:160px; margin-left:-180px; }}
.row {{ display:flex; gap:26px; justify-content:center; }}
.card {{ width:310px; padding:26px 18px; border:5px solid #3a4848; border-radius:26px; background:rgba(13,18,20,0.85); display:flex; flex-direction:column; align-items:center; gap:10px; }}
.card.wide {{ width:820px; flex-direction:row; justify-content:space-between; text-align:left; padding:24px 34px; }}
.card.on {{ border-color:var(--accent); }}
.card.off {{ opacity:0.55; }}
.card .big {{ font-weight:800; font-size:110px; line-height:0.9; }}
.card .h {{ font-weight:800; font-size:68px; line-height:1; }}
.card .s {{ font-weight:500; font-size:44px; color:var(--muted); line-height:1.15; }}
.card ul {{ list-style:none; font-weight:500; font-size:44px; color:var(--ink); text-align:left; line-height:1.35; }}
.card li::before {{ content:''; display:inline-block; width:14px; height:14px; border-radius:50%; background:var(--accent); margin-right:12px; vertical-align:middle; }}
.card li.bad::before {{ background:#e0493a; }}
.scale {{ width:820px; }}
.scale .bar {{ height:22px; border-radius:11px; background:linear-gradient(90deg,#e0493a,#ff7a1a 50%,#f4f1ec); }}
.scale .ends {{ display:flex; justify-content:space-between; font-weight:700; font-size:40px; color:var(--muted); margin-top:12px; }}
.tile {{ width:170px; height:190px; border-radius:24px; display:flex; align-items:center; justify-content:center; font-weight:800; font-size:110px; color:#0d1214; }}
.chip {{ display:inline-flex; align-items:center; gap:14px; border:4px solid var(--accent); border-radius:999px; padding:10px 28px; font-weight:700; font-size:44px; }}
.chip.cool {{ border-color:#9fd3e6; }}
.check {{ width:820px; border:5px solid var(--accent); border-radius:30px; padding:20px 40px; background:rgba(13,18,20,0.88); }}
.check .it {{ display:flex; justify-content:space-between; align-items:center; font-weight:700; font-size:50px; padding:16px 0; border-bottom:2px solid #2a3535; }}
.check .it:last-child {{ border-bottom:none; }}
.check .it span:first-child {{ color:var(--muted); font-weight:500; }}
.check .v {{ display:flex; align-items:center; gap:18px; }}
.check .ck {{ position:relative; right:auto; top:auto; display:inline-block; width:52px; height:52px; }}
.check .ck::after {{ left:16px; top:8px; width:14px; height:26px; border-width:0 7px 7px 0; }}
.tag {{ position:absolute; font-weight:800; font-size:60px; padding:8px 26px; border-radius:16px; background:#f4f1ec; color:#0d1214; }}
.tag.a {{ background:var(--accent); }}
.oct {{ display:flex; align-items:flex-end; gap:50px; }}
.oct div {{ display:flex; flex-direction:column; align-items:center; gap:14px; font-weight:800; font-size:52px; }}
.oct svg {{ display:block; }}
.knob {{ position:absolute; top:-17px; width:56px; height:56px; border-radius:50%; background:#f4f1ec; border:8px solid var(--accent); }}
.sub {{ left:64px; right:150px; top:1410px; text-align:center; font-weight:700; font-size:54px; line-height:1.15;
  text-shadow:0 3px 10px rgba(0,0,0,0.8); }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
  <audio id="mix" class="clip" src="mix.wav" data-start="0" data-duration="{total}"></audio>
  <div id="bgwrap" class="clip" data-start="0" data-duration="{total}" style="inset:0">{COURT}</div>
  <div id="brandwrap" class="clip" data-start="0" data-duration="{total}" style="inset:0"><div id="brand"><b>{html.escape(cfg.get("tag",""))}</b> · {html.escape(cfg["brand"])}</div></div>
  {chr(10).join(body)}
  {chr(10).join(caps)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
tl.fromTo('#court',{{scale:1.06}},{{scale:1,duration:{total},ease:'none'}},0);
{chr(10).join(anim)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
