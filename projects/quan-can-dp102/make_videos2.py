"""Sinh videos2.json: đợt 3, giọng VieNeu Hải Đăng, mỗi video một phong cách edit.

Lưới 9 ô — Bảng 1: KÊNH CẦU LÔNG ĐÁNH ĐÔI × Bảng 2: DÂN CẦU LÔNG PHONG TRÀO.
Chỉ dùng thông tin sản phẩm từ mô tả shop (cao su mềm êm, nhám bám rít không nhớp dính,
thấm hút mồ hôi, đàn hồi hạn chế nhão/bở, ~1,15 m/cuộn, vỉ 10 cuộn, 6 màu).
"""
import json


def S(src, t=0, zoom="in"):
    return {"src": src, "in": t, "zoom": zoom}


def SP(a, b):
    return {"split": [a, b]}


def B(vo, shots, **kw):
    return dict(vo=vo, shots=shots, **kw)


CTA = "Link ở giỏ hàng nha."

videos = {
    # ---------- phong cách 1: KINETIC (chữ nhảy, cắt nhanh) ----------
    "v11": dict(
        style="kinetic",
        title="Đập mãi không mạnh? Xem lại tay cầm",
        formula="[Bảng 1: Kỹ thuật đánh cầu] × [Bảng 2: Muốn lên trình nhanh]",
        beats=[
            B("Đập cầu mãi mà không mạnh? Khoan đổi vợt đã, lỗi có khi nằm ở chính tay cầm của bạn.",
              [S("2904", 0.3), S("2890", 0.5, "out"), S("2902", 0.5)],
              kw="ĐẬP MÃI|KHÔNG MẠNH?", kw_at="Đập", mood="neg", bright=True, hl=["mạnh", "tay", "cầm"]),
            B("Nhiều người siết chặt cán suốt cả pha cầu, từ lúc chờ cho tới lúc đánh.",
              [S("px:38079", 1.0), S("2902", 4.0)],
              kw="SIẾT CHẶT|CẢ PHA", kw_at="siết", mood="neg", hl=["siết", "chặt"]),
            B("Cổ tay cứng đơ, cú đánh mất hết độ vẩy, đánh xong còn nhanh mỏi tay.",
              [S("px:38079", 5.0, "out"), S("px:20106", 2.0)],
              kw="CỔ TAY|CỨNG ĐƠ", kw_at="Cổ", mood="neg", hl=["cứng", "đơ", "vẩy"]),
            B("Mẹo nhỏ: cầm lỏng tay khi chờ cầu, chỉ siết lại đúng lúc chạm cầu. Lỏng thì cổ tay mới vẩy được.",
              [S("2890", 0.5), S("2891", 2.0, "out"), S("2890", 6.0)],
              kw="LỎNG KHI CHỜ|SIẾT KHI CHẠM", kw_at="Mẹo", hl=["lỏng", "siết", "chạm"],
              katana=["SIẾT CHẶT|CẢ PHA CẦU", "LỎNG KHI CHỜ|SIẾT KHI CHẠM"]),
            B("Nhưng cán trơn mồ hôi thì đâu ai dám cầm lỏng, sợ vợt bay luôn.",
              [S("px:20106", 6.0), S("2902", 2.5, "out")],
              kw="CÁN TRƠN|SAO DÁM LỎNG", kw_at="trơn", mood="neg", hl=["trơn", "mồ", "hôi"]),
            B("Mình quấn Dolphin DP102: cao su mềm êm, mặt nhám, bám rít, thấm hút mồ hôi.",
              [S("2882", 0.5), S("img:2d7f6db2"), S("2891", 4.0)],
              kw="DOLPHIN|DP102", kw_at="Dolphin", sparkle=True, hl=["Dolphin", "DP102", "nhám", "bám", "rít", "thấm"]),
            B("Cầm lỏng tay mà vợt vẫn chắc, cứ thế tập cho quen tay.",
              [S("2890", 3.0, "out"), S("2884", 1.0)],
              kw="LỎNG TAY|VẪN CHẮC", kw_at="lỏng", hl=["lỏng", "chắc"]),
            B("Thử ngay buổi tập tới đi. " + CTA,
              [S("2878", 1.0), S("2884", 3.0, "out")],
              kw="THỬ NGAY|BUỔI TỚI", kw_at="Link", mood="cta", hl=["thử", "Link"], tail=0.7),
        ]),
    # ---------- phong cách 2: SPLIT / CHECKLIST ----------
    "v12": dict(
        style="split",
        title="3 dấu hiệu nên thay quấn cán ngay",
        formula="[Bảng 1: Thể lực & phòng chấn thương] × [Bảng 2: Sợ đau tay, chấn thương]",
        header=["CHECK NHANH CÂY VỢT", "3 dấu hiệu phải thay cán"],
        beats=[
            B("Ba dấu hiệu cho thấy bạn nên thay quấn cán ngay, kẻo tay chịu thiệt.",
              [SP(S("2902", 0.5), S("2890", 0.5)), SP(S("2904", 0.3), S("2891", 2.0))],
              kw_at="Ba"),
            B("Một: mặt cán mòn bóng, sờ vào thấy láng.",
              [S("2902", 2.5), S("2904", 3.0)],
              sign=[1, "MÒN BÓNG"], kw_at="mòn", mood="neg"),
            B("Hai: tay vừa ra mồ hôi là trơn, phải siết thật chặt mới giữ được vợt.",
              [S("px:20106", 3.0), S("2902", 5.0, "out"), S("px:38079", 1.0)],
              sign=[2, "TRƠN TAY"], kw_at="trơn", mood="neg"),
            B("Siết chặt lâu, cổ tay và cẳng tay rất dễ mỏi, đánh vài set là thấy liền.",
              [S("px:38079", 4.0), S("px:38079", 7.0, "out")],
              kw_at="mỏi", mood="neg"),
            B("Ba: cán bị nhão, xẹp, cầm không còn êm.",
              [S("2902", 5.5, "out"), S("2904", 6.0)],
              sign=[3, "NHÃO, XẸP"], kw_at="nhão", mood="neg"),
            B("Mình thay bằng Dolphin DP102: cao su mềm êm, mặt nhám, thấm hút mồ hôi, đàn hồi hạn chế nhão bở.",
              [SP(S("2904", 1.0), S("2891", 4.0)), SP(S("2902", 3.5), S("2890", 2.0)), S("2890", 7.0)],
              kw_at="Dolphin", tags=["CŨ", "DP102"],
              checks=[["Mềm êm", "mềm"], ["Mặt nhám", "nhám"], ["Thấm hút", "thấm"], ["Hạn chế nhão", "hạn"]]),
            B("Một vỉ mười cuộn, mỗi cuộn dài khoảng một mét mười lăm, cần thay là có liền.",
              [S("2878", 0.5), S("img:33db9c0b"), S("2884", 2.0, "out")],
              kw_at="vỉ", stats=[["10", "cuộn / vỉ", "vỉ"], ["~1,15M", "mỗi cuộn", "khoảng"]]),
            B("Cán của bạn dính mấy dấu hiệu rồi? " + CTA,
              [S("2879", 0.5), S("2882", 1.0, "out")],
              kw="Cán bạn dính mấy dấu?", kw_at="Link", mood="cta", tail=0.7),
        ]),
    # ---------- phong cách 3: CINEMA / STORY ----------
    "v13": dict(
        style="cinema",
        title="Nghi thức trước trận",
        formula="[Bảng 1: Chuyện sân phong trào] × [Bảng 2: Muốn chơi đẹp, trông chuyên nghiệp]",
        beats=[
            B("Võ sĩ quấn băng tay trước mỗi trận đấu.",
              [S("px:203720", 1.5), S("px:203720", 20.0)],
              chapter="I · VÕ ĐÀI", type="Nghi thức|trước trận", type_at=0.25, kw_at="Võ"),
            B("Đó là lúc họ chuẩn bị cả đôi tay lẫn cái đầu.",
              [S("px:203720", 10.0, "out")], kw_at="chuẩn"),
            B("Dân cầu lông phong trào như mình, cũng có nghi thức riêng.",
              [S("px:221845", 0.0), S("px:221845", 3.0, "out")],
              chapter="II · SÂN CẦU", kw_at="nghi"),
            B("Trước kèo lớn, mình gỡ lớp cán cũ đã sờn,",
              [S("2902", 1.0), S("2904", 0.5, "out")], kw_at="sờn", mood="neg", note="Cán cũ đã sờn"),
            B("rồi quấn lại một lớp Dolphin DP102 mới.",
              [S("2886", 0.5), S("2885", 1.0, "out")], kw_at="Dolphin", note="Dolphin DP102"),
            B("Cao su mềm êm, mặt nhám bám rít mà không nhớp dính.",
              [S("2891", 1.0), S("2891", 5.0, "out")], kw_at="nhám"),
            B("Cán mới, màu mới, bước ra sân thấy gọn gàng và tự tin hơn hẳn.",
              [S("2890", 0.5), S("2890", 7.0, "out")],
              chapter="III · RA SÂN", kw_at="gọn"),
            B("Có vàng, xanh ngọc, đỏ, đen, trắng, hồng. Kèo tới bạn chọn màu nào? " + CTA,
              [S("img:2280385f"), S("2878", 2.0, "out"), S("2884", 1.0)],
              kw_at="Link", mood="cta", tail=0.9,
              swatches=[["VÀNG", "#ffd23f", "vàng"], ["X.NGỌC", "#2ec4b6", "ngọc"], ["ĐỎ", "#e03131", "đỏ"],
                        ["ĐEN", "#1b1b1b", "đen"], ["TRẮNG", "#f4f4f4", "trắng"], ["HỒNG", "#ff7eb6", "hồng"]]),
        ]),
}

# ======== ĐỢT 4: 3 video mới, thêm B-roll Pexels (pex:<id>) ========
P = lambda i, t=0, z="in": S(f"pex:{i}", t, z)
videos.update({
    # ---------- KINETIC ----------
    "v15": dict(
        style="kinetic",
        title="Chạm 21 điểm chưa chắc thắng",
        formula="[Bảng 1: Luật & tính điểm] × [Bảng 2: Muốn thắng kèo giao lưu]",
        beats=[
            B("Tưởng chạm hai mươi mốt điểm là thắng? Chưa chắc đâu.",
              [P(8053487, 2.0), P(8053314, 1.0, "out")],
              kw="21 ĐIỂM|LÀ THẮNG?", kw_at="Tưởng", mood="neg", bright=True, hl=["thắng", "chắc"]),
            B("Hoà hai mươi đều, phải hơn đối thủ hai điểm mới thắng.",
              [S("2890", 0.5), P(8053662, 1.0)],
              kw_at="Hoà", hl=["hơn", "hai", "thắng"],
              katana=["21 ĐIỂM|LÀ THẮNG", "20 ĐỀU|PHẢI HƠN 2", "TƯỞNG LÀ", "LUẬT ĐÚNG"]),
            B("Kéo tới hai mươi chín đều, ai ghi điểm thứ ba mươi là thắng.",
              [P(8053653, 3.0), P(8795409, 4.0, "out")],
              kw="29 ĐỀU|AI LÊN 30 THẮNG", kw_at="Kéo", hl=["chín", "mươi", "thắng"]),
            B("Mà giờ là tính điểm trực tiếp: pha nào thắng là có điểm, không cần đang giữ giao cầu.",
              [P(8053314, 3.5), P(8053481, 3.0, "out")],
              kw="PHA NÀO THẮNG|CÓ ĐIỂM", kw_at="tính", hl=["trực", "tiếp", "thắng", "điểm"]),
            B("Mấy điểm kéo dài đó, tim đập thình thịch, tay thì ướt sũng mồ hôi.",
              [S("px:20106", 2.0), S("px:38079", 1.0, "out")],
              kw="TAY|ƯỚT SŨNG", kw_at="tay", mood="neg", hl=["ướt", "sũng"]),
            B("Cán trơn một cái, cầu bay ra ngoài là mất điểm quyết định.",
              [S("2902", 1.0), S("2904", 3.0, "out")],
              kw="MẤT ĐIỂM|QUYẾT ĐỊNH", kw_at="mất", mood="neg", hl=["trơn", "mất", "quyết", "định"]),
            B("Mình quấn Dolphin DP102: thấm hút mồ hôi, mặt nhám bám rít mà không nhớp dính.",
              [S("2882", 0.5), S("2891", 2.0, "out"), S("2884", 1.5)],
              kw="DOLPHIN|DP102", kw_at="Dolphin", sparkle=True, hl=["Dolphin", "DP102", "thấm", "nhám", "bám", "rít"]),
            B("Cao su đàn hồi, hạn chế nhão bở, đánh tới điểm cuối vẫn thấy cầm chắc.",
              [S("2890", 6.0, "out"), P(8053309, 2.5)],
              kw="TỚI ĐIỂM CUỐI|VẪN CHẮC", kw_at="đàn", hl=["đàn", "hồi", "chắc"]),
            B("Kèo tới thử xem. " + CTA,
              [S("2878", 1.0), S("2879", 0.5, "out")],
              kw="KÈO TỚI|THỬ NGAY", kw_at="Link", mood="cta", hl=["thử", "Link"], tail=0.7),
        ]),
    # ---------- SPLIT ----------
    "v14": dict(
        style="split",
        title="Đánh đôi đứng đâu cho đúng",
        formula="[Bảng 1: Chiến thuật đánh đôi] × [Bảng 2: Không biết đứng đâu khi đánh đôi]",
        header=["ĐÁNH ĐÔI CƠ BẢN", "3 điều phải nhớ"],
        beats=[
            B("Đánh đôi mà không biết đứng đâu, là hai người cứ chạy trùng chỗ, va vợt vào nhau.",
              [P(8053487, 4.0), P(8053662, 0.5)], kw_at="Đánh"),
            B("Một: khi tấn công, đứng trước sau. Người sau đập cầu, người trước chặn lưới.",
              [P(8053487, 0.5, "out"), P(8053653, 1.0)],
              sign=[1, "TẤN CÔNG: TRƯỚC – SAU", "ok"], kw_at="tấn"),
            B("Hai: khi phòng thủ, đứng ngang hàng, mỗi người giữ một nửa sân.",
              [P(8794913, 1.0), P(8794912, 2.0, "out")],
              sign=[2, "THỦ: NGANG HÀNG", "ok"], kw_at="phòng"),
            B("Ba: cầu đổi hướng liên tục, phải đổi cầm nhanh giữa thuận tay và trái tay.",
              [P(8795409, 3.0), P(8053314, 2.0, "out")],
              sign=[3, "ĐỔI CẦM NHANH", "ok"], kw_at="đổi"),
            B("Cán mà trơn, vợt xoay lệch trong tay là đổi cầm không kịp.",
              [S("2902", 1.5), S("px:20106", 4.0, "out")], kw_at="trơn", mood="neg"),
            B("Mình quấn Dolphin DP102: mặt nhám, bám rít, thấm hút mồ hôi, đổi cầm vẫn thấy chắc tay.",
              [SP(S("2902", 3.0), S("2891", 3.0)), SP(S("2904", 1.0), S("2890", 1.5))],
              kw_at="Dolphin", tags=["CÁN CŨ", "DP102"],
              checks=[["Mặt nhám", "nhám"], ["Bám rít", "bám"], ["Thấm hút", "thấm"], ["Chắc tay", "chắc"]]),
            B("Một vỉ mười cuộn, sáu màu, đủ quấn cho cả cặp đánh đôi.",
              [S("2878", 2.0), S("img:2280385f")],
              kw_at="vỉ", stats=[["10", "cuộn / vỉ", "mười"], ["6", "màu", "sáu"]]),
            B("Lưu lại để nhớ đội hình nha. Link ở giỏ hàng.",
              [P(8053481, 2.0), S("2884", 1.0, "out")],
              kw="Lưu lại để nhớ!", kw_at="Link", mood="cta", tail=0.7,
              boxes=["TRƯỚC – SAU", "NGANG HÀNG", "ĐỔI CẦM"]),
        ]),
    # ---------- CINEMA ----------
    "v16": dict(
        style="cinema",
        title="Pha cầu dài nhất kèo",
        formula="[Bảng 1: Bộ chân & di chuyển] × [Bảng 2: Sợ bị đồng đội trách]",
        beats=[
            B("Pha cầu dài nhất của kèo tối nay.",
              [P(8053487, 1.0)], chapter="I · PHA CẦU", type="Pha cầu|dài nhất", type_at=0.25, kw_at="Pha"),
            B("Đối thủ đánh cao sâu, mình lùi về cuối sân.",
              [P(8795409, 2.0), P(8794912, 1.0, "out")], kw_at="lùi"),
            B("Đánh xong phải quay về giữa sân ngay, không thì đồng đội phải chạy thay.",
              [P(8053653, 2.0), P(8053940, 1.0, "out")], kw_at="giữa", note="Về giữa sân sau mỗi cú"),
            B("Chân chạy liên tục, tay thì ướt đẫm mồ hôi.",
              [S("px:20106", 3.0), P(8053662, 1.0, "out")], chapter="II · BÀN TAY", kw_at="ướt", mood="neg"),
            B("Cán vợt trơn đi, cầm không còn chắc.",
              [S("2902", 2.0, "out")], kw_at="trơn", mood="neg", note="Cán trơn"),
            B("Từ hôm đó, mình thay quấn cán Dolphin DP102, mặt nhám, thấm hút mồ hôi.",
              [S("2886", 0.5), S("2891", 2.0, "out")], chapter="III · THAY CÁN", kw_at="Dolphin", note="Dolphin DP102"),
            B("Giờ chạy cả pha dài, mình vẫn thấy vợt nằm chắc trong tay.",
              [S("2890", 3.0), P(8053309, 3.0, "out")], kw_at="chắc"),
            B("Có vàng, xanh ngọc, đỏ, đen, trắng, hồng. Chọn một màu cho kèo tới nhé. " + CTA,
              [S("img:2280385f"), S("2878", 2.0, "out"), S("2884", 1.0)],
              kw_at="Link", mood="cta", tail=0.9,
              swatches=[["VÀNG", "#ffd23f", "vàng"], ["X.NGỌC", "#2ec4b6", "ngọc"], ["ĐỎ", "#e03131", "đỏ"],
                        ["ĐEN", "#1b1b1b", "đen"], ["TRẮNG", "#f4f4f4", "trắng"], ["HỒNG", "#ff7eb6", "hồng"]]),
        ]),
})

common = {"voice": "Hải Đăng", "brand": "ACM TUẤN QUANG"}

if __name__ == "__main__":
    out = {"common": common, "videos": videos}
    open("videos2.json", "w").write(json.dumps(out, ensure_ascii=False, indent=1))
    print("ok", list(videos))
