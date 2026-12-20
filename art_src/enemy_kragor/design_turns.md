# Kragor – Huyết Trảo Gỉ Sét: hồ sơ đổi sang trận theo lượt

Nguồn: `~/Downloads/Game/Kragor – Huyết Trảo Gỉ Sét/mo_ta.md`, viết cho game màn ngang thời gian thực. Các quyết định đổi sang trận theo lượt được chủ dự án chọn ngày 2026-12-19. Hệ số sát thương lấy từ hồ sơ làm điểm xuất phát. Số chốt sau khi chạy mô phỏng bằng bot và được chủ dự án duyệt.

## Vai trò

Elite ở các nút Elite của chương 2 và 3. Malvok giữ chương 1. Thẻ tên: "KRAGOR", phụ đề "Rust-Claw Fiend".

## Nội tại

- **Vết Rách Rỉ Sét:** dùng chung trạng thái Xuất Huyết của Malvok. Mỗi nhát vuốt trúng hero cộng 1 cộng dồn. Ở Pha 2, đòn cuối của mỗi chiêu cộng 2. Đủ 6 cộng dồn thì Vỡ Huyết: mất một phần trăm máu tối đa, và hồi máu giảm một nửa trong 2 lượt của hero.
- **Sống Lưng Gai Xương:** sau khi Kragor dùng chiêu 4 hoặc 5 nhát, trong lượt kế của hero dãy gai lưng sáng lên. Mỗi đòn hero đánh trúng lúc đó dội lại một ít sát thương.
- **Máu Điên Giác Đấu (Pha 2, dưới 50% máu):** gai lưng nháy đỏ, ra đòn nhanh hơn, đòn cuối mỗi chiêu cộng 2 Xuất Huyết, có thêm chiêu Huyết Tế Nghiền Xương. Bù lại, khi bị choáng Kragor chịu thêm 30% sát thương.

## Luật chung cho từng nhát

- **Phá thủ:** đỡ thường tính như bị trúng, chỉ đỡ hoàn hảo hoặc né mới an toàn. HUD hiện biểu tượng cảnh báo riêng và chữ NOT PERFECT.
- **Phá chuỗi:** né hoàn hảo đúng nhát đó thì các nhát còn lại bị huỷ, hiện chữ COMBO BROKEN. Né thường thì chuỗi vẫn tiếp tục.

## Bộ chiêu (5 chiêu, 17 nhát)

| Chiêu | Nhát | Sát thương | Đỡ / né | Ghi chú |
|---|---|---|---|---|
| Hàm Xé Rung Trời | 1 Sóng Gầm | 0.4x | chỉ né | Trúng thì hero mất 1 AP. Trúng hay né, Kragor đều được Hưng Phấn (+15% sát thương trong 2 lượt của hắn). |
| | 2 Táp | 0.9x | đỡ, né | 1 Xuất Huyết. Đỡ hoàn hảo thì Kragor mất Hưng Phấn. |
| Tam Trảo Xé Thịt | 1 Chém Ngang | 0.7x | đỡ, né | |
| | 2 Xé Dọc | 0.85x | đỡ, né | |
| | 3 Chụp Chữ X (đến trễ) | 1.35x | phá thủ nhẹ | Đỡ thường chịu nửa sát thương. Đỡ hoàn hảo thì Kragor bật hai tay ra, cộng thêm Break. |
| Bổ Trực Vuốt Xiên | 1 Phóng Đâm | 1.2x | đỡ, né | Phá chuỗi: né hoàn hảo thì bỏ qua nhát 2 và 3. |
| | 2 Móc Ngược | 0.95x | đỡ, né | |
| | 3 Giáng Sập | 1.25x | đỡ, né | Hai biến thể, báo trước bằng động tác khác nhau: nện vuốt (cộng Xuất Huyết) hoặc đạp chân (chỉ né được, không có Xuất Huyết). Đề xuất. |
| Huyết Tế Nghiền Xương (chỉ Pha 2) | 1 Cào Nền Lùi Đà | 0.65x | đỡ, né | |
| | 2 Dộng Đáp | 1.5x | phá thủ | Phá chuỗi: né hoàn hảo thì bỏ qua nhát 3 và 4. |
| | 3 Miết Cày Đất | 0.8x | đỡ, né | |
| | 4 Sóng Quạt Huyết Ấn | 1.4x | chỉ né | 2 Xuất Huyết. Đề xuất. |
| Liên Trảm Bão Vuốt | 1, 2 | 0.45x mỗi nhát | đỡ, né | Nhịp nhanh, nghỉ ngắn sau nhát 2. |
| | 3, 4 | 0.55x mỗi nhát | đỡ, né | |
| | 5 Xoay Giáng | 1.35x | phá thủ | Đỡ hoàn hảo thì đầy Break, Kragor choáng ở lượt sau. |

Mọi nhát vuốt trúng hero đều cộng 1 Xuất Huyết, trừ các nhát ghi khác trong bảng. Sóng Gầm và cú đạp chân không phải vuốt.

## Phần không chuyển sang

- **Hyper-armor:** trận theo lượt không có cơ chế cắt ngang đòn. Ở Pha 2, khi bị đánh Kragor chỉ khựng nhẹ.
- **Huỷ chuỗi khi người chơi lùi xa (Combo Cancel):** không áp dụng, vì không có khoảng cách thật.
- **Hitbox và z_index trong Godot:** thay bằng thời điểm trúng đòn và thứ tự lớp của rig trong dữ liệu.

## Hiệu ứng

- Không dùng vòng tròn.
  - Sóng gầm: vệt gió thẳng và bụi bắn ra từ hàm.
  - Choáng: một tia loé hình chữ thập, bụi màu vàng xương rơi lập loè quanh đầu.
- Màu: `#231F20` than đen, `#6B1D26` đỏ máu khô, `#9E825E` vàng xương cũ, `#59453B` đồng gỉ.

## Pilot (làm trong bản sao dự án, gửi demo để duyệt trước)

- Bộ phận và khung xương. Tách riêng hàm, gai lưng, ốp vuốt, dây khoá, khố vải và móng chân.
- Các động tác: đứng thở, trúng đòn, choáng, chết.
- Chiêu Tam Trảo Xé Thịt, có Xuất Huyết.

Sau khi duyệt pilot: 4 chiêu còn lại, AI chọn chiêu, các nội tại (chạy mô phỏng trước) và âm thanh.

## Tiến độ (làm từng chiêu một, theo GIF chủ dự án gửi)

- Đứng thở (rig): đã duyệt.
- Trúng đòn, choáng, chết, Tam Trảo bản rig đầu: chưa đạt, sẽ làm lại theo GIF như Hàm Xé.
- **Hàm Xé Rung Trời: đã duyệt hình (2026-12-19, bản 3) và cơ chế (2026-12-19).** Khung lấy từ GIF đã tách nền và ép về lưới 128,
  hiệu ứng gầm và vồ vẽ bằng code (EnemyFlipFx). Cơ chế: Sóng Gầm trúng thì hero mất 1 AP; trúng hay né, Kragor được Hưng Phấn
  (đòn mạnh hơn 15%, lượt đang đánh tính là lượt 1 trong 2, nên tác dụng lên Táp và lượt kế); đỡ hoàn hảo Táp thì mất Hưng Phấn.
  Mới nằm trong bản sao demo; chưa có âm thanh.
