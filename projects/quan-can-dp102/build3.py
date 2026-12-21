#!/usr/bin/env python3
"""Video affiliate thử nghiệm (v17) với 4 phần học từ video-shotcraft (Apache-2.0, Vincentwei1021):

  1. Spotlight sản phẩm  : sân khấu tối, vệt đèn quét tìm sản phẩm, mở sáng + đẩy cận, giữ ≥1s.
  2. Thẻ sản phẩm tự điền : khung con trỏ cam chạy trước, từng ô (ảnh, tên, nhãn, sửa lỗi, công dụng,
                            màu, đánh giá, nút) lần lượt rơi vào chỗ; cụm "vấn đề" bị gạch rồi
                            cụm "giải pháp" bật lò xo; bút dạ quét dưới dòng công dụng.
  3. Khớp nhịp nhạc       : nhạc 120 BPM tự tạo, mọi điểm cắt cảnh rơi đúng nhịp (lưới 0,5s),
                            tối đa 3 cú đập toàn màn hình.
  4. Câu âm thanh         : riser -> impact -> sparkle ở lúc lộ sản phẩm và lúc chốt CTA.

Chạy: python3 build3.py v17  ->  out/v17/hf  (rồi: cd out/v17/hf && hyperframes render -o ../../v17.mp4)
"""
import hashlib, html, json, math, shutil, sys

from build import CACHE, D, FPS, SR, dur_of, make_sfx, run
from build2 import CART, FONTS, FX_CSS, LOOK, SFX2, Base, Mix, assemble, find, render_shot, sfx, voice_all

BPM = 120
G = 60 / BPM  # 0.5s một nhịp

SFX2.update({
    # tiếng dâng: nhiễu lọc quét lên + sine trượt cao dần, to dần rồi cắt gọn ở điểm impact
    "riser": "aevalsrc='0.22*sin(2*PI*(180+900*t*t)*t)*t+0.18*(random(0)*2-1)*t*t':d=1.0:s=48000,"
             "highpass=f=300,afade=t=in:d=0.6:curve=exp,volume=1.4",
    "impact": "aevalsrc='0.95*sin(2*PI*(42+160*exp(-t*20))*t)*exp(-t*4)+0.35*(random(0)*2-1)*exp(-t*30)':d=1.2:s=48000",
})


def S(src, t=0, zoom="in"):
    return {"src": src, "in": t, "zoom": zoom}


BLUR = "gblur=sigma=26,eq=brightness=-0.28:saturation=0.8"
# giá lấy từ trang shop (người dùng gửi ảnh): 169.000đ giảm 20% còn 135.200đ, Freeship — có thể đổi theo khuyến mãi
PRICE = dict(old="169.000đ", new="135.200đ", off="-20%", note="*Giá theo khuyến mãi, có thể thay đổi")
COLORS = [("Vàng", "#ffd21f", "vàng"), ("Xanh ngọc", "#3fd1b5", "ngọc"), ("Đỏ", "#e8323c", "đỏ"),
          ("Hồng", "#f7a8c4", "hồng"), ("Đen", "#15171a", "đen"), ("Trắng", "#f4f4f2", "trắng")]

VIDEO = dict(
    title="Mồ hôi tay trơn vợt? Thử DP102",
    formula="[Bảng 1: Review phụ kiện] × [Bảng 2: Sợ trơn tay khi đánh]",
    voice="Hải Đăng",
    brand="ACM TUẤN QUANG",
    beats=[
        dict(kind="broll", vo="Tay ra mồ hôi là cầm vợt trơn tuột?",
             shots=[S("2902", 4.0), S("2890", 0.5, "out")], hl=["mồ", "hôi", "trơn", "tuột?"]),
        dict(kind="broll", vo="Cán cũ bóng lì, đập mạnh một cái là lỏng tay liền.",
             shots=[S("pex:8053940", 0.5), S("2891", 1.0, "out")], hl=["bóng", "lì,", "lỏng"]),
        # spotlight: 3 nhịp quét tìm -> impact -> giọng đọc -> giữ
        dict(kind="spot", vo="Thử cái này nè.", lead=3 * G, hold=1.2, shots=[S("pex:8053314", 1.0)]),
        dict(kind="card", vo="Quấn cán cao su Dolphin DP102.", cv=("2886", 0.3), shots=[S("pex:8053314", 4.0)]),
        dict(kind="card", vo="Mặt nhám bám tay, thấm hút mồ hôi tốt, không nhớp dính.", cv=("2891", 1.0), shots=[S("pex:8053662", 1.0)]),
        dict(kind="card", vo="Có vàng, xanh ngọc, đỏ, hồng, đen và trắng.", cv=("2885", 0.3), shots=[S("pex:8053487", 0.5)]),
        dict(kind="card", vo="Một vỉ mười cuộn, cả nhóm chia nhau mỗi người một màu.", cv=("2878", 0.3), shots=[S("pex:8794912", 1.0)]),
        dict(kind="card", vo="Người mua chấm bốn phẩy tám trên năm sao.", cv=("2890", 1.0), shots=[S("pex:8053653", 1.0)]),
        dict(kind="card", vo="Giờ đang giảm hai mươi phần trăm, lại miễn phí vận chuyển.", price=True, cv=("2884", 0.3), shots=[S("pex:8794913", 1.0)]),
        dict(kind="card", vo="Giá có thể thay đổi theo chương trình khuyến mãi. Thấy một trăm ba mươi lăm nghìn là chốt ngay, kẻo lại về một trăm sáu mươi chín nghìn.",
             urgent=True, tail=G, cv=("2886", 3.5), shots=[S("pex:8794912", 4.0)]),
        dict(kind="cta", vo="Link ở giỏ hàng, bấm vào xem giá nha.", hold=1.0, cv=("2890", 6.0), shots=[S("pex:8053481", 1.0)]),
    ],
)


def snap(t):
    return math.ceil(t / G - 1e-6) * G


def make_bgm(total, duck):
    """House 120 BPM: kick 4/4, clap phách 2-4, hi-hat lệch phách, bass nhảy nửa nhịp. Đoạn spotlight hạ nhạc (breakdown)."""
    out = CACHE / f"bgm3_{total:.2f}_{duck[0]:.2f}_{duck[1]:.2f}.wav"
    if out.exists():
        return out
    b = G
    k = f"0.95*sin(2*PI*(46+150*exp(-mod(t,{b})*30))*mod(t,{b}))*exp(-mod(t,{b})*9)"
    cl = f"0.32*(random(1)*2-1)*exp(-mod(t+{b},{2*b})*24)*lt(mod(t+{b},{2*b}),0.2)"
    hh = f"0.16*(random(0)*2-1)*exp(-mod(t+{b/2},{b})*90)"
    notes = [55.0, 55.0, 65.4, 49.0]
    sel = "+".join(f"{f}*eq(mod(floor(t/{4*b}),4),{i})" for i, f in enumerate(notes))
    bass = f"0.26*sin(2*PI*({sel})*t)*exp(-mod(t+{b/2},{b})*7)"
    stab = f"0.06*(sin(2*PI*2*({sel})*4*t)+sin(2*PI*2*({sel})*5*t))*exp(-mod(t+{b/2},{2*b})*10)"
    a, z = duck
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{k}+{cl}+{hh}+{bass}+{stab}':d={total+0.5:.2f}:s=48000",
         "-af", f"highpass=f=30,lowpass=f=10000,volume=enable='between(t,{a},{z})':volume=0.22,"
                f"afade=t=out:st={max(total-1.2,0):.2f}:d=1.2", "-ac", 2, out])
    return out


CSS = """
#shade { inset:0; background:linear-gradient(rgba(13,15,18,0.55) 0%, transparent 24%, transparent 66%, rgba(13,15,18,0.8) 100%); }
#prog { left:0; top:0; height:12px; width:1080px; background:var(--accent); transform-origin:left center; }
.wd { left:40px; right:40px; top:1120px; text-align:center; font-weight:800; font-size:100px; line-height:1; text-transform:uppercase;
  color:#fff; -webkit-text-stroke:4px #0d0f12; paint-order:stroke fill; text-shadow:0 10px 30px rgba(0,0,0,0.6); }
.wd.hl { color:var(--accent); font-size:116px; }
.cap { left:70px; right:70px; top:1512px; text-align:center; }
.cap span { display:inline; background:#f4f1ec; color:#0d0f12; font-weight:700; font-size:36px; line-height:1.4; padding:3px 14px; border-radius:10px; }
.flash { inset:0; background:#fff; }

/* ---- 1. spotlight ---- */
#stage { inset:0; background:#0d0f12; overflow:hidden; }
#stage .prod { position:absolute; left:130px; top:400px; width:820px; height:820px; border-radius:36px; overflow:hidden;
  background:url(assets/hero.jpg) center/cover; box-shadow:0 40px 90px rgba(0,0,0,0.7); }
#stage .dark { position:absolute; inset:0; --sx:160px; --sy:700px; --sr:230px;
  background:radial-gradient(circle at var(--sx) var(--sy), rgba(13,15,18,0) 0, rgba(13,15,18,0) var(--sr),
             rgba(13,15,18,0.94) calc(var(--sr) + 190px)); }
#stage .beam { position:absolute; left:240px; top:-140px; width:600px; height:1500px; transform-origin:50% 0; transform:rotate(38deg);
  background:linear-gradient(rgba(255,226,180,0.34), rgba(255,200,140,0.06) 80%, transparent);
  clip-path:polygon(44% 0, 56% 0, 100% 100%, 0 100%); mix-blend-mode:screen; filter:blur(6px); }
#stage .lab { position:absolute; left:0; right:0; top:1262px; text-align:center; font-weight:700; font-size:36px; letter-spacing:0.32em; color:#d6d1c9; }
#stage .big { position:absolute; left:0; right:0; top:1305px; text-align:center; font-weight:800; font-size:150px; line-height:1; color:var(--accent);
  text-shadow:0 10px 40px rgba(255,122,26,0.35); }
#stage .brand { position:absolute; left:0; right:0; top:300px; text-align:center; font-weight:800; font-size:32px; letter-spacing:0.3em; color:#8b867f; }

/* ---- 2. thẻ sản phẩm tự điền ---- */
#card { left:60px; top:282px; width:960px; height:1210px; background:#f4f1ec; color:#0d0f12; border-radius:34px;
  box-shadow:0 40px 100px rgba(0,0,0,0.55); transform-origin:50% 40%; }
#card .f { position:absolute; left:40px; right:40px; }
#card .sk { position:absolute; inset:0; background:#dedad3; border-radius:14px; }
#card .ct { position:relative; height:100%; }
#card .img { top:36px; height:270px; }
#cardvid { left:100px; top:318px; width:880px; height:270px; border-radius:20px; object-fit:cover; transform-origin:440px 448px; }
#card .ttl { top:322px; height:84px; }
#card .ttl .ct { font-weight:800; font-size:72px; line-height:84px; text-transform:uppercase; white-space:nowrap; }
#card .pills { top:416px; height:58px; }
#card .pills .ct { display:flex; gap:14px; }
#card .pill { background:#0d0f12; color:#f4f1ec; font-weight:700; font-size:32px; line-height:58px; padding:0 22px; border-radius:999px; }
#card .fix { top:490px; height:96px; }
#card .fix .old { position:absolute; left:0; top:0; font-weight:800; font-size:66px; line-height:96px; color:#6d6a65; text-transform:uppercase; white-space:nowrap; transform-origin:left center; }
#card .fix .old i { position:absolute; left:-6px; right:-6px; top:50%; height:9px; margin-top:-4px; background:#e0262f; border-radius:5px; transform-origin:left center; }
#card .fix .new { position:absolute; left:0; top:0; font-weight:800; font-size:74px; line-height:96px; color:var(--accent); text-transform:uppercase; white-space:nowrap; transform-origin:left center; opacity:0; }
#card .ln { height:58px; }
#card .ln .ct { font-weight:700; font-size:46px; line-height:58px; white-space:nowrap; }
#card .ln .mk { position:absolute; left:-8px; top:6px; height:46px; background:rgba(255,122,26,0.28); border-radius:6px; transform-origin:left center; }
#card .l1 { top:596px; } #card .l2 { top:660px; }
#card .l1 .mk { width:420px; } #card .l2 .mk { width:340px; }
#card .sw { top:734px; height:80px; }
#card .sw .ct { display:flex; gap:22px; align-items:center; }
#card .sw i { width:72px; height:72px; border-radius:50%; border:4px solid #fff; box-shadow:0 4px 14px rgba(0,0,0,0.25); }
#card .rt { top:830px; height:70px; }
#card .rt .ct { display:flex; align-items:baseline; gap:18px; font-weight:800; }
#card .rt b { font-size:66px; line-height:70px; color:var(--accent); }
#card .rt span { font-weight:700; font-size:34px; color:#6d6a65; text-transform:uppercase; letter-spacing:0.06em; }
#card .btn { top:1090px; height:96px; border-radius:22px; overflow:hidden; background:#d6d1c9; }
#card .btn .fill { position:absolute; inset:0; background:var(--accent); transform-origin:left center; }
#card .pr { top:916px; height:158px; }
#card .pr .old { position:absolute; left:0; top:0; font-weight:700; font-size:50px; line-height:60px; color:#6d6a65; transform-origin:left center; }
#card .pr .old i { position:absolute; left:-4px; right:-4px; top:50%; height:6px; margin-top:-3px; background:#e0262f; border-radius:3px; transform-origin:left center; }
#card .pr .new { position:absolute; left:0; top:44px; font-weight:800; font-size:104px; line-height:104px; color:var(--accent); transform-origin:left 70%; opacity:0; }
#card .pr .off { position:absolute; left:430px; top:66px; background:#e0262f; color:#fff; font-weight:800; font-size:44px; padding:2px 16px; border-radius:12px; opacity:0; }
#card .pr .fs { position:absolute; left:590px; top:66px; background:#0d0f12; color:#f4f1ec; font-weight:800; font-size:44px; padding:2px 18px; border-radius:12px; opacity:0; }
#card .pr .nt { position:absolute; right:0; top:14px; font-weight:500; font-size:24px; color:#8b867f; }
#card .btn .ct { display:flex; align-items:center; justify-content:center; gap:18px; font-weight:800; font-size:54px; color:#0d0f12; }
#cur { position:absolute; left:0; top:0; width:100px; height:100px; border:5px solid var(--accent); border-radius:18px;
  box-shadow:0 0 0 8px rgba(255,122,26,0.18), 0 0 26px rgba(255,122,26,0.55); }
#cur em { position:absolute; right:-5px; top:-38px; background:var(--accent); color:#0d0f12; font-style:normal; font-weight:800; font-size:24px;
  letter-spacing:0.1em; padding:2px 10px; border-radius:8px 8px 0 0; }
"""

# toạ độ các ô trong thẻ (left, top, width, height) — con trỏ nhảy theo bảng này
BOX = {"img": (40, 36, 880, 270), "ttl": (40, 322, 880, 84), "pills": (40, 416, 880, 58), "fix": (40, 490, 880, 96),
       "l1": (40, 596, 880, 58), "l2": (40, 660, 880, 58), "sw": (40, 734, 880, 80), "rt": (40, 830, 880, 70),
       "pr": (40, 916, 880, 158),
       "btn": (40, 1090, 880, 96)}


class Aff(Base):
    css = CSS

    def cursor_to(self, key, t):
        x, y, w, h = BOX[key]
        p = 12
        self.a(f"tl.to('#cur',{{x:{x-p},y:{y-p},width:{w+2*p},height:{h+2*p},duration:0.2,ease:'power2.inOut'}},{t-0.2:.3f});")

    def land(self, key, t, mode="rise", dy=22):
        """Ô rơi vào chỗ: bộ xương xám mờ đi, nội dung trồi lên/bật ra."""
        self.cursor_to(key, t)
        self.a(f"tl.to('#card .{key} .sk',{{opacity:0,duration:0.25}},{t+0.05:.3f});")
        if mode == "pop":
            self.a(f"tl.fromTo('#card .{key} .ct',{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:'back.out(2.4)'}},{t+0.05:.3f});")
        else:
            self.a(f"tl.fromTo('#card .{key} .ct',{{y:{dy},opacity:0,filter:'blur(6px)'}},{{y:0,opacity:1,filter:'blur(0px)',duration:0.45,ease:'expo.out'}},{t+0.05:.3f});")
        self.A.add(sfx("tick"), t, 0.5)

    def build(self):
        T, B = self.total, self.beats
        self.e(f"<div id='shade' class='clip' data-start='0' data-duration='{T}'></div>")
        self.e(f"<div id='prog' class='clip' data-start='0' data-duration='{T}'></div>")
        self.a(f"tl.fromTo('#prog',{{scaleX:0}},{{scaleX:1,duration:{T},ease:'none'}},0);")
        slams = 0

        # --- 0. mở đầu b-roll, chữ nhảy ---
        for bi, b in enumerate(B):
            if b["kind"] != "broll":
                continue
            self.vo(b)
            hl = {x.lower() for x in b.get("hl", [])}
            ws = b["words"]
            for wi, w in enumerate(ws):
                s = b["start"] + w[1]
                e = b["start"] + ws[wi + 1][1] if wi + 1 < len(ws) else b["start"] + b["dur"] - 0.02
                is_hl = w[0].lower() in hl
                wid = f"w{bi}_{wi}"
                self.e(f"<div id='{wid}' class='wd{' hl' if is_hl else ''} clip' data-start='{s:.3f}' data-duration='{max(e-s,0.05):.3f}'>"
                       f"{html.escape(w[0].rstrip('?.,'))}</div>")
                if is_hl:
                    self.a(f"tl.fromTo('#{wid}',{{scale:1.7,rotation:-5}},{{scale:1,rotation:0,duration:0.14,ease:'back.out(3)'}},{s:.3f});")
                    self.A.add(sfx("pop"), s, 0.45)
                else:
                    self.a(f"tl.fromTo('#{wid}',{{scale:0.75,y:20}},{{scale:1,y:0,duration:0.08,ease:'power2.out'}},{s:.3f});")
        B = [b for b in B if b["kind"] != "broll"]  # từ đây: spot, card..., cta

        # --- 1. spotlight sản phẩm ---
        b = B[0]
        st, du = b["start"], b["dur"]
        imp = st + b["lead"]  # đúng nhịp
        self.vo(b)
        self.e(f"<div id='stage' class='clip' data-start='{st}' data-duration='{du}'><div class='brand'>{html.escape(self.cfg['brand'])}</div>"
               f"<div class='prod'></div><div class='beam'></div><div class='dark'></div>"
               f"<div class='lab'>QUẤN CÁN CAO SU</div><div class='big'>DOLPHIN DP102</div></div>")
        sweep = imp - st
        self.a(f"tl.fromTo('#stage .dark',{{'--sx':'150px','--sy':'640px','--sr':'200px'}},"
               f"{{'--sx':'900px','--sy':'1180px','--sr':'230px',duration:{sweep*0.55:.3f},ease:'sine.inOut'}},{st});")
        self.a(f"tl.to('#stage .dark',{{'--sx':'540px','--sy':'900px','--sr':'300px',duration:{sweep*0.45:.3f},ease:'power2.out'}},{st+sweep*0.55:.3f});")
        self.a(f"tl.fromTo('#stage .beam',{{rotation:38}},{{rotation:-30,duration:{sweep*0.55:.3f},ease:'sine.inOut'}},{st});")
        self.a(f"tl.to('#stage .beam',{{rotation:0,duration:{sweep*0.45:.3f},ease:'power2.out'}},{st+sweep*0.55:.3f});")
        # impact: đèn bật sáng hẳn, sản phẩm đẩy cận rồi thở chậm
        self.a(f"tl.to('#stage .dark',{{'--sr':'900px',duration:0.35,ease:'power3.out'}},{imp:.3f});")
        self.a(f"tl.to('#stage .beam',{{opacity:0,duration:0.4}},{imp:.3f});")
        self.a(f"tl.fromTo('#stage .prod',{{scale:0.9}},{{scale:1,duration:0.4,ease:'back.out(1.6)',immediateRender:false}},{imp:.3f});")
        self.a(f"tl.to('#stage .prod',{{scale:1.05,duration:{st+du-imp-0.4:.3f},ease:'none'}},{imp+0.4:.3f});")
        self.a(f"tl.fromTo('#stage .lab',{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3}},{imp+0.1:.3f});")
        self.a(f"tl.fromTo('#stage .big',{{scale:1.6,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:'power4.in'}},{imp:.3f});")
        self.e(f"<div id='fls' class='flash clip' data-start='{imp:.3f}' data-duration='0.16'></div>")
        self.a(f"tl.fromTo('#fls',{{opacity:0.8}},{{opacity:0,duration:0.16,immediateRender:false}},{imp:.3f});")
        self.a(f"tl.fromTo('#root',{{x:-16,y:10}},{{x:0,y:0,duration:0.24,ease:'rough({{strength:4,points:10}})',immediateRender:false}},{imp:.3f});")
        slams += 1
        self.sparkle("spk1", imp + 0.1, st + du - imp - 0.1, box=(130, 400, 820, 820), n=22)
        self.A.add(sfx("riser"), imp - 1.0, 0.8)
        self.A.add(sfx("impact"), imp, 0.95)
        self.A.add(sfx("shimmer"), imp + 0.05, 0.6)
        self.word_caps(b, 90, True, "tl.fromTo('#ID',{y:14,scale:0.85},{y:0,scale:1,duration:0.08,ease:'power2.out'},T0);")

        # --- 2. thẻ sản phẩm tự điền (b2..b6) ---
        c0 = B[1]["start"]
        cend = T
        sk = "<div class='sk'></div>"
        pills = "".join(f"<div class='pill'>{x}</div>" for x in ("CAO SU", "VỈ 10 CUỘN", "DÀI 1150MM"))
        sw = "".join(f"<i style='background:{c}'></i>" for _, c, _ in COLORS)
        self.e(f"<div id='card' class='clip' data-start='{c0}' data-duration='{cend-c0:.3f}'>"
               f"<div class='f img'>{sk}<div class='ct'></div></div>"
               f"<div class='f ttl'>{sk}<div class='ct'>Quấn cán Dolphin DP102</div></div>"
               f"<div class='f pills'>{sk}<div class='ct'>{pills}</div></div>"
               f"<div class='f fix'>{sk}<div class='ct'><div class='old'>Cán trơn tuột<i></i></div><div class='new'>Bám tay · không nhớp</div></div></div>"
               f"<div class='f ln l1'>{sk}<div class='ct'><div class='mk'></div>Thấm hút mồ hôi tốt</div></div>"
               f"<div class='f ln l2'>{sk}<div class='ct'><div class='mk'></div>Cao su mềm, êm tay</div></div>"
               f"<div class='f sw'>{sk}<div class='ct'>{sw}</div></div>"
               f"<div class='f rt'>{sk}<div class='ct'><b>★ <em style='font-style:normal' id='rv'>0,0</em>/5</b><span>Đánh giá người mua</span></div></div>"
               f"<div class='f pr'>{sk}<div class='ct'><div class='old'>{PRICE['old']}<i></i></div><div class='new'>{PRICE['new']}</div>"
               f"<div class='off'>{PRICE['off']}</div><div class='fs'>FREESHIP</div><div class='nt'>{html.escape(PRICE['note'])}</div></div></div>"
               f"<div class='f btn'><div class='fill'></div><div class='ct'>{CART.format(s=58, c='#0d0f12')}LINK Ở GIỎ HÀNG</div></div>"
               f"<div id='cur'><em>DP102</em></div></div>")
        # khung ảnh = video quay thật, đặt ngay trên thẻ, đi theo đúng chuyển động của thẻ
        self.e(f"<video id='cardvid' class='clip' src='cardvid.mp4' muted playsinline data-start='{c0}' data-duration='{cend-c0:.3f}'></video>")
        for sel in ("#card", "#cardvid"):
            self.a(f"tl.fromTo('{sel}',{{y:60,scale:0.94}},{{y:0,scale:1,duration:0.4,ease:'expo.out'}},{c0});")
            self.a(f"tl.to('{sel}',{{scale:1.03,duration:{cend-c0-0.6:.3f},ease:'sine.inOut'}},{c0+0.45:.3f});")
        self.a(f"tl.fromTo('#card',{{opacity:0}},{{opacity:1,duration:0.3}},{c0});")
        self.a(f"tl.fromTo('#cardvid',{{opacity:0,filter:'blur(8px)'}},{{opacity:1,filter:'blur(0px)',duration:0.45,ease:'expo.out'}},{c0+0.4:.3f});")
        x, y, w, h = BOX["img"]
        self.a(f"tl.set('#cur',{{x:{x-12},y:{y-12},width:{w+24},height:{h+24}}},{c0});")
        self.A.add(sfx("whoosh"), c0 - 0.2, 0.7)

        b2, b3, b4, bp, b5, bpr, bu, b6 = B[1:9]
        for bb in (b2, b3, b4, bp, b5, bpr, bu, b6):
            self.vo(bb)
        w = lambda bb, word, n=1: find(word, bb["words"], self.w0(bb), n)
        self.cursor_to("img", c0 + 0.35)
        self.a(f"tl.to('#card .img .sk',{{opacity:0,duration:0.25}},{c0+0.4:.3f});")
        self.A.add(sfx("tick"), c0 + 0.35, 0.5)
        self.land("ttl", w(b2, "Dolphin"))
        self.land("pills", w(b2, "cao"), "pop")
        # cụm sửa lỗi: hiện "cán trơn tuột" -> gạch -> "bám tay" bật lò xo
        t_fix = b3["start"] + 0.05
        self.cursor_to("fix", t_fix + 0.05)
        self.a(f"tl.to('#card .fix .sk',{{opacity:0,duration:0.2}},{t_fix:.3f});")
        self.a(f"tl.fromTo('#card .fix .old',{{y:20,opacity:0}},{{y:0,opacity:1,duration:0.3,ease:'expo.out'}},{t_fix:.3f});")
        t_b = w(b3, "bám")
        self.a(f"tl.fromTo('#card .fix .old i',{{scaleX:0}},{{scaleX:1,duration:0.18,ease:'power2.in'}},{t_b-0.25:.3f});")
        self.a(f"tl.to('#card .fix .old',{{scale:0.5,opacity:0,y:-30,duration:0.22,ease:'power2.in'}},{t_b-0.05:.3f});")
        self.a(f"tl.fromTo('#card .fix .new',{{scale:1.25,opacity:0}},{{scale:1,opacity:1,duration:0.45,ease:'back.out(2.6)',immediateRender:false}},{t_b+0.05:.3f});")
        self.A.add(sfx("slash"), t_b - 0.25, 0.6)
        self.A.add(sfx("pop"), t_b + 0.05, 0.6)
        for key, word in (("l1", "thấm"), ("l2", "nhớp")):
            t = w(b3, word)
            if key == "l2":
                t = max(t, w(b3, "thấm") + 0.7)
            self.land(key, t)
            self.a(f"tl.fromTo('#card .{key} .mk',{{scaleX:0}},{{scaleX:1,duration:0.2,ease:'power2.out'}},{t+0.3:.3f});")
        self.cursor_to("sw", w(b4, "vàng"))
        self.a(f"tl.to('#card .sw .sk',{{opacity:0,duration:0.2}},{w(b4, 'vàng'):.3f});")
        for i, (_, _, word) in enumerate(COLORS):
            t = w(b4, word)
            self.a(f"tl.fromTo('#card .sw i:nth-child({i+1})',{{scale:0}},{{scale:1,duration:0.35,ease:'back.out(3)'}},{t:.3f});")
            self.A.add(sfx("pop"), t, 0.35)
        t_p = w(bp, "mười")  # nhấn lại nhãn VỈ 10 CUỘN
        self.cursor_to("pills", t_p)
        self.a(f"tl.fromTo('#card .pill:nth-child(2)',{{scale:1,backgroundColor:'#0d0f12'}},{{scale:1.18,backgroundColor:'#ff7a1a',duration:0.25,ease:'back.out(3)',immediateRender:false}},{t_p:.3f});")
        self.a(f"tl.to('#card .pill:nth-child(2)',{{scale:1,duration:0.3}},{t_p+0.6:.3f});")
        self.A.add(sfx("pop"), t_p, 0.5)
        self.a(f"tl.fromTo('#card .sw i',{{y:0}},{{y:-14,duration:0.12,yoyo:true,repeat:1,stagger:0.08,ease:'power2.out',immediateRender:false}},{w(bp, 'màu'):.3f});")
        t_r = w(b5, "chấm")
        self.land("rt", t_r)
        self.a(f"(function(){{const el=document.querySelector('#rv');const o={{v:0}};"
               f"tl.fromTo(o,{{v:0}},{{v:4.8,duration:1.1,ease:'power2.out',onUpdate:()=>{{el.textContent=o.v.toFixed(1).replace('.',',');}}}},{t_r+0.1:.3f});}})();")
        for k in range(7):
            self.A.add(sfx("tick"), t_r + 0.15 + k * 0.13, 0.3)
        # giá: giá gốc hiện -> giữ cho đọc -> gạch, thu nhỏ -> giá mới bật lò xo + chip -20% + FREESHIP
        t0 = bpr["start"] + 0.05
        self.land("pr", t0)
        t_g = max(w(bpr, "giảm"), t0 + 0.7)
        self.a(f"tl.fromTo('#card .pr .old i',{{scaleX:0}},{{scaleX:1,duration:0.18,ease:'power2.in'}},{t_g-0.2:.3f});")
        self.a(f"tl.to('#card .pr .old',{{scale:0.7,duration:0.2,ease:'power2.in'}},{t_g:.3f});")
        self.a(f"tl.fromTo('#card .pr .new',{{scale:1.3,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:'back.out(2.4)',immediateRender:false}},{t_g+0.05:.3f});")
        self.a(f"tl.fromTo('#card .pr .off',{{x:-30,opacity:0}},{{x:0,opacity:1,duration:0.25,ease:'back.out(2)',immediateRender:false}},{t_g+0.25:.3f});")
        t_m = w(bpr, "miễn")
        self.a(f"tl.fromTo('#card .pr .fs',{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:'back.out(2.6)',immediateRender:false}},{t_m:.3f});")
        self.A.add(sfx("slash"), t_g - 0.2, 0.5)
        self.A.add(sfx("stamp"), t_g + 0.05, 0.8)
        self.A.add(sfx("ding"), t_g + 0.1, 0.4)
        self.A.add(sfx("pop"), t_m, 0.5)
        # nhắc giá thay đổi: ghi chú sáng lên, giá mới nhấp nháy, giá gốc rung đỏ
        t_n = w(bu, "thay")
        self.a(f"tl.fromTo('#card .pr .nt',{{color:'#8b867f',scale:1}},{{color:'#e0262f',scale:1.15,transformOrigin:'right center',duration:0.25,ease:'back.out(2)',immediateRender:false}},{t_n:.3f});")
        t_l = w(bu, "lăm")
        self.a(f"tl.to('#card .pr .new',{{scale:1.15,duration:0.18,yoyo:true,repeat:3,ease:'sine.inOut'}},{t_l-0.3:.3f});")
        self.A.add(sfx("pop"), t_l - 0.3, 0.5)
        t_c = w(bu, "chín")
        self.a(f"tl.fromTo('#card .pr .old',{{x:0,color:'#6d6a65'}},{{x:8,color:'#e0262f',duration:0.06,yoyo:true,repeat:7,ease:'none',immediateRender:false}},{t_c-0.5:.3f});")
        self.A.add(sfx("tick"), t_c - 0.5, 0.6)
        # CTA: riser -> impact (đúng nhịp, đầu b6) -> sparkle; nút tô cam từ trái sang
        imp2 = b6["start"]
        self.cursor_to("btn", imp2)
        self.a(f"tl.to('#cur',{{opacity:0,duration:0.25}},{imp2+0.1:.3f});")
        self.a(f"tl.fromTo('#card .btn .fill',{{scaleX:0}},{{scaleX:1,duration:0.3,ease:'power2.out'}},{imp2:.3f});")
        self.a(f"tl.fromTo('#card .btn',{{scale:0.94}},{{scale:1,duration:0.4,ease:'back.out(2.5)',immediateRender:false}},{imp2:.3f});")
        self.a(f"tl.to('#card .btn',{{scale:1.04,duration:0.25,yoyo:true,repeat:{max(int((T-imp2-0.6)/0.5),1)},ease:'sine.inOut',immediateRender:false}},{imp2+0.5:.3f});")
        self.e(f"<div id='fl2' class='flash clip' data-start='{imp2:.3f}' data-duration='0.14'></div>")
        self.a(f"tl.fromTo('#fl2',{{opacity:0.6}},{{opacity:0,duration:0.14,immediateRender:false}},{imp2:.3f});")
        self.a(f"tl.fromTo('#root',{{x:14,y:-8}},{{x:0,y:0,duration:0.22,ease:'rough({{strength:4,points:10}})',immediateRender:false}},{imp2:.3f});")
        slams += 1
        self.sparkle("spk2", imp2 + 0.1, T - imp2 - 0.1, box=(80, 1494, 920, 16), n=14)
        self.A.add(sfx("riser"), imp2 - 1.0, 0.8)
        self.A.add(sfx("impact"), imp2, 0.85)
        self.A.add(sfx("shimmer"), imp2 + 0.05, 0.6)
        self.A.add(sfx("ding"), imp2 + 0.1, 0.45)
        for bi in range(1, 9):
            self.word_caps(B[bi], 100 + bi, True, "tl.fromTo('#ID',{y:14,scale:0.85},{y:0,scale:1,duration:0.08,ease:'power2.out'},T0);")
        assert slams <= 3
        # cắt cảnh b-roll: phồng nhẹ nền + swish (chỉ lớp nền, không tính là cú đập toàn màn)
        for i, c in enumerate(self.cuts):
            if i:
                self.A.add(sfx("swish"), c - 0.04, 0.35)


def main(vid="v17"):
    cfg = VIDEO
    OUT = D / "out" / vid
    HF = OUT / "hf"
    CACHE.mkdir(exist_ok=True)
    HF.mkdir(parents=True, exist_ok=True)
    shutil.copytree(D / "fonts", HF / "assets" / "fonts", dirs_exist_ok=True)
    run(["ffmpeg", "-v", "error", "-y", "-i", D / "img/2280385f-image.jpg", "-vf", "crop=1110:990:48:100,scale=900:-2", "-q:v", "3", HF / "assets/hero.jpg"])
    run(["ffmpeg", "-v", "error", "-y", "-i", D / "img/5f9ed706-image.jpg", "-vf", "crop=1090:420:60:700,scale=1000:-2", "-q:v", "3", HF / "assets/card.jpg"])
    make_sfx()

    vo = voice_all(cfg["beats"], cfg["voice"], 1.0)
    t, beats = 0.0, []
    for s, (wav, words) in zip(cfg["beats"], vo):
        lead = s.get("lead", 0)
        dur = snap(lead + dur_of(wav) + 0.12 + s.get("hold", 0) + s.get("tail", 0))  # mỗi đoạn dài tròn số nhịp
        beats.append(dict(s, start=round(t, 4), dur=dur, words=words, wav=wav, vo_at=lead))
        t += dur
    total = round(t, 4)

    parts, durs, cuts = [], [], []
    for b in beats:
        n = len(b["shots"])
        per = snap(b["dur"] / n) if n > 1 else b["dur"]
        acc = 0.0
        for si, sh in enumerate(b["shots"]):
            d = per if si < n - 1 else b["dur"] - acc
            look = LOOK["kinetic"] if b["kind"] == "broll" else f"{LOOK['split']},{BLUR}"
            key = hashlib.md5(json.dumps([sh, d, look, "aff"], sort_keys=True).encode()).hexdigest()[:10]
            out = CACHE / f"shot4_{key}.mp4"
            render_shot(sh, d, look, 0.08, out)
            parts.append(out)
            durs.append(d)
            cuts.append(round(b["start"] + acc, 3))
            acc += d
    assemble(parts, durs, None, HF / "bg.mp4")
    # video quay thật cho khung ảnh của thẻ: mỗi đoạn thẻ một cảnh, đổi cảnh đúng nhịp
    cparts = []
    for b in beats:
        if not b.get("cv"):
            continue
        n, t0 = b["cv"]
        src = D / "proxy" / f"IMG_{n}.mp4"
        avail = dur_of(src) - t0 - 0.05
        slow = f"setpts={b['dur']/avail:.4f}*PTS," if avail < b["dur"] else ""
        o = CACHE / f"cv_{n}_{t0}_{b['dur']}.mp4"
        if not o.exists():
            run(["ffmpeg", "-v", "error", "-y", "-ss", t0, "-i", src, "-t", b["dur"], "-vf",
                 f"{slow}fps={FPS},scale=1320:405:force_original_aspect_ratio=increase,crop=1320:405,{LOOK['split']}",
                 "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", FPS, o])
        cparts.append(o)
    lst = HF / "cv.txt"
    lst.write_text("".join(f"file '{p}'\n" for p in cparts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", HF / "cardvid.mp4"])

    A = Mix()
    Gx = Aff(cfg, beats, cuts, total, A)
    Gx.build()
    sp = next(b for b in beats if b["kind"] == "spot")
    A.add(make_bgm(total, (sp["start"], sp["start"] + sp["lead"])), 0, 0.42)
    A.render(total, HF / "mix.wav")
    (HF / "index.html").write_text(Gx.page(), encoding="utf-8")
    off = [round((c / G) % 1 * G, 3) for c in cuts]
    print(f"{vid}: total {total:.2f}s, {len(parts)} cảnh; lệch nhịp các điểm cắt: {off}")
    for b in beats:
        print(f"  {b['start']:6.2f} {b['dur']:5.2f}  [{b['kind']}] {b['vo']}")


if __name__ == "__main__":
    main(*(sys.argv[1:] or ["v17"]))
