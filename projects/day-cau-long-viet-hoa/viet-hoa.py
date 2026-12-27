# Việt hoá video: xoá chữ Trung (theo kết quả OCR từng khung) rồi viết chữ Việt đúng vị trí, cỡ và màu gốc.
# Dùng: python viet-hoa.py <thư mục khung png> <ocr.json> <tu-dien.json> <thư mục font> <thư mục ra>
import sys, json, re, difflib, glob, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FR, OCR, DIC, FONTS, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
frames = sorted(glob.glob(FR + "/*.png"))
NF = len(frames)
H, W = cv2.imread(frames[0]).shape[:2]
ocr = {int(k): v for k, v in json.load(open(OCR)).items()}
if len(sys.argv) > 6:  # lượt OCR phóng to 2x cho nhãn một chữ (vai/khuỷu/cổ tay)
    for k, v in json.load(open(sys.argv[6])).items(): ocr.setdefault(int(k), []).extend(v)
dic = json.load(open(DIC))
CJK = re.compile(r"[\u4e00-\u9fff]")
norm = lambda s: re.sub(r"[\s,，、/／·.:：°m²]", "", s.replace("顿", "帧").replace("颜", "帧"))
keys = list(dic); nkeys = [norm(k) for k in keys]

def match(t):
    n = norm(t)
    best, sc = None, 0
    for k, nk in zip(keys, nkeys):
        r = difflib.SequenceMatcher(None, n, nk).ratio()
        if r > sc: best, sc = k, r
    return best if sc >= .55 else None

# ---- 1. gom phát hiện thành vệt theo thời gian ----
dets = {}
unk = {}
for f in range(NF):
    for box, t, s in ocr.get(f, []):
        if not CJK.search(t): continue
        k = match(t)
        xs = [p[0] for p in box]; ys = [p[1] for p in box]
        b = np.array([min(xs), min(ys), max(xs), max(ys)], float)
        if k is None: unk.setdefault(t, []).append(f); k = "?" + t
        dets.setdefault(f, []).append((k, b))
tracks = []  # mỗi vệt: key, {f: box}
for f in range(NF):
    for k, b in dets.get(f, []):
        c = (b[:2] + b[2:]) / 2
        best = None
        for tr in tracks:
            if tr["k"] != k or f - tr["last"] > 12 or f in tr["b"]: continue
            pc = (tr["b"][tr["last"]][:2] + tr["b"][tr["last"]][2:]) / 2
            d = np.linalg.norm(pc - c)
            if d < 60 * (1 + (f - tr["last"]) / 4) and (best is None or d < best[0]): best = (d, tr)
        if best: tr = best[1]
        else: tr = {"k": k, "b": {}}; tracks.append(tr)
        tr["b"][f] = b; tr["last"] = f
# lấp chỗ trống, làm mượt, nới đầu/cuối cho đoạn mờ dần
EXT = 6
for tr in tracks:
    fs = sorted(tr["b"])
    full = {}
    for a, b in zip(fs, fs[1:]):
        for f in range(a, b):
            u = (f - a) / (b - a); full[f] = tr["b"][a] * (1 - u) + tr["b"][b] * u
    full[fs[-1]] = tr["b"][fs[-1]]
    sm = {}
    for f in full:
        nb = [full[g] for g in range(f - 3, f + 4) if g in full]
        sm[f] = np.mean(nb, 0)
    # cỡ chữ ổn định: dùng chiều cao trung vị của vệt
    hmed = np.median([v[3] - v[1] for v in sm.values()])
    for f in sm:
        cy = (sm[f][1] + sm[f][3]) / 2; sm[f][1], sm[f][3] = cy - hmed / 2, cy + hmed / 2
    a, b = fs[0], fs[-1]
    if len(fs) >= 3:
        for g in range(1, EXT + 1):
            if a - g >= 0: sm[a - g] = sm[a]
            if b + g < NF: sm[b + g] = sm[b]
    tr["s"] = sm; tr["n"] = len(fs)
# giữ cả vệt chỉ có 1 khung (OCR đọc lệch một lần vẫn phải xoá chữ gốc)
print("vệt:", len(tracks), "| chưa dịch:", {k: len(v) for k, v in unk.items()})

F = lambda w, s: ImageFont.truetype(f"{FONTS}/BeVietnamPro-{w}.ttf", max(8, int(s)))

def draw_label(img, text, box, color, region, weight="Bold", align=None, alpha=1.0, color2=None):
    x0, y0, x1, y1 = box; h = y1 - y0; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    lo, hi = region
    if align is None: align = "l" if x0 < W * .08 else ("r" if x1 > W * .92 else "c")
    size = h * .86; font = F(weight, size)
    while font.getlength(text) > hi - lo and size > h * .5: size *= .95; font = F(weight, size)
    tw = font.getlength(text)
    x = {"l": x0, "r": x1 - tw, "c": cx - tw / 2}[align]
    x = min(max(x, lo), hi - tw)
    asc, desc = font.getmetrics()
    y = cy - asc + (asc - desc * .2) * .5 + desc * .1
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x, y + 1), text, font=font, fill=(0, 10, 14, int(200 * alpha)))
    lay = sh.filter(ImageFilter.GaussianBlur(2.2))
    dl = ImageDraw.Draw(lay)
    if color2 is not None and "," in text:  # tiêu đề hai màu: phần sau dấu phẩy tô màu nhấn như bản gốc
        i = text.index(",") + 1; p1, p2 = text[:i], text[i:]
        dl.text((x, y), p1, font=font, fill=tuple(int(c) for c in color) + (int(255 * alpha),))
        dl.text((x + font.getlength(p1), y), p2, font=font, fill=tuple(int(c) for c in color2) + (int(255 * alpha),))
    else:
        dl.text((x, y), text, font=font, fill=tuple(int(c) for c in color) + (int(255 * alpha),))
    return Image.alpha_composite(img, lay)

def two_tone(bgr, b):
    """Trả về (màu trắng, màu nhấn) nếu dòng chữ gốc có phần trắng bên trái và phần cam/vàng bên phải."""
    x0, y0, x1, y1 = [int(round(v)) for v in b]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 - x0 < 20 or y1 - y0 < 10: return None
    p = bgr[y0:y1, x0:x1].astype(int); B_, G_, R_ = p[..., 0], p[..., 1], p[..., 2]
    wm = (R_ > 170) & (G_ > 170) & (B_ > 160) & (abs(R_ - B_) < 45)
    om = (R_ > 170) & (G_ > 110) & (B_ < 120) & (R_ - B_ > 80)
    if wm.sum() < 25 or om.sum() < 25: return None
    xs = np.arange(x1 - x0)[None, :].repeat(y1 - y0, 0)
    if xs[om].mean() <= xs[wm].mean() + (x1 - x0) * .15: return None
    return p[wm].mean(0)[::-1], p[om].mean(0)[::-1]

def text_color(bgr, b):
    x0, y0, x1, y1 = [int(round(v)) for v in b]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 - x0 < 3 or y1 - y0 < 3: return (230, 240, 240), 0
    p = bgr[y0:y1, x0:x1].reshape(-1, 3).astype(float)
    lum = p @ [.114, .587, .299]
    bg = np.median(lum); hi = lum >= np.percentile(lum, 93)
    c = p[hi].mean(0)[::-1]
    return c, float(np.percentile(lum, 97) - bg)

# ---- kiểu chữ riêng cho tiêu đề mở đầu và khung kết ----
def intro_title(img, text, box, size_k, alpha=1.0, blur=0, align="c", maxw=480):
    x0, y0, x1, y1 = box; h = y1 - y0
    size = h * size_k; font = F("Black", size)
    while font.getlength(text) > maxw: size *= .96; font = F("Black", size)
    tw = font.getlength(text)
    x = (x0 + x1) / 2 - tw / 2 if align == "c" else x1 - tw
    asc, desc = font.getmetrics(); y = (y0 + y1) / 2 - asc * .66
    st = max(3, int(size * .13))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((x, y), text, font=font, fill=(255, 196, 40, 255), stroke_width=st + 3, stroke_fill=(255, 196, 40, 255))
    d.text((x, y), text, font=font, fill=(255, 255, 255, 255), stroke_width=st, stroke_fill=(255, 255, 255, 255))
    d.text((x, y), text, font=font, fill=(27, 58, 120, 255))
    if blur: lay = lay.filter(ImageFilter.BoxBlur(blur))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    return Image.alpha_composite(img, lay)

def gradient_text(img, text, x, y, font, cols, skew=.18, stroke=None):
    tw = int(font.getlength(text)) + 40; asc, desc = font.getmetrics(); th = asc + desc + 20
    m = Image.new("L", (tw, th), 0); ImageDraw.Draw(m).text((10, 10), text, font=font, fill=255)
    g = np.zeros((th, tw, 3), float); u = np.linspace(0, 1, tw)[None, :, None]
    stops = np.array(cols, float)
    seg = np.clip(u * (len(cols) - 1), 0, len(cols) - 1.001); i = seg.astype(int); fr = seg - i
    g[:] = stops[i[..., 0]] * (1 - fr) + stops[i[..., 0] + 1] * fr
    tile = Image.fromarray(g.astype(np.uint8)).convert("RGBA"); tile.putalpha(m)
    sh = Image.new("RGBA", (tw, th), (0, 0, 0, 0)); sh.putalpha(m.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * .8)))
    tile = Image.alpha_composite(sh, tile)
    tile = tile.transform((tw + int(th * skew), th), Image.AFFINE, (1, skew, -th * skew, 0, 1, 0), Image.BICUBIC)
    img.alpha_composite(tile, (int(x - 10), int(y - 10)))
    return img

def end_card(img, boxes):
    # dòng 1: TRÁI TAY (chuyển màu vàng → lục → xanh ngọc), dòng 2: >> CHÉO SÂN (trắng), nhãn: PHÂN TÍCH 3D
    b1 = boxes.get("反手过渡"); b2 = boxes.get("过渡斜线"); b3 = boxes.get("3D鉴赏")
    if b1 is not None:
        h = b1[3] - b1[1]; f1 = F("BlackItalic", h * 1.02)
        gradient_text(img, "TRÁI TAY", b1[0], b1[1] - h * .12, f1, [(255, 236, 60), (150, 240, 70), (60, 230, 220)])
    if b2 is not None:
        h = b2[3] - b2[1]; f2 = F("BlackItalic", h * .98)
        gradient_text(img, "CHÉO SÂN", b2[0], b2[1] - h * .1, f2, [(255, 255, 255), (235, 250, 250)])
    if b3 is not None:  # vẽ lại nguyên nhãn xanh chéo (đo từ khung gốc) rồi viết chữ
        poly = [(286, 266), (581, 250), (581, 293), (286, 307)]
        g = np.zeros((H, W, 3), np.uint8); u = np.clip((np.arange(W) - 286) / 295, 0, 1)[None, :, None]
        g[:] = (np.array([180, 249, 90]) * (1 - u) + np.array([30, 246, 226]) * u).astype(np.uint8)
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(poly, fill=255)
        img.paste(Image.fromarray(g).convert("RGBA"), (0, 0), m)
        f3 = F("Black", 25); t = "PHÂN TÍCH 3D"; tw = f3.getlength(t)
        ImageDraw.Draw(img).text((433 - tw / 2, 278 - f3.getmetrics()[0] * .62), t, font=f3, fill=(14, 38, 40, 255))
    return img

# ---- 2. xử lý từng khung ----
for t in tracks: t["first"], t["lastraw"] = min(t["b"]), max(t["b"])
title_tr = next((t for t in tracks if t["k"] == "反手过渡斜线"), None)
first_title = title_tr["first"] if title_tr else 15
sub_tr = next((t for t in tracks if t["k"] == "3D鉴赏" and t["first"] < 90), None)
END_KEYS = ("反手过渡", "过渡斜线", "3D鉴赏")
END0 = min((f for t in tracks if t["k"] in END_KEYS[:2] for f in t["b"] if f > NF - 40), default=NF)  # khung kết vào bằng cú cắt
inter = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def ov(a, b):  # phần chồng nhau so với hộp nhỏ hơn
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
    return ix / max(1, min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])))

# lượt đầu: độ tương phản chuẩn của từng vệt (để chữ Việt mờ/hiện đúng nhịp chữ gốc)
refs = {}
for f in range(NF):
    act = [(t, t["b"][f]) for t in tracks if f in t["b"]]
    if not act: continue
    bgr = cv2.imread(frames[f])
    for t, b in act: refs.setdefault(id(t), []).append(text_color(bgr, b)[1])
refs = {k: max(10., float(np.percentile(v, 75))) for k, v in refs.items()}

F0, F1 = int(os.environ.get("TU", 0)), int(os.environ.get("DEN", NF))  # chạy lại một đoạn khung
for f in range(F0, min(F1, NF)):
    bgr = cv2.imread(frames[f]); bgr0 = bgr.copy()
    end = f >= END0
    act = [(t, t["s"][f]) for t in tracks if f in t["s"]]
    if f > 90:  # chữ khung kết chỉ có sau cú cắt; chữ HUD không kéo dài sang khung kết
        act = [(t, b) for t, b in act if (t["k"] in END_KEYS) == end or (end and f in t["b"])]
    raw, rawk = [], []
    for box, txt, sc in ocr.get(f, []):
        xs = [p[0] for p in box]; ys = [p[1] for p in box]; raw.append(np.array([min(xs), min(ys), max(xs), max(ys)]))
        rawk.append(match(txt) if CJK.search(txt) else None)
    def covers_other(t, b):  # hộp nội suy/nới thêm đè lên chữ khác đang hiện thật trong khung này
        for rb, rk in zip(raw, rawk):
            if rk == t["k"] or not inter(rb, b): continue
            ix = max(0, min(rb[2], b[2]) - max(rb[0], b[0])) * max(0, min(rb[3], b[3]) - max(rb[1], b[1]))
            if ix > .3 * (rb[2] - rb[0]) * (rb[3] - rb[1]): return True
        return False
    mask = np.zeros((H, W), np.uint8); info = []
    for t, b in act:
        k = t["k"]; pad = 4 if k not in ("反手过渡斜线",) + END_KEYS[:2] else 9
        col, con = text_color(bgr, b)
        if f not in t["b"] and not end and (con / refs.get(id(t), 40) < .3 or covers_other(t, b)): continue  # đoạn nới thêm mà chữ đã tắt
        info.append((t, b, col, con))
        x0, y0, x1, y1 = b
        cv2.rectangle(mask, (int(x0 - pad), int(y0 - pad)), (int(x1 + pad), int(y1 + pad)), 255, -1)
        if k == "3D鉴赏" and end: cv2.rectangle(mask, (280, 245), (590, 312), 255, -1)
    if title_tr is not None and f < first_title:  # tiêu đề đang bay vào, chữ nhoè
        b0 = title_tr["b"][first_title]; cv2.rectangle(mask, (int(b0[0] - 260), int(b0[1] - 10)), (W, int(b0[3] + 50)), 255, -1)
    if sub_tr is not None and f < sub_tr["first"]:
        b0 = sub_tr["b"][sub_tr["first"]]; cv2.rectangle(mask, (int(b0[0] - 120), int(b0[1] - 8)), (W, int(b0[3] + 8)), 255, -1)
    if mask.any():
        bgr = cv2.inpaint(bgr, mask, 6, cv2.INPAINT_TELEA)
        bl = cv2.GaussianBlur(bgr, (0, 0), 3); m3 = cv2.GaussianBlur(mask, (0, 0), 2)[..., None] / 255.
        bgr = (bgr * (1 - m3) + bl * m3).astype(np.uint8)
    img = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA")
    if end:  # khung kết hiện dần theo đúng nhịp chữ gốc
        ek = [(t, b, con) for t, b, _, con in info if t["k"] in END_KEYS]
        ea = float(np.clip(np.mean([con / refs.get(id(t), 40) for t, b, con in ek]) if ek else 0, 0, 1)) ** 1.5
        if ea > .02: img = Image.blend(img, end_card(img.copy(), {t["k"]: b for t, b, _ in ek}), ea)
    if True:
        draw = [x for x in info if not x[0]["k"].startswith("?")]
        drop = set()
        for A in draw:  # chuyển cảnh: hai chữ chồng chỗ thì chỉ hiện một (cũ trước, mới sau điểm giữa)
            for B in draw:
                if A is B or ov(A[1], B[1]) < .25 or A[0]["k"] == B[0]["k"] and A[0]["first"] == B[0]["first"]: continue
                old, new = (A, B) if A[0]["first"] <= B[0]["first"] else (B, A)
                ro, rn = f in old[0]["b"], f in new[0]["b"]
                if ro != rn: drop.add(id(new[0]) if ro else id(old[0])); continue
                mid = (new[0]["first"] + old[0]["lastraw"]) / 2
                drop.add(id(new[0]) if f < mid else id(old[0]))
        draw = [x for x in draw if id(x[0]) not in drop]
        merged = []
        for A in draw:
            for B in draw:
                if A is B or abs((A[1][1] + A[1][3]) / 2 - (B[1][1] + B[1][3]) / 2) > .5 * (A[1][3] - A[1][1]) or A[1][2] - B[1][0] > .5 * (A[1][3] - A[1][1]) or A[1][0] >= B[1][0]: continue
                for sep in ("·", "/", ""):
                    jk = A[0]["k"] + sep + B[0]["k"]
                    if jk in dic and B[1][0] - A[1][2] < 120:
                        ub = np.array([A[1][0], min(A[1][1], B[1][1]), B[1][2], max(A[1][3], B[1][3])])
                        merged.append(({"k": jk, "first": A[0]["first"]}, ub, A[2], min(A[3], B[3]), A[0], B[0]))
        used = {id(m[4]) for m in merged} | {id(m[5]) for m in merged}
        for m in merged:  # xoá cả dấu ngăn cách ở giữa rồi viết một dòng
            x0, y0, x1, y1 = m[1]; mk = np.zeros((H, W), np.uint8); cv2.rectangle(mk, (int(x0 - 4), int(y0 - 4)), (int(x1 + 4), int(y1 + 4)), 255, -1)
            arr = cv2.cvtColor(np.array(img.convert("RGB")), cv2.COLOR_RGB2BGR); arr = cv2.inpaint(arr, mk, 5, cv2.INPAINT_TELEA)
            img = Image.fromarray(cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)).convert("RGBA")
        refs.update({id(m[0]): refs.get(id(m[4]), 40) for m in merged})
        draw = [x for x in draw if id(x[0]) not in used] + [m[:4] for m in merged]
        for t, b, col, con in draw:
            if id(t) in drop: continue
            k = t["k"]; vi = dic[k]
            if k in END_KEYS[:2]: continue  # chữ của khung kết chỉ vẽ ở khung kết
            a = float(np.clip((con / refs.get(id(t), 40) - .25) / .75, 0, 1))
            if k in [m[0]["k"] for m in merged]: a = max(a, .9 if con > 25 else a)
            if k == "反手过渡斜线": img = intro_title(img, vi, b, .9, alpha=a); continue
            if k == "3D鉴赏" and (end or f > 90): continue
            if k == "3D鉴赏": img = intro_title(img, vi, b, .8, alpha=a, align="r", maxw=280); continue
            if a <= .03 or not vi: continue  # mảnh chữ đã gộp vào dòng bên cạnh: chỉ xoá
            h = b[3] - b[1]; cy = (b[1] + b[3]) / 2; lo, hi = 16, W - 16; w = b[2] - b[0]; al = None
            if any(abs(x[1][0] - b[0]) < 5 and abs((x[1][1] + x[1][3]) / 2 - cy) > h for x in draw if x[0] is not t):
                al = "l"; hi = min(hi, b[2] + .6 * w)  # cột chữ canh trái (bảng): giữ canh trái, không tràn sang hình bên phải
            if len(k) <= 2 and not k.startswith("?"): lo, hi = max(lo, b[0] - .35 * w), min(hi, b[2] + .35 * w)  # nhãn ngắn trong ô
            for nb in raw + [x[1] for x in draw if x[0] is not t and id(x[0]) not in drop]:
                if abs((nb[1] + nb[3]) / 2 - cy) > .5 * h or inter(nb, b): continue
                if nb[2] <= b[0] + 2: lo = max(lo, nb[2] + .45 * h)
                elif nb[0] >= b[2] - 2: hi = min(hi, nb[0] - .45 * h)
            tt = two_tone(bgr0, b) if "," in vi else None
            if tt is not None: col, col2 = tt
            else: col2 = None
            img = draw_label(img, vi, b, col, (lo, hi), weight="ExtraBold" if h > 34 else "Bold", alpha=a, color2=col2, align=al)
        if title_tr is not None and f < first_title:
            u = f / max(1, first_title); b0 = title_tr["b"][first_title]
            if u > .15: img = intro_title(img, dic["反手过渡斜线"], b0, .9, alpha=min(1, (u - .15) * 1.6), blur=int((1 - u) * 14))
    img.convert("RGB").save(f"{OUT}/{f + 1:04d}.png")
    if f % 200 == 0: print(f, flush=True)
