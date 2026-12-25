# Âm thanh Hellfire Samurai: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục>`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Crimson Chain Slash (`sk_karma_chain`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `chain_wind` | 0 | Chạy tới, kiếm bén lửa | 0.44 s | gió lẫn lửa, bị nhát đầu nuốt |
| ★ | `chain_lash1` | 400 | Xích quấn địch sau nhát 1 | 0.27 s | xích sắt chạy rồi sập lại |
| ★ | `chain_lash2` | 580 | Xích quấn địch sau nhát 2 | 0.30 s | nặng hơn |
| ★ | `chain_lash3` | 780 | Xích quấn địch sau nhát 3 | 0.34 s | nặng nhất |
| ★ | `chain_snap` | 840 | Xích siết lại rồi nổ tung (1,00 s) | 0.95 s | sắt rên dâng dần, lặng, nổ, mắt xích rơi |

## Bloodfire Wave (`sk_karma_wave`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `wave_charge` | 0 | Lửa rút vào lưỡi kiếm | 0.34 s | hút vào, trầm |
| ★ | `wave_burn` | 300 | Chữ X cháy treo trong không khí | 0.40 s | lửa âm ỉ |
| ★ | `wave_fly` | 560 | Đao khí xuyên qua địch (0,70 s) rồi bay đi | 1.05 s | hút, khối lực, gầm trầm dần |

## Hell Rush (`sk_karma_rush`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `rush_draw` | 0 | Tay lên chuôi | 0.20 s | thép khẽ, hơi hút |
| ★ | `rush_dash` | 120 | Lao xuyên qua địch (0,33 s), đất cháy sau lưng | 0.62 s | xé gió, lửa |
| ★ | `rush_tear` | 930 | Vết chém khựng (0,94 s) rồi bung (1,09 s) | 1.10 s | đá rạn, im, rồi nặng và gầm |
| ★ | `rush_pit` | 1270 | Hố địa ngục mở, tay quỷ ghì, kéo xuống | 0.72 s | trầm sâu, thì thầm, xương, nuốt |
| ★ | `rush_rise` | 1930 | Trồi lên ở chỗ cũ | 0.50 s | hơi trầm thở ra |

## Heavenfire Pyre (`sk_karma_pyre`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `pyre_torch` | 170 | Kiếm giơ lên trời, lưỡi bén lửa (0,21 s) | 0.24 s | lửa bén phừng, ngắn |
| ★ | `pyre_plant` | 392 | Cắm kiếm xuống nền đá (0,40 s) | 0.42 s | nặng, khô, đá vỡ, thép trầm và ngắn |
| ★ | `pyre_crack` | 400 | Vết nứt chạy dưới đất tới chân địch (0,40 đến 0,54 s) | 0.36 s | đá toác từng nhịp, nhanh và to dần |
| ★ | `pyre_burst1` | 510 | Cột lửa thứ 1 phụt lên (0.54 s; tiếng mở trước 30 ms) | 0.50 s | lửa phụt, cột sau to và trầm hơn cột trước, tắt nhanh |
| ★ | `pyre_burst2` | 630 | Cột lửa thứ 2 phụt lên (0.66 s; tiếng mở trước 30 ms) | 0.56 s | lửa phụt, cột sau to và trầm hơn cột trước, tắt nhanh |
| ★ | `pyre_burst3` | 750 | Cột lửa thứ 3 phụt lên (0.78 s; tiếng mở trước 30 ms) | 0.62 s | lửa phụt, cột sau to và trầm hơn cột trước, tắt nhanh |
| ★ | `pyre_burst4` | 870 | Cột lửa thứ 4 phụt lên (0.90 s; tiếng mở trước 30 ms) | 0.68 s | lửa phụt, cột sau to và trầm hơn cột trước, tắt nhanh |
| ★ | `pyre_sky` | 920 | Gió bị hút lên mây, rồi cột lửa trời giáng xuống (1,08 s; chạm ở giây 0,16 của file) | 1.30 s | to nhất đúng lúc chạm, rồi cháy tàn dần |

## Purgatory Guard (`sk_karma_guard`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `guard_raise` | 120 | Nâng kiếm | 0.34 s | gió thấp, thép thì thầm |
| ★ | `guard_stroke` | 300 | Tay vuốt dọc lưỡi, lửa lạnh chạy theo | 0.50 s | lửa lạnh, thì thầm |
| ★ | `guard_oni` | 680 | Oni hiện sau lưng, mở mắt (0,89 s) | 1.05 s | hít vào rồi gầm trầm |

## Hellfire Mark (`sk_karma_mark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `mark_fling` | 50 | Hất lửa đi (0,30 s) | 0.34 s | hút, vụt |
| ★ | `mark_sear` | 380 | Mực cháy vỡ trên ngực địch, rút thành ấn (0,40 s) | 0.42 s | vỡ, xèo |
| ★ | `mark_stamp` | 760 | Ấn bùng cháy lúc kiếm vào bao (0,80 s) | 0.80 s | sắt nung đóng xuống, rên trầm |

## Netherworld Step (`sk_karma_step`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `step_pit` | 0 | Hố nuốt anh (0,19 s) | 0.36 s | mở và nuốt trong chớp mắt |
| ★ | `step_pop1` | 610 | Nghiệp Hỏa thứ 1 nổ | 0.30 s | ngắn, rách |
| ★ | `step_pop2` | 675, 805 | Nghiệp Hỏa thứ 2 và 4 nổ | 0.32 s | to dần |
| ★ | `step_pop3` | 740, 870 | Nghiệp Hỏa thứ 3 và 5 nổ | 0.36 s | to dần |
| ★ | `step_big` | 930 | Từ 6 Nghiệp Hỏa: cú nổ có Oni (0,955 s) | 0.90 s | nặng, Oni gầm |
| ★ | `step_back` | 830 | Hố kéo anh về | 0.46 s | như lúc đi |

## Ash Absorption (`sk_karma_absorb`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `absorb_pull` | 160 | Ba cú giật lửa khỏi địch, rút vào kiếm (0,605 s) | 0.52 s | xé, rít, im bặt |
| ★ | `absorb_heal` | 600 | Lửa bừng trong người, hồi máu (0,86 s) | 1.00 s | ấm, trầm |

## Reverse Scale Riposte (`sk_karma_riposte`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `riposte_sink` | 0 | Giáp nén, lửa bật dưới chân (0,26 s) | 0.42 s | giáp, lửa |
| ★ | `riposte_burst` | 420 | Cột lửa sau nhát hất (0,445 s) | 0.95 s | nặng, lửa vút cao, vảy sắt |

## Undying Flame Body (`sk_karma_body`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `body_plant` | 400 | Cắm kiếm xuống đá (0,43 s) | 0.50 s | nặng, khô |
| ★ | `body_rise` | 470 | Lửa phủ kín người, Oni hít vào | 0.45 s | dâng dần rồi khựng |
| ★ | `body_oni` | 870 | Oni nhập xác (0,90 s) | 1.15 s | gầm, lửa nổ tung |

## Soulsever (`sk_karma_sever`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `sever_leap` | 280 | Lửa lạnh bật anh lên (0,30 s) | 0.50 s | lạnh, vút |
| ★ | `sever_draw` | 620 | Thép lóe trên không (0,77 s) | 0.35 s | nín thở, thép khẽ, hút |
| ★ | `sever_souls` | 1010 | Hồn bị xé ra (1,04 s) | 1.10 s | lực lạnh, gào bay lên |
| ★ | `sever_gate` | 1420 | Hố xanh kéo về | 0.70 s | trầm, lạnh |

## Unseal: Asura Realm (`sk_karma_realm`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `realm_gather` | 0 | Lửa chiến trường bị hút về | 0.40 s | hút, đá rung |
| ★ | `realm_leap` | 370 | Nhảy lên (0,38 s) | 0.36 s | bật, vút |
| ★ | `realm_oni` | 450 | Oni khổng lồ dựng dậy, nâng kiếm | 0.50 s | gầm dâng dần, gân xương, nín |
| ★ | `realm_slam` | 1010 | Oni bổ xuống (1,04 s) | 1.10 s | nặng nhất các chiêu thường |
| ★ | `realm_rift` | 1360 | Khe rách thở, đất nứt khắp nơi | 1.05 s | trầm sâu, đá nứt chạy |

## Sự kiện cơ chế (Thế, Nghiệp Hỏa, khiên, phản nổ)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `stance_ash` | 0 | Chuyển sang Thế Tàn Tro | 0.50 s | hơi thở ra, tro |
| ★ | `stance_inferno` | 0 | Chuyển sang Thế Hỏa Ngục | 0.50 s | bén lửa |
| ★ | `stance_purgatory` | 0 | Chuyển sang Thế Luyện Ngục | 0.55 s | lửa lạnh |
| ★ | `stance_realm` | 0 | Vào A Tu La Giới | 0.90 s | vật khổng lồ thở |
| ★ | `karma_burn` | 0 | Nghiệp Hỏa đốt địch | 0.50 s | bùng, xèo |
| ★ | `shield_block` | 0 | Khiên lửa đỡ đòn | 0.45 s | đục, sâu |
| ★ | `shield_break` | 0 | Khiên lửa vỡ | 0.70 s | xé, lửa lạnh tan |
| ★ | `body_reflect` | 0 | Hỏa Thân đốt ngược địch | 0.60 s | quất, bùng |
