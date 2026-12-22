# Âm thanh Malvok: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_enemy_cues.py wire <thư mục>`. Hiện mỗi id đã có âm tạm tổng hợp bằng code; file thật cùng id sẽ thay nó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Lúc phát**: tên clip của Malvok và số ms tính từ lúc clip bắt đầu (game tự nhanh lên khi Malvok vào Cuồng Nộ), hoặc sự kiện trong trận.
- Âm cảnh báo đòn, đỡ, né, trúng đòn chung của game vẫn phát như cũ.

| | id | Lúc phát | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `cleave_heft` | `atk_cleave` 120 | Trọng Trảm: cúi gồng, vác đao ra sau đầu | 0.9 s | gầm gừ trầm trong họng, giáp xương kẽo kẹt |
| ★ | `cleave_wind` | `atk_cleave` 1500, `atk_cleave_chain` 650 | Đao bổ xuống (kết thúc đúng lúc đao chạm đất) | 0.4 s | gió nặng, trầm, rít dần lên |
| ★ | `cleave_slam` | `atk_cleave` 1850, `atk_cleave_chain` 1000 | Đao cắm xuống đất (trúng hay né đều có) | 0.9 s | nổ trầm, đá vỡ vụn, kim loại ngân |
|  | `cleave_wrench` | `atk_cleave` 2240 | Giật đao khỏi đất | 0.35 s | kim loại cạ đá, sỏi rơi |
|  | `claw_snarl` | `atk_claw` 40 | Cào Nhanh: nhe nanh trước khi vung | 0.35 s | khịt gầm ngắn |
| ★ | `claw_rake` | `atk_claw` 400, `atk_ripper_1` 450 | Móng vuốt cào qua (Cào Nhanh, nhát 1 của Liên Kích) | 0.3 s | vút nhanh, ba vệt cào sắc |
|  | `ripper_scrape` | `atk_ripper_2` 300 | Liên Kích nhát 2: lưỡi răng cưa kéo lê trên đất | 0.35 s | kim loại rỉ cạ đá, lạo xạo |
| ★ | `ripper_rip` | `atk_ripper_2` 540 | Liên Kích nhát 2: đao hất ngược lên | 0.35 s | vút lên, răng cưa rít |
| ★ | `tail_swish` | `atk_ripper_3` 560, `atk_tailwhip` 220 | Đuôi quét (Liên Kích nhát 3, Quất Đuôi) | 0.35 s | gió quét thấp, dày |
| ★ | `tail_crack` | `atk_ripper_3` 750, `atk_tailwhip` 400 | Đuôi quất tới (đúng lúc đòn chạm) | 0.25 s | tiếng roi xương quất đanh |
|  | `dash_crouch` | `atk_dash` 200, `atk_dash_feint` 200 | Lao Đâm: khom người, mắt lóe | 0.6 s | gầm khẽ, giáp kẽo kẹt |
|  | `dash_feint` | `atk_dash_feint` 880 | Đòn nhử: giậm chân giả | 0.3 s | giậm đất đục, hừ mũi |
| ★ | `dash_rush` | `atk_dash` 760, `atk_dash_feint` 1160 | Lao tới | 0.35 s | bước chân dồn dập, gió ào |
| ★ | `dash_thrust` | `atk_dash` 1100, `atk_dash_feint` 1500 | Mũi đao đâm tới (đúng lúc đòn chạm) | 0.3 s | kim loại đâm phập |
|  | `horn_snort` | `atk_horn` 160 | Húc Sừng: cúi đầu lấy đà | 0.35 s | hừ mũi mạnh |
| ★ | `horn_gore` | `atk_horn` 500 | Sừng húc tới (đúng lúc đòn chạm) | 0.35 s | xương va chạm trầm, đục |
| ★ | `stomp_quake` | `atk_stomp` 600 | Dậm đất | 0.9 s | nổ trầm, mặt đất rung, đá lăn |
| ★ | `roar_howl` | `atk_roar` 380 | Tiếng Hú (vào Cuồng Nộ) | 1.3 s | gầm dài, khàn, rung cả ngực |
|  | `roar_wave` | `atk_roar` 980 | Sóng xung kích quét tới hero | 0.5 s | gió đẩy ào, rung trầm |
| ★ | `hurt_grunt` | `hurt` 0 | Bị đánh trúng (nhiều nhát liền chỉ kêu một lần) | 0.3 s | gầm đau ngắn |
| ★ | `death_groan` | `defeated` 0 | Chết: lảo đảo, rống hấp hối | 1.2 s | rống dài trầm dần, đứt hơi |
| ★ | `death_knee` | `defeated` 620 | Quỳ một gối, đao cắm xuống đất | 0.5 s | giáp đập đất, đao ngân |
|  | `death_ash` | `defeated` 1850 | Tan thành tro | 1.0 s | xèo xèo, vụn tro rơi |
|  | `stagger_groan` | sự kiện `staggered` | Bị choáng (thanh Break đầy); không còn phát từ 2026-12-22, thay bằng `enemy_break` | 0.6 s | rên choáng, giáp lạch cạch |
| ★ | `rust_bleed` | sự kiện `bleed` | Gỉ Sét: hero dính một tầng Xuất huyết | 0.35 s | xé răng cưa ướt |
| ★ | `rust_burst` | sự kiện `rust` | Gỉ Sét: tầng thứ 3 nổ, Rỉ Sét bám | 0.6 s | bung ướt, kim loại rỉ vỡ vụn |
|  | `rust_heal_choke` | sự kiện `rustHeal` | Hồi máu bị Rỉ Sét cắt nửa | 0.4 s | tiếng hồi máu bị nghẹn, đục |
| ★ | `carapace_ignite` | sự kiện `carapaceOn` | Vỏ Gai: gai lưng bốc lửa (sau đòn nặng) | 0.5 s | xương kẽo kẹt, lửa bùng |
| ★ | `carapace_glance` | sự kiện `carapaceHit` | Đòn nhảy chém bị gai đỡ bớt | 0.35 s | lưỡi kiếm cạ gai, tia lửa |
