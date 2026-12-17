# Việc chưa làm: Blade Pulse

Cập nhật: 2026-12-17. Phần đã làm nằm trong `PLAN.md` (Task 15.1 đến 15.6). Việc phát hành chi tiết nằm ở
`docs/release_checklist_android.md`. Ở đây chỉ gom những việc còn dở, theo thứ tự nên làm.

## 1. Kế hoạch nâng cấp 5 giai đoạn

| Giai đoạn | Tình trạng |
|---|---|
| 1. Bộ UI pixel gothic | Xong (Task 15.1, 15.4) |
| 2. Responsive, vùng an toàn | Xong (Task 15.6) |
| 3. Luồng chơi và giữ trạng thái giữa các node | Chưa làm |
| 4. Cân bằng và AI kẻ địch | Chưa làm |
| 5. Đề xuất mở rộng, hiệu năng | Chưa làm |

Giai đoạn 3 và 4 cần chủ dự án trả lời 4 câu trước khi làm:
1. Chọn phần thưởng (blessing) sau mỗi lần hạ địch, hay chỉ sau elite và trước boss?
2. Những trạng thái nào được giữ qua các node trong một chuyến (HP, AP, Thế, Nghiệp Hỏa, khiên, buff)?
3. Có được đổi kinh tế phòng thủ (AP khi đỡ/né, phản đòn) không?
4. Có thêm icon cảnh báo đòn nặng không?

## 2. Hiệu năng (ngân sách đã duyệt, đo trên Pixel 3)

Lần đo gần nhất (15 phút bot) vượt 5 trên 8 ngân sách trong `tests/autoplay/perf_budget.json`:
- Khựng ≥ 100 ms ngoài lúc chuyển màn: khoảng 19 lần mỗi phút (ngân sách 0,5). Phần lớn xảy ra ngay sau khi bấm ở Home hoặc mở popup. Mở tab SHOP lần đầu đứng hình hơn 3 giây.
- Thời gian khung p95 22,8 ms (ngân sách 18).
- Draw call đỉnh khoảng 800 (ngân sách 400).
- Bộ nhớ đồ họa 329 đến 401 MB (ngân sách 256), tăng theo số hero đã xem.
- PSS đỉnh 459 đến 490 MB (ngân sách 450).

Không nới ngân sách để báo cáo đạt; muốn đổi thì hỏi chủ dự án trước.

## 3. Chặn phát hành (chi tiết trong checklist)

- Chưa có mua hàng và quảng cáo thật (plugin Google Play Billing, AdMob chưa cài), nên shop và nút xem quảng cáo thất bại trên điện thoại.
- App icon, splash và 48 âm thanh của samurai là đồ tạm (âm tổng hợp bằng code).
- Chưa có chính sách bảo mật, Data safety, phân loại nội dung, trang cửa hàng.
- Chưa build bản release: preset còn xuất APK (Play cần AAB), chưa ký bằng keystore release, versionCode vẫn là 1.
- Chưa xử lý app xuống nền giữa trận (không tự tạm dừng, không lưu; nhịp đỡ đòn tính theo đồng hồ thật).
- Quyền INTERNET và ACCESS_NETWORK_STATE đang bật nhưng chưa dùng.
- Credit (font OFL, pixelfx MIT) chưa hiện trong game.

## 4. Chưa thử được

- Máy có tai thỏ thật và máy Android 15 trở lên (tràn viền). Pixel 3 không có tai thỏ.
- Nút Back ở Home và các popup.
- Android tắt app khi đang ở nền giữa một chuyến expedition: tiến trình có được lưu không.
- Chạy dài (bot mới chạy 15 phút mỗi lượt).

## 5. Gameplay còn dang dở

- **Temper Blade** (tab Talents) chỉ trừ 200 Gold và hiện dòng chữ, chưa tăng chỉ số nào.
- **Daily Boss** chỉ là chơi lại màn 1-10: chưa giới hạn mỗi ngày, chưa có phần thưởng riêng.
- **Mutator BLIND_FOG** (chương 3) không có tác dụng trong trận, chỉ hiện ở Home. POISON_MIASMA (chương 2) thì có.
- **Cây kỹ năng** mới có cho Hellfire Samurai. Bốn hero còn lại mỗi người có 2 chiêu.
- **Expedition** mới có 1 loại sự kiện (Forsaken Crossroads) và 2 khế ước.
- Nội dung: 7 kẻ địch (2 boss), 3 chương, 20 màn. Tab Shop, Modes, Talents còn trống nhiều chỗ.

## 6. Hình ảnh và âm thanh

- Lớp pixel hóa cho VFX (đã demo, chủ dự án chọn "để sau").
- Âm thanh thật thay cho 48 âm tạm của samurai (`data/audio.json`, chuyển file bằng `tools/audio/to_wav.sh`).
- Chữ trong UI đang viết thẳng trong code, chưa sẵn sàng dịch.
