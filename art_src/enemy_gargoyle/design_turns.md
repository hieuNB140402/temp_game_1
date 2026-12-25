# Gargoyle (Crypt Sentinel): hồ sơ theo lượt

Bộ dữ liệu của chủ dự án: `~/Downloads/gargoyle_rig_package/` (bản chép dữ liệu trong `source/`, không chép `godot_project/`).
Quái thường, pixel art 64×64 (cao 58 ô), 16 bộ phận đã vẽ bù, khung xương 18 xương, chuyển động có sẵn cho 6 trạng thái
(idle, hit, stun, die, attack_1 đâm, attack_2 đâm rồi quẹt chéo) và 5 bộ hiệu ứng (thrust, slash, hit_spark, stun_star, die_dust).

## Quyết định của chủ dự án (2026-12-20)

- **Cỡ:** 64×64 phóng x1.5 như hero: 6 rig px mỗi ô, display 0.8271, 1 ô = 4,96 điểm (cao khoảng 290 điểm).
- **Chỗ xuất hiện:** cả 42 nút quái thường của chiến dịch bốc quái cũ của nút hoặc Gargoyle (50/50, `enemyPool`), từ màn 1-1;
  Gargoyle vào danh sách quái thường của các chế độ (Endless, Trial, Treasure).
- **Chỉ số:** 250 máu, 40 công, 12 thủ, Break 105 (giữa Hollow Footman và Crypt Hound). Tên "Gargoyle", phụ đề "Crypt Sentinel".
- **Đòn (theo gói, số tạm):** Đâm 1.0x đỡ và né; Combo đâm 0.6x rồi quẹt chéo 0.8x, đều đỡ và né. Không nội tại.
- **Duyệt 2 đợt:** đợt 1 rig, đứng thở, trúng đòn, choáng, chết; đợt 2 hai đòn. Mình tự làm, không dùng agent.

## Tiến độ

1. **Đợt 1 đã duyệt (2026-12-20):** rig từ `parts_canvas64` (0 px lệch hình gốc), chuyển động của gói kéo chậm (đứng thở x2,
   choáng x2, chết x1.6 rồi vỡ thành bụi đá; nâng hông để không lún sàn), hiệu ứng của gói qua `EnemyRigLoops` (thêm kiểu
   chạy một lần); demo `build/demo/gargoyle_dot1/`.
2. **Đợt 2 đã duyệt (2026-12-20):** `atk_gargoyle_thrust` (clip `atk_gthrust_1`, trúng 0.73 s, impact 1150 ms) và `atk_gargoyle_combo`
   (`atk_gcombo_1` / `atk_gcombo_2`, impact 1100 / 2047 ms); chuyển động của gói kéo dài, khựng 0.12 s ở đỉnh, nhát quẹt bước tới và
   hãm cánh để thân không đè hero (tầm 250); hiệu ứng thrust / slash / hit_spark của gói; âm thanh tạm `tools/audio/gargoyle_cues.json`
   + `synth_gargoyle.py`; demo `build/demo/gargoyle_dot2/`.

## Làm lại từng mục (duyệt 2026-12-23, Task 20.21)

Đứng thở giữ nguyên (chỉ vá lỗ ở gốc cánh). `gargoyle_anims.py`: trúng đòn, choáng (khuỵu gối chống dao), gục (dao rơi, nứt vỡ thành đá). `wip/attacks.py`: Blade Thrust và Twin Cut
(nhát đầu nay là cú xé lên), chạy vào bằng chân bám sàn ("march"). Hiệu ứng: `fx/stone.py`, `fx/blade.py`, `fx/trail.py` (vệt chém vẽ từ chính rig, chạy lại khi đổi clip). Demo `build/demo/enemy_review/gargoyle/`.

## Màn ra sân (duyệt 2026-12-25)

"Tượng đá vỡ tại chỗ", 1,2 giây: clip `enter` trong `gargoyle_anims.py` (`STATUE`, `WAKES` 0,52 s là lúc vỏ vỡ), hiệu ứng `fx/waking.py <rig dir> <out dir>` (tượng, vết nứt và mảnh vỡ
vẽ từ chính rig bằng `fx/rigpic.py`: chạy lại khi đổi `STATUE`, rồi `pack.py`). `rig.json` `enter.still`: tượng đứng sẵn từ khung hình đầu cho tới lượt nó. Demo `build/demo/entrance/beasts/1_gargoyle*`.
