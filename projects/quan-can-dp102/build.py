#!/usr/bin/env python3
"""Dựng video affiliate quấn cán DP102 (1080x1920, ~30s) theo Lưới 9 ô.

Mỗi video = nhiều "beat" (một câu lời đọc). Mỗi beat chia thành 1-3 cảnh cắt 2-3 giây
(clip tự quay, B-roll Pixabay hoặc ảnh sản phẩm). Đồ hoạ HyperFrames: tiêu đề + từ khoá
hiện đúng lúc đọc, phụ đề karaoke, cảnh chê trắng đen + chữ neon, thẻ đánh giá, nút giỏ hàng.

Chạy: python3 build.py v1   ->  out/v1/hf  (rồi: cd out/v1/hf && hyperframes render -o ../../v1.mp4)
"""
import asyncio, hashlib, html, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

D = Path(__file__).resolve().parent
CACHE = D / "cache"
FPS, SR = 30, 48000
BPM = 120


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"FAIL {' '.join(map(str, cmd[:10]))}\n{r.stderr[-2500:]}")
    return r.stdout


def norm(w):
    return re.sub(r"[^\wÀ-ỹ]", "", w.lower())


def dur_of(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))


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
    "whoosh": "anoisesrc=d=0.45:c=pink:a=0.9,highpass=f=400,lowpass=f=7000,afade=t=in:d=0.25:curve=exp,afade=t=out:st=0.25:d=0.2,volume=0.5",
    "swish": "anoisesrc=d=0.18:c=white:a=0.5,highpass=f=2500,afade=t=in:d=0.08,afade=t=out:st=0.08:d=0.1,volume=0.35",
    "pop": "aevalsrc='0.55*sin(2*PI*(500+1800*exp(-t*35))*t)*exp(-t*28)':d=0.18:s=48000",
    "glitch": "aevalsrc='0.35*sgn(sin(2*PI*70*t))*exp(-t*7)+0.25*sin(2*PI*1400*t)*lt(mod(t,0.06),0.03)*exp(-t*8)':d=0.35:s=48000",
    "ding": "aevalsrc='0.35*(sin(2*PI*1568*t)+0.6*sin(2*PI*2093*t)+0.3*sin(2*PI*3136*t))*exp(-t*3.5)':d=1.3:s=48000",
    "hit": "aevalsrc='0.8*sin(2*PI*(55+120*exp(-t*25))*t)*exp(-t*9)':d=0.4:s=48000",
}


def make_sfx():
    for k, f in SFX.items():
        p = CACHE / f"sfx_{k}.wav"
        if not p.exists():
            run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f, "-ac", "2", "-ar", SR, p])


def make_bgm(total):
    out = CACHE / f"bgm_{BPM}_{total:.2f}.wav"
    if out.exists():
        return out
    b = 60 / BPM
    k = f"0.85*sin(2*PI*(50+110*exp(-mod(t,{b:.5f})*30))*mod(t,{b:.5f}))*exp(-mod(t,{b:.5f})*12)"
    h = f"0.16*(random(0)*2-1)*exp(-mod(t+{b/2:.5f},{b:.5f})*90)"
    cl = f"0.22*(random(1)*2-1)*exp(-mod(t+{b:.5f},{2*b:.5f})*40)*lt(mod(t+{b:.5f},{2*b:.5f}),0.2)"
    pad = (f"0.05*(sin(2*PI*110*t)+0.7*sin(2*PI*164.8*t)+0.5*sin(2*PI*220*t)+0.4*sin(2*PI*277.2*t))"
           f"*(0.75+0.25*sin(2*PI*t/{8*b:.4f}))")
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{k}+{h}+{cl}+{pad}':d={total+0.5:.2f}:s=48000",
         "-af", f"highpass=f=35,lowpass=f=9000,afade=t=in:d=0.3,afade=t=out:st={max(total-1.2,0):.2f}:d=1.2",
         "-ac", 2, out])
    return out


# ---------- nguồn hình ----------
def source(name):
    """Trả về (đường dẫn, loại): portrait | cover4k | fill | image."""
    if name.startswith("img:"):
        return D / "img" / f"{name[4:]}-image.jpg", "image"
    if name.startswith("pex:"):  # B-roll Pexels, đã cắt sẵn khung dọc 1080x1920
        return D / "broll" / f"pex_{name[4:]}_p.mp4", "portrait"
    if name.startswith("px:"):
        return D / "broll" / f"px_{name[3:]}.mp4", "fill"
    p = D / "proxy" / f"IMG_{name}.mp4"
    w, h = map(int, run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height", "-of", "csv=p=0", p]).split(","))
    if w > h:
        return D / "src" / f"IMG_{name}.mov", "cover4k"
    return p, "portrait"


def render_shot(sh, d, out):
    if out.exists():
        return
    path, kind = source(sh["src"])
    zin = sh.get("zoom", "in")
    n = max(int(d * FPS), 1)
    z = f"1+0.10*on/{n}" if zin == "in" else f"1.10-0.10*on/{n}"
    zp = f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
    look = ",hue=s=0,eq=contrast=1.18:brightness=-0.06" if sh.get("bw") else ",eq=saturation=1.12:contrast=1.04"
    if sh.get("vivid"):  # mở đầu tươi sáng
        look = ",eq=saturation=1.55:contrast=1.08:brightness=0.04:gamma=0.95,unsharp=5:5:0.6"
    inp = ["-ss", sh.get("in", 0), "-t", d + 0.5, "-i", path]
    if kind == "image":
        inp = ["-loop", "1", "-t", d + 0.5, "-i", path]
    slow = ""
    if kind != "image":
        avail = dur_of(path) - sh.get("in", 0) - 0.05
        if avail < d:
            slow = f"setpts={d/avail:.4f}*PTS,"
    if kind == "portrait":
        vf = f"{slow}scale=1620:2880:flags=lanczos,{zp}{look}"
    elif kind == "cover4k":
        vf = f"{slow}crop=ih*9/16:ih,scale=1620:2880:flags=lanczos,{zp}{look}"
    else:  # fill: nền mờ + khung giữa
        fgw = 1080 if kind == "fill" else 940
        off = -20 if kind == "fill" else 110
        vf = (f"{slow}fps={FPS},split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"gblur=sigma=40,eq=brightness=-0.18[bg];[b]scale={fgw}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+{off},"
              f"scale=1620:2880,{zp}{look}")
    run(["ffmpeg", "-v", "error", "-y", *inp, "-t", d, "-filter_complex" if "[" in vf else "-vf", vf,
         "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", FPS, out])


def resolve(word, words, base, nth=1):
    hits = [i for i, w in enumerate(words) if norm(word) in [norm(x) for x in w[0].split()]]
    if not hits:
        print(f"  ! từ '{word}' không có trong lời đọc")
        return base + words[0][1]
    return round(base + words[hits[min(nth, len(hits)) - 1]][1], 3)


def chunk_words(words, max_words=5, max_gap=0.45):
    chunks, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w[1] - cur[-1][2] > max_gap or re.search(r"[.,:?!]$", cur[-1][0])):
            chunks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        if len(cur) == 1 and chunks:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    return chunks


def main(vid):
    allcfg = json.loads((D / "videos.json").read_text())
    cfg = dict(allcfg["common"], **allcfg["videos"][vid])
    OUT = D / "out" / vid
    HF = OUT / "hf"
    CACHE.mkdir(exist_ok=True)
    HF.mkdir(parents=True, exist_ok=True)
    shutil.copytree(D / "fonts", HF / "assets" / "fonts", dirs_exist_ok=True)
    make_sfx()

    t, beats = 0.0, []
    for s in cfg["beats"]:
        key = hashlib.md5(f"{cfg['voice']}|{cfg['rate']}|{cfg.get('pitch')}|{s['vo']}".encode()).hexdigest()[:10]
        mp3 = CACHE / f"vo_{key}.mp3"
        words = tts(s["vo"], cfg, mp3)
        dur = round((words[-1][2] + 0.18 + s.get("tail", 0)) * FPS) / FPS
        beats.append(dict(s, start=round(t, 4), dur=dur, words=words, mp3=mp3))
        t += dur
    total = round(t, 4)

    # ---- nền: chia cảnh ----
    parts, cuts = [], []
    for bi, b in enumerate(beats):
        n = min(len(b["shots"]), max(1, round(b["dur"] / 2.4)))  # mỗi cảnh ~2-3 giây
        acc = 0.0
        for si, sh in enumerate(b["shots"][:n]):
            d = round(b["dur"] / n * FPS) / FPS if si < n - 1 else round((b["dur"] - acc) * FPS) / FPS
            sh = dict(sh, bw=sh.get("bw", b.get("mood") == "neg"), vivid=b.get("mood") == "pop")
            key = hashlib.md5(json.dumps([sh, d, "v2"], sort_keys=True).encode()).hexdigest()[:10]
            out = CACHE / f"shot_{key}.mp4"
            render_shot(sh, d, out)
            parts.append(out)
            cuts.append(round(b["start"] + acc, 3))
            acc += d
    lst = OUT / "bg.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", HF / "bg.mp4"])

    # ---- âm thanh ----
    inputs, filt, labels = [], [], []

    def add(path, at, vol):
        k = len(labels)
        inputs.extend(["-i", path])
        ms = int(max(at, 0) * 1000)
        filt.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{k}]")
        labels.append(f"[a{k}]")

    els, anim, caps = [], [], []
    for bi, b in enumerate(beats):
        st, du, mood = b["start"], b["dur"], b.get("mood", "color")
        add(b["mp3"], st, 1.0)
        kt = resolve(b["kw_at"], b["words"], st) if b.get("kw_at") else st + 0.1
        if bi:
            add(CACHE / ("sfx_glitch.wav" if mood == "neg" else "sfx_whoosh.wav"), st - (0 if mood == "neg" else 0.22), 0.8)
        add(CACHE / ("sfx_ding.wav" if mood == "cta" else "sfx_pop.wav"), kt, 0.6)
        bid = f"b{bi}"
        hk = min(kt, st + 0.7)  # từ khoá tiêu đề không vào trễ quá 0.7s
        # tiêu đề + từ khoá
        if b.get("kw"):
            a, _, c = b["kw"].partition("|")
            kwh = html.escape(a) + (f"<em>{html.escape(c)}</em>" if c else "")
            cls = {"neg": "head neg", "pop": "head pop"}.get(mood, "head")
            els.append(f"<div id='{bid}h' class='{cls} clip' data-start='{st}' data-duration='{du}'>"
                       f"<div class='lead'>{html.escape(b.get('lead',''))}</div><div class='kw'>{kwh}</div></div>")
            anim.append(f"tl.fromTo('#{bid}h .lead',{{y:-24,opacity:0}},{{y:0,opacity:1,duration:0.2,ease:'power3.out'}},{st});")
            if mood == "neg":
                anim.append(f"tl.fromTo('#{bid}h .kw',{{opacity:0,scale:1.12}},{{opacity:1,scale:1,duration:0.06,ease:'none'}},{hk});")
                anim.append(f"tl.to('#{bid}h .kw',{{opacity:0.35,duration:0.04,yoyo:true,repeat:3,ease:'none'}},{hk+0.08});")
            else:
                anim.append(f"tl.fromTo('#{bid}h .kw',{{scale:1.35,opacity:0}},{{scale:1,opacity:1,duration:0.18,ease:'back.out(2)'}},{hk});")
        if mood == "pop":
            els.append(f"<div id='{bid}burst' class='burst clip' data-start='{st}' data-duration='{min(du,1.6)}'>"
                       + "".join(f"<i style='--c:{c};--s:{z}px;left:{x}px;top:{y}px'></i>" for c, z, x, y in
                                 (("#ffd23f", 520, 300, 280), ("#ff7a1a", 380, 760, 420), ("#2ee6c5", 300, 120, 560), ("#ff4fa3", 260, 880, 200)))
                       + "</div>")
            anim.append(f"tl.fromTo('#{bid}burst i',{{scale:0,opacity:0.95}},{{scale:1.6,opacity:0,duration:0.9,stagger:0.08,ease:'power2.out'}},{st});")
            anim.append(f"tl.fromTo('#bg',{{scale:1.18}},{{scale:1,duration:0.5,ease:'power3.out',immediateRender:false}},{st});")
            add(CACHE / "sfx_hit.wav", st, 0.9)
            anim.append(f"tl.set('#shade',{{opacity:0.4}},{st});")
            anim.append(f"tl.fromTo('#shade',{{opacity:0.4}},{{opacity:1,duration:0.4,immediateRender:false}},{st+du-0.4:.3f});")
        if mood == "neg":
            anim.append(f"tl.fromTo('#bg',{{x:-14}},{{x:0,duration:0.18,ease:'rough({{strength:3,points:8}})'}},{st});")
        if bi and beats[bi - 1].get("mood") == "neg" and mood != "neg":
            els.append(f"<div id='fl{bi}' class='flash clip' data-start='{st}' data-duration='0.3'></div>")
            anim.append(f"tl.fromTo('#fl{bi}',{{opacity:0.95}},{{opacity:0,duration:0.3,ease:'power2.out'}},{st});")
        # thẻ đặc biệt
        if b.get("quote"):
            q = b["quote"]
            els.append(f"<div id='{bid}q' class='quote clip' data-start='{st}' data-duration='{du}'><div class='stars'>{'★'*5}</div>"
                       f"<div class='qt'>“{html.escape(q['text'])}”</div><div class='who'>{html.escape(q['who'])}</div></div>")
            anim.append(f"tl.fromTo('#{bid}q',{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:'back.out(1.6)'}},{kt});")
            anim.append(f"tl.fromTo('#{bid}q .stars',{{scale:0.3,opacity:0,transformOrigin:'left center'}},{{scale:1,opacity:1,duration:0.4,ease:'back.out(2)'}},{kt+0.1});")
        if b.get("scores"):
            rows = "".join(f"<div class='row' data-w='{html.escape(w)}'><span>{html.escape(n)}</span><div class='track'><i style='width:{v*10}%'></i></div><b>{v}/10</b></div>"
                           for n, v, w in b["scores"])
            els.append(f"<div id='{bid}s' class='scores clip' data-start='{st}' data-duration='{du}'><div class='st'>{html.escape(b.get('scores_title',''))}</div>{rows}</div>")
            anim.append(f"tl.fromTo('#{bid}s',{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.25}},{st+0.05});")
            for ri, (n, v, w) in enumerate(b["scores"]):
                rt = resolve(w, b["words"], st)
                anim.append(f"tl.fromTo('#{bid}s .row:nth-of-type({ri+2})',{{opacity:0.25}},{{opacity:1,duration:0.15}},{rt});")
                anim.append(f"tl.fromTo('#{bid}s .row:nth-of-type({ri+2}) i',{{scaleX:0}},{{scaleX:1,duration:0.4,ease:'power2.out'}},{rt});")
                add(CACHE / "sfx_pop.wav", rt, 0.45)
        if b.get("big"):
            els.append(f"<div id='{bid}g' class='big clip' data-start='{st}' data-duration='{du}'>{b['big']}</div>")
            anim.append(f"tl.fromTo('#{bid}g',{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:'back.out(2.2)'}},{kt});")
        if b.get("steps"):
            chips = "".join(f"<div class='chip'><b>{i+1}</b>{html.escape(txt)}</div>" for i, (txt, _) in enumerate(b["steps"]))
            els.append(f"<div id='{bid}p' class='steps clip' data-start='{st}' data-duration='{du}'>{chips}</div>")
            for i, (_, w) in enumerate(b["steps"]):
                rt = resolve(w, b["words"], st)
                anim.append(f"tl.fromTo('#{bid}p .chip:nth-child({i+1})',{{x:-120,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:'back.out(1.8)'}},{rt});")
                add(CACHE / "sfx_pop.wav", rt, 0.45)
        if mood == "cta":
            els.append(f"<div id='cta' class='clip' data-start='{st}' data-duration='{du}'><div class='btn'>"
                       "<svg width='64' height='64' viewBox='0 0 24 24' fill='none' stroke='#0d0f12' stroke-width='2.4' stroke-linecap='round' stroke-linejoin='round'><circle cx='9' cy='20' r='1.6'/><circle cx='18' cy='20' r='1.6'/><path d='M2 3h3l2.6 11.5a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L21 7H6.2'/></svg>"
                       "<span>THÊM VÀO GIỎ HÀNG</span></div>"
                       "<svg class='arrow' width='90' height='120' viewBox='0 0 90 120' fill='none' stroke='#ff7a1a' stroke-width='12' stroke-linecap='round' stroke-linejoin='round'><path d='M45 10 V100 M12 68 L45 102 L78 68'/></svg></div>")
            anim.append(f"tl.fromTo('#cta .btn',{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:'back.out(2)'}},{kt});")
            anim.append(f"tl.to('#cta .btn',{{scale:1.06,duration:0.22,yoyo:true,repeat:{max(int((st+du-kt-0.3)/0.44),1)},ease:'sine.inOut',immediateRender:false}},{kt+0.3});")
            anim.append(f"tl.fromTo('#cta .arrow',{{y:-20,opacity:0}},{{y:0,opacity:1,duration:0.2}},{kt+0.15});")
        # phụ đề karaoke
        for ci, ch in enumerate(chunk_words(b["words"])):
            c0 = st + ch[0][1]
            nxt = b["words"].index(ch[-1]) + 1
            c1 = st + (b["words"][nxt][1] if nxt < len(b["words"]) else du - 0.03)
            cid = f"c{bi}_{ci}"
            spans = "".join(f"<span id='{cid}_{wi}'>{html.escape(w[0])}</span> " for wi, w in enumerate(ch))
            caps.append(f"<div id='{cid}' class='sub clip' data-start='{c0:.3f}' data-duration='{min(c1, st+du) - c0:.3f}'>{spans}</div>")
            for wi, w in enumerate(ch):
                anim.append(f"tl.fromTo('#{cid}_{wi}',{{color:'#f4f1ec',scale:1}},{{color:'#ffd23f',scale:1.08,duration:0.06,immediateRender:false}},{st + w[1]:.3f});")
                anim.append(f"tl.fromTo('#{cid}_{wi}',{{color:'#ffd23f',scale:1.08}},{{color:'#f4f1ec',scale:1,duration:0.1,immediateRender:false}},{st + w[2]:.3f});")
    # punch-in ở mỗi điểm cắt
    for i, c in enumerate(cuts):
        if i:
            anim.append(f"tl.fromTo('#bg',{{scale:1.07}},{{scale:1,duration:0.3,ease:'power3.out',immediateRender:false}},{c});")
            add(CACHE / "sfx_swish.wav", c - 0.06, 0.5)

    add(make_bgm(total), 0, 0.42)
    filt.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11[out]")
    run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ar", SR, "-ac", 2, HF / "mix.wav"])

    (HF / "index.html").write_text(page(cfg, els, caps, anim, total), encoding="utf-8")
    (OUT / "timeline.json").write_text(json.dumps(
        [{"start": b["start"], "dur": b["dur"], "vo": b["vo"]} for b in beats], ensure_ascii=False, indent=2))
    print(f"{vid}: total {total:.2f}s, {len(parts)} cảnh")
    for b in beats:
        print(f"  {b['start']:6.2f} {b['dur']:5.2f} x{len(b['shots'])}  {b['vo']}")


def page(cfg, els, caps, anim, total):
    ff = "\n".join(
        f'@font-face {{ font-family:"BC"; font-weight:{w}; src:url(assets/fonts/barlow-condensed-{sub}-{w}-normal.woff2) format("woff2"); unicode-range:{rng}; }}'
        for w in (500, 700, 800)
        for sub, rng in (("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB"),
                         ("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2122,U+2212,U+2605")))
    return f"""<!doctype html>
<html lang="vi" data-resolution="portrait">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{ff}
:root {{ --ground:#0d0f12; --ink:#f4f1ec; --muted:#d6d1c9; --accent:#ff7a1a; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"BC",sans-serif; color:var(--ink); }}
#root > .clip {{ position:absolute; }}
#bg {{ inset:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 45%; }}
#shade {{ inset:0; background:linear-gradient(rgba(13,15,18,0.85) 0%, rgba(13,15,18,0.55) 14%, transparent 30%, transparent 62%, rgba(13,15,18,0.7) 76%, rgba(13,15,18,0.85) 100%); }}
#brand {{ left:64px; top:150px; display:flex; align-items:center; gap:14px; font-weight:800; font-size:30px; letter-spacing:0.1em; }}
#brand i {{ width:22px; height:22px; border-radius:50%; background:var(--accent); box-shadow:0 0 0 5px rgba(255,122,26,0.3); }}
.head {{ left:64px; right:150px; top:215px; }}
.head .lead {{ font-weight:600; font-size:48px; color:var(--muted); text-shadow:0 2px 10px rgba(0,0,0,0.7); }}
.head .kw {{ font-weight:800; font-size:128px; line-height:0.95; margin-top:6px; text-transform:uppercase; transform-origin:left center;
  text-shadow:0 4px 24px rgba(0,0,0,0.6); }}
.head .kw em {{ font-style:normal; color:var(--accent); }}
.head.pop .kw {{ display:inline; color:#0d0f12; background:#ffd23f; padding:2px 22px; line-height:1.18; box-decoration-break:clone;
  -webkit-box-decoration-break:clone; text-shadow:none; box-shadow:0 10px 30px rgba(0,0,0,0.35); }}
.head.pop .kw em {{ color:#d6340f; }}
.head.pop .lead {{ color:#fff; }}
.burst {{ inset:0; pointer-events:none; }}
.burst i {{ position:absolute; width:var(--s); height:var(--s); margin:calc(var(--s) / -2) 0 0 calc(var(--s) / -2); border-radius:50%;
  border:18px solid var(--c); }}
.head.neg .kw, .head.neg .kw em {{ color:#fff4ea; text-shadow:0 0 6px #fff, 0 0 18px #ff2e4d, 0 0 42px #ff2e4d, 0 0 90px #ff2e4d; }}
.flash {{ inset:0; background:#fff; }}
.sub {{ left:64px; right:150px; top:1390px; text-align:center; font-weight:800; font-size:62px; line-height:1.15; text-transform:uppercase;
  -webkit-text-stroke:2px rgba(0,0,0,0.6); text-shadow:0 4px 14px rgba(0,0,0,0.9); }}
.sub span {{ display:inline-block; }}
.quote {{ left:64px; right:150px; top:700px; background:rgba(13,15,18,0.9); border:4px solid var(--accent); border-radius:28px; padding:34px 40px; }}
.quote .stars {{ color:#ffd23f; font-size:58px; }}
.quote .qt {{ font-weight:700; font-size:62px; line-height:1.12; margin-top:14px; }}
.quote .who {{ font-weight:500; font-size:36px; color:var(--muted); margin-top:18px; }}
.scores {{ left:64px; right:150px; top:640px; background:rgba(13,15,18,0.9); border-radius:28px; padding:30px 40px; border:4px solid #2b3036; }}
.scores .st {{ font-weight:700; font-size:38px; color:var(--accent); letter-spacing:0.06em; margin-bottom:10px; }}
.scores .row {{ display:flex; align-items:center; gap:22px; font-weight:800; font-size:56px; padding:12px 0; }}
.scores .row span {{ width:250px; }}
.scores .track {{ flex:1; height:22px; border-radius:11px; background:#2b3036; overflow:hidden; }}
.scores .track i {{ display:block; height:100%; background:linear-gradient(90deg,#ff7a1a,#ffd23f); transform-origin:left center; }}
.big {{ left:64px; right:150px; top:720px; text-align:center; font-weight:800; font-size:230px; line-height:1; color:#ffd23f;
  text-shadow:0 6px 30px rgba(0,0,0,0.7); }}
.big small {{ display:block; font-size:58px; color:var(--ink); margin-top:10px; }}
.steps {{ left:64px; right:150px; top:760px; display:flex; flex-direction:column; gap:26px; }}
.chip {{ display:flex; align-items:center; gap:26px; background:rgba(13,15,18,0.88); border-left:12px solid var(--accent); border-radius:18px; padding:20px 30px;
  font-weight:800; font-size:64px; text-transform:uppercase; }}
.chip b {{ color:var(--accent); font-size:80px; }}
#cta {{ left:64px; top:1130px; width:860px; }}
#cta .btn {{ display:inline-flex; align-items:center; gap:22px; background:var(--accent); color:#0d0f12; padding:26px 44px; border-radius:999px;
  font-weight:800; font-size:62px; transform-origin:left center; box-shadow:0 10px 40px rgba(255,122,26,0.45); }}
#cta .arrow {{ display:block; margin:14px 0 0 60px; }}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
  <video id="bg" class="clip" src="bg.mp4" muted playsinline data-start="0" data-duration="{total}"></video>
  <audio id="mix" class="clip" src="mix.wav" data-start="0" data-duration="{total}"></audio>
  <div id="shade" class="clip" data-start="0" data-duration="{total}"></div>
  <div id="brand" class="clip" data-start="0" data-duration="{total}"><i></i>{html.escape(cfg['brand'])}</div>
  {chr(10).join(els)}
  {chr(10).join(caps)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(anim)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    for v in sys.argv[1:] or ["v1"]:
        main(v)
