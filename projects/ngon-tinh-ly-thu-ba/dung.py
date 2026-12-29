"""Dựng phim ngắn ngôn tình 'Ly thứ ba' (ngang 1920x1080, khung 2.4:1 có dải đen).
Chạy: python3 dung.py <thư mục video gốc> <thư mục font> <nhac.wav> <thư mục tạm> <out.mp4>"""
import sys, os, glob, subprocess, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC, FONT, NHAC, TMP, OUT = sys.argv[1:6]
os.makedirs(TMP, exist_ok=True)
W, H, TOP, IH = 1920, 1080, 140, 800
def src(n): return glob.glob(f"{SRC}/*IMG_{n}*")[0]
XF = 0.45  # thời gian chuyển cảnh
# (clip, bắt đầu, kết thúc, tốc độ, chương, [(t0, t1, phụ đề)], kiểu)
CANH = [
 (3071, 1.0, 3.6, .6, "", [(0, 2.2, "Có người phải đợi đến ly thứ ba…"), (2.3, 4.1, "…mới dám nắm tay em.")], "hook"),
 (3070, 1.0, 6.5, .85, "LY THỨ NHẤT", [(.4, 2.7, "Quay lại đầu buổi tối hôm ấy."), (2.9, 6.0, "Em nói đủ thứ chuyện trên đời.")], ""),
 (3069, 0.3, 6.5, 1, "LY THỨ NHẤT", [(.3, 3.0, "Anh cũng vậy, chuyện gì cũng kể…"), (3.2, 5.8, "…trừ chuyện của hai đứa mình.")], ""),
 (3070, 17.0, 20.0, .75, "LY THỨ NHẤT", [(.3, 1.9, "Em giả vờ không để ý,"), (2.0, 3.6, "nhưng vẫn đếm từng lần anh nhìn sang.")], ""),
 (3067, 11.5, 18.5, 1, "LY THỨ HAI", [(.5, 3.4, "Bạn anh dúi vào tay anh một mảnh giấy."), (3.6, 6.6, "Anh đọc rất lâu, mà chẳng nói câu nào.")], "doc"),
 (3068, 0.4, 2.2, .6, "LY THỨ HAI", [(.3, 2.6, "Chỉ có đôi mắt là đỏ hoe.")], ""),
 (3067, 1.0, 4.8, .85, "LY THỨ HAI", [(.4, 4.0, "Anh gục vào vai bạn, cười mà như sắp khóc.")], "doc"),
 (3069, 6.6, 8.4, .6, "LY THỨ BA", [(.4, 2.6, "Ly thứ ba, anh nâng lên…")], ""),
 (3071, 0.0, 5.6, .7, "LY THỨ BA", [(.3, 1.9, "…rồi đặt xuống."), (2.1, 4.9, "Đưa tay qua nồi lẩu còn đang bốc khói,"), (5.1, 7.6, "và nắm lấy tay em.")], ""),
 (3070, 22.0, 24.2, .7, "", [(.3, 2.8, "Hoá ra có những lời thương…")], ""),
 (3071, 4.0, 5.6, .35, "", [], "ket"),
]
# khung 2.4:1: (tâm x, mép trên y) theo tỉ lệ
VT = {3071: (.5, .04), 3069: (.5, .06), 3068: (.5, .02), 3070: (.5, .06)}
GRADE = ("eq=contrast=1.06:saturation=0.86:gamma=0.97,"
         "colorbalance=rs=.05:bs=-.02:rm=.03:bm=-.03:rh=.03:bh=-.05,"
         "split[a][b];[b]gblur=sigma=18[g];[a][g]blend=all_mode=screen:all_opacity=.2,"
         "vignette=PI/5,noise=alls=5:allf=t")
def font(name, size): return ImageFont.truetype(f"{FONT}/{name}", size)
def shadow_text(img, xy, text, f, fill, anchor="mm", blur=6, spacing=0):
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.text((xy[0] + 2, xy[1] + 3), text, font=f, fill=(0, 0, 0, 220), anchor=anchor, spacing=spacing)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=f, fill=fill, anchor=anchor, spacing=spacing)
def png(name, draw):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw(im); p = f"{TMP}/{name}.png"; im.save(p); return p
def spaced(s): return " ".join(s)
segs = []
for i, (n, a, b, sp, chap, subs, kind) in enumerate(CANH):
    dur = (b - a) / sp
    ins = ["-ss", str(a), "-t", str(b - a), "-i", src(n)]
    if kind == "doc":  # clip dọc: đặt giữa, hai bên là chính hình đó làm mờ
        fc = (f"[0:v]setpts=PTS/{sp},fps=30,split[p][q];"
              f"[p]scale={W}:-2,crop={W}:{IH},gblur=sigma=40,eq=brightness=-.12[bg];"
              f"[q]crop=iw:iw:0:ih*.11,scale={IH}:{IH}[fg];[bg][fg]overlay=(W-w)/2:0,")
    else:
        cx, ty = VT[n]
        fc = (f"[0:v]crop=iw:iw/2.4:iw*{cx}-iw/2:ih*{ty},scale={W}:{IH},setpts=PTS/{sp},"
              + ("minterpolate=fps=30:mi_mode=blend," if sp < 1 else "fps=30,"))
    if kind == "ket": fc += "gblur=sigma=14,eq=brightness=-.18,"
    fc += GRADE + f",pad={W}:{H}:0:{TOP}:black,format=rgba[v0]"
    over = []
    if kind == "hook":
        over.append((png(f"tieu-de", lambda im: (shadow_text(im, (W // 2, TOP + 300), "Ly thứ ba", font("Playfair-Italic.ttf", 150), (255, 236, 214, 255), blur=12),
                                                   shadow_text(im, (W // 2, TOP + 430), spaced("MỘT TỐI Ở QUÁN LẨU"), font("BeVietnamPro-Medium.ttf", 30), (255, 220, 170, 235)))), 0, dur - .2, False))
    if kind == "ket":
        over.append((png("ket1", lambda im: shadow_text(im, (W // 2, TOP + 300), "…không cần nói thành câu.", font("Playfair-Italic.ttf", 92), (255, 236, 214, 255), blur=12)), .2, dur, True))
        over.append((png("ket2", lambda im: (shadow_text(im, (W // 2, TOP + 500), "Nếu là bạn: người NÓI thương trước, hay người NẮM TAY trước?", font("Lora-Italic.ttf", 46), (255, 255, 255, 245)),
                                              shadow_text(im, (W // 2, TOP + 580), "Bình luận 1 hoặc 2, và kể chuyện của bạn nhé", font("BeVietnamPro-Medium.ttf", 32), (255, 210, 150, 240)))), 1.2, dur, True))
    if chap:
        over.append((png(f"chuong{i}", lambda im: shadow_text(im, (90, TOP // 2), spaced(chap), font("BeVietnamPro-SemiBold.ttf", 30), (230, 190, 120, 255), anchor="lm", blur=3)), 0, dur, False))
    for k, (t0, t1, s) in enumerate(subs):
        over.append((png(f"sub{i}_{k}", lambda im, s=s: shadow_text(im, (W // 2, TOP + IH + 70), s, font("Lora-Italic.ttf", 50), (255, 255, 255, 250), blur=4)), t0, t1, i > 0 or k > 0))
    last = "v0"
    for k, (p, t0, t1, fade) in enumerate(over):
        ins += ["-loop", "1", "-t", f"{dur:.3f}", "-i", p]
        fi = f"fade=t=in:st={t0}:d=0.35:alpha=1," if fade else ""
        fc += f";[{k + 1}:v]format=rgba,{fi}fade=t=out:st={max(t0, t1 - .35):.2f}:d=0.35:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:enable='between(t,{t0},{t1})'[v{k + 1}]"
        last = f"v{k + 1}"
    fc += f";[{last}]format=yuv420p[out]"
    o = f"{TMP}/seg{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[out]", "-t", f"{dur:.3f}", "-r", "30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "16", o], check=True)
    segs.append((o, dur)); print(i, n, round(dur, 2), flush=True)
# ghép bằng chuyển cảnh mờ dần (đoạn 1→2: qua màn đen)
ins, fc, off, last = [], "", 0.0, "0:v"
for i, (o, d) in enumerate(segs): ins += ["-i", o]
for i in range(1, len(segs)):
    off += segs[i - 1][1] - XF
    tr = "fadeblack" if i in (1, len(segs) - 1) else "fade"
    fc += f"[{last}][{i}:v]xfade=transition={tr}:duration={XF}:offset={off:.3f}[x{i}];"; last = f"x{i}"
total = off + segs[-1][1]
fc += f"[{last}]fade=t=out:st={total - .8:.2f}:d=0.8[vout];"
fc += f"[{len(segs)}:a]atrim=0:{total:.3f},afade=t=out:st={total - 2.5:.2f}:d=2.5,loudnorm=I=-14.5:TP=-1.5:LRA=11[aout]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-i", NHAC, "-filter_complex", fc, "-map", "[vout]", "-map", "[aout]",
                "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", OUT], check=True)
json.dump({"tong_giay": round(total, 2), "canh": [[c[0], round(s[1], 2)] for c, s in zip(CANH, segs)]}, open(f"{TMP}/moc.json", "w"))
print("xong", round(total, 2))
