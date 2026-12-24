# Âm thanh Kobold_mage: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_enemy_cues.py wire <thư mục>`. Mỗi id đã có tiếng trong game (Task 20.47); file cùng id sẽ thay nó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Lúc phát**: tên clip của Malvok và số ms tính từ lúc clip bắt đầu (game tự nhanh lên khi Malvok vào Cuồng Nộ), hoặc sự kiện trong trận.
- Âm cảnh báo đòn, đỡ, né, trúng đòn chung của game vẫn phát như cũ.

| | id | Lúc phát | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `kob_chant` | `atk_kfire_1` 40, `atk_kvolley_1` 40 | Lẩm bẩm với cây gậy | 0.55 s | khàn, thì thầm |
|  | `kob_charge` | `atk_kfire_1` 100, `atk_kvolley_1` 60 | Lửa bị hút vào đầu gậy | 0.5 s | lửa chạy ngược, tối dần |
| ★ | `kob_cast` | `atk_kfire_1` 600, `atk_kvolley_1` 540, 1180, `atk_kvolley_2` 90 | Phóng cầu lửa | 0.42 s | lửa phụt đi, gầm nhẹ |
|  | `kob_orb` | `atk_kvolley_1` 820 | Quả cầu lửa treo trên trời | 1.2 s | cháy, phập phồng |
| ★ | `kob_burst` | `atk_kfire_1` 860, `atk_kvolley_1` 1410, `atk_kvolley_2` 320 | Cầu lửa bùng trên người hero (90 ms hút vào) | 0.7 s | bùng, gầm, khô |
| ★ | `kob_comet` | `atk_kvolley_3` 130 | Quả cuối: sao lửa lao xuống, nó rít lên | 0.55 s | lửa lớn, tiếng rít |
| ★ | `kob_burst_big` | `atk_kvolley_3` 380 | Sao lửa nổ, đá vỡ (90 ms hút vào) | 1 s | bùng lớn, gầm sâu, đá |
|  | `kob_hurt` | `hurt` 0, `hurt_stunned` 0 | Trúng đòn | 0.3 s | ré cụt |
|  | `kob_groan` | `stagger` 40 | Choáng: loạng choạng, ngồi phịch xuống | 0.95 s | rên khàn, chìm xuống |
|  | `kob_rise` | `recover` 40 | Hết choáng: bám gậy đứng dậy, nện gậy, lửa bùng lại | 0.95 s | gằn, gậy nện, lửa |
| ★ | `kob_shriek` | `defeated` 30 | Chết: thét rồi chìm vào giọng khác | 0.95 s | thét gãy, tối dần |
|  | `kob_douse` | `defeated` 780 | Gậy đổ, lửa tắt | 0.6 s | gỗ sắt cùn, xì tắt |
| ★ | `kob_ash` | `defeated` 1130 | Lửa của chính nó bùng lên, cháy thành tro | 1.6 s | lửa gầm chậm, lách tách, thì thầm |
