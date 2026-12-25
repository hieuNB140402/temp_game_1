# Lantern Warlock (Thầy Tà Lồng Đèn): hồ sơ theo lượt

Dữ liệu của chủ dự án: một ảnh 64 x 64 (`source/full.png`, gốc `warrior_3_S_seed_f01.png`): pháp sư áo choàng đen trùm mũ, mắt đỏ, xách lồng đèn lửa xanh,
đã quay mặt về phía hero. Không có bộ phận, clip hay hiệu ứng sẵn.

## Quyết định của chủ dự án (2026-12-23)

- Quái thường hạng B, đứng tại chỗ, quỷ triệu hồi ra đánh. Lửa hồn xanh lam, thân quỷ đen, mắt và vết nứt đỏ.
- Chỉ số đã duyệt sau mô phỏng: 220 máu, 35 công, 10 thủ, Break 70. Chia đều chỗ với 4 quái thường kia ở mọi nút thường, Trial, Abyss, Treasure.
- Demon Grasp (Quỷ Trảo): 1 đòn 1.2, chỉ né. Sửa 1 lần: ngón gầy có đốt, vuốt cong dài.
- Imp Rush (Tiểu Quỷ Xung Phong): 0.6 + 0.8, đỡ hoặc né. Sửa 1 lần: tiểu quỷ dữ và gầy hơn, cỡ giữ nguyên.
- Hellgate (Cổng Địa Ngục): 0.5 + 0.5 (đỡ hoặc né) + 1.0 phun lửa (chỉ né). Sửa 4 lần: quỷ nhiều lớp góc cạnh, không tròn, trơn hay giống ống; hai đòn đầu
  là bàn tay đập từ trên không xuống đất; hai tay giống nhau, móng nhọn, khuỷu tay ở dưới; cú đập nhanh gấp 1,5 lần (nhịp báo trước giữ nguyên).
- Tay áo cầm đèn là một mảnh liền: giơ đèn lên không được hở.
- Âm tạm phải có lực: tiếng nổ đầu gắt, cú rơi trầm, đá vỡ; dồn vào dải loa điện thoại phát được.

## Rig

- `rig/tools/cut_parts.py <full.png> <out>`: cắt các bộ phận, ghép lại khớp ảnh gốc (trừ 5 đốm lạc và kính đèn). `warlock_pose.py`: bộ giải tư thế.
  `warlock_anims.py`: các trạng thái. `warlock_attacks.py`: các clip chiêu.
- Dựng: `<venv python> -I rig/tools/build_warlock.py source <out>` ("parts 16 anims 14"), chép vào `assets/sprites/units/enemy_lantern_warlock/rig/` trừ `_*.png`.
- `rig/tools/attacks_data.py`: bản lưu của script đã ghi khối `attacks` vào `data/enemies.json` lúc làm demo: `python3 attacks_data.py <project>/data/enemies.json`.

## Hiệu ứng (60 khung/giây, một ô là một điểm ảnh của hero, `px` 4.96)

- Vẽ ra một thư mục tạm: `<venv python> -I fx/<tên>.py <out>`: `lamp.py` (lửa đèn), `states.py`, `grasp.py`, `imps.py`, `gate.py` (khoảng 20 giây, 8 tiến trình).
  Dùng chung: `soulfire.py`, `fxkit.py`; `sculpt.py` nặn thân quỷ từ các khối góc cạnh, mảng giáp, da rách và mạch nứt.
- Rồi nén: `<venv python> -I fx/pack.py <out>` (114 MB còn 7 MB khi mở), chép vào `assets/sprites/vfx/enemy_lantern_warlock/`. Không để tấm thừa: `FxWarm` mở hết.
- Tay quỷ của Hellgate có hai lớp: `gate_arm*_back` (bắp tay, sau lưng pháp sư) và `gate_arm*` (cẳng tay, bàn tay).
- `EnemyMoveDirector`: `"until": "defence"` tắt hiệu ứng ngay khi đòn của nó được phân định, `"until": "stagger"` chỉ tắt khi bị phá thế, `"on"` nhận cả bản hoàn hảo (spec 04).

Âm tạm: `tools/audio/warlock_cues.json` + `synth_warlock.py` (18 âm). Quay demo: `tools/rig/warlock_{idle,hurt,stagger,staggera,death,attack}_shot.gd`.
Demo đã duyệt: `build/demo/lantern_warlock/`.

## His entrance (Task 20.145, approved 2026-12-25)
Clip `enter`, 1.3 s, `rig/tools/warlock_enter.py` (steps, path, moment of the flare). Build the rig first: it writes `_enter.json` (where the flame is each frame), which `fx/procession.py <source/full.png> <_enter.json> <vfx dir>` needs; then `pack.py`.
Sheets `enter_mist` (in front) and `enter_dead` (behind him). The owner wants the dead all but lost in the dark (`GHOST`, `FAINT`) until the fire leaps up.
