#!/usr/bin/env python3
"""Bộ dựng đợt 3: giọng VieNeu-TTS (Hải Đăng) + 3 phong cách edit khác nhau.

  kinetic : cắt nhanh ~1.8s, chữ nhảy từng từ giữa màn hình, nhãn dán nghiêng, nháy trắng,
            thanh tiến trình, băng chạy chữ CTA, màu rực, nhạc 128 BPM.
  split   : chia đôi màn hình CŨ/MỚI, khung tiêu đề cố định + chấm đếm 1/2/3, thẻ số 01-03,
            danh sách tích, phụ đề hộp trắng, chuyển cảnh trượt ngang, nhạc pluck 100 BPM.
  cinema  : khung điện ảnh 2 dải đen, màu ấm + hạt phim, hoà tan chậm, chữ gõ máy, phụ đề
            thường (không viết hoa), chương, bảng màu cuối, nhạc nền ambient.

Chạy: python3 build2.py v11 v12 v13  ->  out/vN/hf  (rồi hyperframes render)
"""
import hashlib, html, json, os, re, shutil, subprocess, sys
from pathlib import Path

from build import CACHE, D, FPS, SR, SFX, chunk_words, dur_of, make_sfx, norm, run, source

VIENEU = Path("/home/user/VieNeu-TTS")

STYLE = {
    "kinetic": dict(shot=1.8, gap=0.10, tempo=1.0, bpm=128, xf=None),
    "split": dict(shot=2.8, gap=0.22, tempo=1.0, bpm=100, xf=("slideleft", 0.32)),
    "cinema": dict(shot=3.0, gap=0.38, tempo=0.97, bpm=72, xf=("fade", 0.55)),
}

SFX2 = {
    "tick": "aevalsrc='0.6*sin(2*PI*2400*t)*exp(-t*90)+0.3*sin(2*PI*1200*t)*exp(-t*60)':d=0.08:s=48000",
    "slide": "anoisesrc=d=0.32:c=pink:a=0.6,bandpass=f=1800:w=1400,afade=t=in:d=0.16,afade=t=out:st=0.16:d=0.16,volume=0.45",
    "check": "aevalsrc='0.35*sin(2*PI*880*t)*exp(-t*14)*lt(t,0.09)+0.35*sin(2*PI*1320*(t-0.09))*exp(-(t-0.09)*10)*gte(t,0.09)':d=0.45:s=48000",
    "boom": "aevalsrc='0.9*sin(2*PI*(38+60*exp(-t*6))*t)*exp(-t*2.2)':d=1.8:s=48000",
    "shimmer": "aevalsrc='0.12*(sin(2*PI*1760*t)+sin(2*PI*2217*t)+sin(2*PI*2637*t))*(1-exp(-t*6))*exp(-t*1.6)':d=1.8:s=48000",
    "type": "anoisesrc=d=0.04:c=white:a=0.5,highpass=f=3000,afade=t=out:d=0.04,volume=0.4",
    "slash": "anoisesrc=d=0.3:c=white:a=0.9,highpass=f=1800,afade=t=in:d=0.05,afade=t=out:st=0.06:d=0.24,volume=0.8",
    "stamp": "aevalsrc='0.9*sin(2*PI*(70+200*exp(-t*40))*t)*exp(-t*14)':d=0.3:s=48000",
}


def sfx(name):
    p = CACHE / f"sfx_{name}.wav"
    if not p.exists():
        f = SFX.get(name) or SFX2[name]
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f, "-ac", "2", "-ar", SR, p])
    return p


# ---------------- giọng đọc ----------------
def voice_all(beats, voice, tempo):
    jobs, res = [], []
    for b in beats:
        key = hashlib.md5(f"vieneu|{voice}|{b['vo']}".encode()).hexdigest()[:10]
        raw = CACHE / f"vn_{key}.wav"
        res.append(raw)
        if not raw.exists():
            jobs.append({"text": b["vo"], "out": str(raw), "voice": voice})
    if jobs:
        jf = CACHE / "vn_jobs.json"
        jf.write_text(json.dumps(jobs, ensure_ascii=False))
        env = dict(os.environ, HF_HUB_DISABLE_XET="1")
        r = subprocess.run([VIENEU / ".venv/bin/python", D / "vieneu_tts.py", jf], env=env, capture_output=True, text=True)
        print(r.stdout)
        if r.returncode:
            sys.exit(r.stderr[-3000:])
    out = []
    for raw in res:
        words = json.loads(raw.with_suffix(".json").read_text())
        wav = raw.with_name(raw.stem + f"_t{tempo}.wav")
        if not wav.exists():
            run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={tempo}", "-ar", SR, wav])
        out.append((wav, [[w, s / tempo, e / tempo] for w, s, e in words]))
    return out


def find(word, words, base, nth=1):
    hits = [i for i, w in enumerate(words) if norm(word) == norm(w[0]) or norm(word) in norm(w[0])]
    if not hits:
        print(f"  ! từ '{word}' không có trong lời đọc")
        return base + words[0][1]
    return round(base + words[hits[min(nth, len(hits)) - 1]][1], 3)


# ---------------- hình ----------------
LOOK = {
    "kinetic": "eq=saturation=1.42:contrast=1.12:brightness=0.03:gamma=0.96,unsharp=5:5:0.6",
    "kinetic_neg": "hue=s=0.2,eq=contrast=1.25:brightness=0.02:gamma=1.1,colorchannelmixer=rr=1.15:gg=0.92:bb=0.92",
    "split": "eq=saturation=1.1:contrast=1.04:brightness=0.04,colorbalance=bs=0.04:bm=0.03:rs=-0.02",
    "split_neg": "eq=saturation=0.45:contrast=1.06:brightness=-0.01",
    "cinema": "eq=saturation=0.95:contrast=1.04:brightness=0.03:gamma=1.15,colorbalance=rs=0.08:gs=0.02:bs=-0.07:rm=0.05:bm=-0.05,"
              "vignette=PI/5,noise=alls=10:allf=t",
    "cinema_neg": "eq=saturation=0.6:contrast=1.05:brightness=0.02:gamma=1.15,colorbalance=rs=0.05:bs=-0.04,vignette=PI/3.8,noise=alls=12:allf=t",
}


def frame_filter(path, kind, w, h, d, sh):
    """Chuỗi filter đưa 1 nguồn về khung w x h."""
    slow = ""
    if kind != "image":
        avail = dur_of(path) - sh.get("in", 0) - 0.05
        if avail < d:
            slow = f"setpts={d/avail:.4f}*PTS,"
    if kind == "cover4k":
        slow += "crop=ih*9/16:ih," if h > w else ""
    if kind in ("fill", "image") and h > w * 1.2:
        fgw = 1080 if kind == "fill" else 940
        off = -20 if kind == "fill" else 110
        return (f"{slow}fps={FPS},split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
                f"gblur=sigma=40,eq=brightness=-0.18[bg];[b]scale={fgw}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+{off}")
    return f"{slow}fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}"


def render_shot(sh, d, look, zoom_amt, out):
    if out.exists():
        return
    n = max(int(d * FPS), 1)
    if "split" in sh:  # hai nguồn chồng trên/dưới
        inp, parts = [], []
        for i, s in enumerate(sh["split"]):
            path, kind = source(s["src"])
            if kind == "cover4k":
                path = D / "proxy" / f"IMG_{s['src']}.mp4"
            inp += (["-loop", "1", "-t", d + 0.5, "-i", path] if kind == "image" else ["-ss", s.get("in", 0), "-t", d + 0.5, "-i", path])
            ff = frame_filter(path, kind if kind != "cover4k" else "portrait", 1080, 956, d, s)
            parts.append(f"[{i}:v]{ff}[p{i}]")
        z = f"1+{zoom_amt}*on/{n}"
        fc = ";".join(parts) + (f";[p0]pad=1080:964:0:0:color=0x0d0f12[t];[t][p1]vstack,"
                                f"scale=1620:2880,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},{look}[v]")
        run(["ffmpeg", "-v", "error", "-y", *inp, "-t", d, "-filter_complex", fc, "-map", "[v]", "-an",
             "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", FPS, out])
        return
    path, kind = source(sh["src"])
    z = f"1+{zoom_amt}*on/{n}" if sh.get("zoom", "in") == "in" else f"{1+zoom_amt}-{zoom_amt}*on/{n}"
    zp = f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
    inp = ["-loop", "1", "-t", d + 0.5, "-i", path] if kind == "image" else ["-ss", sh.get("in", 0), "-t", d + 0.5, "-i", path]
    base = frame_filter(path, kind, 1080, 1920, d, sh)
    vf = f"{base},scale=1620:2880,{zp},{look}"
    run(["ffmpeg", "-v", "error", "-y", *inp, "-t", d, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-an",
         "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", FPS, out])


def assemble(parts, durs, xf, out):
    if not xf:
        lst = out.with_suffix(".txt")
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])
        return
    kind, T = xf
    inp, fc, prev, off = [], [], "[0:v]", 0.0
    for p in parts:
        inp += ["-i", p]
    for i in range(1, len(parts)):
        off += durs[i - 1]
        t = kind[i] if isinstance(kind, dict) and i in kind else (kind if isinstance(kind, str) else kind["*"])
        fc.append(f"{prev}[{i}:v]xfade=transition={t}:duration={T}:offset={off:.3f}[x{i}]")
        prev = f"[x{i}]"
    run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", prev, "-an",
         "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", FPS, out])


# ---------------- nhạc nền ----------------
def make_bgm(style, total):
    bpm = STYLE[style]["bpm"]
    out = CACHE / f"bgm2_{style}_{total:.2f}.wav"
    if out.exists():
        return out
    b = 60 / bpm
    if style == "kinetic":  # trống dồn + bass sub + hi-hat 1/8
        k = f"0.95*sin(2*PI*(48+140*exp(-mod(t,{b:.5f})*32))*mod(t,{b:.5f}))*exp(-mod(t,{b:.5f})*10)"
        h = f"0.14*(random(0)*2-1)*exp(-mod(t,{b/2:.5f})*120)"
        sn = f"0.3*(random(1)*2-1)*exp(-mod(t+{b:.5f},{2*b:.5f})*28)*lt(mod(t+{b:.5f},{2*b:.5f}),0.25)"
        bass = f"0.18*sin(2*PI*55*t)*(0.5+0.5*sin(2*PI*t/{b:.5f}))"
        expr = f"{k}+{h}+{sn}+{bass}"
    elif style == "split":  # pluck arpeggio + kick nhẹ
        notes = [261.6, 329.6, 392.0, 523.3, 392.0, 329.6, 293.7, 392.0]
        q = b / 2
        sel = "+".join(f"{f}*eq(mod(floor(t/{q:.5f}),8),{i})" for i, f in enumerate(notes))
        pl = f"0.22*sin(2*PI*({sel})*t)*exp(-mod(t,{q:.5f})*9)"
        k = f"0.55*sin(2*PI*(50+90*exp(-mod(t,{b:.5f})*30))*mod(t,{b:.5f}))*exp(-mod(t,{b:.5f})*11)"
        sh = f"0.07*(random(0)*2-1)*exp(-mod(t+{b/2:.5f},{b:.5f})*60)"
        expr = f"{pl}+{k}+{sh}"
    else:  # ambient: pad chậm + nốt piano thưa
        pad = (f"0.07*(sin(2*PI*110*t)+0.8*sin(2*PI*130.8*t)+0.6*sin(2*PI*164.8*t)+0.5*sin(2*PI*220*t))"
               f"*(0.7+0.3*sin(2*PI*t/{8*b:.4f}))")
        bar = 4 * b
        notes = [440.0, 392.0, 329.6, 293.7]
        sel = "+".join(f"{f}*eq(mod(floor(t/{bar:.5f}),4),{i})" for i, f in enumerate(notes))
        pn = f"0.2*(sin(2*PI*({sel})*t)+0.3*sin(4*PI*({sel})*t))*exp(-mod(t,{bar:.5f})*1.6)"
        hiss = "0.012*(random(0)*2-1)"
        expr = f"{pad}+{pn}+{hiss}"
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}':d={total+0.5:.2f}:s=48000",
         "-af", f"highpass=f=35,lowpass=f=9000,afade=t=in:d=0.4,afade=t=out:st={max(total-1.5,0):.2f}:d=1.5",
         "-ac", 2, out])
    return out


# ---------------- dựng ----------------
def main(vid):
    allcfg = json.loads((D / "videos2.json").read_text())
    cfg = dict(allcfg["common"], **allcfg["videos"][vid])
    style = cfg["style"]
    S = STYLE[style]
    OUT = D / "out" / vid
    HF = OUT / "hf"
    CACHE.mkdir(exist_ok=True)
    HF.mkdir(parents=True, exist_ok=True)
    shutil.copytree(D / "fonts", HF / "assets" / "fonts", dirs_exist_ok=True)
    make_sfx()

    vo = voice_all(cfg["beats"], cfg["voice"], S["tempo"])
    t, beats = 0.25 if style == "cinema" else 0.0, []
    for s, (wav, words) in zip(cfg["beats"], vo):
        dur = round((dur_of(wav) + S["gap"] + s.get("tail", 0)) * FPS) / FPS
        beats.append(dict(s, start=round(t, 4), dur=dur, words=words, wav=wav))
        t += dur
    if style == "cinema":
        beats[0]["start"] = 0.0
        beats[0]["dur"] = round((beats[0]["dur"] + 0.25) * FPS) / FPS
        beats[0]["vo_at"] = 0.25
    total = round(t, 4)

    # ---- nền ----
    T = S["xf"][1] if S["xf"] else 0
    parts, durs, cuts = [], [], []
    for bi, b in enumerate(beats):
        n = min(len(b["shots"]), max(1, round(b["dur"] / S["shot"])))
        acc = 0.0
        for si, sh in enumerate(b["shots"][:n]):
            d = round(b["dur"] / n * FPS) / FPS if si < n - 1 else round((b["dur"] - acc) * FPS) / FPS
            neg = b.get("mood") == "neg"
            look = LOOK[f"{style}_neg" if neg and not b.get("bright") else style]
            zoom = {"kinetic": 0.14, "split": 0.06, "cinema": 0.05}[style]
            last = bi == len(beats) - 1 and si == n - 1
            rd = d if (last or not T) else d + T
            key = hashlib.md5(json.dumps([sh, rd, look, zoom, "s3"], sort_keys=True).encode()).hexdigest()[:10]
            out = CACHE / f"shot3_{key}.mp4"
            render_shot(sh, rd, look, zoom, out)
            parts.append(out)
            durs.append(d)
            cuts.append(round(b["start"] + acc, 3))
            acc += d
    xf = S["xf"]
    if style == "cinema":
        # đổi chương bằng fade-đen, còn lại hoà tan
        chap_cuts = {i for i, c in enumerate(cuts) if any(abs(c - b["start"]) < 1e-3 and b.get("chapter") for b in beats[1:])}
        xf = ({"*": "fade", **{i: "fadeblack" for i in chap_cuts}}, xf[1])
    assemble(parts, durs, xf, HF / "bg.mp4")

    # ---- âm thanh + đồ hoạ ----
    A = Mix()
    G = {"kinetic": Kinetic, "split": Split, "cinema": Cinema}[style](cfg, beats, cuts, total, A)
    G.build()
    A.add(make_bgm(style, total), 0, {"kinetic": 0.40, "split": 0.36, "cinema": 0.5}[style])
    A.render(total, HF / "mix.wav")
    (HF / "index.html").write_text(G.page(), encoding="utf-8")
    print(f"{vid} [{style}]: total {total:.2f}s, {len(parts)} cảnh")
    for b in beats:
        print(f"  {b['start']:6.2f} {b['dur']:5.2f}  {b['vo']}")


class Mix:
    def __init__(self):
        self.inputs, self.filt, self.labels = [], [], []

    def add(self, path, at, vol):
        k = len(self.labels)
        self.inputs += ["-i", path]
        ms = int(max(at, 0) * 1000)
        self.filt.append(f"[{k}:a]aresample={SR},aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[a{k}]")
        self.labels.append(f"[a{k}]")

    def render(self, total, out):
        self.filt.append("".join(self.labels) + f"amix=inputs={len(self.labels)}:normalize=0,atrim=0:{total},"
                         "loudnorm=I=-14:TP=-1.5:LRA=11[out]")
        run(["ffmpeg", "-v", "error", "-y", *self.inputs, "-filter_complex", ";".join(self.filt), "-map", "[out]",
             "-ar", SR, "-ac", 2, out])


FONTS = "\n".join(
    f'@font-face {{ font-family:"BC"; font-weight:{w}; src:url(assets/fonts/barlow-condensed-{sub}-{w}-normal.woff2) format("woff2"); unicode-range:{rng}; }}'
    for w in (500, 700, 800)
    for sub, rng in (("vietnamese", "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB"),
                     ("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+2122,U+2212,U+2605")))

CART = ("<svg width='{s}' height='{s}' viewBox='0 0 24 24' fill='none' stroke='{c}' stroke-width='2.4' stroke-linecap='round' "
        "stroke-linejoin='round'><circle cx='9' cy='20' r='1.6'/><circle cx='18' cy='20' r='1.6'/>"
        "<path d='M2 3h3l2.6 11.5a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L21 7H6.2'/></svg>")
CHECK = "<svg width='{s}' height='{s}' viewBox='0 0 24 24' fill='none' stroke='{c}' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'><path d='M4 12.5l5 5L20 6.5'/></svg>"
CROSS = "<svg width='{s}' height='{s}' viewBox='0 0 24 24' fill='none' stroke='{c}' stroke-width='3.2' stroke-linecap='round'><path d='M6 6l12 12M18 6L6 18'/></svg>"


FX_CSS = """
.spk { pointer-events:none; }
.spk i { position:absolute; width:14px; height:14px; border-radius:50%; background:#fff8e1;
  box-shadow:0 0 10px 4px rgba(255,214,120,0.9), 0 0 24px 8px rgba(255,170,60,0.45); }
.leak { inset:0; mix-blend-mode:screen; pointer-events:none; }
.leak i { position:absolute; width:900px; height:900px; border-radius:50%;
  background:radial-gradient(circle, rgba(255,150,60,0.55) 0%, rgba(255,110,40,0.18) 45%, transparent 70%); }
.kat { inset:0; background:rgba(13,15,18,0.55); }
.kat .box { position:absolute; left:70px; right:70px; top:560px; height:360px; }
.kat .half { position:absolute; inset:0; display:flex; flex-direction:column; justify-content:center; }
.kat .lab { font-weight:700; font-size:34px; letter-spacing:0.2em; color:#b9b4ac; }
.kat .old { font-weight:800; font-size:118px; line-height:0.98; text-transform:uppercase; color:#d9d4cc; }
.kat .h1 { clip-path:polygon(0 0,100% 0,100% 15%,0 85%); }
.kat .h2 { clip-path:polygon(0 85%,100% 15%,100% 100%,0 100%); }
.kat .blade { position:absolute; left:-40px; right:-40px; top:50%; height:10px; margin-top:-5px; background:#fff; border-radius:5px;
  transform-origin:left center; transform:rotate(-13deg); box-shadow:0 0 14px #fff, 0 0 30px #ff7a1a, 0 0 60px #ff7a1a; }
.kat .new { position:absolute; left:70px; right:70px; top:620px; }
.kat .new .lab { color:#ff7a1a; }
.kat .new .t { font-weight:800; font-size:118px; line-height:0.98; text-transform:uppercase; color:#ffd23f; text-shadow:0 6px 30px rgba(0,0,0,0.6); }
.kat .wf { position:absolute; inset:0; background:#fff; opacity:0; }
"""


class Base:
    css = ""

    def word_caps(self, b, bi, span, anim):
        """Phụ đề từng chữ một: mỗi chữ hiện tới khi chữ sau bắt đầu (hoặc tắt nếu nghỉ lâu)."""
        ws, w0 = b["words"], self.w0(b)
        for wi, w in enumerate(ws):
            txt = w[0]
            if not norm(txt):
                continue
            s0 = w0 + w[1]
            nxt = w0 + ws[wi + 1][1] if wi + 1 < len(ws) else b["start"] + b["dur"] - 0.03
            s1 = min(nxt, w0 + w[2] + 0.45)
            cid = f"c{bi}_{wi}"
            inner = f"<span>{html.escape(txt)}</span>" if span else html.escape(txt)
            self.e(f"<div id='{cid}' class='cap clip' data-start='{s0:.3f}' data-duration='{max(s1 - s0, 0.06):.3f}'>{inner}</div>")
            self.a(anim.replace("#ID", f"#{cid}").replace("T0", f"{s0:.3f}"))

    def sparkle(self, sid, st, du, box=(80, 500, 920, 900), n=26):
        x0, y0, w, h = box
        dots = []
        for i in range(n):  # vị trí "ngẫu nhiên" có seed cố định
            x = x0 + (i * 397 % 1000) / 1000 * w
            y = y0 + (i * 613 % 1000) / 1000 * h
            sc = 0.5 + (i * 211 % 100) / 100
            dots.append(f"<i style='left:{x:.0f}px;top:{y:.0f}px;transform:scale({sc:.2f})'></i>")
        self.e(f"<div id='{sid}' class='spk clip' style='inset:0' data-start='{st}' data-duration='{du}'>{''.join(dots)}</div>")
        self.a(f"tl.fromTo('#{sid} i',{{opacity:0}},{{opacity:1,duration:0.18,yoyo:true,repeat:{max(int(du/0.36)-1,1)},stagger:{{each:0.07,from:'random'}},ease:'sine.inOut'}},{st});")

    def light_leak(self, total):
        self.e(f"<div id='leak' class='leak clip' data-start='0' data-duration='{total}'><i style='left:-380px;top:180px'></i>"
               f"<i style='left:560px;top:1100px'></i></div>")
        self.a(f"tl.fromTo('#leak i:nth-child(1)',{{x:0,y:0,opacity:0.5}},{{x:420,y:260,opacity:0.9,duration:{total},ease:'sine.inOut'}},0);")
        self.a(f"tl.fromTo('#leak i:nth-child(2)',{{x:0,y:0,opacity:0.8}},{{x:-380,y:-300,opacity:0.4,duration:{total},ease:'sine.inOut'}},0);")

    def katana(self, kid, st, du, old, new, lab_old="CÁCH CŨ", lab_new="CÁCH MỚI"):
        """#27 chữ katana: cụm CŨ bị chém chéo -13°, tách đôi văng ra, cụm MỚI trượt lên."""
        def blk(t):
            return f"<div class='lab'>{html.escape(lab_old)}</div><div class='old'>{'<br>'.join(html.escape(x) for x in t.split('|'))}</div>"
        newt = "<br>".join(html.escape(x) for x in new.split("|"))
        self.e(f"<div id='{kid}' class='kat clip' data-start='{st}' data-duration='{du}'><div class='box'>"
               f"<div class='half h1'>{blk(old)}</div><div class='half h2'>{blk(old)}</div><div class='blade'></div></div>"
               f"<div class='new'><div class='lab'>{html.escape(lab_new)}</div><div class='t'>{newt}</div></div><div class='wf'></div></div>")
        c = st + 0.75
        self.a(f"tl.fromTo('#{kid}',{{opacity:0}},{{opacity:1,duration:0.15}},{st});")
        self.a(f"tl.fromTo('#{kid} .box',{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.2,ease:'power2.out'}},{st});")
        self.a(f"tl.fromTo('#{kid} .blade',{{scaleX:0,opacity:1}},{{scaleX:1,duration:0.23,ease:'power3.in'}},{c:.3f});")
        self.a(f"tl.fromTo('#{kid} .wf',{{opacity:0.9}},{{opacity:0,duration:0.1,immediateRender:false}},{c+0.23:.3f});")
        self.a(f"tl.to('#{kid} .blade',{{opacity:0,duration:0.2}},{c+0.3:.3f});")
        self.a(f"tl.to('#{kid} .h1',{{x:-140,y:-70,rotation:-7,opacity:0,duration:0.6,ease:'power2.out'}},{c+0.25:.3f});")
        self.a(f"tl.to('#{kid} .h2',{{x:140,y:70,rotation:6,opacity:0,duration:0.6,ease:'power2.out'}},{c+0.25:.3f});")
        self.a(f"tl.fromTo('#{kid} .new',{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:'back.out(1.6)'}},{c+0.5:.3f});")
        self.A.add(sfx("slash"), c, 0.9)
        self.A.add(sfx("hit"), c + 0.23, 0.8)

    def __init__(self, cfg, beats, cuts, total, mix):
        self.cfg, self.beats, self.cuts, self.total, self.A = cfg, beats, cuts, total, mix
        self.els, self.anim = [], []

    def e(self, s):
        self.els.append(s)

    def a(self, s):
        self.anim.append(s)

    def vo(self, b):
        self.A.add(b["wav"], b["start"] + b.get("vo_at", 0), 1.0)

    def w0(self, b):
        return b["start"] + b.get("vo_at", 0)

    def kt(self, b, word=None, nth=1):
        word = word or b.get("kw_at")
        return find(word, b["words"], self.w0(b), nth) if word else b["start"] + 0.1

    def page(self):
        return f"""<!doctype html>
<html lang="vi" data-resolution="portrait">
<head>
<meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
{FONTS}
:root {{ --ground:#0d0f12; --ink:#f4f1ec; --muted:#d6d1c9; --accent:#ff7a1a; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
html, body {{ width:1080px; height:1920px; overflow:hidden; background:var(--ground); }}
#root {{ position:relative; width:1080px; height:1920px; overflow:hidden; font-family:"BC",sans-serif; color:var(--ink); }}
#root > .clip {{ position:absolute; }}
#bg {{ inset:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 45%; }}
{self.css}
{FX_CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{self.total}" data-width="1080" data-height="1920">
  <video id="bg" class="clip" src="bg.mp4" muted playsinline data-start="0" data-duration="{self.total}"></video>
  <audio id="mix" class="clip" src="mix.wav" data-start="0" data-duration="{self.total}"></audio>
  {chr(10).join(self.els)}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(self.anim)}
window.__timelines["main"] = tl;
tl.seek(0);
</script>
</body>
</html>
"""


# ======== 1. KINETIC ========
class Kinetic(Base):
    css = """
#shade { inset:0; background:radial-gradient(ellipse at 50% 45%, transparent 35%, rgba(13,15,18,0.55) 100%); }
#prog { left:0; top:0; height:14px; width:1080px; background:var(--accent); transform-origin:left center; }
#brand { left:70px; top:262px; font-weight:800; font-size:30px; letter-spacing:0.12em; color:#fff; padding:8px 18px;
  border:3px solid #fff; border-radius:10px; }
.stk { left:70px; top:340px; max-width:860px; transform-origin:left center; transform:rotate(-4deg); }
.stk span { display:inline; font-weight:800; font-size:104px; line-height:1.22; text-transform:uppercase; color:#0d0f12;
  background:#ffd23f; padding:2px 24px; box-decoration-break:clone; -webkit-box-decoration-break:clone; box-shadow:10px 10px 0 #0d0f12; }
.stk.neg span { background:#ff2e4d; color:#fff; }
.stk.cta span { background:var(--accent); color:#0d0f12; }
.wd { left:40px; right:40px; top:1060px; text-align:center; font-weight:800; font-size:100px; line-height:1; text-transform:uppercase;
  color:#fff; -webkit-text-stroke:4px #0d0f12; paint-order:stroke fill; text-shadow:0 10px 30px rgba(0,0,0,0.6); }
.wd.hl { color:#ffd23f; font-size:117px; }
.wd.neg { color:#ff4d63; }
.flash { inset:0; background:#fff; }
.frame { inset:0; border:26px solid #ff2e4d; }
.tick { left:0; right:0; top:1340px; height:130px; background:var(--accent); overflow:hidden; display:flex; align-items:center; }
.tick .row { display:flex; gap:60px; white-space:nowrap; font-weight:800; font-size:76px; color:#0d0f12; padding-left:40px; }
.tick .row span { display:flex; align-items:center; gap:24px; }
.big2 { left:60px; right:60px; top:560px; text-align:center; font-weight:800; font-size:120px; line-height:1; text-transform:uppercase; }
.big2 b { display:block; color:#ffd23f; font-size:200px; }
"""

    def build(self):
        T = self.total
        self.e(f"<div id='shade' class='clip' data-start='0' data-duration='{T}'></div>")
        self.e(f"<div id='prog' class='clip' data-start='0' data-duration='{T}'></div>")
        self.a(f"tl.fromTo('#prog',{{scaleX:0}},{{scaleX:1,duration:{T},ease:'none'}},0);")
        self.e(f"<div id='brand' class='clip' data-start='0' data-duration='{T}'>{html.escape(self.cfg['brand'])}</div>")
        for bi, b in enumerate(self.beats):
            st, du, mood = b["start"], b["dur"], b.get("mood", "pos")
            self.vo(b)
            kt = self.kt(b)
            bid = f"b{bi}"
            if bi:
                self.e(f"<div id='fl{bi}' class='flash clip' data-start='{st}' data-duration='0.14'></div>")
                self.a(f"tl.fromTo('#fl{bi}',{{opacity:0.85}},{{opacity:0,duration:0.14}},{st});")
                self.A.add(sfx("whoosh"), st - 0.2, 0.75)
            if b.get("katana"):
                self.katana(f"{bid}kt", st, du, *b["katana"])
            if b.get("sparkle"):
                self.sparkle(f"{bid}sp", kt, st + du - kt, box=(80, 520, 900, 760))
                self.A.add(sfx("shimmer"), kt, 0.5)
            if b.get("kw") and not b.get("katana"):
                cls = {"neg": "stk neg", "cta": "stk cta"}.get(mood, "stk")
                lines = "<br>".join(f"<span>{html.escape(x)}</span>" for x in b["kw"].split("|"))
                self.e(f"<div id='{bid}k' class='{cls} clip' data-start='{st}' data-duration='{du}'>{lines}</div>")
                hk = min(kt, st + 0.5)
                self.a(f"tl.fromTo('#{bid}k',{{scale:2.2,opacity:0}},{{scale:1,opacity:1,duration:0.16,ease:'power4.in'}},{hk});")
                self.a(f"tl.fromTo('#root',{{x:-18,y:10}},{{x:0,y:0,duration:0.22,ease:'rough({{strength:4,points:10}})',immediateRender:false}},{hk+0.16:.3f});")
                self.A.add(sfx("hit"), hk + 0.14, 0.9)
            if mood == "neg":
                self.e(f"<div id='{bid}f' class='frame clip' data-start='{st}' data-duration='{du}'></div>")
                self.a(f"tl.fromTo('#{bid}f',{{opacity:0}},{{opacity:0.9,duration:0.12,yoyo:true,repeat:{max(int(du/0.5),1)},ease:'none'}},{st});")
            if b.get("big"):
                top, bot = b["big"]
                self.e(f"<div id='{bid}g' class='big2 clip' data-start='{st}' data-duration='{du}'>{html.escape(top)}<b>{html.escape(bot)}</b></div>")
            if mood == "cta":
                item = f"<span>{CART.format(s=70, c='#0d0f12')}LINK Ở GIỎ HÀNG</span><span>•</span>"
                self.e(f"<div id='tk' class='tick clip' data-start='{st}' data-duration='{du}'><div class='row'>{item*6}</div></div>")
                self.a(f"tl.fromTo('#tk',{{y:200}},{{y:0,duration:0.25,ease:'back.out(1.6)'}},{kt});")
                self.a(f"tl.fromTo('#tk .row',{{x:0}},{{x:-1400,duration:{du},ease:'none'}},{st});")
                self.A.add(sfx("ding"), kt, 0.6)
            # chữ nhảy từng từ
            hl = {norm(x) for x in b.get("hl", [])}
            ws = b["words"]
            w0 = self.w0(b)
            for wi, w in enumerate(ws):
                if b.get("big") or b.get("katana") or not norm(w[0]):
                    continue
                s = w0 + w[1]
                e = w0 + ws[wi + 1][1] if wi + 1 < len(ws) else st + du - 0.02
                is_hl = norm(w[0]) in hl
                cls = "wd hl" if is_hl else ("wd neg" if mood == "neg" else "wd")
                wid = f"w{bi}_{wi}"
                txt = re.sub(r"[.,:;?!…]+$", "", w[0])
                self.e(f"<div id='{wid}' class='{cls} clip' data-start='{s:.3f}' data-duration='{max(e - s, 0.05):.3f}'>{html.escape(txt)}</div>")
                if is_hl:
                    self.a(f"tl.fromTo('#{wid}',{{scale:1.8,rotation:-6}},{{scale:1,rotation:0,duration:0.14,ease:'back.out(3)'}},{s:.3f});")
                    self.A.add(sfx("pop"), s, 0.5)
                else:
                    self.a(f"tl.fromTo('#{wid}',{{scale:0.75,y:20}},{{scale:1,y:0,duration:0.08,ease:'power2.out'}},{s:.3f});")
        for i, c in enumerate(self.cuts):
            if i:
                self.a(f"tl.fromTo('#bg',{{scale:1.12}},{{scale:1,duration:0.25,ease:'power3.out',immediateRender:false}},{c});")
                self.A.add(sfx("swish"), c - 0.05, 0.5)


# ======== 2. SPLIT / CHECKLIST ========
class Split(Base):
    css = """
#shade { inset:0; background:linear-gradient(rgba(13,15,18,0.55) 0%, transparent 22%, transparent 70%, rgba(13,15,18,0.75) 100%); }
#hdr { left:50px; right:50px; top:262px; background:#f4f1ec; color:#0d0f12; border-radius:24px; padding:20px 30px;
  display:flex; align-items:center; justify-content:space-between; box-shadow:0 12px 40px rgba(0,0,0,0.35); }
#hdr .t { font-weight:800; font-size:50px; line-height:1; text-transform:uppercase; }
#hdr .t small { display:block; font-weight:700; font-size:26px; letter-spacing:0.14em; color:var(--accent); margin-bottom:6px; }
#hdr .dots { display:flex; gap:12px; }
#hdr .dots i { width:46px; height:46px; border-radius:50%; background:#d6d1c9; color:#0d0f12; font-style:normal; font-weight:800; font-size:30px;
  display:flex; align-items:center; justify-content:center; }
#hdr .dots i.on { background:var(--accent); color:#fff; }
.tag { left:50px; font-weight:800; font-size:40px; padding:8px 24px; border-radius:999px; letter-spacing:0.08em; }
.tag.old { top:420px; background:#2b3036; color:#fff; }
.tag.new { top:1000px; background:var(--accent); color:#0d0f12; }
.div { left:0; top:956px; width:1080px; height:8px; background:var(--accent); transform-origin:left center; }
.sign { left:50px; top:640px; display:flex; align-items:stretch; }
.sign .n { background:var(--accent); color:#0d0f12; font-weight:800; font-size:150px; line-height:1; padding:14px 28px; border-radius:24px 0 0 24px; }
.sign .l { position:relative; background:#f4f1ec; color:#0d0f12; padding:18px 34px; border-radius:0 24px 24px 0; display:flex; align-items:center; gap:20px;
  font-weight:800; font-size:76px; text-transform:uppercase; line-height:0.95; }
.sign .strike { position:absolute; left:20px; top:10px; width:calc(100% - 40px); height:calc(100% - 20px); overflow:visible; }
.checks { left:50px; right:50px; top:1060px; display:grid; grid-template-columns:1fr 1fr; gap:18px; }
.ck { background:rgba(244,241,236,0.96); color:#0d0f12; border-radius:18px; padding:16px 20px; display:flex; align-items:center; gap:14px;
  font-weight:800; font-size:48px; text-transform:uppercase; }
.ck svg { flex:none; background:#1fa463; border-radius:50%; padding:6px; }
.stats { left:50px; right:50px; top:1060px; display:flex; gap:22px; }
.stat { flex:1; background:rgba(244,241,236,0.96); color:#0d0f12; border-radius:22px; padding:24px; text-align:center; }
.stat b { display:block; font-size:120px; line-height:1; color:var(--accent); }
.stat span { font-weight:700; font-size:40px; text-transform:uppercase; }
.cap { left:70px; right:70px; top:1470px; text-align:center; }
.cap span { display:inline; background:#f4f1ec; color:#0d0f12; font-weight:700; font-size:36px; line-height:1.4; padding:3px 14px;
  border-radius:10px; box-decoration-break:clone; -webkit-box-decoration-break:clone; }
.endc { left:70px; right:70px; top:620px; background:#f4f1ec; color:#0d0f12; border-radius:30px; padding:40px; }
.endc .q { font-weight:800; font-size:78px; line-height:1; text-transform:uppercase; }
.endc .bx { display:flex; gap:20px; margin-top:26px; }
.endc .bx i { flex:1; border:5px solid #0d0f12; border-radius:16px; font-style:normal; font-weight:800; font-size:44px; text-align:center; padding:12px 0; }
.endc .pill { margin-top:30px; display:inline-flex; align-items:center; gap:16px; background:var(--accent); border-radius:999px; padding:18px 36px;
  font-weight:800; font-size:56px; }
"""

    def build(self):
        T = self.total
        self.e(f"<div id='shade' class='clip' data-start='0' data-duration='{T}'></div>")
        sub, title = self.cfg["header"]
        dots = "".join(f"<i id='dot{i}'>{i}</i>" for i in (1, 2, 3))
        self.e(f"<div id='hdr' class='clip' data-start='0' data-duration='{T}'><div class='t'><small>{html.escape(sub)}</small>"
               f"{html.escape(title)}</div><div class='dots'>{dots}</div></div>")
        self.a("tl.fromTo('#hdr',{y:-200,opacity:0},{y:0,opacity:1,duration:0.4,ease:'back.out(1.5)'},0.05);")
        for bi, b in enumerate(self.beats):
            st, du, mood = b["start"], b["dur"], b.get("mood", "pos")
            self.vo(b)
            kt = self.kt(b)
            bid = f"b{bi}"
            if any("split" in s for s in b["shots"]):
                self.e(f"<div id='{bid}d' class='div clip' data-start='{st}' data-duration='{du}'></div>")
                self.a(f"tl.fromTo('#{bid}d',{{scaleX:0}},{{scaleX:1,duration:0.45,ease:'power3.inOut'}},{st+0.15});")
                lo, ln = b.get("tags", ["CŨ", "MỚI"])
                self.e(f"<div id='{bid}to' class='tag old clip' data-start='{st}' data-duration='{du}'>{lo}</div>")
                self.e(f"<div id='{bid}tn' class='tag new clip' data-start='{st}' data-duration='{du}'>{ln}</div>")
                self.a(f"tl.fromTo(['#{bid}to','#{bid}tn'],{{x:-260}},{{x:0,duration:0.3,stagger:0.12,ease:'back.out(1.8)'}},{st+0.3});")
            if b.get("sign"):
                n, lab = b["sign"][:2]
                good = len(b["sign"]) > 2 and b["sign"][2] == "ok"
                icon = CHECK.format(s=64, c="#1fa463") if good else CROSS.format(s=64, c="#d6340f")
                strike = ("<svg class='strike' viewBox='0 0 100 100' preserveAspectRatio='none'><line x1='0' y1='88' x2='100' y2='12' "
                          "stroke='#e0262f' stroke-width='9' stroke-linecap='round' pathLength='1' stroke-dasharray='1' stroke-dashoffset='1' "
                          "vector-effect='non-scaling-stroke' style='stroke-width:12px'/></svg>")
                self.e(f"<div id='{bid}s' class='sign clip' data-start='{st}' data-duration='{du}'><div class='n'>0{n}</div>"
                       f"<div class='l'>{icon}{html.escape(lab)}{'' if good else strike}</div></div>")
                if not good:
                    self.a(f"tl.fromTo('#{bid}s .strike line',{{attr:{{'stroke-dashoffset':1}}}},{{attr:{{'stroke-dashoffset':0}},duration:0.3,ease:'power2.in'}},{kt+0.45:.3f});")
                    self.A.add(sfx("slash"), kt + 0.45, 0.6)
                self.a(f"tl.fromTo('#{bid}s .n',{{x:-300,opacity:0}},{{x:0,opacity:1,duration:0.28,ease:'power3.out'}},{st+0.05});")
                self.a(f"tl.fromTo('#{bid}s .l',{{scaleX:0,transformOrigin:'left center'}},{{scaleX:1,duration:0.3,ease:'power3.out'}},{kt});")
                self.a(f"tl.set('#dot{n}',{{backgroundColor:'#ff7a1a',color:'#ffffff'}},{st+0.05});")
                self.A.add(sfx("tick"), st + 0.05, 0.9)
                self.A.add(sfx("check" if good else "stamp"), kt, 0.7)
            if b.get("checks"):
                items = "".join(f"<div class='ck'>{CHECK.format(s=40, c='#fff')}{html.escape(x)}</div>" for x, _ in b["checks"])
                self.e(f"<div id='{bid}c' class='checks clip' data-start='{st}' data-duration='{du}'>{items}</div>")
                for i, (_, w) in enumerate(b["checks"]):
                    rt = find(w, b["words"], self.w0(b))
                    self.a(f"tl.fromTo('#{bid}c .ck:nth-child({i+1})',{{scale:0.5,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:'back.out(2.2)'}},{rt});")
                    self.A.add(sfx("check"), rt, 0.55)
            if b.get("stats"):
                tiles = "".join(f"<div class='stat'><b>0</b><span>{html.escape(l)}</span></div>" for v, l, _ in b["stats"])
                self.e(f"<div id='{bid}t' class='stats clip' data-start='{st}' data-duration='{du}'>{tiles}</div>")
                for i, (_, _, w) in enumerate(b["stats"]):
                    rt = find(w, b["words"], self.w0(b))
                    self.a(f"tl.fromTo('#{bid}t .stat:nth-child({i+1})',{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:'back.out(1.8)'}},{rt});")
                    self.A.add(sfx("tick"), rt, 0.8)
                    v = b["stats"][i][0]  # #4 đếm số: chạy từ 0 tới đích trong ~1 giây
                    m = re.match(r"([^0-9]*)([0-9]+(?:,[0-9]+)?)(.*)", v)
                    pre, num, suf = m.groups()
                    dec = len(num.split(",")[1]) if "," in num else 0
                    tgt = float(num.replace(",", "."))
                    self.a(f"(function(){{const el=document.querySelector('#{bid}t .stat:nth-child({i+1}) b');const o={{v:0}};"
                           f"tl.fromTo(o,{{v:0}},{{v:{tgt},duration:1,ease:'power2.out',onUpdate:()=>{{el.textContent='{pre}'+o.v.toFixed({dec}).replace('.',',')+'{suf}';}}}},{rt});}})();")
                    for k in range(6):
                        self.A.add(sfx("tick"), rt + 0.1 + k * 0.13, 0.35)
            if mood == "cta":
                boxes = "".join(f"<i>{x}</i>" for x in b.get("boxes", ["MÒN BÓNG", "TRƠN", "NHÃO"]))
                self.e(f"<div id='endc' class='endc clip' data-start='{st}' data-duration='{du}'><div class='q'>{html.escape(b['kw'])}</div>"
                       f"<div class='bx'>{boxes}</div><div class='pill'>{CART.format(s=56, c='#0d0f12')}LINK Ở GIỎ HÀNG</div></div>")
                self.a(f"tl.fromTo('#endc',{{y:300,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:'back.out(1.4)'}},{st+0.1});")
                self.a(f"tl.fromTo('#endc .bx i',{{scale:0}},{{scale:1,duration:0.2,stagger:0.12,ease:'back.out(2)'}},{st+0.4});")
                self.a(f"tl.fromTo('#endc .pill',{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.25,ease:'back.out(2)'}},{kt});")
                self.a(f"tl.to('#endc .pill',{{scale:1.06,duration:0.25,yoyo:true,repeat:{max(int((st+du-kt-0.3)/0.5),1)},ease:'sine.inOut',immediateRender:false}},{kt+0.3});")
                self.A.add(sfx("ding"), kt, 0.6)
            if bi:
                self.A.add(sfx("slide"), st - 0.05, 0.7)
            # phụ đề hộp trắng, từng chữ một
            self.word_caps(b, bi, True, "tl.fromTo('#ID',{y:14,scale:0.85},{y:0,scale:1,duration:0.08,ease:'power2.out'},T0);")
        for i, c in enumerate(self.cuts):
            if i:
                self.A.add(sfx("swish"), c, 0.35)


# ======== 3. CINEMA / STORY ========
class Cinema(Base):
    css = """
.bar { left:0; width:1080px; height:250px; background:#000; }
#barT { top:0; } #barB { bottom:0; }
#chap { left:0; right:0; top:120px; text-align:center; font-weight:700; font-size:30px; letter-spacing:0.5em; color:var(--accent); }
.tw { left:80px; right:80px; top:780px; text-align:center; font-weight:500; font-size:96px; line-height:1.05; color:#fff;
  text-shadow:0 4px 30px rgba(0,0,0,0.7); }
.tw span { opacity:0; }
.cap { left:90px; right:90px; top:1440px; height:80px; text-shadow:0 2px 14px rgba(0,0,0,0.95); display:flex; align-items:center; justify-content:center; text-align:center;
  font-weight:500; font-size:34px; line-height:1.18; color:#f4f1ec; }
.note { left:80px; top:1180px; font-weight:700; font-size:64px; color:#fff; border-left:8px solid var(--accent); padding-left:26px;
  text-shadow:0 4px 20px rgba(0,0,0,0.8); }
.sw { left:80px; right:80px; top:1100px; display:flex; justify-content:space-between; }
.sw div { text-align:center; font-weight:700; font-size:30px; color:#f4f1ec; letter-spacing:0.06em; }
.sw i { display:block; width:120px; height:120px; border-radius:50%; margin:0 auto 14px; border:5px solid rgba(255,255,255,0.85);
  box-shadow:0 10px 30px rgba(0,0,0,0.5); }
.endl { left:0; right:0; top:1290px; text-align:center; font-weight:700; font-size:52px; color:#fff; }
.endl u { text-decoration:none; border-bottom:5px solid var(--accent); padding-bottom:4px; }
.tc { left:70px; top:300px; }
.tc .blk { position:absolute; left:-20px; top:-14px; right:-34px; bottom:-14px; background:rgba(13,15,18,0.62); border-left:10px solid var(--accent);
  transform-origin:left center; }
.tc .lab { position:relative; font-weight:700; font-size:30px; letter-spacing:0.4em; color:var(--accent); }
.tc .tt { position:relative; font-weight:800; font-size:92px; line-height:1; color:#fff; }
#brand { left:0; right:0; top:300px; text-align:center; text-shadow:0 2px 16px rgba(0,0,0,0.8); font-weight:800; font-size:34px; letter-spacing:0.3em; color:#fff; }
"""

    def build(self):
        T = self.total
        self.light_leak(T)
        self.e(f"<div id='barT' class='bar clip' data-start='0' data-duration='{T}'></div>")
        self.e(f"<div id='barB' class='bar clip' data-start='0' data-duration='{T}'></div>")
        self.a("tl.fromTo('#barT',{y:-250},{y:0,duration:0.45,ease:'power2.out'},0);")
        self.a("tl.fromTo('#barB',{y:250},{y:0,duration:0.45,ease:'power2.out'},0);")
        self.A.add(sfx("boom"), 0.0, 0.8)
        chaps = [(i, b) for i, b in enumerate(self.beats) if b.get("chapter")]
        for k, (i, b) in enumerate(chaps):
            cid = f"ch{k}"
            lab, _, tt = b["chapter"].partition(" · ")
            t0 = b["start"] + (0.15 if k else 1.9)
            hold = 2.2
            self.e(f"<div id='{cid}' class='tc clip' data-start='{t0:.3f}' data-duration='{hold:.2f}'><div class='blk'></div>"
                   f"<div class='lab'>PHẦN {html.escape(lab)}</div><div class='tt'>{html.escape(tt)}</div></div>")
            self.a(f"tl.fromTo('#{cid} .blk',{{scaleX:0}},{{scaleX:1,duration:0.35,ease:'power3.out'}},{t0:.3f});")
            self.a(f"tl.fromTo('#{cid} .lab, #{cid} .tt',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.35,stagger:0.12}},{t0+0.25:.3f});")
            self.a(f"tl.to('#{cid}',{{opacity:0,duration:0.35}},{t0+hold-0.4:.3f});")
        for bi, b in enumerate(self.beats):
            st, du = b["start"], b["dur"]
            self.vo(b)
            kt = self.kt(b)
            bid = f"b{bi}"
            if b.get("type"):  # chữ gõ máy
                chars = "".join(f"<span>{html.escape(c) if c != ' ' else '&nbsp;'}</span>" if c != "|" else "<br>" for c in b["type"])
                t0 = b.get("type_at", st + 0.3)
                self.e(f"<div id='{bid}y' class='tw clip' data-start='{st}' data-duration='{du}'>{chars}</div>")
                nch = len([c for c in b["type"] if c != "|"])
                self.a(f"tl.to('#{bid}y span',{{opacity:1,duration:0.01,stagger:0.05}},{t0});")
                self.a(f"tl.to('#{bid}y',{{opacity:0,duration:0.4}},{st+du-0.45:.3f});")
                for i in range(0, nch, 2):
                    self.A.add(sfx("type"), t0 + i * 0.05, 0.6)
            if b.get("note"):
                self.e(f"<div id='{bid}n' class='note clip' data-start='{kt}' data-duration='{st+du-kt:.3f}'>{html.escape(b['note'])}</div>")
                self.a(f"tl.fromTo('#{bid}n',{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.6,ease:'power2.out'}},{kt});")
                self.A.add(sfx("shimmer"), kt, 0.5)
            if b.get("swatches"):
                self.sparkle(f"{bid}sp", st + 0.3, du - 0.3, box=(60, 500, 940, 560), n=18)
                sw = "".join(f"<div><i style='background:{c}'></i>{html.escape(n)}</div>" for n, c, _ in b["swatches"])
                self.e(f"<div id='{bid}w' class='sw clip' data-start='{st}' data-duration='{du}'>{sw}</div>")
                for i, (_, _, w) in enumerate(b["swatches"]):
                    rt = find(w, b["words"], self.w0(b))
                    self.a(f"tl.fromTo('#{bid}w div:nth-child({i+1})',{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.4,ease:'power2.out'}},{rt});")
            if b.get("mood") == "cta":
                self.e(f"<div id='endl' class='endl clip' data-start='{kt}' data-duration='{st+du-kt:.3f}'><u>Link ở giỏ hàng</u></div>")
                self.a(f"tl.fromTo('#endl',{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.6}},{kt});")
                self.e(f"<div id='brand' class='clip' data-start='{st}' data-duration='{du}'>{html.escape(self.cfg['brand'])}</div>")
                self.a(f"tl.fromTo('#brand',{{opacity:0}},{{opacity:1,duration:0.8}},{st+0.2});")
                self.A.add(sfx("shimmer"), kt, 0.6)
            # phụ đề thường, từng chữ một, mờ vào nhẹ
            self.word_caps(b, bi, False, "tl.fromTo('#ID',{opacity:0},{opacity:1,duration:0.08},T0);")
        for i, c in enumerate(self.cuts):
            if i and any(abs(c - b["start"]) < 1e-3 and b.get("chapter") for b in self.beats):
                self.A.add(sfx("boom"), c, 0.45)


if __name__ == "__main__":
    for v in sys.argv[1:] or ["v11"]:
        main(v)
