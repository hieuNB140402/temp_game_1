# Âm thanh Malvok: danh sách cần làm

Mỗi dòng là một file. Đặt tên file đúng **id** (đuôi tuỳ ý: wav, m4a, mp3, ogg, flac), bỏ vào một thư mục, rồi chạy `tools/audio/wire_enemy_cues.py wire <thư mục>`. Mỗi id đã có tiếng trong game (Task 20.47); file cùng id sẽ thay nó.

- **★** = quan trọng nhất (làm trước). Còn lại là tuỳ chọn.
- **Lúc phát**: tên clip của Malvok và số ms tính từ lúc clip bắt đầu (game tự nhanh lên khi Malvok vào Cuồng Nộ), hoặc sự kiện trong trận.
- Âm cảnh báo đòn, đỡ, né, trúng đòn chung của game vẫn phát như cũ.

| | id | Lúc phát | Khoảnh khắc | Dài | Cảm giác |
|---|---|---|---|---|---|
|  | `cleave_heft` | `atk_cleave` 60 | Heavy Cleave: hạ người, kéo lê đao | 1.1 s | gầm trong ngực, sắt gỉ kéo trên đá |
|  | `malvok_growl` | `atk_claw` 40, `atk_ripper_1` 60 | Mở các đòn nhanh | 0.5 s | gằn qua răng |
|  | `cleave_wind` | `atk_cleave` 1330, `atk_cleave_chain` 500, `atk_ripper_3` 250 | Nhấc đao qua đầu | 0.36 s | gầm siết, gió nặng |
| ★ | `cleave_slam` | `atk_cleave` 1650, `atk_cleave_chain` 800, `atk_ripper_3` 550 | Đao bổ tận sàn, chạm ở 200 ms | 1.15 s | đanh, tấm sắt dày, đá vỡ, gió ma |
|  | `cleave_wrench` | `atk_cleave` 2240 | Giật đao khỏi đá | 0.4 s | sắt nghiến, sỏi |
|  | `claw_snarl` | `atk_claw` 700, `atk_ripper_1` 960 | Nhe nanh khi giơ vuốt | 0.35 s | gằn dâng lên |
| ★ | `claw_rake` | `atk_claw` 1060, `atk_ripper_1` 1320 | Móng vuốt cào, chạm ở 180 ms | 0.65 s | bốn vuốt, rách, đanh |
|  | `ripper_scrape` | `atk_ripper_2` 180 | Lưỡi răng cưa kéo lê trên đất | 0.4 s | sắt gỉ trên đá |
| ★ | `ripper_rip` | `atk_ripper_2` 420 | Đao xé ngược lên, chạm ở 200 ms | 0.8 s | đanh, sắt, gió ma |
|  | `dash_crouch` | `atk_dash` 200, `atk_dash_feint` 200 | Lunge: khom người | 0.6 s | thở phì như bò tót, gằn |
|  | `dash_feint` | `atk_dash_feint` 930 | Đòn nhử: giậm chân giả | 0.35 s | đá, gằn cụt |
| ★ | `dash_thrust` | `atk_dash` 1000, `atk_dash_feint` 1300 | Lao tới đâm, chạm ở 200 ms | 0.85 s | gió hút, đanh, tấm sắt |
|  | `horn_snort` | `atk_horn` 160 | Horn Charge: cúi đầu, cào chân | 0.5 s | phì mũi như bò tót |
| ★ | `horn_gore` | `atk_horn` 1340 | Sừng húc, chạm ở 160 ms | 0.75 s | xương sọ, sắt, gằn |
| ★ | `stomp_quake` | `atk_stomp` 520 | Dậm nứt sàn, chạm ở 80 ms | 0.95 s | trầm sâu, đá vỡ |
|  | `tail_swish` | `atk_tailwhip` 220 | Quất đuôi: đuôi vung | 0.35 s | gió nặng |
| ★ | `tail_crack` | `atk_tailwhip` 440 | Đuôi quất, chạm ở 120 ms | 0.6 s | roi da dày, đanh |
| ★ | `roar_howl` | `atk_roar` 1190 | Frenzied Howl, mở pha 2 | 1.35 s | sư tử và gấu gầm, hạ một quãng tám |
| ★ | `roar_wave` | `atk_roar` 1450 | Sóng gầm quét tới hero | 0.6 s | không khí đập, bụi đá |
| ★ | `enter_roar` | `enter` 1030 | Vào trận: há miệng gầm, tiếng bật ra ở 120 ms | 1.35 s | gầm thú lớn, trầm, rách, xích và chìa khóa rung theo |
|  | `hurt_grunt` | `hurt` 0, `hurt_stunned` 0 | Trúng đòn | 0.34 s | gằn cụt, giáp sắt |
|  | `stagger_groan` | `stagger` 40 | Choáng: khuỵu gối, chống đao | 1.1 s | rên trầm, sắt nện sàn |
|  | `rise_growl` | `recover` 60 | Hết choáng: chống đao đứng dậy, gầm | 0.95 s | thở phì rồi gầm |
| ★ | `death_groan` | `defeated` 20 | Chết: tiếng gầm cạn dần | 1.5 s | gầm vỡ, chìm sâu |
| ★ | `death_knee` | `defeated` 640 | Quỳ một gối, đao cắm xuống | 0.5 s | sắt dày, đá |
| ★ | `death_ash` | `defeated` 1950 | Tan thành tro | 1.2 s | sắt rã, lửa tối, thì thầm |
|  | `rust_bleed` | sự kiện `bleed` | Rust: hero dính một tầng Bleed | 0.35 s | rách ướt |
| ★ | `rust_burst` | sự kiện `rust` | Rust: tầng thứ 3 nổ | 0.6 s | ướt, gỉ nghiến |
|  | `rust_heal_choke` | sự kiện `rustHeal` | Hồi máu bị Rust cắt nửa | 0.4 s | sắt chạy ngược, nghẹn |
| ★ | `carapace_ignite` | sự kiện `carapaceOn` | Gai lưng bốc lửa | 0.5 s | lửa gầm |
|  | `carapace_glance` | sự kiện `carapaceHit` | Đòn chém bị gai đỡ bớt | 0.35 s | sắt, xương |
