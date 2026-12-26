# Valeria Veyr (Đao Phủ Đỏ Thẫm): hồ sơ theo lượt

Hero thứ 4, hạng S, hai dạng. Dữ liệu của chủ dự án (`source/`): hai ảnh tư thế chiến đấu lưới 64 x 64 (`mortal.png`, `corrupted.png`, thay bộ 80 x 80 từ 2026-12-25), hai ảnh chính diện (`front_*.webp`), tài liệu thiết kế `design.md`, tiếng chém `sound/slpash_2.m4a`.

## Quyết định của chủ dự án (2026-12-23)

- Giữ từng ô pixel của ảnh. Từ 2026-12-25 (Task 20.90) một ô bằng ô của mọi hero (4,963 pt); trước đó nhỏ hơn 14%.
- Kiếm dài, mũi vượt đỉnh đầu khi đứng thủ; không áo choàng, giữ tà quần. Bụng, eo, hông dùng chung một hình cho mọi dáng và liền nhau; giơ tay không hở nách.
- Đầu và tóc thu còn 13 ô (ảnh gốc 15 ô, Task 20.173, 2026-12-26): `rig/tools/small_head.py` bớt nguyên hàng và cột, không phóng thu. Lưỡi kiếm giữ đủ bề rộng xuống tận chắn tay.
- Trái, phải tính theo mắt nhân vật. Tay trái sau ngực vẽ đủ, không hở khi duỗi hay thu. Thân, eo và hông phải liền.
- Động tác dứt khoát, có lực. Nhát bổ thường: tay và kiếm thẳng hàng; riêng nhát bổ khổng lồ của tuyệt kỹ thì kiếm trễ theo tay.
- Hiệu ứng: lưỡi liềm mảnh và rõ, đi đúng đường kiếm, chỉ bắt đầu khi bắt đầu chém; không có "xương cá" trên người địch; chiêu thường không tối nền, tuyệt kỹ thì tối.
- Luật: Huyết Ấn không tự mất. Hắc Hóa đến hết màn chơi (qua mọi hiệp), tự vào khi còn 50% máu hoặc bằng chiêu Ashen Awakening (đã vào thì khóa chiêu). Từ 2026-12-24: vào thì máu tụt về 50% và không hồi quá 50%; gây thêm 35%, phần hồi dư quy gấp đôi thành sát thương, tối đa 50%; nhận thêm 50%.
- Số liệu, giá 3.600 Gem và cốt truyện đã duyệt (spec 11, 12; `docs/story/hero_valeria_veyr.md`).
- Âm thanh: mọi nhát chém và cú đâm của Barrage, Storm dùng tiếng của chủ dự án (thêm đuôi mượt). Hiệu ứng do code tạo: trầm, bùng nổ, khô; không vang,
  không "boong boong", không "blink blink".
- Kiếm (2026-12-24): vẽ thẳng trên một đường 45 độ, chuôi, ngọc và mũi cùng trục; mũi nhọn một pixel, đoạn vuốt ngắn. Kiếm trong hai ảnh nguồn bị méo nên không dùng nữa.

## Dựng lại

- Tất cả: `<venv python> -I art_src/hero_valeria/build.py <thư mục tạm> <project> [rig|fx]` ("parts 83 anims 21", 0 px lệch; cần numpy, scipy, Pillow).
- `rig/tools/`: `figure.py` đọc ảnh từng ô, `cut_plan.py` chỗ cắt, `under.py` phần vẽ tiếp dưới bộ phận bên cạnh, `edits.py` phần vẽ thêm (tay giơ cao, `BODY`: bụng, eo, hông), `cells64.py` đọc ảnh lưới 64, `valeria_pose.py` bộ giải tư thế, `valeria_anims.py` các clip, `preview.py` xem thử không cần game.
- `rig/tools/sword.py` vẽ kiếm cho cả hai dạng (`END`: chỗ dừng của từng hàng lưỡi). Trong thế thủ kiếm thấp hơn hình cũ 4,9 độ; `valeria_pose.py` tự xoay bù ở các tư thế khác,
  nên clip và hiệu ứng vẫn tính theo đường kiếm cũ. Đổi kiếm thì chạy lại `fx/shades.py`, `fx/states.py`.
- Đơn vị: clip và hiệu ứng tính theo đơn vị 4,254 pt, một ô pixel là 7/6 đơn vị (`Z` trong `fx/fxkit.py`). `LARGER` trong `cuts.py`: 14 sheet vẽ to hơn 17% cho kiếm dài.
- Avatar và hình cho poster: `portraits/make.py <avatar.png>`, rồi `art_src/ui_modes/{hero_cards,home_posters,archive_posters}.py`.
- `fx/`: `states.py`, `cuts.py`, `trial.py`, `ash.py` (60 khung/giây), `shades.py` nướng bóng né (chạy lại khi hình đổi).
- Dạng Hắc Hóa: cùng khớp và clip, khác ảnh (`rig/dark/`, `forms` trong `rig.json`, `RigForm.gd`). Hiệu ứng đổi sang tím (`tones` trong `karma_fx.json`), hắc khí bốc sau lưng (`AbyssAura.gd`).
- Cảnh chuyển dạng: `fx/abyss.py` (`<rig dựng xong> <out> [rise|burst]`): máu bị hút vào ngực, lửa liếm từ chân lên (giáp đổi theo rãnh `creep` của clip, phải khớp `LINE` trong `abyss.py`), lặng, nổ lúc 1,12 giây. `awake_veins` và `awake_pillar` không còn dùng.
- Ảnh chiêu: `tools/rig/skill_art_shot.gd` rồi `art_src/ui_skill_tree/calm.py`. Icon trạng thái: `art_src/ui_icons/make_small.py`.
- Âm thanh chiêu, đỡ và hét: `tools/audio/synth_valeria_skills.py` (Task 20.185). Bộ cũ `synth_valeria.py` cùng `valeria_cues.json` chỉ còn cho màn ra sân; không wire lại.
  Mỗi chiêu có `"impact": "none"` để tắt tiếng trúng chung.
- Quay thử: `tools/rig/valeria_shot.gd` (ui, half, skill, hold, sound).

## Màn ra sân (2026-12-25, Task 20.143)

- Bản duyệt là bản 3: rơi xuống Vực Tro Tàn, sáu kiếm đen của Dòng Tu ném theo, gượng dậy hai lần, một nhát hất làm vỡ hết. Bản 1 (kéo lê kiếm đi vào) và bản 2 (kiếm cắm theo gót chân) bị thay vì chủ dự án muốn cảm giác bị phản bội và đúng truyện.
- Clip `enter` và đường rơi `ENTER_ROAD`, rung `ENTER_SHAKES` trong `valeria_anims.py`; `build_valeria.py` ghi vào `rig.json` `enter`. Hiệu ứng: `fx/states.py <out> enter_crash enter_swords enter_ashfall enter_glare enter_embers`, rồi `art_src/enemy_veyrath/fx/pack.py` trên thư mục chỉ có các sheet đó.
- `ORDER` (chỗ, giờ, độ nghiêng của từng kiếm) phải khớp với `ENTER_SHAKES` và mốc `vv_order` trong `tools/audio/valeria_cues.json`.
