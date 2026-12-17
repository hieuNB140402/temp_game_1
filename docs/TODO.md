# Việc chưa làm: Blade Pulse

Cập nhật: 2026-12-17. Phần đã làm nằm trong `PLAN.md` (Task 15.1 đến 15.7). Việc phát hành chi tiết nằm ở
`docs/release_checklist_android.md`. Ở đây chỉ gom những việc còn dở, theo thứ tự nên làm.

## 1. Kế hoạch nâng cấp 5 giai đoạn

| Giai đoạn | Tình trạng |
|---|---|
| 1. Bộ UI pixel gothic | Xong (Task 15.1, 15.4) |
| 2. Responsive, vùng an toàn | Xong (Task 15.6) |
| 3. Luồng chơi và giữ trạng thái giữa các node | Xong (Task 15.7): bước nhận thưởng gộp, giữ trạng thái hero, nền hệ hiệu ứng chung |
| 4. Cân bằng và AI kẻ địch | Chưa làm |
| 5. Đề xuất mở rộng, hiệu năng | Chưa làm |

Chủ dự án đã chốt 4 câu cho Giai đoạn 3 và 4 (2026-12-17); câu 1 và 2 đã làm xong ở Task 15.7, kèm 2 quyết định khi duyệt demo: sang node mới tính là một lượt của hero (độc chảy máu cắn, buff và khiên giảm 1 lượt), và 4 Upgrade Stones của node Elite vào túi như Hell Ember (trả cuối chuyến, mất nếu thua):
1. **Chọn Blessing:** sau mỗi trận, gộp thành một bước nhanh. Hạ địch xong thì phần thưởng bay vào túi ngay trên màn, không còn hộp thắng trận riêng; 3 thẻ Blessing trượt lên, chạm một thẻ là chọn và đi tiếp.
2. **Giữ qua các node trong một chuyến:** mọi thứ trên người hero (HP, AP, Thế, khiên, buff và debuff kể cả thiêu đốt/chảy máu với số lượt còn lại, lượt A Tu La Giới). Hiệu ứng nằm trên kẻ địch (Nghiệp Hỏa, Dấu Ấn, Vỡ Giáp) mất theo địch. Chỉ reset khi bắt đầu chuyến mới hoặc thua.
3. **Kinh tế phòng thủ** (AP khi đỡ/né, phản kích, cửa sổ đỡ): được chỉnh khi cân bằng, nhưng phải mô phỏng bằng bot và báo số cho chủ dự án duyệt trước khi áp.
4. **Icon cảnh báo đòn nặng:** không thêm. Người chơi đọc đòn bằng động tác và màu cảnh báo (vàng: đỡ được, xanh: chỉ né được).

Thứ tự đề xuất cho kế hoạch mở rộng (`De_xuat_mo_rong_gameplay_va_tien_trinh.md` của chủ dự án): cơ chế lõi trước (đã xong: luồng thưởng, giữ trạng thái, nền hệ hiệu ứng chung `RunEffects` mà Relic, Curse, Mutator sẽ gắn vào; còn lại: Break → Stagger → Execution, tương tác trạng thái, Perfect Chain nhẹ, cho BLIND_FOG tác dụng thật), rồi kẻ địch (move set dạng dữ liệu, AI, cân bằng), rồi chế độ (Boss Rush, Relic + Endless Abyss), nhân vật sau cùng.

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
- **Mutator BLIND_FOG** (chương 3) không có tác dụng trong trận, chỉ hiện ở Home. Cả hai mutator giờ là dữ liệu trong `data/expedition.json` (`mutators`); POISON_MIASMA chạy qua `RunEffects`, BLIND_FOG chưa có trigger nào.
- **Cây kỹ năng** mới có cho Hellfire Samurai. Bốn hero còn lại mỗi người có 2 chiêu.
- **Expedition** mới có 1 loại sự kiện (Forsaken Crossroads) và 2 khế ước.
- Nội dung: 7 kẻ địch (2 boss), 3 chương, 20 màn. Tab Shop, Modes, Talents còn trống nhiều chỗ.

## 6. Hình ảnh và âm thanh

- Lớp pixel hóa cho VFX (đã demo, chủ dự án chọn "để sau").
- Âm thanh thật thay cho 48 âm tạm của samurai (`data/audio.json`, chuyển file bằng `tools/audio/to_wav.sh`).
- Chữ trong UI đang viết thẳng trong code, chưa sẵn sàng dịch.
