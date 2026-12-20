# Âm thanh Aldric Veyr: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục> --manifest tools/audio/aldric_cues.json`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Trảm Thiết Căn Bản (`sk_aldric_basic`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_basic_swing` | 170 | Đánh thường: vung kiếm qua đầu | 0.3 s | gió nặng của trường kiếm |
| ★ | `al_basic_hit` | 340 | Đánh thường: nhát bổ trúng | 0.3 s | thép chém vào giáp, tiếng va đục |

## Phản Đòn Thành Lũy (`sk_aldric_counter`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_counter_cut` | 180 | Phản kích sau khi đỡ | 0.35 s | vút nhanh rồi keng |

## Lưỡi Cắt Rách Giáp (`sk_aldric_rend`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_drag` | 80 | Lưỡi kiếm kéo sát đất lúc lao tới | 0.35 s | thép cào đá, tóe lửa |
| ★ | `al_upcut` | 400 | Nhát hất chéo lên xé giáp | 0.35 s | vút lên, giáp rách kêu rít |

## Mũi Kiếm Xẻ Thịt (`sk_aldric_pierce`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_thrust` | 400; Liên Kích Cán & Mũi: 870; Phá Thiết Tam Liên: 400 | Đâm xuyên | 0.25 s | vút thẳng, xuyên giáp khô |
| ★ | `al_rip` | 700 | Giật kéo rạch ngược | 0.35 s | xé thịt, máu bắn |

## Đập Cạnh Khiên Đè Thế (`sk_aldric_shieldslam`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_shield_bash` | 440; Húc Thuẫn Đoạt Nhịp: 440; Lập Trận Thành Lũy: 440; Khí Thế Chiến Trường: 440; Phán Quyết Thành Lũy: 550 | Khiên húc vào ngực | 0.35 s | khiên sắt dày đập đục, vang trầm |
| ★ | `al_flat_slam` | 730 | Bản kiếm giáng xuống | 0.4 s | thép bẹt đập mạnh, keng dày |

## Húc Thuẫn Đoạt Nhịp (`sk_aldric_ram`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_ram_dash` | 220 | Lao tới sau khiên | 0.3 s | gió rít thấp, giáp lạch cạch |

## Liên Kích Cán & Mũi (`sk_aldric_combo`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_hilt_jab` | 420 | Thúc đốc kiếm | 0.2 s | cộc gọn, kim loại ngắn |
| ★ | `al_edge_sweep` | 640; Giáp Sắt Phản Đòn: 420; Phán Quyết Thành Lũy: 930 | Quẹt mép khiên / quét ngang | 0.35 s | thép miết qua giáp, tia lửa |

## Chấn Địa Phá Sơn (`sk_aldric_quake`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_ground_slam` | 440; Thiên Tru Thiết Trảm: 440; Phán Quyết Thành Lũy: 1300 | Dộng khiên xuống đá | 0.5 s | đá vỡ, chấn động trầm |
| ★ | `al_heavy_chop` | 800; Khí Thế Chiến Trường: 690 | Bổ dọc nặng qua đầu | 0.45 s | gió nặng rồi chém sâu, sàn rung |

## Lập Trận Thành Lũy (`sk_aldric_bulwark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_shield_plant` | 700 | Ghim khiên xuống sàn | 0.3 s | khiên cắm đá, bụi rơi |
|  | `al_ward_up` | 760; Giáp Sắt Phản Đòn: 700 | Có Giáp ảo / Phản đòn | 0.6 s | ánh kim ngân dài, ấm |

## Giáp Sắt Phản Đòn (`sk_aldric_ironwall`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `al_steel_glint` | 750; Phán Quyết Thành Lũy: 280 | Lóe ánh thép | 0.4 s | ting cao, sáng |

## Khí Thế Chiến Trường (`sk_aldric_warcry`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_knock` | 200 | Gõ bản kiếm lên khiên | 0.35 s | keng vang, khí thế |

## Song Trảm Đổ Sập (`sk_aldric_collapse`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_hammer_swing` | 420 | Vung khiên như búa | 0.45 s | gió rất trầm, va đục lớn |
| ★ | `al_collapse` | 830 | Bổ sập xuống đá | 0.7 s | chém nặng, đá sập, rền |

## Phá Thiết Tam Liên (`sk_aldric_triple`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_uppercut` | 680 | Móc khiên hất lên | 0.35 s | va đục rồi vút lên |
| ★ | `al_pin_chop` | 1040 | Bổ ghim sàn | 0.6 s | thép cắm đá, chấn động |

## Thiên Tru Thiết Trảm (`sk_aldric_heaven`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_rise_cut` | 660; Phán Quyết Thành Lũy: 1460 | Hất trảm ngược khổng lồ | 0.45 s | vút lên rộng, gió xé |
| ★ | `al_heaven_chop` | 1040 | Nhảy bổ xuống | 0.8 s | rơi nặng, nổ đá, rền dài |

## Phán Quyết Thành Lũy (`sk_aldric_execute`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_ult_dim` | 0 | Tuyệt kỹ: trời tối, mặt trời đen | 1.2 s | rền trầm dâng lên, gió lạnh |
| ★ | `al_giant_fall` | 1700 | Thanh kiếm khổng lồ rơi từ trời | 0.3 s | rít dài trượt xuống |
| ★ | `al_ult_impact` | 1900 | Cắm kiếm, thanh kiếm khổng lồ đâm xuống | 1.2 s | nổ lớn, thép ngân, đá vỡ, rền dài |
