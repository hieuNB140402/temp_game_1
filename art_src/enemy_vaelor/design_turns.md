# Vaelor, Kẻ Canh Giữ Vết Nứt: hồ sơ theo lượt

Bộ dữ liệu của chủ dự án: `~/Downloads/Vaelor - Kẻ Canh Giữ Vết Nứt/` (bản chép dữ liệu trong `source/`, không chép `godot_import.gd`
và GIF demo). Hiệp sĩ rồng, kiếm lớn tay trái (phía hero), áo choàng, rune đỏ trên ngực và mắt.

## Kiểm tra bộ dữ liệu (2026-12-20)

- Pixel art gốc 128×128: 19 bộ phận đã cắt sát, vẽ bù phần khuất; khung xương 20 xương (`skeleton_atlas.json`: cha, vị trí, thứ tự
  vẽ, `canvas_pos`, `pivot_in_part`). Ghép lại đúng ảnh so sánh của gói. Chỉ lưỡi kiếm có 22 điểm bán trong suốt.
- Cao 106 ô (hàng 12 đến 117, gồm sừng), Malvok 108 ô: cùng cỡ elite. Mặt quay trái. Đế chân sau chạm hàng 117.
- 14 tấm hiệu ứng pixel cùng lưới 128 (`source/vfx/vfx_metadata.json`: khung, fps, điểm neo, cộng sáng), 8 GIF demo cho đứng thở,
  trúng đòn, choáng và 4 chiêu. Gói không có số (sát thương, trạng thái) và không có chuyển động từng chiêu dạng dữ liệu (chỉ `idle`,
  `walk`, `attack_slash` mẫu): chuyển động dựng theo GIF (chỉ để lấy nhịp và cảm giác, không dò khung).

## Quyết định của chủ dự án (2026-12-20)

- **Vai trò:** Vaelor ngang hàng Malvok, thay chỗ Veyrath: từ chương 1 màn 6 trở đi, nút Elite bốc Malvok hoặc Vaelor (`enemyPool`).
  Trong các chế độ: Vaelor vào danh sách Elite (thay Veyrath).
- **Veyrath lên boss:** boss của 3 màn chốt chương 1-10, 2-5, 3-5 (thay Cathedral Warden ở đó); trong các chế độ, Veyrath vào danh
  sách Boss. Chỉ số boss: mạnh hơn Cathedral Warden 20%: 816 máu, 52 công, 24 thủ, Break 200 (tier BOSS: to hơn 16% trong trận).
- **Cỡ Vaelor:** như Malvok (display 0.8271, 1 ô = 3,3 điểm).
- **Chiêu:** 4 chiêu theo GIF của gói, số như Malvok (số tạm, duyệt theo từng demo), không nội tại:

| Chiêu | Nhát | Sát thương | Đỡ / né | Ghi chú |
|---|---|---|---|---|
| S1 Trảm Trọng Lực | 1 chém vòng nặng | 1.4x | chỉ né | Cày kiếm tóe đá, vệt cung đen viền đỏ, khựng hình, rung, nổ dung nham (`heavy_cleave_arc`, `ground_drag_sparks`, `lava_impact_burst`) |
| S2 Mưa Lưỡi Kiếm Đỏ | 1, 2 chém ngang | 0.45x, 0.45x | đỡ, né | `crimson_slash_line` |
| | 3 cào vuốt tay phải | 0.5x | đỡ, né | `claw_rake_violet` |
| | 4 đâm thẳng | 0.7x | chỉ né | Sóng xung kích nón, Xuất Huyết (`thrust_shockwave_cone`, `bleed_droplets`) |
| S3 Sóng Hư Không | 1, 2 cột gai đá | 0.6x, 0.8x | chỉ né | Đập kiếm xuống, vết nứt đỏ lan, 2 cột gai trồi (`abyssal_fissure`, `abyssal_spike_small` / `_large`) |
| S4 Gầm Thét Long Tộc | 1, 2, 3 vòng sóng âm | 0.35x mỗi vòng | chỉ né | Mắt và ngực rực sáng; trúng cả 3 thì hero -1 AP lượt sau (`roar_shockwave_ring`, `ash_ember_burst`) |

- Trúng đòn: `hit_armor_shards`; choáng: `stun_wisps` (lặp quanh sừng).
- **Chia việc:** mình dựng rig và đứng thở trước, gửi duyệt; duyệt xong 4 agent làm 4 chiêu song song (hướng dẫn chung như
  `art_src/enemy_veyrath/AGENT_BRIEF.md`), cùng lúc mình làm trúng đòn, choáng, chết và chuyển Veyrath lên boss.

## Thứ tự làm

1. Rig + đứng thở (demo, duyệt). **Đứng thở đã duyệt (2026-12-20)**: 3.0 s, ngực thở chậm, áo choàng bay, mắt sáng theo nhịp; demo
   `build/demo/vaelor_dung_tho/`.
2. Song song: 4 chiêu (agent) | trúng đòn, choáng, chết, Veyrath boss (mình). Mỗi phần một demo, duyệt.
   **Trúng đòn, choáng, chết đã duyệt (2026-12-20)** (`rig/tools/vaelor_states.py`; choáng: cắm kiếm tựa người, đốm lửa hồn
   `stun_wisps` quanh sừng qua `EnemyRigLoops.gd`); demo `build/demo/vaelor_trang_thai/`.
   **Veyrath lên boss đã duyệt (2026-12-20)**: tier BOSS, 816 / 52 / 24 / 200, boss của 1-10, 2-5, 3-5; Elite pool đổi Veyrath
   thành Vaelor; chế độ: Boss của Trial, Endless, Treasure cấp 2-3, Survival, Boss Rush 4 trận, mục tiêu Bounty; demo
   `build/demo/veyrath_boss/` (dữ liệu và test sửa trong bản sao `vgame`).
   **S1 Trảm Trọng Lực đã duyệt (2026-12-20, bản 1, agent)**: clip `atk_cleave_1` (2.9 s, trúng 1.58 s), cue 60 / impact 1180 ms;
   cày kiếm tóe lửa khi tiến, khựng có lóe, chém vòng lên, `heavy_cleave_arc` + `lava_impact_burst`, rung 16 px + khựng hình 0.09 s
   (`shake` nhận `stop`, sheet nhận `speed` trong EnemyMoveDirector). Mã trong bản sao `ag_v1/game`, clip `wip/skill1.py`, demo
   `build/demo/vaelor_chieu1/`. Weight 22, UNBLOCKABLE, heavy.
   **S2 Mưa Lưỡi Kiếm Đỏ đã duyệt (2026-12-20, bản 1, agent)**: 4 clip `atk_flurry_1..4`, trúng ở 1000 / 1540 / 2220 / 3060 ms;
   2 chém ngang đỏ, cào vuốt tím, đâm thẳng chỉ né có Xuất Huyết (trường `bleed` của VeyrathRend, `bleedFx` qua VaelorFlurryHud).
   Mã trong bản sao `ag_v2/game`, clip `wip/skill2.py`, demo `build/demo/vaelor_chieu2/`. Weight 25, COMBO_3.
   **S3 Sóng Hư Không đã duyệt (2026-12-20, bản 1, agent)**: clip `atk_rift_1` / `atk_rift_2`, trúng ở 1500 / 2750 ms, đứng xa;
   đập kiếm, vết nứt `abyssal_fissure` chạy tới hero, nền rực báo trước, cột gai nhỏ rồi lớn; né `graveDodge` leap. Mã trong bản sao
   `ag_v3/game` (VaelorRift*.gd), clip `wip/skill3.py`, demo `build/demo/vaelor_chieu3/`. Weight 20, UNBLOCKABLE.
   **S4 Gầm Thét Long Tộc đã duyệt (2026-12-20, bản 1, agent)**: 3 clip `atk_roar_1..3`, trúng ở 1150 / 2030 / 2950 ms; vòng sóng âm
   sinh ở miệng rồi bay sang hero, trúng thì nhiễu hình 0.22 s; trúng cả 3 thì DAZED -1 AP (`roarDaze`, dùng lại Daze của
   VeyrathRend). Mã trong bản sao `ag_v4/game` (VaelorRoar*.gd), clip `wip/skill4.py`, demo `build/demo/vaelor_chieu4/`. Weight 20,
   CURSE.
3. Gộp 3 chiều, test, đưa vào game, chỉnh dữ liệu chặng và chế độ.

## Làm lại từng mục (duyệt 2026-12-23, Task 20.21)

Đứng thở giữ nguyên. Dựng: `python -I rig/tools/build_vaelor.py source <out>` (không cần `VAELOR_EXTRA`; `wip/` là bản cũ). `vaelor_solve.py` giải dáng từng khung, `vaelor_states.py` các trạng thái, `vaelor_attacks.py` bốn chiêu,
`vaelor_walk.py` bước hiệp sĩ (hai bước chậm, bước ba lao), `vaelor_hand.py` bàn tay xòe vuốt. Hiệu ứng: `fx/states.py`, `ground.py`, `trail.py` (vẽ từ rig, chạy lại khi đổi clip), `rift.py` (Void Wave: khe nứt, ấn tròn, gai đá trước và sau hero),
`roar.py` (Dragon Roar: vòng gầm dày, hero đứng bên trong). Gai đá đâm đúng khung hero mất máu, né hoàn toàn thoát vùng gai. Demo `build/demo/enemy_review/vaelor/`.

## Màn ra sân (duyệt 2026-12-25, Task 20.148)

1,6 giây, "Trồi ra từ khe nứt, cắm kiếm": khe lửa chạy từ mép phải vào rồi toác ra; kiếm, sừng và bàn vuốt trồi lên, hắn bấu mép đá kéo mình lên, ghìm kiếm ra sau đầu, bổ cả thân xuống cắm đúng đầu khe: đá sụt thành hố, lửa tắt
từ lưỡi kiếm ra xa và khe khép lại. `rig/tools/vaelor_enter.py` (`RIFT` giữ các mốc, `DEPTH` độ sâu), `fx/enter.py` (`enter_rift_back`, `enter_rift_front`; lưỡi lửa là `fire()`, dung nham là `lava()`), `fx/trail.py` (`enter_arc`). Tiếng của chính hắn.
Ba bản: lửa phải chi tiết, cú bổ phải nặng, tay không được xoay tròn. Hai lỗi tay: bàn tay kiếm đi sát vai thì cả tay vòng ra sau lưng (giữ nó ở phía trước); khớp kết thúc ở 360 độ thì game quay ngược cả vòng khi nối sang thế đứng (trừ đi cho về 0).
Demo `build/demo/entrance/vaelor/`.

## Hiệu ứng và âm thanh, đợt hai (duyệt 2026-12-27, Task 20.182): "Sức hút của Vết Nứt"

Lưỡi kiếm đã ngấm sức hút của Vết Nứt, càng vung càng nặng. Không còn lửa, không trăng khuyết trơn, không vòng tròn: khe rách đen mảnh viền sáng lạnh, gạch đá của sàn bị kéo theo rồi buông rơi. Clip, thời điểm trúng và chỉ số không đổi.
- `fx/pull.py <thư mục rig> <out> [tên]`, rồi `art_src/enemy_veyrath/fx/pack.py <out>` (ô 4,96 điểm; riêng `lava_drag` giữ 3,31). Đầu file ghi từng tấm. Vệt kiếm vẽ theo rig: đổi clip thì chạy lại.
- Cái bung ra từ hero (`crush_s`, `crush_l`, `claw_shut`, `void_out`) là `"on": "HIT"`: 0,06 giây đầu hút vào, đúng lúc mất máu thì bung ra. Mảng sàn (`slab_rip_*`) và chỗ cắm kiếm có `"stays": true`, nên né sớm vẫn thấy.
- Void Wave: `VaelorRiftFx.RUN` phải bằng `RUN` trong `pull.py` (mép vực chạy bao nhiêu ô một giây), `STRIKE_FRAME` bằng `STRIKE` x 60. Viền sáng lạnh dưới chân hero là dấu báo né.
- Dragon Roar: `roar_draw` hít vào trước mỗi tiếng; `roar_ring_*` vẫn giữ tên và 8 chặng nhưng là bức tường bụi đá. `rift.py`, `roar.py` đã bị thay, không có `--old` thì tự dừng; `trail.py` chỉ còn `enter_arc`.
- 19 tiếng mới trong `tools/audio/synth_vaelor.py` (`drawn`: hút vào; `heavy`: khối sắt cùn; `raining`: đá rơi; `split`: đá tách từ sâu; `tone`). Test: `tests/test_vaelor.gd` (`test_pull`). Demo: `build/demo/foe_fx_1/vaelor/`.
