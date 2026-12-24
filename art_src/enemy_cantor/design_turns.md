# Eclipse Cantor (Kẻ Xướng Nguyệt Thực): hồ sơ theo lượt

Dữ liệu của chủ dự án: hai ảnh 64 x 64 (`source/robe.png`, `source/legs.png`, gốc `~/Downloads/quai vat 2`) của cùng một nhân vật, trùng nhau từng điểm trừ vạt áo trước
và tay trái. Ảnh `legs` cho đủ chân và lót áo choàng, ảnh `robe` cho vạt áo và tay giơ; chỉ phải vẽ thêm lưng áo choàng và các đầu khớp.

## Quyết định của chủ dự án (2026-12-24)

- Quái thường hạng B, đồng môn cũ của Althea, đứng tại chỗ niệm phép. Tím đen viền trắng. Đêm của ông là Nguyệt Thực Đen (Hollow Eclipse), không phải Nhật Thực Đen.
- Chỉ số đã duyệt sau mô phỏng: 230 máu, 38 công, 10 thủ, Break 80. Mọi nút thường chương 1 đến 3 và nhóm quái thường của các chế độ, chia đều với các quái thường khác.
  Ông cũng là quái chính của chương 4: trận thường đầu của 4-1 đến 4-5 và trận thường cuối của 4-5 là của riêng ông, `atkScale` riêng 7.25 / 7.95 / 8.65 / 9.30 / 9.90 (`tools_port/ch4_atk.py`, chạy lại sau `ch45_ramp.py`).
- Choáng và chết: "Đứng thẳng, đầu cúi xuống, không chịu khuất phục", không bao giờ quỳ. Khi chết, ông bị hút vào vầng trăng trên trượng.
- Broken Verse (Câu Chú Gãy): 0.5 + 0.7, đỡ hoặc né. Fallen Moon (Trăng Rơi): 1.1, chỉ né. Total Eclipse (Nguyệt Thực Toàn Phần): 0.4 + 0.4 (đỡ hoặc né), im lặng, 1.0 (chỉ né).
- Âm thanh: hợp xướng tối ép vào mũ sắt, chữ cuối luôn lạc giọng; duyệt ngay bản đầu.

## Rig

- `<venv python> -I rig/tools/build_cantor.py source <out>` ("parts 28 anims 14"), chép vào `assets/sprites/units/enemy_eclipse_cantor/rig/` trừ `_*.png`.
  `cut_parts.py` cắt lớp, `cantor_pose.py` giải tư thế (tay giơ cao thì vai nhấc theo), `cantor_anims.py` các trạng thái, `cantor_attacks.py` các chiêu. Có hai bộ tay trái: buông và giơ.
- `rig/tools/attacks_data.py <project>/data/enemies.json`: ghi khối `attacks`.

## Hiệu ứng (60 khung/giây, một ô là một điểm ảnh của hero, `px` 4.96)

- `<venv python> -I fx/<tên>.py`: `moon.py <source> <out>` (trăng trên trượng, tia, trăng trong tay), `states.py <out>`, `verse.py <source> <out>`, `fall.py <out>`, `eclipse.py <out>`.
- Rồi nén: `<venv python> -I fx/pack.py <out>` (47 MB còn 2 MB khi mở). Đổi cỡ một tấm thì phải `--import` lại, không thì khung bị cắt sai.
- `EnemyMoveDirector` học thêm: `at: "hero_home"` (chỗ hero đứng, dù hero đang bị đẩy lùi), `behind: "enemy"` (vẽ sau lưng địch), `dim: [độ tối, vào, giữ, ra]` (nền tối đi).

Âm: `tools/audio/cantor_cues.json` + `synth_cantor.py` (20 âm, từ các bản thu CC0 đã có). Quay demo: `tools/rig/cantor_*_shot.gd`. Demo đã duyệt: `build/demo/eclipse_cantor/`.
`tools_port/`: các script đã ghép ông vào game.
