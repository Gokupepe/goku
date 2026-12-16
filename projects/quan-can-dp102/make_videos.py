"""Sinh videos.json: 5 video quấn cán Dolphin DP102 theo Lưới 9 ô.

Công thức mỗi video: [Bảng 1: Review phụ kiện] × [Bảng 2: <nhu cầu>].
Chỉ dùng thông tin sản phẩm người dùng cung cấp (mô tả shop, ảnh hãng, đánh giá thật).
Nguồn hình: số = clip tự quay (IMG_xxxx), px:<id> = B-roll Pixabay, img:<id> = ảnh sản phẩm.
"""
import json


def B(vo, shots, kw="", lead="", kw_at="", mood="color", **kw2):
    return dict(vo=vo, shots=[s if isinstance(s, dict) else {"src": s[0], "in": s[1], "zoom": s[2] if len(s) > 2 else "in"} for s in shots],
                kw=kw, lead=lead, kw_at=kw_at, mood=mood, **kw2)


CTA = "Link ở giỏ hàng nha."

videos = {
    "v1": dict(
        title="Cầm chặt quá, tay mỏi nhừ",
        formula="[Bảng 1: Review phụ kiện] × [Bảng 2: Sợ đau tay, chấn thương]",
        beats=[
            B("Đánh xong mà cổ tay mỏi nhừ?", [("px:38079", 1.0), ("2902", 0.5, "out")],
              lead="Đánh xong mà...", kw="CỔ TAY |MỎI NHỪ?", kw_at="mỏi", mood="neg"),
            B("Có khi tại bạn đang siết vợt quá chặt đó.", [("px:20106", 2.0), ("2902", 3.5)],
              lead="Có khi tại bạn", kw="SIẾT VỢT |QUÁ CHẶT", kw_at="siết", mood="neg"),
            B("Tay ra mồ hôi, cán thì trơn, nên cứ phải nắm chặt vì sợ vợt bay.", [("px:20106", 7.0, "out"), ("2904", 0.3), ("2902", 5.0, "out")],
              lead="Tay ra mồ hôi", kw="CÁN |TRƠN", kw_at="trơn", mood="neg"),
            B("Mình thay quấn cán cao su Dolphin DP102.", [("2878", 0.5), ("2891", 0.3, "out")],
              lead="Đổi ngay", kw="DOLPHIN |DP102", kw_at="Dolphin"),
            B("Mặt cán nhám, bám rít mà không bị nhớp dính.", [("img:2d7f6db2", 0), ("2891", 4.0)],
              lead="Mặt cán nhám", kw="BÁM RÍT |KHÔNG NHỚP", kw_at="bám"),
            B("Thấm hút mồ hôi, nên mình cầm lỏng tay hơn mà vẫn chắc.", [("2890", 0.5), ("2890", 6.5, "out"), ("2884", 1.0)],
              lead="Thấm hút mồ hôi", kw="CẦM |LỎNG TAY", kw_at="lỏng"),
            B("Cao su đàn hồi tốt, hạn chế nhão và bở khi sử dụng.", [("2891", 5.0), ("img:2d7f6db2", 0, "out")],
              lead="Cao su đàn hồi", kw="HẠN CHẾ |NHÃO, BỞ", kw_at="nhão"),
            B("Đó là cảm nhận của mình. Tay hay ra mồ hôi thì thử đi. " + CTA, [("2890", 3.0), ("2882", 1.0, "out"), ("2878", 4.0)],
              lead="Tay hay ra mồ hôi?", kw="THỬ |NGAY", kw_at="Link", mood="cta", tail=0.6),
        ]),
    "v2": dict(
        title="Đừng ôm vợt ra tiệm chỉ để quấn cán",
        formula="[Bảng 1: Review phụ kiện] × [Bảng 2: Ít thời gian tập]",
        beats=[
            B("Quấn cái cán thôi mà, đừng ôm vợt ra tiệm nữa!", [("px:15604", 3.0), ("2902", 1.0, "out")],
              lead="Quấn cái cán thôi mà", kw="ĐỪNG RA |TIỆM", kw_at="tiệm", mood="neg"),
            B("Ngồi chờ muốn mệt, trong khi thời gian ra sân vốn đã ít.", [("px:15604", 12.0, "out"), ("px:108956", 4.0)],
              lead="Ngồi chờ muốn mệt", kw="GIỜ RA SÂN |ĐÃ ÍT", kw_at="thời", mood="neg"),
            B("Giờ mình mua sẵn quấn cán Dolphin DP102, một vỉ 10 cuộn để ở nhà.", [("2879", 0.5), ("2878", 1.0, "out"), ("2884", 0.5)],
              lead="Mua sẵn để ở nhà", kw="VỈ |10 CUỘN", kw_at="vỉ"),
            B("Mỗi cuộn dài khoảng 1 mét 15, cán mòn là tự thay liền.", [("img:33db9c0b", 0), ("2885", 0.5)],
              lead="Mỗi cuộn dài", kw="KHOẢNG |1,15 M", kw_at="khoảng"),
            B("Cao su đàn hồi, hạn chế nhão và bở, cầm lại mềm êm.", [("2891", 5.0), ("2890", 9.0, "out")],
              lead="Cao su đàn hồi", kw="CẦM |MỀM ÊM", kw_at="mềm"),
            B("Gỡ cán cũ, quấn từ đuôi lên, dán băng chốt ở đầu là xong.", [("2902", 1.5), ("2886", 0.5), ("2891", 2.0, "out")],
              lead="Tự thay tại nhà", kw="", kw_at="Gỡ",
              steps=[["Gỡ cán cũ", "Gỡ"], ["Quấn từ đuôi lên", "quấn"], ["Dán băng chốt", "dán"]]),
            B("Bỏ sẵn vài cuộn trong balo, cần là có liền. " + CTA, [("2882", 0.5), ("2884", 2.0, "out"), ("2890", 2.0)],
              lead="Bỏ sẵn trong balo", kw="CẦN LÀ |CÓ LIỀN", kw_at="Link", mood="cta", tail=0.6),
        ]),
    "v3": dict(
        title="Vợt ai cũng giống nhau",
        formula="[Bảng 1: Review phụ kiện] × [Bảng 2: Muốn chơi đẹp, trông chuyên nghiệp]",
        beats=[
            B("Ra sân có hay cầm nhầm vợt người khác không?", [("px:221845", 0.5), ("2902", 2.0, "out")],
              lead="Ra sân có hay...", kw="CẦM |NHẦM VỢT?", kw_at="nhầm", mood="neg"),
            B("Ai cũng cán trắng cán đen, để chung một chỗ là hết biết cây nào của ai.", [("px:108956", 8.0), ("px:221845", 3.0, "out"), ("2902", 5.0)],
              lead="Cán trắng, cán đen", kw="AI CŨNG |GIỐNG AI", kw_at="cây", mood="neg"),
            B("Đổi qua quấn cán Dolphin DP102, có vàng, xanh ngọc, đỏ, hồng, đen và trắng.", [("img:2280385f", 0), ("2884", 0.5, "out"), ("2885", 2.0)],
              lead="Dolphin DP102", kw="CHỌN |MÀU RIÊNG", kw_at="vàng"),
            B("Mình chọn màu vàng, đứng xa nhìn cái là nhận ra vợt mình.", [("2882", 1.0), ("2890", 4.0, "out")],
              lead="Đứng xa nhìn cái", kw="NHẬN RA |NGAY", kw_at="nhận"),
            B("Mặt cán nhám, bám tay, thấm hút mồ hôi tốt.", [("img:2d7f6db2", 0), ("2891", 5.0, "out")],
              lead="Không chỉ đẹp", kw="BÁM TAY |THẤM HÚT", kw_at="bám"),
            B("Cán cũ quấn xong nhìn gọn gàng như mới, cầm lại mềm êm.", [("2904", 0.5), ("2891", 1.0, "out")],
              lead="Cán cũ quấn xong", kw="GỌN GÀNG |NHƯ MỚI", kw_at="gọn"),
            B("Cả nhóm mỗi người một màu cho dễ nhận. Bạn chọn màu nào? " + CTA, [("img:2280385f", 0), ("2890", 7.0), ("2878", 2.0, "out")],
              lead="Bạn chọn màu nào?", kw="MỖI NGƯỜI |MỘT MÀU", kw_at="Link", mood="cta", tail=0.6),
        ]),
    "v4": dict(
        title="Điểm quyết định mà vợt trượt tay",
        formula="[Bảng 1: Review phụ kiện] × [Bảng 2: Muốn thắng kèo giao lưu]",
        beats=[
            B("Điểm quyết định, đập một cú mà vợt trượt trong tay.", [("px:221845", 2.0), ("px:20106", 4.0, "out")],
              lead="Điểm quyết định", kw="VỢT |TRƯỢT TAY", kw_at="trượt", mood="neg"),
            B("Thua kèo chỉ vì cái cán mòn, tiếc lắm luôn.", [("2902", 0.3), ("2902", 4.5, "out")],
              lead="Tiếc lắm luôn", kw="THUA VÌ |CÁN MÒN", kw_at="cán", mood="neg"),
            B("Pha nào cũng phải siết chặt vì sợ tuột, đánh sao nổi.", [("px:20106", 9.0), ("2904", 6.0, "out")],
              lead="Pha nào cũng", kw="SỢ |TUỘT VỢT", kw_at="tuột", mood="neg"),
            B("Cán mà đã bóng, lì như vầy thì thay đi.", [("2902", 2.0), ("2904", 1.0, "out")],
              lead="Cán bóng, lì như vầy?", kw="ĐẾN LÚC |THAY", kw_at="thay"),
            B("Mình dùng quấn cán cao su Dolphin DP102, mềm êm, bề mặt nhám bám tay.", [("2904", 4.0), ("img:2d7f6db2", 0, "out"), ("2891", 3.0)],
              lead="Dolphin DP102", kw="NHÁM |BÁM TAY", kw_at="nhám"),
            B("Thấm hút mồ hôi tốt, hỗ trợ hạn chế trơn trượt.", [("2890", 1.0), ("img:5f9ed706", 0, "out")],
              lead="Thấm hút mồ hôi", kw="HẠN CHẾ |TRƠN TRƯỢT", kw_at="trơn"),
            B("Đổi cán mới trước kèo, cầm vào là thấy khác liền.", [("2891", 2.0), ("2882", 2.0, "out")],
              lead="Trước mỗi kèo", kw="CẦM VÀO |THẤY KHÁC", kw_at="khác"),
            B("Kèo tới, đừng để cái cán làm bạn tiếc. " + CTA, [("2890", 8.0, "out"), ("2878", 5.0)],
              lead="Kèo tới rồi", kw="THAY CÁN |TRƯỚC TRẬN", kw_at="Link", mood="cta", tail=0.6),
        ]),
    "v5": dict(
        title="Sợ mua về vài bữa là nhão?",
        formula="[Bảng 1: Review phụ kiện] × [Bảng 2: Sợ mua đồ phí tiền, không hợp]",
        beats=[
            B("Sợ mua quấn cán về, dùng vài bữa là nhão, phí tiền?", [("2902", 0.5), ("px:108956", 12.0, "out")],
              lead="Dùng vài bữa là nhão?", kw="PHÍ |TIỀN?", kw_at="phí", mood="neg"),
            B("Xem người mua thật nói gì về Dolphin DP102 nè.", [("2878", 2.0), ("2879", 3.0, "out")],
              lead="Người mua thật", kw="NÓI GÌ |VỀ DP102?", kw_at="nói"),
            B("Có khách mua lại lần hai, khen dùng mãi mới hỏng để thay.", [("2884", 0.5)],
              lead="", kw="", kw_at="khách",
              quote=dict(text="Ngon nhé, đã mua lại lần 2 vì mãi mới hỏng để thay", who="Khách mua DP102 vỉ 10 cái · 5 sao")),
            B("Hãng tự chấm: độ êm 9, thấm hút 8, bám tay 8, độ bền 7 trên 10.", [("2891", 1.0), ("2890", 5.0, "out")],
              lead="", kw="", kw_at="Hãng", scores_title="HÃNG DOLPHIN TỰ CHẤM",
              scores=[["Độ êm", 9, "êm"], ["Thấm hút", 8, "thấm"], ["Bám tay", 8, "bám"], ["Độ bền", 7, "bền"]]),
            B("Cao su đàn hồi tốt, hạn chế nhão và bở khi sử dụng.", [("2891", 5.0), ("img:33db9c0b", 0, "out")],
              lead="Đúng nỗi lo của bạn", kw="HẠN CHẾ |NHÃO, BỞ", kw_at="nhão"),
            B("Trang sản phẩm đang được 4,8 trên 5 sao.", [("2890", 2.0), ("2885", 3.0, "out")],
              lead="Trang sản phẩm", kw="", kw_at="4,8", big="4,8<span style='font-size:0.4em;color:#f4f1ec'>/5</span><small>ĐIỂM ĐÁNH GIÁ</small>"),
            B("Vỉ 10 cuộn, mua một lần để dành thay dần. " + CTA, [("2878", 5.0), ("2884", 3.0, "out"), ("2882", 2.0)],
              lead="Vỉ 10 cuộn", kw="MUA 1 LẦN |THAY DẦN", kw_at="Link", mood="cta", tail=0.6),
        ]),
}

common = dict(voice="vi-VN-NamMinhNeural", rate="+2%", pitch="+2Hz", brand="ACM TUẤN QUANG")
open("videos.json", "w").write(json.dumps(dict(common=common, videos=videos), ensure_ascii=False, indent=1))
