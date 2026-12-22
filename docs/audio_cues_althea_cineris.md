# Âm thanh Althea Cineris: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_cues.py wire <thư mục> --manifest tools/audio/althea_cues.json`. Không cần đủ hết: thiếu file nào thì chiêu đó im lặng ở chỗ đó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Thời điểm** tính bằng ms từ lúc chiêu bắt đầu (sự kiện của hero tính từ lúc sự kiện xảy ra). Một file có thể phát nhiều lần (ví dụ 5 cột lửa).
- Âm đòn trúng chung của game (hit nhẹ/nặng) vẫn phát như cũ; nếu muốn tắt cho chiêu nào thì báo.
- Độ dài chỉ là gợi ý: file dài hơn vẫn phát hết.

## Wick Flick (`sk_althea_basic`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_flick` | 250; Wick Counter: 60; Warden's Spark: 420 | Đánh thường: búng tay, tia lửa bay đi | 0.3 s | búng lửa, vút nhẹ |
| ★ | `ac_pop` | 510; Wick Counter: 240 | Đánh thường: tia lửa nổ trên địch | 0.3 s | nổ nhỏ, bụi sao |

## Warden's Spark (`sk_althea_spark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_burst` | 715; Cinder Lash: 915; Sovereign Crescent: 915 | S01: lửa bùa bùng lên trên địch | 0.5 s | lửa bùng, rung trầm |

## Gilded Aegis (`sk_althea_aegis`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_ward` | 250; Crimson Mend: 600; Eclipse Crucible: 1370; Sanctum of the Waning Moon: 1950 | S02: khiên trăng dựng lên | 0.8 s | chuông pha lê, ngân sáng |

## Moonmark Bolt (`sk_althea_moonmark`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_bolt` | 330, 415; Astral Judgement: 1083, 1213, 1343 | S03: hai tia trăng bay đi | 0.35 s | vút cao, trong |
| ★ | `ac_mark` | 585 | S03: dấu trăng khắc lên địch | 0.7 s | chuông nhỏ, thủy tinh |

## Cinder Lash (`sk_althea_lash`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_whip` | 480, 650 | S04: roi lửa quất | 0.35 s | roi vút, lửa xém |

## Searing Shackle (`sk_althea_shackle`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_chain` | 640; Sanctum of the Waning Moon: 560 | S05: xiềng lửa siết lại | 0.6 s | xích sắt kéo căng |
| ★ | `ac_snap` | 915 | S05: xiềng vỡ, để lại lời nguyền | 0.5 s | xích đứt, vỡ giòn |

## Crimson Mend (`sk_althea_mend`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_mend` | 250; Sanctum Renewal: 900 | S06: ánh hồng chữa lành | 1.0 s | ấm, hợp âm dâng lên |

## Mirror of the Vigil (`sk_althea_mirror`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_mirror` | 250 | S07: gương trăng mở ra | 0.7 s | thủy tinh miết, ngân |
| ★ | `ac_beam` | 415; Sovereign Crescent: 1083 | S07: tia gương bắn thẳng | 0.5 s | tia sáng rít, gọn |

## Rift Execution (`sk_althea_rift`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_rift` | 330; Astral Judgement: 333 | S08: bốn khe nứt mở quanh địch | 0.6 s | hút gió ngược, trầm |
| ★ | `ac_cut` | 575, 660, 825; Sovereign Crescent: 575, 660, 825; Sanctum of the Waning Moon: 730, 860, 990, 1120 | S08: các nhát xé từ khe nứt | 0.25 s | xé vải, sắc |
| ★ | `ac_shatter` | 915; Sovereign Crescent: 1000 | S08: dấu trăng vỡ tung | 0.8 s | vỡ pha lê lớn |

## Sanctum Renewal (`sk_althea_renewal`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_drain` | 415 | S09: vòng ma trận hút sinh lực | 0.9 s | luồng khí kéo về, thì thầm |

## Astral Judgement (`sk_althea_judgement`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_meteor` | 560, 730; Eclipse Crucible: 410, 660, 830 | S10: hai thiên thạch đầu rơi xuống | 0.5 s | rít xuống, nổ đá |
| ★ | `ac_meteor_big` | 985; Eclipse Crucible: 1075 | S10: thiên thạch lớn | 0.9 s | nổ trầm, đá văng |

## Eclipse Crucible (`sk_althea_crucible`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_eclipse` | 150; Sovereign Crescent: 250; Sanctum of the Waning Moon: 60 | S11: nhật thực mở ra | 1.1 s | trầm dâng, lạnh |

## Sovereign Crescent (`sk_althea_sovereign`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_crescent` | 1150 | S12: vầng trăng cắt ngang, nổ lớn | 1.1 s | vút rộng, ngân pha lê |

## Sanctum of the Waning Moon (`sk_althea_execute`)

| | id | Thời điểm (ms) | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
| ★ | `ac_pillar` | 1250 | ULT: cột sáng dội xuống | 0.6 s | luồng sáng đặc, rung sàn |
| ★ | `ac_requiem` | 1620 | ULT: trăng vàng khép lại, mọi thứ vỡ tan | 2.0 s | chuông nhà thờ ngân sâu, pha lê vỡ |
