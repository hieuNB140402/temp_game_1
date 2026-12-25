# Âm thanh Hellfire Samurai: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục>`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Crimson Chain Slash (`sk_karma_chain`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `chain_wind` | 0 | Nhân vật lấy đà, kiếm bốc lửa | 0.3 s | gió rít ngắn lẫn lửa bén vào lưỡi |
| ★ | `chain_cut1` | 390, 500 | Nhát chém thứ nhất và thứ hai (cùng một file, phát 2 lần) | 0.25 s | vút gọn, lửa xẹt, nhẹ hơn nhát cuối |
| ★ | `chain_cut3` | 630 | Nhát chém thứ ba, ngang và nặng nhất | 0.5 s | vút dài + dư âm lửa ù, có độ nặng |

## Bloodfire Wave (`sk_karma_wave`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `wave_charge` | 0 | Rút kiếm ra sau thấp, dồn lực | 0.25 s | hơi thở nén, lửa dồn lại |
| ★ | `wave_sweep` | 170 | Quét ngang rất nhanh, đao khí rời lưỡi | 0.35 s | vút rất nhanh, đỏ thẫm, tiếng rít sắc |
|  | `wave_fly` | 250 | Làn sóng lửa đen bay tới địch | 0.3 s | ù ù lửa lao đi, nhỏ dần |
| ★ | `wave_hit` | 340 | Đao khí chém chữ X vào địch | 0.4 s | chém xé + lửa nổ, hai nhát chéo |

## Hell Rush (`sk_karma_rush`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `rush_draw` | 0 | Cúi người, rút kiếm về sau | 0.25 s | kim loại rút khỏi vỏ nhẹ + lửa |
| ★ | `rush_dash` | 290 | Lao thẳng qua địch | 0.2 s | vụt cực nhanh, áp suất gió |
| ★ | `rush_pierce` | 340 | Chém xuyên giáp, giáp nứt vỡ | 0.5 s | kim loại vỡ rạn, mảnh giáp văng, lửa xẹt |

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
|  | `guard_raise` | 140 | Nâng kiếm ngang ngực, mũi kiếm quay lại | 0.4 s | xoay kiếm nhẹ, kim loại, hơi lạnh |
| ★ | `guard_stroke` | 330 | Tay vuốt dọc lưỡi, lửa lạnh chạy theo tay | 0.65 s | lửa lạnh trườn dọc lưỡi, ma sát kim loại + băng, tăng dần cao độ |
| ★ | `guard_flick` | 745 | Tay nhấc khỏi mũi kiếm và hất | 0.4 s | tia lửa lạnh bắn ra đầu mũi, chớp sáng sắc, dư âm trong |

## Ash Absorption (`sk_karma_absorb`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `absorb_orb` | 100 | Quả cầu vàng nạp năng lượng trước ngực | 1.0 s | hum ấm tăng dần, lấp lánh, đầy năng lượng |
|  | `absorb_threads` | 120 | Các sợi lửa từ địch bị hút về | 0.6 s | lửa bị kéo đi, ào ào, nhẹ |
| ★ | `absorb_heal` | 520 | Hồi máu, quả cầu tan vào người | 0.5 s | chuông ấm nhẹ, tan êm |

## Reverse Scale Riposte (`sk_karma_riposte`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `riposte_sink` | 0 | Hạ thấp người, gồng | 0.3 s | nặng, nén, tiếng giáp động |
| ★ | `riposte_cut` | 385 | Chém ngược từ dưới lên | 0.35 s | vút từ thấp lên cao, lửa phụt, rất dứt khoát |
| ★ | `riposte_burst` | 440 | Ngôi sao bùng nổ trên mặt địch | 0.5 s | nổ lửa lớn, tia lửa, nặng và gọn (đòn mạnh nhất) |

## Undying Flame Body (`sk_karma_body`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `body_plant` | 300 | Cắm kiếm trước mặt | 0.3 s | cắm xuống nền, trầm |
| ★ | `body_roar` | 450 | Ngả người gầm, lửa bùng quanh | 1.0 s | gầm trầm (nhân vật/quỷ), lửa bùng, rung |
| ★ | `body_ignite` | 520 | Cột lửa đỏ thẫm dựng sau lưng | 0.8 s | lửa cháy ào lên, lặng dần thành cháy nền |

## Hellfire Mark (`sk_karma_mark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `mark_signal` | 0 | Gồng người, tay nắm chuôi kiếm, vỏ kiếm xoay ngang | 0.3 s | nhẹ, kim loại và hơi thở |
| ★ | `mark_thrust` | 150 | Rút kiếm ngang theo vỏ, hất mũi kiếm ném dấu ấn | 0.3 s | vút thẳng, sắc, ngắn |
| ★ | `mark_flare` | 190 | Dấu ấn lửa bay tới, đóng vào ngực địch, lửa leo lên đầu | 0.7 s | xì xì lửa bay lên, vút cao |
| ★ | `mark_stamp` | 480 | Chuôi kiếm chạm vỏ (cạch), dấu ấn bùng cháy trên đầu địch | 0.5 s | chuông trầm đóng dấu, lửa nhỏ, dư âm |

## Netherworld Step (`sk_karma_step`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `step_vanish` | 90 | Nhân vật tan thành khói đen | 0.4 s | gió ngược, khói xì, biến mất êm |
| ★ | `step_stab` | 430 | Đâm từ sau lưng | 0.3 s | đâm sắc, im lặng trước đó rồi cú gọn |
| ★ | `step_burst` | 510 | Nghiệp Hỏa phun ra từ vết thương | 0.8 s | lửa trào lên, phun từng đợt, dư âm cháy |

## Soulsever (`sk_karma_sever`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `sever_draw` | 180 | Thế iai tĩnh lặng, rút kiếm chậm theo đường vỏ, ánh lạnh trên thép | 0.3 s | hơi nín, kim loại rất nhẹ |
|  | `sever_dash` | 340 | Biến mất, lướt xuyên qua địch (chỉ một vệt thẳng) | 0.2 s | vụt, gió |
| ★ | `sever_cut` | 785 | Cạch: kiếm vào vỏ, vết chém trắng xanh mở trên người địch | 0.5 s | một nhát cắt thật sạch, cao, kèm tiếng 'ting' sáng, rồi im |
|  | `sever_souls` | 830 | Hồn lửa lạnh bị xé ra khỏi vết chém, bay lên | 1.0 s | thì thầm, gió nhẹ, hơi ma mị |

## Unseal: Asura Realm (`sk_karma_realm`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `realm_crouch` | 0 | Nhún người, gồng | 0.3 s | trầm, lực dồn, giáp động |
|  | `realm_leap` | 380 | Bật nhảy lên, rút kiếm theo đường vỏ | 0.3 s | bật mạnh, gió |
| ★ | `realm_slam` | 1040 | Lao xuống chém dọc, mũi kiếm đập xuống nền đá | 0.7 s | nặng, đập xuống nền đá, rung sâu, màn hình tối lại |
| ★ | `realm_rift` | 1250 | Nền đá nứt toác ngang cả đấu trường, ánh đỏ đen trào lên, khe nứt lún vào nền | 0.6 s | đất nứt rền, lửa tím phun theo thứ tự |
| ★ | `realm_pillar` | 1150 | Ngay sau nhát chém, không gian nứt toác theo quỹ đạo lưỡi kiếm thành khe A Tu La | 0.9 s | cột lửa gầm, huyền ảo, tím, vang xa |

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
