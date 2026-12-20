---
name: giong-hieu-ung
description: "Giọng đọc tiếng Việt VieNeu-TTS (mặc định Hải Đăng, 25 giọng) + 33 hiệu ứng video ngắn 9:16 (caption, katana, trước–sau, đếm số, chương, CTA, lấp lánh, light leak, neon sau chủ thể…). Dùng khi cần lồng tiếng/đọc lời tiếng Việt hoặc thêm hiệu ứng cho video TikTok/Reels."
---

# Giọng đọc + Hiệu ứng video

## Phần 1 — Giọng đọc VieNeu-TTS

**Cài (mỗi lần máy khởi động lại, chạy nhiều lần vẫn an toàn):**
```bash
bash .claude/skills/giong-hieu-ung/scripts/setup.sh
```
Bộ này clone `https://github.com/pnnbao97/VieNeu-TTS` vào `/home/user/VieNeu-TTS`, chạy `uv sync` (bản CPU, không cần GPU) và tải model v3 Turbo (48 kHz). Phải đặt `HF_HUB_DISABLE_XET=1` vì máy chủ xethub của Hugging Face bị chặn.

**Đọc lời:**
```bash
HF_HUB_DISABLE_XET=1 /home/user/VieNeu-TTS/.venv/bin/python .claude/skills/giong-hieu-ung/scripts/doc.py "Lời đọc" out.wav "Hải Đăng" 1.0
```
- Tham số: lời đọc (hoặc đường dẫn file .txt), file ra, giọng (mặc định **Hải Đăng**), tốc độ (mặc định 1.0).
- `doc.py --list` liệt kê 25 giọng. Nổi bật: Hải Đăng (nam Bắc, tự nhiên), Adam bựa (nam Bắc, tự nhiên, chậm hơn), Trúc Ly, Mai Anh (nữ Bắc), Quang Sơn, Ngọc Trân (giọng Trung), Thùy Dung, Thái Sơn (giọng Nam).
- Tốc độ CPU: đọc 1 giây audio mất ~0,6 giây. Lần đầu nạp model mất thêm thời gian.
- Hải Đăng đọc khá nhanh: video ~30 giây cần khoảng 140–160 âm tiết.
- Thẻ cảm xúc (thử nghiệm) chèn thẳng vào lời: `[cười]`, `[thở dài]`, `[hắng giọng]`.
- VieNeu không trả mốc thời gian từng chữ; cần phụ đề khớp lời thì ước lượng theo khoảng lặng (xem `projects/quan-can-dp102/vieneu_tts.py`).
- Nhân bản giọng từ đoạn ghi âm 3–8 giây của chính người dùng: xem README của VieNeu-TTS. Chỉ dùng giọng của người đã đồng ý.

## Phần 2 — Hiệu ứng video (gộp từ skill video-effects)
Dựng video motion graphics từ tư liệu người dùng đưa (ảnh, clip, logo, giọng đọc, nhạc). Không tự sinh cảnh quay người thật.

### Bước 0 — Hỏi đủ đầu vào (một lần, gọn)
- Mục tiêu: giới thiệu dịch vụ / kết quả liệu trình / ưu đãi / cảm nhận khách / dạy một công cụ
- Tư liệu: ảnh trước–sau, clip quay, logo, file giọng đọc, nhạc nền, ảnh chụp màn hình công cụ
- Maintrack: clip chính (hoặc ít nhất 1 frame) để biết vị trí mặt chủ thể; bản tách nền chủ thể nếu dùng #2, #15, #22, #28, #30, #31, #32 hoặc #33
- Hiệu ứng muốn dùng (theo mã bên dưới) — nếu người dùng không chọn, tự đề xuất 5–7 hiệu ứng hợp mục tiêu
- Màu + font thương hiệu. Hai preset nếu chưa có:
  - **Spa ấm**: kem #F5EFE6, nâu đất #8B6F5A, vàng champagne #D4B483
  - **Rêu sang**: nền xanh rêu #2F4A3A (opacity 0.9, bo góc 16px), chữ kem #F3EEE3, nhãn vàng #C9A86A chữ in hoa giãn chữ, mục đang chọn nền kem chữ rêu
- Thời lượng: mặc định 15–30 giây (video dạy học có thể 60–90 giây)

Thiếu tư liệu thì dùng khung giữ chỗ có ghi chú rõ để người dùng thay sau.

### Thông số mặc định
- 1080x1920, 30fps; chữ nằm trong vùng an toàn (cách mép trên 250px, mép dưới 400px)
- Mỗi cảnh 2–4 giây, hook xuất hiện trong 0.5 giây đầu
- Mỗi hiệu ứng là một component riêng nhận props (chữ, ảnh, màu, thời điểm) để tái sử dụng
- Font tiếng Việt: cài qua npm (vd `@fontsource/be-vietnam-pro`, import file `vietnamese-700.css`/`-800.css`) để dấu hiển thị đúng khi render

### Quy tắc layer (áp dụng cho MỌI hiệu ứng)
- Mỗi hiệu ứng là một **layer nền trong suốt** đặt lên video chính (maintrack). Không bao giờ phủ nền đặc kín khung hình; nếu cần nền để chữ dễ đọc thì dùng dải/khối bán trong suốt (rgba opacity 0.3–0.5 + blur) để vẫn thấy maintrack phía sau.
- Xuất layer riêng có kênh alpha để người dùng tự đặt lên maintrack trong CapCut/Premiere: ProRes 4444 (`--codec=prores --prores-profile=4444 --image-format=png --pixel-format=yuva444p10le`) hoặc WebM VP9 có alpha. Chỉ xuất MP4 ghép sẵn khi người dùng gửi maintrack và yêu cầu.
- **Không che mặt chủ thể.** Hỏi (hoặc xem frame của maintrack) vị trí mặt và vùng trống; mọi bảng, thẻ, chữ đặt ở vùng trống hoặc nửa dưới ngực trở xuống.
- Hiệu ứng "sau lưng chủ thể" (#2, #22, #28, #30, #31, #32, #33, phần sau của #15) cần **bản tách nền chủ thể** (video matte có alpha, tạo bằng tính năng xoá nền của CapCut, Runway…). Thứ tự lớp: maintrack → hiệu ứng phía sau → chủ thể đã tách nền → hiệu ứng phía trước. Không có matte thì đặt hiệu ứng vào vùng trống, không chồng lên người.
- Hiệu ứng bám lời thoại (#3, #20, #29) cần **lời thoại có mốc thời gian**: tạo từ file giọng nói theo skill remotion-captions, hoặc người dùng đưa mốc thời gian.

### Danh mục hiệu ứng

#### A. Chữ & phụ đề
1. **hook-chu**: dải nền trong suốt mờ (rgba tối opacity ~0.3 + backdrop blur 5px), ngang khung ở 1/3 dưới, vẫn thấy maintrack phía sau; chữ hiện từng dòng/từng từ, fade + trượt lên 20px, lệch nhau 4–6 frame, spring mềm; từ khóa đổi màu nhấn.
2. **chu-roi**: từng chữ rơi từ trên xuống, chạm "sàn" rồi nảy 1–2 lần (spring damping thấp, mass 1), lệch nhau 2 frame. **Vị trí: 1/3 trên, bên trái khung**, chữ lớn tối đa 2 dòng. Đặt **sau lưng chủ thể** (dưới lớp matte) để người luôn đứng trước chữ; không có matte thì dời chữ vào vùng trống, tuyệt đối không đè lên mặt.
3. **caption-lon**: phụ đề chữ đậm cỡ 72–96px, 2–4 từ mỗi lần, viền/bóng tối để đọc trên mọi nền; từ đang nói phóng 1.1 và đổi màu. Tạo từ file giọng nói theo skill remotion-captions.
4. **dem-so**: số chạy từ 0 đến giá trị đích trong 1 giây, easing out.
5. **title-card**: thẻ tiêu đề chương — nhãn nhỏ in hoa ("PHẦN 2") + tiêu đề lớn, nền khối màu trượt vào rồi chữ fade, giữ 1.5–2 giây.
28. **chu-neon-sau**: một từ/cụm 1–2 từ cảm xúc mạnh dạng **chữ neon nhấp nháy nằm sau chủ thể**. Thứ tự lớp: maintrack → lớp tối bán trong suốt (rgba đen opacity ~0.75–0.8, phủ cả khung) → chữ neon → chủ thể đã tách nền (giữ nguyên độ sáng, có thể thêm glow trắng rất nhẹ quanh viền) → caption phía trước. Kết quả: **chỉ chủ thể và chữ là sáng**, nền tối hẳn. Chữ neon: rất đậm, cỡ lớn trải gần hết chiều ngang (chiều cao chữ ~20% chiều rộng khung), đặt **cao hơn đỉnh đầu** để đầu chủ thể chỉ che phần chân chữ, chữ vẫn đọc trọn; lõi chữ gần trắng, glow màu nhấn (mặc định đỏ hồng #FF4D6D), text-shadow nhiều lớp (trắng lõi + 3–4 lớp glow cùng màu loang rộng dần). Nhấp nháy kiểu đèn neon: bật lên chập chờn 2–3 lần trong ~6 frame, giữ sáng, thỉnh thoảng chớp tắt 1 frame. Dùng ở câu cảm xúc/cao trào, tối đa 1–2 lần mỗi video.
30. **hook-ket-qua**: hook mở đầu bằng **kết quả cuối cùng** (thành phẩm, màn hình kết quả, ảnh sau liệu trình được phép dùng) rồi mới kể quá trình.
   - Khung kết quả (video/ảnh chụp màn hình, bo góc lớn ~3%, bóng đổ) đặt ở **1/3 trên**, rộng ~92%, **nằm sau chủ thể**: thứ tự lớp maintrack → khung kết quả → chủ thể đã tách nền (giống #28). Đầu chủ thể chỉ được che **mép dưới** khung; phần quan trọng của kết quả phải lộ rõ. Nếu cần, dời/phóng lớp chủ thể xuống thấp để chừa chỗ.
   - **Câu tiêu đề nằm trên chủ thể** (lớp trước cùng), ngang cằm–ngực, không che mắt/miệng: ô icon vuông bo góc (icon hoặc logo của chính người dùng) + khối chữ đậm 2 dòng, chữ vàng nhạt trên nền màu nhấn bán trong suốt, viền nét đứt.
   - Chuyển động: khung kết quả rơi nhẹ xuống + phóng 0.9→1 (spring) → ô icon bật xoay nhẹ → khối chữ trượt vào từ phải, lệch nhau ~4 frame. Toàn bộ trong 0.7 giây đầu video.
   - Kết quả phải là thật (đúng thứ video sẽ hướng dẫn làm ra), không dựng kết quả giả.
31. **caption-truoc-sau**: hook gồm hai lớp chữ kẹp chủ thể ở giữa. **Tiêu đề lớn** (1–2 từ mỗi dòng, tối đa 2 dòng, chữ in hoa rất đậm màu trắng, cao ~20% chiều rộng khung, đặt ~27–50% chiều cao) nằm **sau lưng chủ thể**; **caption phụ** nhỏ hơn (~7% chiều rộng, vàng nhạt #FFF0B8, có bóng) nằm **trước chủ thể**, ngang bụng–hông. Tiêu đề phải đọc được dù bị người che giữa chữ: chọn từ quen, chữ đủ to để phần lộ ra hai bên vẫn nhận ra. Chuyển động: tiêu đề thu nhỏ từ 1.35→1 + fade, sau ~4 frame caption phụ trượt lên. Chỉ dùng ở hook.

#### B. Trước – sau & màu
6. **truoc-sau-truot**: vạch dọc chia khung, **bên trái là bản gốc, bên phải là bản đã chỉnh**; vạch trượt qua lại (interpolate + clipPath), nhãn "Gốc" trái / "Đã chỉnh" phải. Với **so màu phim**: bên trái gốc để xám (grayscale), bên phải bản đã grade tươi và đẹp hơn (tăng bão hoà, tương phản nhẹ). Với ảnh trước–sau liệu trình: giữ nguyên hai ảnh thật, không dùng filter làm đẹp.
7. **chia-doi**: hai ảnh song song trượt vào từ hai phía, nhãn thời gian liệu trình.
8. **thanh-chinh-mau**: mô phỏng thanh trượt (nhiệt độ, độ sáng, bão hòa…) có núm chạy; khung hình bên cạnh đổi theo giá trị bằng CSS filter cùng lúc.
9. **mau-dien-anh**: grade điện ảnh — tăng tương phản, hạ bão hòa nhẹ, ám ấm vùng sáng; thêm viền đen 2 cạnh (letterbox 2.35:1), hạt phim nhẹ và vignette.
10. **ken-burns**: scale 1→1.12 và dịch nhẹ trong suốt cảnh.

#### C. Không khí spa
11. **lap-lanh**: 20–40 hạt sáng, vị trí ngẫu nhiên có seed cố định, nhấp nháy opacity; glow bằng drop-shadow.
12. **light-leak**: gradient radial màu ấm, opacity 0.2–0.4, mixBlendMode screen, trôi chậm.
13. **chuyen-canh-mem**: @remotion/transitions (fade, slide), blur chuyển cảnh 8px→0.

#### D. Giao diện mô phỏng (cho video dạy công cụ)
Tự vẽ giao diện tối giản; không chèn logo hay wordmark của app nào.
14. **khung-prompt**: **phong cách khung chat Claude**: nền ngà #FAF9F5, viền #E5E1D6, bo góc lớn, placeholder chữ serif nghiêng ("Hôm nay mình giúp gì cho bạn?"), nút "+" và nút công cụ góc trái dưới, **nút gửi vuông bo góc màu cam Claude #D97757** ở góc phải dưới (mờ khi trống, sáng khi có chữ). Chữ gõ từng ký tự + con trỏ, nút gửi nhấn xuống, rồi hiện dấu chấm cam "Đang trả lời…". Đặt ở nửa dưới, không che mặt. Không vẽ logo/ngôi sao Claude hay chữ "Claude"; cần giống y hệt thì dùng bản quay màn hình thật của người dùng.
15. **storyboard**: 6–8 ảnh xếp thành **vòng tròn (elip) bay quanh chủ thể**, quay đều (khoảng 12 giây/vòng) sao cho ảnh ở phía trước đi **từ trái sang phải**. Ảnh ở nửa sau vòng nằm **sau chủ thể** (dưới matte), nhỏ và mờ hơn; ảnh ở nửa trước nằm trước chủ thể. **Ảnh đang ở chính giữa phía trước: viền sáng lên (glow màu nhấn), phóng to ~1.12 và nhô lên một chút** so với các ảnh còn lại. Số thứ tự cảnh ở góc mỗi ảnh.
16. **gach-cheo-icon**: icon hiện ra rồi một đường chéo đỏ tự vẽ qua (strokeDashoffset), icon mờ đi — dùng cho "sai lầm thường gặp" / "đừng làm thế này".
17. **keo-tha-file**: con trỏ chuột kéo biểu tượng file theo đường cong vào ô "thả file", ô sáng viền rồi hiện dấu tích.
18. **timeline-dung**: giao diện timeline nhiều track (video, chữ, nhạc), các clip trượt vào vị trí, đầu phát (playhead) chạy ngang.
19. **xoa-ung-dung**: lưới icon ứng dụng rung nhẹ, dấu X xuất hiện, một icon thu nhỏ biến mất và lưới dồn lại.

#### E. Điều hướng & danh sách
20. **danh-sach-chuong**: bảng nổi bán trong suốt ở **phía trống bên cạnh chủ thể, không che mặt** (bảng hẹp ~40–45% chiều ngang): nhãn "TRONG VIDEO NÀY" + bộ đếm "01 / N", danh sách có ô tick. **Mỗi mục được tick đúng lúc lời thoại nhắc tới nội dung đó** (lấy mốc thời gian từ lời thoại): mục đang nói nền sáng + dấu ✓ bật lên, mục đã qua giữ ✓ và mờ đi.
21. **danh-sach-video**: các dòng video (thumbnail + tiêu đề + thời lượng) trượt vào lần lượt.
22. **khung-video**: dùng khi cần chèn một khung video/hình minh hoạ mà chủ thể lại đứng che chỗ đó. Trình tự (khoảng 0.5 giây, chạy cùng lúc):
   - Tạo lớp phủ chủ thể **khớp đúng vị trí** với maintrack (dùng bản tách nền chủ thể), để lúc bắt đầu không thấy nhảy hình.
   - Maintrack phía dưới **mờ dần** (blur 0→12px, tối nhẹ, phóng nhẹ ~1.05).
   - Lớp chủ thể đã tách nền **trượt xuống dưới** (~35–45% chiều cao) sao cho mặt nằm ở khoảng 55–75% khung, vẫn rõ nét và tiếp tục nói.
   - Đồng thời ở nửa trên hiện lần lượt (lệch nhau 4–5 frame, trượt lên + fade): dòng nhỏ dẫn ý → **tiêu đề lớn** (màu nhấn sáng) → **khung video bo góc** rộng ~84%, tỉ lệ 16:9–16:10, có bóng đổ → dòng nhỏ chuyển ý → **câu nhấn lớn** (màu nhấn thứ hai). Mẫu bố cục: chữ nhỏ ~8% từ trên, tiêu đề ~13%, khung video ~20–48%, caption dưới ~50–60%.
   - Kết thúc: đảo ngược (caption và khung mờ đi, chủ thể trượt về chỗ cũ, maintrack hết mờ) hoặc cắt thẳng sang cảnh sau.
   - Không có bản tách nền chủ thể thì không làm được hiệu ứng này; hỏi người dùng hoặc dùng phương án đặt khung video ở vùng trống.
   - Ngoại lệ của quy tắc layer: vì phải làm mờ chính maintrack, đoạn này cần clip maintrack làm đầu vào và xuất bản đã ghép sẵn cho đúng khoảng thời gian đó (người dùng đặt đè lên đúng đoạn trên timeline).
23. **quy-trinh**: các bước 1→2→3 hiện lần lượt, đường nối vẽ dần.
29. **lien-ket**: sơ đồ liên kết các tác nhân. **Dùng khi lời thoại nói về**: sự liên kết, sơ đồ, các phòng ban trong công ty, các bước chăm da có logic, các yếu tố ảnh hưởng lẫn nhau, đội agent và flow làm việc, các bước/yếu tố để dựng video.
   - Nền: lớp tối bán trong suốt (~0.65) + blur mạnh (12–14px) phủ maintrack, vẫn thấy lờ mờ chủ thể.
   - Dòng dẫn nhỏ ở trên (~12% từ trên). **Node trung tâm**: hình tròn viền màu nhấn có icon + nhãn nhỏ bên dưới, kèm **thẻ nhãn nghiêng** (nền sáng, chữ đậm) bật ra cạnh node. **Dây nối nét đứt** tự vẽ dần từ **dưới nhãn** node trung tâm tới các **node con** (thẻ kính mờ bo góc: icon trong ô trắng + tên); dây không được cắt qua chữ.
   - Trình tự: dòng dẫn → node trung tâm bật lên (spring) → thẻ nhãn → dây vẽ dần → node con bật lên lần lượt, lệch nhau 4–5 frame. Node con hiện **khớp với lúc lời thoại nhắc tới** từng tác nhân.
   - Bố cục theo số node: 2 node con hai bên; 3–4 node chia hàng; flow tuần tự thì xếp dọc hoặc zíc-zắc với mũi tên; tối đa ~6 node để đọc được trên điện thoại.
   - Icon tự vẽ đơn giản. Không vẽ logo thương hiệu (OpenAI, Anthropic…); nếu người dùng muốn có logo thật, dùng file logo họ cung cấp và đã có quyền sử dụng.

#### H. Khoe kết quả & liệt kê
32. **broll-cuon**: dùng khi cần **khoe thành quả hàng loạt** / nhiều kết quả giống nhau. Maintrack là b-roll quay màn hình có động tác **cuộn lên hoặc lướt ngang liên tục** (lưới video của kênh, danh sách đơn, ảnh kết quả khách…); chủ thể đã tách nền **phủ lên trước**, phóng to ~1.15 và đặt thấp, mặt ở khoảng 1/3 giữa. Nếu chỉ có ảnh tĩnh thì tự dựng lưới 3 cột cuộn đều (≈9 giây/vòng, nối liền không giật). Caption ngắn trước chủ thể ngang ngực. B-roll và số liệu (view, đơn, kết quả) phải là của chính người dùng, không dựng số giả.
33. **nen-giay**: phân đoạn liệt kê có minh hoạ. Nền **giấy trắng nhàu** thay cho maintrack (ngoại lệ của quy tắc nền trong suốt: xuất bản đã ghép sẵn cho đoạn này). Chủ thể đã tách nền thu nhỏ ~60%, **viền trắng kiểu sticker** (stroke trắng ~1% chiều rộng + bóng nhẹ), đặt **góc trái dưới**, vẫn nói tiếp. Phía trên: số thứ tự nghiêng nhỏ ("#01") → **tiêu đề mục lớn** màu vàng đậm có bóng → chữ phụ nhỏ xám; dưới đó là **hàng 3–4 video minh hoạ** dọc 9:16 (clip thật của người dùng), mỗi clip có caption riêng, bật lên lần lượt lệch nhau ~4 frame. Dùng khi liệt kê các loại nội dung, các ví dụ, các mục trong một danh sách.

#### F. Kêu gọi hành động
24. **uu-dai-dem-nguoc**: thẻ ưu đãi bật lên + đồng hồ đếm ngược trang trí.
25. **cta-binh-luan**: câu mời bình luận một từ khóa (vd "Comment SPA để nhận…"), từ khóa đóng khung nhấp nháy, mũi tên chỉ xuống.
26. **o-binh-luan**: ô bình luận mô phỏng, chữ gõ từng ký tự rồi hiện thành bong bóng bình luận. Nội dung là câu người xem được mời gõ, không phải bình luận giả gán cho người thật.

#### G. Cũ → mới
27. **chu-katana**: cụm chữ CŨ (nhãn nhỏ "CÁCH CŨ", màu xám nhạt) hiện 0.5–1 giây → một đường kiếm sáng (thanh trắng có glow màu nhấn) chém chéo khoảng −13° qua chữ trong ~7 frame, loé trắng 1 frame → chữ tách làm hai theo đường chém (clipPath đa giác), hai nửa văng ngược chiều, xoay nhẹ và mờ dần trong ~0.6 giây → cụm chữ MỚI (nhãn "CÁCH MỚI", màu nhấn) trượt lên hiện ra và giữ lại. Nền là lớp tối bán trong suốt + blur nhẹ, vẫn thấy chủ thể.
   - **Chỉ dùng khi có cặp cũ → mới**: một thứ đã cũ/sai bị thay bằng một thứ mới. Ví dụ: "Claude hao token" → "7 bước tiết kiệm"; "Detox làn da" → "Chăm sóc từ bên trong". Không dùng để giới thiệu một tiêu đề đơn lẻ không có thứ bị thay thế.
   - Mỗi video tối đa 1 lần, đặt ở hook hoặc ở điểm chuyển ý chính.
   - Bắt buộc có đủ hai cụm chữ; nếu người dùng chỉ đưa một cụm, hỏi lại cụm còn lại.

Logo đầu/cuối: dùng **title-card** + glow, hoặc scale 0.8→1 cho logo.

### Khung dựng gợi ý
- **Spa 20 giây**: hook-chu hoặc hook-ket-qua (2s) → ken-burns/clip (4s) → quy-trinh (5s) → truoc-sau-truot (5s) → uu-dai hoặc cta-binh-luan (2s) → logo (2s)
- **Video dạy công cụ 60 giây**: hook-ket-qua + danh-sach-chuong ở cảnh đầu → mỗi chương mở bằng title-card, minh họa bằng nhóm D hoặc lien-ket → caption-lon xuyên suốt → cta-binh-luan + o-binh-luan cuối

### Cách làm
1. Đọc skill remotion-best-practices (và remotion-create nếu chưa có dự án).
2. Viết từng hiệu ứng thành component, ghép bằng Sequence/Series.
3. Render thử vài frame bằng `remotion still` trên một frame maintrack thật; kiểm tra chữ đọc rõ trên điện thoại, chữ/khung phía sau không bị chủ thể che mất phần quan trọng, không che mặt. Nếu máy không tải được Chrome của Remotion thì truyền `--browser-executable` tới Chrome có sẵn.
4. Xuất bằng remotion-render: mặc định từng hiệu ứng thành layer có alpha (ProRes 4444 / WebM VP9); chỉ xuất MP4 ghép sẵn khi có maintrack và người dùng yêu cầu. Gửi file cho người dùng.

### Luật cứng
- Không làm mịn da, chỉnh dáng, đổi màu da hay ghép mặt trên ảnh/clip kết quả. Ảnh trước–sau giữ nguyên, chỉ cắt khung và chỉnh sáng đồng đều cho cả hai. Hiệu ứng màu (8, 9, so màu ở 6) chỉ dùng cho cảnh quay không khí, không áp lên ảnh kết quả liệu trình.
- Lời cảm nhận khách chỉ dùng câu khách thật nói; không tự viết rồi gán cho khách.
- Không dùng nhạc có bản quyền; dùng nhạc người dùng cung cấp hoặc để trống kèm ghi chú.
- Tránh chữ cam kết kết quả tuyệt đối ("hết 100%", "vĩnh viễn").
- chu-katana chém một cách làm/quan niệm, không chém tên thương hiệu, sản phẩm hay người cụ thể của bên khác.