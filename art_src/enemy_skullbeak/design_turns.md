# Skullbeak (Quạ Mỏ Sọ): hồ sơ theo lượt

Dữ liệu của chủ dự án: `~/Downloads/quai_vat_chim/` (chép vào `source/`): hai hình liền khối (mặt trước 2048 px, mặt sau 1408 px đã bị xoá
đầu) và `mota.md` (mô tả 2 chiêu). Không có bộ phận, khung xương hay clip sẵn.

## Quyết định của chủ dự án (2026-12-23)

- Tên Skullbeak, tiếng Việt "Quạ Mỏ Sọ". Quái thường hạng B, chia đều chỗ với 3 quái thường kia ở mọi nút thường, Trial, Abyss, Treasure.
- Chỉ số đã duyệt sau mô phỏng: 250 máu, 36 công, 10 thủ, Break 130 (lúc đầu tạm như Kobold Mage).
- Feather Fan (Quạt Lông Vũ): 2 đòn 0.6 + 0.8, cả 2 đỡ và né được.
- Skyfall Dive (Lao Từ Trời): 3 đòn 0.6 + 0.6 + 1.0, cả 3 đỡ và né được (chủ dự án chọn cho đỡ cả cú lao).
- Duyệt 4 lần, lần nào cũng ngay vòng đầu: rig và đứng thở; trúng đòn, choáng, gục; chiêu 1; chiêu 2.

## Rig

- `rig/tools/pixelize.py`: đưa hình về lưới pixel của chính nó (`python -I pixelize.py <png> 17.07 front_grid.png`): 108 x 95 ô, cỡ quái thường
  trên lưới 128 (4 px rig một ô, hiển thị 0.8271: 3.31 pt một ô).
- `cut_parts.py`: cắt 18 bộ phận bằng đa giác, vẽ bù phần khuất; ghép lại khớp hình gốc 0 px. `build_skullbeak.py`: khớp xoay và rig.json
  (khung 960, đủ chỗ bay lên). `skullbeak_pose.py`: chân hai đốt đặt cố định bàn chân, có scale. `skullbeak_anims.py`: 7 trạng thái.
- Chiêu ở `rig/tools/wip/feather_fan.py`, `skyfall_dive.py` (biến `SKULLBEAK_EXTRA`, cách nhau bằng dấu hai chấm).
- Dựng: `SKULLBEAK_EXTRA=<2 file wip> <venv python> -I rig/tools/build_skullbeak.py source <out>` ("0 px off", "parts 18 anims 13"), chép vào
  `assets/sprites/units/enemy_skullbeak/rig/` trừ `_*.png`. Các dòng WARN "leg short" (tối đa 11 px) là chấp nhận được.
- Xem nhanh không cần game: `pose_sheet.py`; dưới sàn: `floor_check.py` (còn 2 đến 4 px, chưa tới một ô).

## Hiệu ứng

`fx/states.py` và `fx/feathers.py <out>` (dùng `fx/fxkit.py`) vẽ thẳng ra `assets/sprites/vfx/enemy_skullbeak/`, 30 khung/giây: feather_puff,
stun_stars, feather_fall, dust_puff, feather_dart, wing_arc, wing_arc_down, feather_hit, feather_stuck, lift_gust, dive_streak, dive_impact, ground_crack.

Cú lao dùng kiểu tiếp cận mới "dive" của `EnemyMoveDirector`: lượn tới cách hero `diveFrom`, treo 0,1 giây, rồi lao tới `reach` trong `diveMs`;
thân rơi cùng nhịp trong clip nên đường bay thẳng 45 độ. Đổi `DROP` trong `skyfall_dive.py` thì đổi `diveFrom` theo (`reach` + DROP x 0.8271).

Âm tạm: `tools/audio/skullbeak_cues.json` + `synth_skullbeak.py` (12 âm). Quay demo: `tools/rig/skullbeak_{idle,hurt,stagger,death,attack}_shot.gd`.
Demo đã duyệt: `build/demo/quai_chim/`.
