# Kobold Mage: hồ sơ theo lượt

Bộ dữ liệu của chủ dự án: `~/Downloads/kobold_mage_rig/` (chép dữ liệu, không chép script, vào `source/`): 64x64, 15 bộ phận đã vẽ bù
(`parts_aligned_64x64/`), 4 biểu cảm mắt (`overlays/`), khung xương 17 xương / 16 slot với 6 clip (`data/kobold_mage_skeleton.json`,
khoá x / y / rot theo thời gian, quay mặt sang trái), 45 khung hiệu ứng (`vfx/`, tâm trong `vfx_meta.json`).

## Quyết định của chủ dự án (2026-12-20)

- Quái thường đánh từ xa (không phải boss), cỡ 64x64 phóng x1.5 như hero (G 6, hiển thị 0.8271: 4.96 pt một ô).
- Thay Obsidian Arbalest (quái bắn nỏ cũ, vẽ tạm): 8 nút thường của nó thành Kobold Mage hoặc Gargoyle (50/50); 4 nút Elite của nó
  (2-2, 2-4, 3-2, 3-4) bốc Malvok hoặc Vaelor; trong các chế độ Kobold thay chỗ nó. Arbalest bị xóa khỏi dữ liệu và asset.
- Câu "đưa tổng số quái thường lên 4": chủ dự án bảo bỏ qua.
- Chỉ số tạm "pháp sư mỏng": 220 máu, 42 công, 10 thủ, Break 100. Đứng tại chỗ bắn, không lao tới.
  - Cầu lửa đơn (attack_1hit của gói): 1.0x, đỡ và né được.
  - Mưa cầu lửa (attack_3hit: gọi cầu lửa lên trời rồi bắn 3 phát): 0.6x, 0.6x (đỡ và né được), 1.0x phát lớn cuối chỉ né.
- Duyệt 2 đợt: đợt 1 rig, đứng thở, trúng đòn, choáng, chết; đợt 2 hai đòn bắn.

## Đợt 1 (duyệt 2026-12-20)

Rig `rig/tools/build_kobold.py` (19 phần: 15 bộ phận + khớp mắt + 4 biểu cảm mắt ẩn sẵn; khớp ảnh gốc 0 px), `kobold_anims.py` (clip của gói
kéo chậm: đứng thở x1.5, trúng đòn x1.05, choáng x1.7, chết x1.6 rồi cháy thành tro; thân nâng khỏi sàn, đuôi gập, gậy rơi tự nâng; mắt
đổi bằng scale track), ngọn lửa gậy là sheet của gói lặp ở đầu gậy (EnemyRigLoops "flame", tắt khi chết), hiệu ứng `export_vfx.py`
(13 chuỗi của gói). Demo `build/demo/kobold_dot1/`.

## Đợt 2 (duyệt 2026-12-20)

`rig/tools/wip/attacks.py` (KOBOLD_EXTRA): `atk_kfire_1` (attack_1hit của gói: tụ lửa, khựng 0.12 s, đâm gậy phóng ở 0.62 s, trúng 0.95 s)
và `atk_kvolley_1` (attack_3hit: cầu lửa lên trời 0.55 s, quả cầu treo từ 0.85 s ở điểm "sky", 3 phát trúng 1.5 / 1.95 / 2.45 s); lửa gậy
đổi sang lửa tụ (`charge`) lúc tụ. Dữ liệu `atk_kobold_fireball` (1 nhát 1.0x, đỡ và né) và `atk_kobold_volley` (0.6x, 0.6x đỡ và né, 1.0x
chỉ né), "approach": "none". EnemyMoveDirector: hiệu ứng của nhát có `to` + `travel` bay như đạn (`aim` xoay theo đường bay, `loop` +
`life`), và nhát sau trong cùng một clip dài vẫn phát hiệu ứng của nó. Âm tạm `tools/audio/kobold_cues.json` + `synth_kobold.py` (8 âm).
Demo `build/demo/kobold_dot2/`.

## Làm lại từng mục (duyệt 2026-12-23, Task 20.21)

Đứng thở giữ nguyên. Khớp rỗng "hip" (vạt áo co lại khi hắn ngồi) và "ground". `kobold_anims.py`: `K` (khoá dáng), `solve` (trượng chống sàn hoặc cầm tay), `bake`.
Choáng: ngồi sụp trong vạt áo; gục: trượng đổ tắt lửa, lửa của chính hắn thiêu thành tro. `wip/attacks.py`: `atk_kfire_1`, `atk_kvolley_1/2/3` (mỗi phát một clip, "steady": bị đỡ vẫn vung tiếp). Hiệu ứng lửa: `fx/fire.py`. Demo `build/demo/enemy_review/kobold/`.

## Màn ra sân (duyệt 2026-12-25, bản 2 "leo nặng hơn")

"Leo lên từ miệng lò", 1,3 giây: clip `enter` trong `kobold_anims.py` (`CLIMB` đường kéo người lên, `_grip` giữ bàn tay trên mép lò, `OUT` / `SLAM` / `LIGHT` các mốc), hiệu ứng `fx/hatch.py <out dir>`
(lấy mốc từ clip: vẽ lại khi đổi), rồi `pack.py`. `rig.json` `enter.pit`: phần dưới mép lò không được vẽ. Tiếng nắp lò: `tools/audio/make_hatch.py`. Demo `build/demo/entrance/beasts/3_kobold_v2*`.

## Vá cổ áo (duyệt 2026-12-26, Task 20.168)

Nền lộ qua khe giữa mũ trùm và cổ áo khi hắn cúi đầu, và dưới mũi cổ áo trước ngực (thân áo của gói thiếu hai hàng ô ở đó). `FILL` trong `build_kobold.py` vẽ bù phần vải nằm khuất dưới cổ áo (gấu mũ, ngực áo, lòng cổ, vai),
màu của gói; script dừng lại nếu có ô nào lộ ra lúc đứng yên. Không clip nào đổi. Demo `build/demo/kobold_collar/`.

## Hiệu ứng và tiếng hai chiêu, đợt 2 (duyệt 2026-12-27, Task 20.182)

"Than lò thiêu", đúng truyện kẻ giữ lò, thay cầu lửa cam tròn. Clip, nhịp và chỉ số không đổi.
- `fx/coal.py <out> [tên]`, rồi `pack.py`: `coal_spit` (trượng phụt), `coal_lump` / `coal_bit` (cục than bay), `coal_break` (vỡ, than rơi rồi nguội), `coal_heap` (cả khối vỡ, than phủ chân rồi thành tro);
  mặt trời than của Liên Hoàn Hỏa Cầu: `sun_gather` (40 khung, khung cuối nối đúng khung đầu của `sun_coal`), `sun_coal`, `sun_worn` (khuyết hai mảnh), `sun_split`, `sun_drop` (rơi).
- Trong `data/enemies.json`, cục than được nhổ phải đứng TRƯỚC `sun_coal` / `sun_worn` trong danh sách, cùng `t`: nó chui ra từ sau mặt trời, không chớp lên giữa mặt.
- Tiếng `kob_cast`, `kob_orb`, `kob_burst`, `kob_burst_big`, `kob_comet` trong `tools/audio/synth_kobold.py` (`draught` gió lò, `coals` than nghiến, `breaks` than vỡ).
- Chủ dự án bỏ bản đầu (một miệng lò gang mở trên không) và bản mặt trời tụ quá nhanh ("giật cục"). `fx/fire.py` còn vẽ các tấm `fire_ball/burst/cast/comet/dart/orb` cũ: đã xóa khỏi game, đừng chép lại.
Demo `build/demo/foe_fx_1/kobold/`.
