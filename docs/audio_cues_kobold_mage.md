# Âm thanh Kobold_mage: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_enemy_cues.py wire <thư mục>`. Hiện mỗi id đã có âm tạm tổng hợp bằng code; file thật cùng id sẽ thay nó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Lúc phát**: tên clip của Malvok và số ms tính từ lúc clip bắt đầu (game tự nhanh lên khi Malvok vào Cuồng Nộ), hoặc sự kiện trong trận.
- Âm cảnh báo đòn, đỡ, né, trúng đòn chung của game vẫn phát như cũ.

| | id | Lúc phát | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `kob_charge` | `atk_kfire_1` 120, `atk_kvolley_1` 120 | Tụ lửa ở đầu gậy | 0.5 s | lửa bùng, tí tách, hơi rít |
| ★ | `kob_cast` | `atk_kfire_1` 600, `atk_kvolley_1` 540, 1180, `atk_kvolley_2` 90, `atk_kvolley_3` 150 | Phóng cầu lửa | 0.35 s | phụt lửa, gió vút |
| ★ | `kob_burst` | `atk_kfire_1` 950, `atk_kvolley_1` 1500, `atk_kvolley_2` 410, `atk_kvolley_3` 470 | Cầu lửa nổ trúng hero | 0.45 s | nổ lửa giòn, lách tách |
|  | `kob_orb` | `atk_kvolley_1` 850 | Quả cầu lửa treo trên trời | 1.2 s | lửa cháy rền, ngân trầm |
|  | `kob_hiss` | sự kiện `staggered` | Bị Break, choáng | 0.5 s | tiếng rít khàn của bò sát |
|  | `kob_shriek` | `defeated` 40 | Chết: kêu thét | 0.5 s | thét chói, nghẹn |
|  | `kob_douse` | `defeated` 800 | Gậy rơi, lửa tắt | 0.6 s | gậy gỗ lăn cộc, lửa xèo tắt |
| ★ | `kob_ash` | `defeated` 1150, 1900 | Lửa của chính nó bùng lên, rồi cháy thành tro | 0.9 s | than nổ lách tách, gió thổi tro |
