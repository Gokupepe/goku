# Ghi nhớ cho Claude: kênh video ngắn

## Quy trình bắt buộc cho MỌI yêu cầu làm video
**1. Đọc yêu cầu → 2. Lên kịch bản → 3. Tạo video → 4. Tự xem lại và tối ưu viral → rồi mới gửi.**
Chi tiết và bảng kiểm tra bước 4 (hook, giữ chân người xem, mâu thuẫn kéo bình luận, kỹ thuật): skill `.claude/skills/quy-trinh-video/SKILL.md`. Luôn đọc skill này trước khi làm video.

## Cài đặt đầu phiên (máy cloud bị xoá khi khởi động lại)
- Giọng đọc mặc định **Hải Đăng** (VieNeu-TTS): `bash .claude/skills/giong-hieu-ung/scripts/setup.sh`
- Bộ kỹ năng phim ngắn (tham khảo khi viết kịch bản):
  `git clone --depth 1 https://github.com/zenstory-ai/drama-skills /home/user/zenstory-ai/drama-skills && for s in /home/user/zenstory-ai/drama-skills/skills/*; do ln -sfn "$s" ~/.claude/skills/$(basename "$s"); done`
- Hugging Face: luôn đặt `HF_HUB_DISABLE_XET=1` (máy chủ xethub bị chặn).
- Python gọi HTTPS qua proxy cần CA `/root/.ccr/ca-bundle.crt`.

## Kênh
- 5 nhân vật, mỗi nhân vật một series, mỗi video chỉ một phong cách. Bảng phân vai nằm trong skill quy-trinh-video.
- Series chính: **Sợi chỉ đỏ** (anh hoodie xanh than + cô áo len kem, tóc nâu; minh họa phẳng có màu, toàn thân — `projects/soi-chi-do-lan-thu-10/chars.py`; sợi chỉ đỏ là đồ vật xuyên suốt, luôn buộc vào neo bàn tay). Bản nét mực cũ bị chê xấu, không dùng nữa.
- Mẫu dựng video: `projects/soi-chi-do-lan-thu-10/` (`./build.sh`; nhân vật `chars.py`, cảnh `canh.py`).
- Viết tiếng Việt có dấu đầy đủ. Không dùng nhạc hay hình có bản quyền. Không quy chụp, xúc phạm cả một giới khi tạo mâu thuẫn.
