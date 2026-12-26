# Black Tide Caller (Kẻ Gọi Triều Đen), id `enemy_eclipse_cantor`: hồ sơ theo lượt

Dữ liệu của chủ dự án: hai ảnh 64 x 64 (`source/robe.png`, `source/legs.png`, gốc `~/Downloads/quai vat 2`) của cùng một nhân vật, trùng nhau từng điểm trừ vạt áo trước
và tay trái. Ảnh `legs` cho đủ chân và lót áo choàng, ảnh `robe` cho vạt áo và tay giơ; chỉ phải vẽ thêm lưng áo choàng và các đầu khớp.

## Quyết định của chủ dự án (2026-12-24)

- Bản đầu là Eclipse Cantor (Kẻ Xướng Nguyệt Thực), đứng tại chỗ đọc chú. Vào game rồi thì bị bỏ: động tác cứng, hiệu ứng chưa đẹp, chưa ra chất. Bản cũ còn trong git (Task 20.59) và `build/demo/black_tide/v1_backup.tgz`.
- Bản mới: người đo thủy triều, biển đen đi theo ông. Lơ lửng trên vũng nước, lướt tới lui khi niệm phép, áo choàng gợn sóng thật.
- Hạng B, 230 máu, 38 công, 10 thủ, Break 80. Mọi nút thường chương 1 đến 3 và nhóm quái thường của các chế độ; quái chính của chương 4 (trận thường đầu của 4-1 đến 4-5, trận thường cuối của 4-5), `atkScale` riêng 7.25 / 7.95 / 8.65 / 9.30 / 9.90 (`tools_port/ch4_atk.py`, chạy lại sau `ch45_ramp.py`).
- Choáng và chết: "Đứng thẳng, đầu cúi xuống, không chịu khuất phục", không bao giờ quỳ. Choáng thì rơi xuống đá, nước chảy hết. Chết thì bị hút vào vầng trăng, trăng thành một giọt nước.
- Rising Tide (Triều Dâng) 0.5 + 0.7, đỡ hoặc né. Undertow (Sóng Rút) 1.1, chỉ né, hero nhảy tới trước. Moontide (Nguyệt Triều) 0.4 + 0.4 (đỡ hoặc né), biển lặng, tường nước 1.0 (chỉ né, hero nhảy qua đỉnh sóng).
- Xích hay nước đều không được giống ống: mép rách không đều, ngọn sáng, đuôi mảnh dần.

## Rig

- `<venv python> -I rig/tools/build_cantor.py source <out>` ("parts 28 anims 14"), chép vào `assets/sprites/units/enemy_eclipse_cantor/rig/` trừ `_rest*`.
  `cut_parts.py` cắt lớp, `cantor_pose.py` giải tư thế, `cantor_anims.py` các trạng thái (`hover(t)` là nhịp trôi), `cantor_attacks.py` các chiêu. Có hai bộ tay trái: buông và giơ.
- `CAPS` trong `cut_parts.py` (Task 20.169, 2026-12-26): đầu tròn của bắp tay và cẳng tay cầm trượng, nằm khuất trong mảnh kế tiếp, để khuỷu và cổ tay gập tới đâu cũng không hở nền; kèm ô bị giáp vai bỏ trống. Đổi dáng tay thì xem lại hai chỗ này ở idle.
- `CLOTH` và `PAD` trong `build_cantor.py`: phần áo gợn sóng (`scenes/battle/RigCloth.gd`).
- `tools_port/wire.py <project>/data/enemies.json`: ghi khối `attacks` (đường lướt của ông là `path`).

## Hiệu ứng (60 khung/giây, một ô là một điểm ảnh của hero, `px` 4.96)

- Ba chiêu (Task 20.183, 2026-12-27) là nước mô phỏng: `sea.py` (hạt nước và cách vẽ), `breaker.py` (con sóng: dáng vẽ tay tới lúc đổ, rồi thả cho mô phỏng). `<venv python> -I fx/<tên>.py <vfx dir> [tên tấm]`: `waves.py` (Triều Dâng, hai sóng nhỏ của Nguyệt Triều), `ebbing.py` (Sóng Rút), `moonfall.py` (Nguyệt Triều). Mỗi con sóng mất vài giây.
- Trạng thái: `<venv python> -I fx/<tên>.py source <vfx dir> [tên tấm]`: `tide.py` (trăng trên trượng, vũng nước, giọt nước), `tide_states.py` (trúng đòn, choáng, đứng dậy, chết). `tide_wave.py` chỉ còn phục vụ `flood.py`.
- Rồi nén: `<venv python> -I fx/pack.py <vfx dir>`. Đổi cỡ một tấm thì phải `--import` lại, không thì khung bị cắt sai.
- Nước đổ xuống hero 0,06 giây sau `impactTimeMs`, đúng lúc mất máu (`test_cantor` giữ điều này). Tấm phải tan hết trước mép của nó: xem lại trên màn 900 x 960 (`fade` trong `breaker.py`).
- Gu của chủ dự án: biển đêm thật, nặng, bạc ánh trăng; bụng sóng tối, bọt rách; trăng là khối cầu có vành bạc mờ, không phải đĩa phẳng gắn gai.

Âm: `tools/audio/cantor_cues.json` + `synth_cantor.py` (trạng thái và lúc xuất hiện, nước CC0 ở `sound/`); ba chiêu: `synth_cantor_skills.py` (`btv_*`). Quay demo: `tools/rig/cantor_*_shot.gd`, phim có tiếng `tools/rig/enemy_sound.gd`. Demo đã duyệt: `build/demo/black_tide/`.

## His entrance (Task 20.145, approved 2026-12-25)
Clip `enter`, 1.3 s, `rig/tools/cantor_enter.py`: `far(t)`, `tall(t)` say where the wave is and how high; the clip, the path and the sheets all read them. `fx/flood.py <source dir> <vfx dir>`, then `pack.py`: `enter_wave` (in front of him, he stands on it) and `enter_wall` (behind him, a tone darker).
He is upright all the way.
