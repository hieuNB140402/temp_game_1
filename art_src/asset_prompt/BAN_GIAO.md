# Bàn giao một nhân vật

Quy trình để làm trọn một nhân vật (hình, trạng thái, chiêu, hiệu ứng, cơ chế, âm thanh) với ít vòng sửa nhất.
Rút ra từ Malvok (nguồn sạch, ít vòng duyệt) và Kragor (nguồn khác lưới, dò từ GIF, nhiều vòng sửa).

## 1. Thư mục

Mỗi nhân vật một thư mục trong `~/Downloads/Game/`:

```text
<Tên nhân vật>/
  mo_ta.md          hồ sơ, viết theo MO_TA_MAU.md
  full.png          hình tổng, tư thế đứng
  parts.png         tấm bộ phận
  poses/            tư thế chính của từng trạng thái và chiêu, tên theo bảng (vd. trung_don_1.png, tam_trao_2.png)
  ref/              mẫu tham khảo: GIF, video, ảnh game khác (vd. tam_trao.gif, tam_trao.txt ghi cần lấy gì)
```

## 2. Gửi theo đợt (duyệt xong đợt trước mới gửi đợt sau)

| Đợt | Bạn gửi | Mình làm | Bạn duyệt |
|---|---|---|---|
| 1 | `full.png`, `mo_ta.md` | Kiểm quy cách. Đặt nhân vật vào trận cạnh hero và Malvok. Đổi hồ sơ sang trận theo lượt, gom mọi chỗ chưa rõ hỏi một lần. | Hình tổng, bảng chiêu theo lượt |
| 2 | `parts.png` | Cắt bộ phận, ráp lại cho khớp từng pixel với `full.png`, dựng xương, làm đứng thở, quét lỗ hở. | Đứng thở |
| 3 | `poses/` của một trạng thái hoặc một chiêu, kèm `ref/` nếu có | Bước 1: làm sạch các tư thế, đặt cạnh ảnh bạn gửi, đánh số. Bước 2: ráp thành động tác trong trận, có hiệu ứng, cơ chế, âm thanh tạm. | Bước 1: tư thế. Bước 2: động tác hoàn chỉnh. |
| 4 | | Chạy mô phỏng bằng bot cho máu, sát thương, nội tại. | Số liệu |
| 5 | | Đưa vào game thật, chạy test và bot, cài lên Pixel 3. | Chơi thử |

Thứ tự ở đợt 3: trúng đòn, choáng, chết, rồi từng chiêu theo thứ tự trong hồ sơ. Một trạng thái hoặc một chiêu mỗi lần.

## 3. Quy cách ảnh

Chi tiết và câu lệnh cho AI tạo ảnh: `PROMPT.md`. Tóm tắt:

- PNG 2048×2048, nền trong suốt. Tư thế cần chỗ thì 3072×2048.
- Lưới 128×128 ô, mỗi ô 16×16 px một màu phẳng. Tối đa 16 màu. Viền tối 1 ô.
- Cỡ theo loại: địch thường cao 90–100 ô, elite 108–113 ô, boss 113–120 ô.
- Quay sang trái, nghiêng 3/4. Đáy bàn chân sau ở y = 1920 px.
- Không vẽ hiệu ứng trong ảnh nhân vật.

Mình kiểm từng file bằng `check_asset.py` trước khi làm. File đạt dưới 85% "pixel nằm đúng ô" thì mình báo bạn tạo lại.
Tạo lại một ảnh nhanh hơn nhiều so với làm sạch một ảnh lệch lưới (Kragor mất nhiều vòng vì `mẫu.png` chỉ đạt 39%).

## 4. Tấm bộ phận

- Cùng cỡ với `full.png`: mỗi bộ phận đúng kích thước như trong hình tổng, cùng lưới ô 16 px, cùng màu và viền.
- Mỗi bộ phận cách nhau ít nhất 3 ô trống. Không ghi chữ, không mũi tên.
- Vẽ đủ phần bị che trong hình tổng. Ở khớp, kéo dài bộ phận thêm khoảng 4 ô để chồng lên bộ phận bên cạnh. Thiếu phần này thì khi cử động sẽ hở lỗ.
- Tách riêng mọi thứ cần cử động riêng: hàm, gai, tóc, áo choàng, khố, dây xích, vũ khí, móng.
- Danh sách thường dùng: đầu, hàm, ngực, bụng, hông, cánh tay trên, cẳng tay, bàn tay (mỗi bên), đùi, cẳng chân, bàn chân (mỗi bên), vũ khí, các mảnh vải và dây.

## 5. Tư thế

- Mỗi hoạt động có 2–6 tư thế. Mỗi nhát đánh cần ít nhất tư thế chuẩn bị và tư thế lúc trúng. Tư thế thu đòn có thể bỏ, vì động tác luôn trở về tư thế đứng.
- Tạo mỗi tư thế từ `full.png` làm mẫu, không dùng tư thế vừa tạo làm mẫu, để nhân vật không lệch dần.
- Đánh số theo thứ tự thời gian: `<tên>_1.png`, `<tên>_2.png`...
- Ảnh tư thế giữ cùng cỡ và cùng mặt đất với `full.png`. Vị trí lệch ngang một chút thì mình tự căn.

## 6. Mẫu chuyển động và hiệu ứng (`ref/`)

- GIF hoặc video chỉ để mình lấy nhịp, cảm giác và tư thế. Mình không dò khung từ GIF nữa (lý do Kragor bị nhòe).
- Kèm một file chữ cùng tên ghi cần lấy gì từ mẫu, vd. `tam_trao.txt`: "lấy nhịp nhát 3 đến trễ; lấy tư thế giơ hai tay; không lấy màu lửa".
- Hiệu ứng mô tả bằng chữ, kèm mã màu và ảnh mẫu nếu có. Game vẽ hiệu ứng bằng code trên lưới pixel 4 điểm, nên chỉnh rất nhanh. Vòng tròn và trăng khuyết được dùng (luật cũ đã bỏ ngày 2026-12-20).

## 7. Hồ sơ

Viết theo `MO_TA_MAU.md`. Hồ sơ viết cho game này: trận theo lượt, mỗi nhát đánh có cửa sổ đỡ và né.
Hồ sơ viết cho game màn ngang thời gian thực (như bản đầu của Kragor) phải đổi lại nhiều chỗ, và mỗi chỗ đổi là một câu hỏi.

## 8. Khi duyệt và góp ý

- Mọi ảnh và GIF mình gửi đều ghi số khung và tên tư thế. Góp ý theo số, vd. "khung 12: mất vuốt", "tam_trao_3: tay quá thấp".
- Ghi cả chỗ muốn giữ, vd. "giữ đầu và hàm như cũ", để mình không đổi nhầm.
- Gom mọi điểm vào một lần góp ý.
- Chỗ nào chưa biết muốn gì, gửi một mẫu ở `ref/` thay vì mô tả.

## 9. Mình tự kiểm trước khi gửi bạn

- Mọi file đầu vào qua `check_asset.py`.
- Bộ phận ráp lại khớp hình tổng. Quét lỗ hở ở mọi động tác.
- Tư thế đúng bảng màu, đúng cỡ, đặt cạnh hình tổng để so.
- Hiệu ứng không che thanh máu và chữ.
- Test, bộ kiểm dữ liệu, chụp màn ở nhiều tỉ lệ màn hình.
