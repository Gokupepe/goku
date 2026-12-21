---
name: quy-trinh-video
description: "Quy trình bắt buộc khi làm bất kỳ video ngắn 9:16 nào cho kênh (chữa lành, tình cảm, Sợi chỉ đỏ…): 1 Đọc yêu cầu → 2 Lên kịch bản → 3 Tạo video → 4 Tự xem lại và tối ưu viral (hook, giữ chân người xem, mâu thuẫn kéo bình luận) trước khi gửi. Dùng mỗi khi người dùng yêu cầu làm, sửa hoặc lên kịch bản video."
---

# Quy trình làm video (luôn làm đủ 4 bước, theo thứ tự)

## 1. Đọc yêu cầu
- Xác định: chủ đề, **nỗi đau hoặc thắc mắc thật** của khán giả, nhân vật/series (bảng dưới), thời lượng, giọng đọc (mặc định **Hải Đăng**, skill `giong-hieu-ung`).
- Xác định **hai phe** trong chủ đề (người nói / người nghe, người ở / người đi…). Không có hai phe thì sẽ không có tranh luận.
- Thiếu thông tin quan trọng thì hỏi **một lần**; còn lại tự quyết và nói rõ giả định.

### Nhân vật và series của kênh (mỗi video chỉ dùng một nhân vật, không trộn phong cách)
| Nhân vật | Series | Dùng khi |
|---|---|---|
| An (chibi phẳng ấm, khăn vàng) | Chuyện hai người | Tình yêu, kỷ niệm, gia đình |
| Mochi (mèo hoodie sticker) | Mochi ơi, nghỉ chút | Mệt mỏi, động viên ngắn 30–60s |
| Bóng (bóng người không mặt, lofi) | Lời thì thầm lúc 0 giờ | Cô đơn, overthinking, đăng khuya |
| Nét (thanh niên nét mực + sợi chỉ đỏ) | Sợi chỉ đỏ (series chính) | Chia tay, đơn phương, buông bỏ |
| Giấy (cắt giấy nhiều lớp) | Thương mình trước đã | Yêu bản thân, chữa lành |

Khung chung của kênh: nền tối có hạt sáng, tiêu đề IN HOA 5–8 chữ ở trên, khung tranh bo góc ở giữa, phụ đề chữ lớn ở dưới, watermark nhỏ.

## 2. Lên kịch bản
- Khung 5 hồi: **Hook → Hoàn cảnh → Lật vấn đề ("Thật ra…") → Đáy cảm xúc → Kết** (lời khuyên cho cả hai phe, câu chốt để chụp màn hình, câu hỏi chọn phe).
- Bản dài (2–3 phút) thêm **trích dẫn người nổi tiếng** sau hồi 3.
- Tham khảo `short-drama-develop` (references/genre-and-hook-playbook.md, chủ đề tình cảm: "độc thoại ngắn + hình ảnh tương phản") và `short-drama-write` (thoại, `scripts/duration_estimate.py`).
- **Một đồ vật mang ý nghĩa xuyên suốt** đổi trạng thái theo mạch truyện; mỗi câu trừu tượng có một hình ảnh cụ thể.
- **Áp dụng drama-skills cho bản ≥ 1 phút** (mẫu: `projects/soi-chi-do-lan-thu-10/`, đọc `kich-ban.md` để xem bảng đối chiếu):
  - Kể ngược: cảnh 0 là kết cục, có một con số hoặc hình đập vào mắt; cảnh 1 bắt đầu bằng "Quay lại…" (script-craft §7.1).
  - Đếm mốc thời gian (lần 1 → 5 → 9 → 10) để người xem chờ tới mốc cuối.
  - Mỗi cảnh trả lời 4 câu: muốn gì / ai cản / phá thế nào / **dừng ở đâu** (script-craft §3). Cảnh kết thúc ở một câu treo.
  - Diễn được thì đừng nói (§4.4): 1–2 nhịp im lặng ≤ 2,5 giây, chỉ hình + chữ + tiếng động; các đoạn không lời cộng lại không quá 4 giây liên tục.
  - Thẻ 破镜重圆: lý do cụ thể (không dùng "tính không hợp"), hồi tưởng tương phản XƯA ấm / NAY lạnh, nhãn trạng thái đồ vật (LÀNH → SỜN → MÒN → CĂNG → ĐỨT), kết buông bỏ trong tử tế.
  - Cuối video có móc tập sau + CTA dễ trả lời (comment một con số).
  - Đo nhịp: `python3 -I ~/.claude/skills/short-drama-breakdown/scripts/breakdown_tool.py measure <mp4> --out <dir> --scene-threshold 0.08`. Mốc tham chiếu: video mẫu 4,0 chữ/giây, video của kênh 4,3–4,5 chữ/giây.
- Hải Đăng đọc nhanh: khoảng 5 âm tiết/giây sau khi tăng tốc 7%. Video 45–55 giây ≈ 220–260 âm tiết.
- Lưu `projects/<series>-tap-N/kich-ban.md` + `script.json` (`[[tiêu đề, lời đọc], ...]`).

## 3. Tạo video
- Dùng mẫu `projects/soi-chi-do-tap-1/` (chép thư mục, sửa `script.json`, hàm `scene(i)` trong `scenes.py`, nhân vật trong `ink.py`), rồi chạy `./build.sh`.
- Giọng: Hải Đăng (VieNeu-TTS), tăng tốc `atempo=1.07`. Mỗi cảnh = 0,25s đầu + lời + 0,35s cuối.
- Hiệu ứng lấy từ `giong-hieu-ung` (phần 2): #3 caption-lon, #11 lap-lanh, #12 light-leak, #10 ken-burns, #27 chu-katana (chỉ khi có cặp cũ → mới), #25 cta-binh-luan.
- Nhạc: `piano.py` (tự tạo, không lo bản quyền). Không dùng nhạc có bản quyền.

## 4. Tự xem lại và tối ưu viral (BẮT BUỘC trước khi gửi)
Chụp khung hình (khung 0, giây 1, 3 và mỗi cảnh) rồi xem bằng mắt; đo âm thanh bằng ffmpeg. Chấm từng mục Đạt/Chưa đạt. **Mục nào chưa đạt thì sửa, dựng lại rồi mới gửi**, kèm bảng chấm điểm.

### A. Hook (0–3 giây)
- [ ] **Khung 0 đã có đủ nội dung** (tiêu đề + hình). Cảnh 1 không được mờ dần từ đen.
- [ ] Câu đầu vào thẳng vấn đề trong ≤1,5 giây. Không mở bằng câu đệm ("Có bao giờ bạn tự hỏi…").
- [ ] Hook có ít nhất một yếu tố: khẳng định gây tranh cãi, con số cụ thể ("mười lần thì chín lần…"), câu hỏi chạm nỗi đau, điều trái lẽ thường.
- [ ] Tiêu đề và câu đọc đầu **bổ sung cho nhau**, không lặp nhau.

### B. Giữ chân người xem
- [ ] Cứ khoảng 3–5 giây có một thay đổi hình ảnh.
- [ ] Có **câu mở vòng** trước giây 15 ("Nhưng có một lần, anh ấy không níu nữa.").
- [ ] Không có quãng im lặng >0,6 giây (`silencedetect=n=-38dB:d=0.6`).
- [ ] Tắt tiếng vẫn hiểu (tiêu đề + phụ đề).
- [ ] Phần kết ≤6 giây sau câu chốt.

### C. Mâu thuẫn và bình luận
- [ ] Có **một câu khiến một phe muốn phản bác**. Nói thẳng, nhưng không xúc phạm hay quy chụp cả một giới.
- [ ] Cả hai phe đều có câu của mình (không đổ lỗi một phía).
- [ ] CTA là **câu hỏi chọn phe** trả lời bằng 1 từ, kèm "kể chuyện của bạn".
- [ ] Soạn sẵn **bình luận ghim** để kéo tranh luận tiếp.

### D. Chia sẻ và lưu
- [ ] Câu chốt đứng riêng một thẻ, chụp màn hình vẫn có nghĩa.
- [ ] Mô tả + tên series + 3–5 hashtag.

### E. Kỹ thuật
- [ ] Chữ trong vùng an toàn (≥250px từ mép trên, ≥400px từ mép dưới trên khung 1080×1920).
- [ ] Âm lượng −14 đến −16 LUFS, đỉnh ≤ −1 dBFS; lời đọc khớp đầu mỗi cảnh.
- [ ] Không có chữ rớt dòng, bị che hoặc tràn khung.
- [ ] Báo cáo trung thực: cái gì đã xem bằng mắt, cái gì chỉ đo bằng số, và **chưa nghe bằng tai**.

## Bàn giao
Gửi MP4 + kịch bản + bảng chấm bước 4 + mô tả/hashtag + bình luận ghim. Lưu mã dựng của video vào `projects/<series>-tap-N/` (MP4/WAV/khung hình đã nằm trong .gitignore).
