# Âm thanh Hellfire Samurai: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục>`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Xích Hỏa Liên Trảm (`sk_karma_chain`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `chain_wind` | 0 | Nhân vật lấy đà, kiếm bốc lửa | 0.3 s | gió rít ngắn lẫn lửa bén vào lưỡi |
| ★ | `chain_cut1` | 390, 500 | Nhát chém thứ nhất và thứ hai (cùng một file, phát 2 lần) | 0.25 s | vút gọn, lửa xẹt, nhẹ hơn nhát cuối |
| ★ | `chain_cut3` | 630 | Nhát chém thứ ba, ngang và nặng nhất | 0.5 s | vút dài + dư âm lửa ù, có độ nặng |

## Huyết Hỏa Đao Khí (`sk_karma_wave`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `wave_charge` | 0 | Rút kiếm ra sau thấp, dồn lực | 0.25 s | hơi thở nén, lửa dồn lại |
| ★ | `wave_sweep` | 170 | Quét ngang rất nhanh, đao khí rời lưỡi | 0.35 s | vút rất nhanh, đỏ thẫm, tiếng rít sắc |
|  | `wave_fly` | 250 | Làn sóng lửa đen bay tới địch | 0.3 s | ù ù lửa lao đi, nhỏ dần |
| ★ | `wave_hit` | 340 | Đao khí chém chữ X vào địch | 0.4 s | chém xé + lửa nổ, hai nhát chéo |

## Địa Ngục Xung Kích (`sk_karma_rush`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `rush_draw` | 0 | Cúi người, rút kiếm về sau | 0.25 s | kim loại rút khỏi vỏ nhẹ + lửa |
| ★ | `rush_dash` | 290 | Lao thẳng qua địch | 0.2 s | vụt cực nhanh, áp suất gió |
| ★ | `rush_pierce` | 340 | Chém xuyên giáp, giáp nứt vỡ | 0.5 s | kim loại vỡ rạn, mảnh giáp văng, lửa xẹt |

## Thiên Hỏa Phần Thành (`sk_karma_pyre`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `pyre_plant` | 310 | Cắm kiếm xuống đất | 0.4 s | cắm nặng xuống nền đá, bụi, rung trầm |
| ★ | `pyre_pillar` | 340, 470, 600, 730, 860 | Năm cột lửa mọc dưới địch, mỗi cột một lần (cùng một file, phát 5 lần) | 0.5 s | lửa phụt lên ào, nổ lửa trầm, mỗi lần cao dần |

## Thế Thủ Luyện Ngục (`sk_karma_guard`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `guard_raise` | 0 | Nâng kiếm ngang ngực, mũi kiếm quay lại | 0.4 s | xoay kiếm nhẹ, kim loại, hơi lạnh |
| ★ | `guard_stroke` | 420 | Tay vuốt dọc lưỡi, lửa lạnh chạy theo tay | 0.65 s | lửa lạnh trườn dọc lưỡi, ma sát kim loại + băng, tăng dần cao độ |
| ★ | `guard_flick` | 1080 | Tay nhấc khỏi mũi kiếm và hất | 0.4 s | tia lửa lạnh bắn ra đầu mũi, chớp sáng sắc, dư âm trong |

## Tàn Tro Hấp Thụ (`sk_karma_absorb`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `absorb_orb` | 100 | Quả cầu vàng nạp năng lượng trước ngực | 1.0 s | hum ấm tăng dần, lấp lánh, đầy năng lượng |
|  | `absorb_threads` | 120 | Các sợi lửa từ địch bị hút về | 0.6 s | lửa bị kéo đi, ào ào, nhẹ |
| ★ | `absorb_heal` | 520 | Hồi máu, quả cầu tan vào người | 0.5 s | chuông ấm nhẹ, tan êm |

## Nghịch Lân Phản Trảm (`sk_karma_riposte`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `riposte_sink` | 0 | Hạ thấp người, gồng | 0.3 s | nặng, nén, tiếng giáp động |
| ★ | `riposte_cut` | 300 | Chém ngược từ dưới lên | 0.35 s | vút từ thấp lên cao, lửa phụt, rất dứt khoát |
| ★ | `riposte_burst` | 340 | Ngôi sao bùng nổ trên mặt địch | 0.5 s | nổ lửa lớn, tia lửa, nặng và gọn (đòn mạnh nhất) |

## Bất Diệt Hỏa Thân (`sk_karma_body`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `body_plant` | 300 | Cắm kiếm trước mặt | 0.3 s | cắm xuống nền, trầm |
| ★ | `body_roar` | 450 | Ngả người gầm, lửa bùng quanh | 1.0 s | gầm trầm (nhân vật/quỷ), lửa bùng, rung |
| ★ | `body_ignite` | 520 | Cột lửa đỏ thẫm dựng sau lưng | 0.8 s | lửa cháy ào lên, lặng dần thành cháy nền |

## Hỏa Ngục Dấu Ấn (`sk_karma_mark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `mark_signal` | 0 | Tay phụ đưa lên, làm dấu ấn | 0.3 s | nhẹ, kim loại và hơi thở |
| ★ | `mark_thrust` | 250 | Bước dài, đâm thẳng ra | 0.3 s | vút thẳng, sắc, ngắn |
| ★ | `mark_flare` | 280 | Pháo hiệu vọt lên trên đầu địch | 0.7 s | xì xì lửa bay lên, vút cao |
| ★ | `mark_stamp` | 700 | Ngôi sao treo, dấu ấn đóng xuống | 0.5 s | chuông trầm đóng dấu, lửa nhỏ, dư âm |

## U Minh Bộ (`sk_karma_step`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `step_vanish` | 0 | Nhân vật tan thành khói đen | 0.4 s | gió ngược, khói xì, biến mất êm |
| ★ | `step_stab` | 340 | Đâm từ sau lưng | 0.3 s | đâm sắc, im lặng trước đó rồi cú gọn |
| ★ | `step_burst` | 360 | Nghiệp Hỏa phun ra từ vết thương | 0.8 s | lửa trào lên, phun từng đợt, dư âm cháy |

## Đoạn Hồn Trảm (`sk_karma_sever`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `sever_draw` | 0 | Kiếm dựng trước mặt, khoảng lặng | 0.3 s | hơi nín, kim loại rất nhẹ |
|  | `sever_dash` | 280 | Lướt qua địch | 0.2 s | vụt, gió |
| ★ | `sever_cut` | 400 | Nhát bổ xuyên người, tia sáng trắng | 0.5 s | một nhát cắt thật sạch, cao, kèm tiếng 'ting' sáng, rồi im |
|  | `sever_souls` | 520 | Linh hồn bay lên, khói tím dưới sàn | 1.0 s | thì thầm, gió nhẹ, hơi ma mị |

## Khai Mở: A Tu La Giới (`sk_karma_realm`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `realm_crouch` | 0 | Nhún người, gồng | 0.3 s | trầm, lực dồn, giáp động |
|  | `realm_leap` | 180 | Bật nhảy lên | 0.3 s | bật mạnh, gió |
| ★ | `realm_slam` | 340 | Cầm kiếm ngược hai tay đập xuống đất | 0.7 s | nặng, đập xuống nền đá, rung sâu, màn hình tối lại |
| ★ | `realm_rift` | 360 | Vết nứt lửa tím chạy dọc mặt đất | 0.6 s | đất nứt rền, lửa tím phun theo thứ tự |
| ★ | `realm_pillar` | 420 | Cột lửa tím vọt lên xuyên địch | 0.9 s | cột lửa gầm, huyền ảo, tím, vang xa |

## Sự kiện cơ chế (Thế, Nghiệp Hỏa, khiên, phản nổ)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `stance_ash` | 0 | Chuyển sang Thế Tàn Tro | 0.5 s | tro tàn, hơi lạnh, lặng, tối |
| ★ | `stance_inferno` | 0 | Chuyển sang Thế Hỏa Ngục | 0.5 s | lửa bùng, nóng, hung hãn |
| ★ | `stance_purgatory` | 0 | Chuyển sang Thế Luyện Ngục | 0.5 s | lạnh, băng, vững như thép |
| ★ | `stance_realm` | 0 | Mở A Tu La Giới (cả hai Thế) | 0.8 s | vừa nóng vừa lạnh, huyền ảo, dữ dội |
| ★ | `karma_burn` | 0 | Nghiệp Hỏa thiêu địch đầu lượt | 0.4 s | lửa cháy xèo, ngắn, không che đòn đánh |
| ★ | `shield_block` | 0 | Khiên lửa lạnh chặn một đòn | 0.4 s | va chạm lạnh, băng và lửa, dứt |
|  | `shield_break` | 0 | Khiên lửa lạnh vỡ hoặc tan | 0.5 s | vỡ vụn băng, tản ra |
| ★ | `body_reflect` | 0 | Đỡ đòn, kiếm nổ lửa vào kẻ tấn công | 0.5 s | nổ lửa mạnh, dứt khoát, đòn phản |

**Đã có tiếng thật:** `ultimate_slash` (tuyệt kỹ Yama's Slash, file chủ dự án gửi 2026-12-22), phát 1.770 ms sau khi bắt đầu, -4,5 dB; chiêu này không phát tiếng trúng đòn.

**Tiếng từng hit (2026-12-22):** `hit_slash` là file `splash.m4a` chủ dự án gửi, tăng 8,9 dB rồi +1,5 dB trong dữ liệu; mỗi hit phát một lần, phần mạnh nhất rơi đúng lúc chạm (layer sớm hơn 120 ms). Phản đòn dùng `hit_slash_now` (cùng tiếng, cắt đầu) theo lúc trừ máu. `chain_cut1`, `chain_cut3`, `wave_sweep`, `rush_pierce`, `riposte_cut`, `step_stab`, `sever_cut` và `basic_attack` không còn được phát.

**Tiếng đút kiếm (2026-12-22):** `sheathe` là file `dut_kiem.m4a` chủ dự án gửi, -3 dB, phát một lần ở 15 đòn có tra kiếm; tiếng cạch nằm ở 170 ms trong file, rơi đúng lúc lưỡi vào hết bao. Đổi nhịp clip nào thì phải dời layer `hs_sheathe` của đòn đó.

**Tiếng rút 2/10 lưỡi kiếm ở Yama's Slash (2026-12-22):** `ultimate_draw` là file `rut_kiem_ultimate_.m4a` chủ dự án gửi (thêm đoạn tắt dần 30 ms ở cuối), phát ở 1.450 ms, trùng tia sáng ở miệng bao.

**Lưu ý:** thời điểm đang dùng nằm trong `data/audio.json`. Bảng ở trên và `tools/audio/samurai_cues.json` là bản cũ: chạy `wire_cues.py wire` cho Samurai sẽ ghi đè tiếng từng hit và các nhịp đã chỉnh.
