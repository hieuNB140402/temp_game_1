# Gargoyle Spearman (Crypt Lancer): hồ sơ theo lượt

Bộ dữ liệu của chủ: `~/Downloads/gargoyle_spearman_rig_b256/` (chép vào `source/`, không chép `godot/`, `scripts/*.py`, `preview.html`).
Lưới 64 x 64, 14 bộ phận, khung xương `gargoyle_skeleton.json` (rest_pos theo cha, gốc ở 32.5, 59.5), 6 clip, 6 bộ hiệu ứng.

## Quyết định của chủ (2026-12-20)

- Quái thường, đồng cấp Gargoyle; 64 x 64 phóng x1.5 như hero (G 6, display 0.8271, 4.96 pt một ô).
- Chỗ xuất hiện: "Sẽ dần thay thế toàn bộ quái cũ (những quái vẽ bằng pixel thô test trước đến giờ không có asset chi tiết).
  Nên giờ sắp xếp tạm ở đâu đó."
- Chỉ số như Gargoyle: 250 máu, 40 công, 12 thủ, Break 105. Đâm giáo 1.0x; combo đâm 0.6x rồi quẹt chéo 0.8x; đều đỡ và né được;
  tầm xa hơn Gargoyle (cán giáo dài). Tên "Gargoyle Spearman", phụ đề "Crypt Lancer".
- Duyệt 2 đợt: đợt 1 trạng thái, đợt 2 hai đòn.

## Đợt 1 (duyệt 2026-12-20)

Rig từ đúng 14 bộ phận (ghép lại lệch 0 px so với ảnh gốc), khung 832 px, gốc (460, 640), sàn ở rig y 646.
- Đứng thở: idle của gói x1.5 (2.4 s).
- Trúng đòn: hit của gói x1.05 (0.5 s), tia lửa ở ngực.
- Choáng: bật ngược rồi khom vào tư thế stun (0.7 s), stun của gói x1.7 lặp (2.04 s) với vòng và sao của gói trên đầu, giật khi trúng
  (0.4 s), hồi lại (0.6 s).
- Chết: die của gói x1.6, giáo tuột tay nằm trên đá; cánh và đuôi gập lại tại gốc thay vì xuyên sàn; bụi đá, rồi tan thành bụi đá
  xám (2.8 s).
Demo: `build/demo/spearman_dot1/`.

## Đợt 2 (duyệt 2026-12-20)

`rig/tools/wip/attacks.py` (build với `SPEARMAN_EXTRA`): hai đòn của gói, nhịp kéo dài như Gargoyle (gồng chậm, khựng 0.12 s có lóe
ở mũi giáo, rồi đòn nhanh của gói), tầm 320 (Gargoyle 250: cán giáo dài).
- `atk_spearman_thrust` (clip `atk_sthrust_1`, trúng 0.75 s, impact 1150 ms): kéo giáo về ngang rồi đâm dài, 1.0x, đỡ và né được.
- `atk_spearman_combo` (COMBO_2): `atk_scombo_1` đâm 0.6x (trúng 0.70 s, impact 1100); `atk_scombo_2` giơ giáo qua đầu rồi bổ chéo
  xuống 0.8x (trúng 0.69 s, impact 2060), bước tới 4 ô lúc bổ để lưỡi qua ngực hero mà thân không chạm hero.
- Mỗi đòn weight 20. Trong trận ở 1-1: đâm -30, combo -18 / -24; đỡ và né đều được.
- Âm tạm: `tools/audio/spearman_cues.json` + `synth_spearman.py` (7 cue: rút giáo, đâm, bổ, gầm khi choáng, thét, giáo rơi, vỡ vụn).
Demo: `build/demo/spearman_dot2/`.

## Chỗ đặt và tên (chủ chọn 2026-12-20)

- Spearman thay Hollow Footman: 8 nút thường của Hollow Footman (1-1, 1-5, 1-6, 1-10, 2-2, 2-3, 3-1, 3-2) bốc Spearman hoặc
  Gargoyle 50/50; trong Trial, Endless và Treasure cấp 1-2 hắn thay Hollow Footman. Hollow Footman còn trong dữ liệu (các test và
  danh sách `waves` cũ dùng), không còn ở nút nào.
- Tên "Gargoyle Spearman", không phụ đề: phụ đề "Crypt Lancer" bị cắt trên thẻ kẻ địch (test_layout).

## Làm lại từng mục (duyệt 2026-12-23, Task 20.21)

Đứng thở giữ nguyên. Chân cắt ở đầu gối (`leg_*` + `leg_*_shin`), khớp rỗng "pelvis" và "ground". Choáng: đu trên cây giáo dựng đứng; gục: tay tuột theo cán, giáo đổ theo sau.
Spear Thrust kiểu kỵ thương, Twin Spear đâm chếch rồi bổ. Hiệu ứng dùng chung `../enemy_gargoyle/fx/` (`stone.py <out> pale`, `trail.py`). Demo `build/demo/enemy_review/spearman/`.

## Màn ra sân (duyệt 2026-12-25)

"Cổng sập sau lưng", 1,3 giây: clip `enter` trong `rig/tools/wip/attacks.py` (`GATE` quãng đường, `WALK` nhịp bước, `SLAM` lúc song sắt chạm ngưỡng), hiệu ứng `fx/gate.py <out dir>`
(`gate_waits` cổng đứng sẵn, `gate` sau lưng hắn, `gate_dark` bóng tối trong lòng cổng phủ trước hắn), rồi `pack.py`. Demo `build/demo/entrance/beasts/2_cam_thuong*`.

## Hiệu ứng và tiếng hai chiêu, đợt 2 (duyệt 2026-12-27, Task 20.182)

"Sắt cổng gỉ", đúng truyện kẻ gác cổng, thay ánh kiếm xanh và vệt cam. Clip, nhịp và chỉ số không đổi.
- `fx/iron.py <rig dir> <out> [tên]`: `iron_drive` (vệt đâm), `iron_out` (năm thanh song ló sau lưng hero, chỉ khi trúng, vẽ phía sau: `"on": "HIT"`, `"behind": true`), `iron_sweep` (đường bổ, vẽ theo rig:
  chạy lại khi đổi clip), `iron_gate` (hàng song cao sau hero) và `iron_fence` (hàng thấp trước mặt), khung 6 là lúc chạm sàn; rồi `pack.py`. Bụi chân dùng chung `enemy_gargoyle/grit_kick`.
- Tiếng `spear_thrust`, `spear_cut`: `punch` (sắt cùn), `grate` (cổng sập), `flakes` (gỉ rơi) trong `tools/audio/synth_spearman.py`. Demo `build/demo/foe_fx_1/spearman/`.
