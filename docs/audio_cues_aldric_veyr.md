# Âm thanh Aldric Veyr: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục> --manifest tools/audio/aldric_cues.json`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Sự kiện cơ chế (Thế, Nghiệp Hỏa, khiên, phản nổ)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_parry` | 0 | Đỡ thành công (parry_khien của chủ dự án) | 1.12 s | khiên sắt chặn vũ khí |

## Iron Cut (`sk_aldric_basic`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_rush` | 83; Armor-Rending Edge: 33; Flesh-Splitting Point: 133; Shield Edge Slam: 100; Tempo Ram: 33; Hilt and Point: 83; Mountain-Breaking Quake: 100; Raise the Bulwark: 67; Ironwall Counter: 83; Battlefield Warcry: 483; Twin Collapse: 100; Triple Ironbreaker: 117; Iron Judgment of the Fallen: 100; Bastion Verdict: 550 | Lao tới (mọi chiêu) | 0.5 s | gió thấp, rất nhẹ |
| ★ | `al_cut` | 338; Hilt and Point: 605; Mountain-Breaking Quake: 897; Ironwall Counter: 322; Battlefield Warcry: 1088; Twin Collapse: 1088; Iron Judgment of the Fallen: 1388; Bastion Verdict: 1047 | Nhát chém của trường kiếm (slpash_2 của chủ dự án, hạ trầm) | 1.05 s | chém dày, nặng |
| ★ | `al_hit` | 533; Hilt and Point: 800; Ironwall Counter: 517; Bastion Verdict: 1242 | Kiếm vào giáp | 0.7 s | va giáp ngắn, nặng, trong |

## Bastion Counter (`sk_aldric_counter`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_counter_hit` | 0; Bastion Counter: 0 | Phản đòn: nhát bổ trúng | 0.7 s | chém xẻ giáp, gọn, không nổ |

## Armor-Rending Edge (`sk_aldric_rend`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_drag` | 100 | Armor-Rending Edge: mũi kiếm cày đá | 0.5 s | thép cào đá trầm |
| ★ | `al_upcut` | 352; Iron Judgment of the Fallen: 710; Bastion Verdict: 1402 | Xé kiếm từ đất lên | 1.05 s | chém ngược rất dày |
| ★ | `al_rip_armour` | 567; Iron Judgment of the Fallen: 933; Bastion Verdict: 1625 | Giáp bị xé, nền đá bật tung | 1.1 s | giáp vỡ, đá nổ trầm, khô |

## Flesh-Splitting Point (`sk_aldric_pierce`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_thrust` | 513; Triple Ironbreaker: 513 | Đâm xuyên giáp | 0.65 s | vút ngắn, xuyên thép nặng |
| ★ | `al_tear` | 670 | Flesh-Splitting Point: xoáy và giật kiếm ra | 0.95 s | xé, chém ngược |

## Shield Edge Slam (`sk_aldric_shieldslam`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_bash` | 517; Raise the Bulwark: 533 | Khiên húc trúng | 0.7 s | khối sắt đục, dày |
| ★ | `al_slam` | 942; Mountain-Breaking Quake: 567; Iron Judgment of the Fallen: 567; Raise the Bulwark: 800 | Mũi khiên bổ xuống nền | 1.1 s | sắt nặng, đá nổ trầm, khô |

## Tempo Ram (`sk_aldric_ram`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_bash_big` | 467; Battlefield Warcry: 933, 1083; Twin Collapse: 533; Bastion Verdict: 958 | Khiên húc mạnh | 0.95 s | khối sắt rất nặng, đá vỡ |
| ★ | `al_plough` | 550; Ironwall Counter: 717 | Cày trên đá | 0.4 s | sắt và đá nghiến |
| ★ | `al_heave` | 703; Triple Ironbreaker: 833 | Hất khiên từ dưới lên | 1 s | gió dày, sắt, đá bật |
| ★ | `al_land` | 1083; Hilt and Point: 1375; Ironwall Counter: 1408; Battlefield Warcry: 1483; Triple Ironbreaker: 1783; Iron Judgment of the Fallen: 2200; Bastion Verdict: 3275 | Địch rơi xuống | 0.4 s | giáp đổ nặng, ngắn |

## Hilt and Point (`sk_aldric_combo`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_pommel` | 533 | Hilt and Point: chuôi kiếm vào mũ | 0.45 s | cộc đục, nặng, ngắn |
| ★ | `al_lance` | 1055 | Hilt and Point: đâm xuyên, nền nứt | 1.2 s | vút, xuyên giáp, đá xẻ |

## Mountain-Breaking Quake (`sk_aldric_quake`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_peaks` | 633 | Quake: núi trồi lên | 0.75 s | đá lớn nhô lên từng ngọn |
| ★ | `al_crush` | 1100; Battlefield Warcry: 1292 | Bổ xuống, đá vỡ tung | 1.3 s | đá sập rất nặng, khô |

## Raise the Bulwark (`sk_aldric_bulwark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_fortress` | 933 | Thành trì trồi lên | 1 s | đất rền, tường đá và cổng khép |
| ★ | `al_gather` | 1600; Ironwall Counter: 1600; Iron Judgment of the Fallen: 1100 | Sức mạnh thu vào khiên | 0.6 s | gió hút vào, khép nặng |

## Bastion Verdict (`sk_aldric_execute`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_city` | 1690 | Tuyệt kỹ: thành trì trồi lên, rồi lặng một nhịp | 0.6 s | đất rền, tường đá khép |
| ★ | `al_dim` | 33 | Tuyệt kỹ: trời tối, tro bắt đầu rơi | 1.1 s | đất rền dâng lên |
| ★ | `al_giant_cut` | 2303 | Tuyệt kỹ: đại kiếm của người khổng lồ | 1.3 s | chém cực trầm |
| ★ | `al_verdict` | 2633 | Tuyệt kỹ: nhát bổ cuối | 2 s | thành vỡ, đá sập, long trời |

## Ironwall Counter (`sk_aldric_ironwall`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_wall` | 1000 | Ironwall: tường khiên cắm xuống | 1.1 s | sắt nặng cắm đá liên tiếp |
| ★ | `al_spears` | 1118 | Ironwall: sáu ngọn giáo đâm ra | 0.75 s | đâm liên tiếp, đanh |

## Battlefield Warcry (`sk_aldric_warcry`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_roar` | 175 | Warcry: đoàn hiệp sĩ gầm | 1 s | nhiều giọng trầm, một nhịp khiên |
| ★ | `al_charge` | 567 | Warcry: đoàn quân xung phong | 0.6 s | đất rền, tiếng hô |

## Twin Collapse (`sk_aldric_collapse`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_tower` | 833 | Twin Collapse: tháp thứ nhất đổ | 1.1 s | tháp đá đổ, trầm |
| ★ | `al_ruin` | 1283 | Twin Collapse: tháp thứ hai sập | 1.6 s | sập từng tầng, rất nặng |

## Triple Ironbreaker (`sk_aldric_triple`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_forge` | 167 | Triple Ironbreaker: lò rèn bừng lên | 0.9 s | hơi lửa trầm |
| ★ | `al_hammer` | 1383 | Triple Ironbreaker: búa đập | 1 s | khối sắt khổng lồ, không ngân |
| ★ | `al_molten` | 1533 | Triple Ironbreaker: đe vỡ, sắt lỏng phụt | 1.3 s | nổ đá, lửa phụt |

## Iron Judgment of the Fallen (`sk_aldric_heaven`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `al_blades` | 600 | Iron Judgment of the Fallen: kiếm của người đã ngã mọc lên | 0.6 s | sắt kéo lên khỏi đá, trầm |
| ★ | `al_heaven_blow` | 1583 | Iron Judgment of the Fallen: đại kiếm giáng | 1.3 s | sét, thép, đá nổ |
| ★ | `al_pillar` | 1850; Bastion Verdict: 2983 | Kiếm, thành và khổng lồ vỡ thành tro | 1.2 s | vỡ khô, tro rào rạt hút đi |
