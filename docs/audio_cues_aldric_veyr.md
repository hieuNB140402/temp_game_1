# Âm thanh Aldric Veyr: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục> --manifest tools/audio/aldric_cues.json`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Iron Cut (`sk_aldric_basic`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_basic_swing` | 380 | Đánh thường: quét kiếm ngang | 0.3 s | gió nặng của trường kiếm |
| ★ | `al_basic_hit` | 520 | Đánh thường: nhát bổ trúng | 0.3 s | thép chém vào giáp, tiếng va đục |

## Bastion Counter (`sk_aldric_counter`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_counter_cut` | 180 | Phản kích sau khi đỡ | 0.35 s | vút nhanh rồi keng |

## Armor-Rending Edge (`sk_aldric_rend`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_drag` | 160 | Lưỡi kiếm kéo sát đất lúc lao tới | 0.35 s | thép cào đá, tóe lửa |
| ★ | `al_upcut` | 540 | Nhát hất chéo lên xé giáp | 0.35 s | vút lên, giáp rách kêu rít |

## Flesh-Splitting Point (`sk_aldric_pierce`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_thrust` | 520; Hilt and Point: 900; Triple Ironbreaker: 500 | Đâm xuyên | 0.25 s | vút thẳng, xuyên giáp khô |
| ★ | `al_rip` | 780 | Giật kéo rạch ngược | 0.35 s | xé thịt, máu bắn |

## Shield Edge Slam (`sk_aldric_shieldslam`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_shield_bash` | 540; Tempo Ram: 450; Raise the Bulwark: 540; Battlefield Warcry: 890; Bastion Verdict: 940 | Khiên húc vào ngực | 0.35 s | khiên sắt dày đập đục, vang trầm |
| ★ | `al_flat_slam` | 880 | Bản kiếm giáng xuống | 0.4 s | thép bẹt đập mạnh, keng dày |

## Tempo Ram (`sk_aldric_ram`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_ram_dash` | 120 | Lao tới sau khiên | 0.3 s | gió rít thấp, giáp lạch cạch |

## Hilt and Point (`sk_aldric_combo`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_hilt_jab` | 500 | Thúc đốc kiếm | 0.2 s | cộc gọn, kim loại ngắn |
| ★ | `al_edge_sweep` | 640; Bastion Verdict: 1180; Ironwall Counter: 510 | Quẹt mép khiên / quét ngang | 0.35 s | thép miết qua giáp, tia lửa |

## Mountain-Breaking Quake (`sk_aldric_quake`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_ground_slam` | 550; Bastion Verdict: 1740; Heaven's Iron Judgment: 540 | Dộng khiên xuống đá | 0.5 s | đá vỡ, chấn động trầm |
| ★ | `al_heavy_chop` | 980; Battlefield Warcry: 1110 | Bổ dọc nặng qua đầu | 0.45 s | gió nặng rồi chém sâu, sàn rung |

## Raise the Bulwark (`sk_aldric_bulwark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_shield_plant` | 850 | Ghim khiên xuống sàn | 0.3 s | khiên cắm đá, bụi rơi |
|  | `al_ward_up` | 1000; Ironwall Counter: 900 | Có Giáp ảo / Phản đòn | 0.6 s | ánh kim ngân dài, ấm |

## Ironwall Counter (`sk_aldric_ironwall`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_steel_glint` | 1000; Bastion Verdict: 140 | Lóe ánh thép | 0.4 s | ting cao, sáng |

## Battlefield Warcry (`sk_aldric_warcry`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_roar` | 140 | Battlefield Warcry: giơ kiếm gầm lên | 0.8 s | tiếng gầm trầm của hiệp sĩ trong mũ sắt (đang dùng tạm tiếng của Samurai) |
| ★ | `al_knock` | 130 | Gõ bản kiếm lên khiên | 0.35 s | keng vang, khí thế |

## Twin Collapse (`sk_aldric_collapse`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_hammer_swing` | 460 | Vung khiên như búa | 0.45 s | gió rất trầm, va đục lớn |
| ★ | `al_collapse` | 1020 | Bổ sập xuống đá | 0.7 s | chém nặng, đá sập, rền |

## Triple Ironbreaker (`sk_aldric_triple`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_uppercut` | 770 | Móc khiên hất lên | 0.35 s | va đục rồi vút lên |
| ★ | `al_pin_chop` | 1110 | Bổ ghim sàn | 0.6 s | thép cắm đá, chấn động |

## Heaven's Iron Judgment (`sk_aldric_heaven`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_rise_cut` | 800; Bastion Verdict: 1490 | Hất trảm ngược khổng lồ | 0.45 s | vút lên rộng, gió xé |
| ★ | `al_heaven_chop` | 1300 | Nhảy bổ xuống | 0.8 s | rơi nặng, nổ đá, rền dài |

## Bastion Verdict (`sk_aldric_execute`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_ult_dim` | 0 | Tuyệt kỹ: trời tối, mặt trời đen | 1.2 s | rền trầm dâng lên, gió lạnh |
| ★ | `al_giant_fall` | 2220 | Thanh kiếm khổng lồ rơi từ trời | 0.3 s | rít dài trượt xuống |
| ★ | `al_ult_impact` | 2340 | Cắm kiếm, thanh kiếm khổng lồ đâm xuống | 1.2 s | nổ lớn, thép ngân, đá vỡ, rền dài |
