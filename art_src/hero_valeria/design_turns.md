# Valeria Veyr (Đao Phủ Đỏ Thẫm): hồ sơ theo lượt

Hero thứ 4, hạng S, hai dạng. Dữ liệu của chủ dự án (`source/`): hai ảnh tư thế chiến đấu lưới 80 x 80 (`mortal.png`, `corrupted.png`), hai ảnh giơ kiếm
(`raised_*.png`), hai ảnh chính diện (`front_*.webp`), tài liệu thiết kế `design.md`, tiếng chém `sound/slpash_2.m4a`.

## Quyết định của chủ dự án (2026-12-23)

- Giữ đủ từng ô pixel của ảnh, cao bằng Samurai: pixel của cô nhỏ hơn các hero khác khoảng 14%.
- Trái, phải tính theo mắt nhân vật. Tay trái sau ngực vẽ đủ, không hở khi duỗi hay thu. Thân, eo và hông phải liền; khi giơ tay thì dùng thân của ảnh giơ kiếm.
- Động tác dứt khoát, có lực. Nhát bổ thường: tay và kiếm thẳng hàng; riêng nhát bổ khổng lồ của tuyệt kỹ thì kiếm trễ theo tay.
- Hiệu ứng: lưỡi liềm mảnh và rõ, đi đúng đường kiếm, chỉ bắt đầu khi bắt đầu chém; không có "xương cá" trên người địch; chiêu thường không tối nền, tuyệt kỹ thì tối.
- Luật: Huyết Ấn không tự mất. Hắc Hóa đến hết trận, tự vào khi còn 50% máu hoặc bằng chiêu Ashen Awakening (đã vào thì khóa chiêu).
- Số liệu, giá 3.600 Gem và cốt truyện đã duyệt (spec 11, 12; `docs/story/hero_valeria_veyr.md`).
- Âm thanh: mọi nhát chém và cú đâm của Barrage, Storm dùng tiếng của chủ dự án (thêm đuôi mượt). Hiệu ứng do code tạo: trầm, bùng nổ, khô; không vang,
  không "boong boong", không "blink blink".

## Dựng lại

- Tất cả: `<venv python> -I art_src/hero_valeria/build.py <thư mục tạm> <project> [rig|fx]` ("parts 83 anims 21", 0 px lệch; cần numpy, scipy, Pillow).
- `rig/tools/`: `figure.py` đọc ảnh từng ô, `cut_plan.py` chỗ cắt, `under.py` phần vẽ tiếp dưới bộ phận bên cạnh, `edits.py` sửa tay và mặt, `raised.py` thân và
  tay của ảnh giơ kiếm, `valeria_pose.py` bộ giải tư thế, `valeria_anims.py` các clip, `preview.py` xem thử không cần game.
- `fx/`: `states.py`, `cuts.py`, `rim.py` (60 khung/giây), `shades.py` nướng bóng né (chạy lại khi hình đổi).
- Dạng Hắc Hóa: cùng khớp và clip, khác ảnh (`rig/dark/`, `forms` trong `rig.json`, `RigForm.gd`).
- Ảnh chiêu: `tools/rig/skill_art_shot.gd` rồi `portraits/skill_tiles.py`. Icon trạng thái: `art_src/ui_status/make_icons.py`.
- Âm thanh: `sound/owner_slash.py`, rồi `tools/audio/synth_valeria.py <out>`, rồi `tools/audio/wire_cues.py wire <out> --manifest tools/audio/valeria_cues.json`.
  Mốc trong `valeria_cues.json` là thời gian thật, đã cộng các nhịp khựng khung. Mỗi chiêu có `"impact": "none"` để tắt tiếng trúng chung.
- Quay thử: `tools/rig/valeria_shot.gd` (ui, half, skill, hold, sound).
