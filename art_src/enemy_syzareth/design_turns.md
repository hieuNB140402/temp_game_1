# Syzareth, Kẻ Khép Hai Vầng: hồ sơ trùm cuối (5-5)

Bản đầu: PLAN Task 20.72. **Làm lại toàn bộ: Task 20.75**, duyệt từng phần cùng chủ dự án ngày 2026-12-24. id `enemy_syzareth`, **rank SS** (hạng riêng của hắn, khung đỏ, từ 2026-12-25), tier BOSS. Truyện: `docs/story/monsters.md`.
**Hình mới: Task 20.101** (2026-12-25), từ ảnh mới của chủ dự án, thay cho cả hai dạng.

## Ảnh và rig

- Nguồn: `source/redraw_2026_12_25/owner_128.png` (ảnh gốc, vốn đã là pixel art 128 x 128, hình 108 x 121). `clean.py` cắt còn **124 x 124** (không thu nhỏ), dọn nền trắng sót, gom còn 28 màu: `syzareth_124.png`, bản được duyệt.
- `rig/tools/twin.py` đặt nó lên khung 128 thành `source/total.png` (Toàn Thực) và tô lại thành `source/twin.png` (Song Thực): bên hero vàng, bên kia bạc, lửa bên bạc là ánh trăng, sọ luôn màu xương. Chỉ đổi màu, không dời điểm ảnh nào.
- Lưới 128, G 4, một điểm ảnh 3,84 pt trên màn hình, cao như trước. Năm loại sheet gắn trên người (`splash`, `leak`, `crown`, `shell`, `parting`) vẽ từ trước cho điểm ảnh 2, nên trong `META` của `syzareth_states.py` phải ghi `cell: 2`, nếu không chúng to gấp đôi và bị xén ở mép khung (Task 20.192); `parting` còn có `free`: vẽ ngoài khung. `snap` vẽ cả người trên một lưới dù bộ phận xoay.
- 35 bộ phận, cùng đường cắt và cùng khớp cho cả hai dạng (`rig/tools/cut_parts.py`): `forms` trong rig.json, `form` trong clip `awaken` (`RigForm.wear`). Bộ ảnh thứ hai ở `rig/twin/`, nạp cùng trận (`FxWarm.enemy`).
- `corona`: vầng nhật thực sau đầu, con của `head`; phần bị đầu che được vẽ bù thành đĩa trọn (`whole_disc`).
- Hai ảnh đầu tiên (lưới 256) ở `source/v1_256/`. Từ chúng chỉ còn dùng cái sọ khổng lồ của Đêm Khép Cánh (`source/skull_256/`), vì mặt mới chỉ rộng 10 điểm ảnh, phóng lên là vỡ khối.
- Phần bắp tay và mạn sườn bị che đã vẽ bù (`INNER`). Lửa ở tay, đuôi, vầng sau đầu, vầng ở ngực: `flames.py`, `RigFlicker`. Bóng tối sống quanh hắn: `DreadShroud`.

## Hai trạng thái

- Toàn Thực (đỏ than) tới 50% máu, rồi một lần duy nhất sang Song Thực (hổ phách và chàm). Đổi dạng là một cảnh riêng, **không phải chiêu** (chủ dự án, 2026-12-25, Task 20.150): `change` trong `enemies.json` chạy clip `awaken` (4,8 giây: cuộn tròn, chìm vào hư không, nổ tung rồi bước ra) sau đòn đưa hắn xuống 50% và trước biển ENEMY TURN, không tên, không đòn, không tốn lượt. Nếu đúng đòn đó làm hắn choáng thì hắn đổi dạng khi có lượt trở lại.
- Nhật Nguyệt Hợp Thực là chiêu thường của Song Thực, được chọn 40% số lượt (`weight` 63 trên 157), khoảng 3 đến 4 lần một trận; trước đó mỗi trận chỉ đúng một lần.
- Song Thực: vàng đỡ hoặc né đều được (từ Task 20.108, 2026-12-25; trước đó chỉ đỡ được), bạc chỉ né được (`canParry` false). Luật này ở Hai Bàn Tay và Hai Nửa.

| Chiêu | Trạng thái | Hệ số | Trả lời (B: cả hai, P: chỉ đỡ, D: chỉ né) | Clip `rig/tools/`, hiệu ứng `fx/` |
|---|---|---|---|---|
| Bóng Săn, Hunting Shadow | Toàn Thực | 0.55 + 0.7 | B B | `syzareth_hunt.py`, `shadow.py` |
| Đuôi Xuyên Bóng, Tail Through the Dark | cả hai | 0.4 + 0.45 + 0.7 | B B D | `syzareth_through.py`, `pierce.py` |
| Nuốt Sáng, Devour the Light | cả hai | 0.4 + 0.4 + 0.75 | B B D | `syzareth_devour.py`, `swallow_light.py` |
| Đêm Khép Cánh, The Closing Night | Toàn Thực | 0.35 + 0.35 + 0.45 + 0.8 | B B B D | `syzareth_closing.py`, `fold_night.py` |
| Hai Bàn Tay, The Two Hands | Song Thực | 0.35 + 0.35 + 0.4 + 0.5 + 0.7 | B D D B D | `syzareth_hands.py`, `grasp.py` |
| Hai Nửa, Two Halves | Song Thực | 0.35 + 0.35 + 0.4 + 0.45 + 0.75 | D B D B D | `syzareth_halves.py`, `split_world.py`, `RigHalves` |
| Nhật Nguyệt Hợp Thực, Syzygy | Song Thực | 0.25 x 5 + 0.35 + 1.2 | B x 6, D | `syzareth_eclipse.py`, `drain.py` |

## Số (mô phỏng, đã duyệt lại sau khi đổi chiêu)

- Gốc 816 / 52 / 24, Break 200. 5-5: `hpScale` 90, `atkScale` 16.5 (mạnh hơn khi lên SS; trước là 85 và 15). Không đỡ thì khoảng 4,5 chiêu là gục, nặng tay hơn mọi trùm khác (mục tiêu riêng của hạng SS trong `data/balance.json`). Bảng đo: spec 11 mục 7b. Bounty: 75% sức ở 5-5, spec 09.

## Gu của chủ dự án về hắn

- Uy nghi: đứng thở thì hông và chân **không nhúc nhích**; trúng đòn chân không lùi; chết không ngã mà bị vầng hợp thực ở ngực nuốt, rồi mặt trăng rời mặt trời thành một hơi bình minh.
- Không đi bộ. Đáng sợ nhờ tối và im lặng rồi vọt tới bất ngờ.
- **Bảy chiêu từ Task 20.188 (2026-12-27):** chất cũ ở dòng dưới bị chê rối và giống nhau. Giờ chỗ hắn đánh là đen tuyệt đối với một đường sáng mảnh, còn chính khung cảnh bị kéo, xé, gập (`fx/bend.py`). Mỗi chiêu làm đúng một việc với nơi này; đòn lớn có hai khung hình không còn chút ánh sáng nào, rồi giữ lực khoảng một phần tư giây. Bóng khổng lồ là chính hình hắn nhuộm tối, không phải mảng phẳng.
  Bẫy đã gặp: dòng hiệu ứng bắt đầu sau đòn sẽ mất nếu đòn bị đỡ; lớp `"over"` phải nằm trên hero (`RigForm._over`); vệt ngang qua khe trông như cái thang; nét vẽ dài bằng không đổ màu kín bảng.
  `hunt.py`, `through.py`, `devour.py`, `closing.py`, `hands.py`, `halves.py`, `eclipse.py` nay chỉ còn là đồ nghề cho bảy file mới; `umbral.py` và `skies.py` còn vẽ cảnh gục. Tiếng: `tools/audio/synth_syzareth_skills.py`.
- Chất hiệu ứng: **bóng tối nuốt ánh sáng** (`umbra.py`): khoảng hư không có sao và tinh vân, viền cháy một phía. Mỗi trạng thái một màu. Không bị cắt bởi cạnh khung vuông.
- Đề tài là nhật thực và nguyệt thực, **không phải con mắt** (đã bỏ hết mắt lớn mắt nhỏ ở Syzygy, lúc gục và trong truyện; chỉ còn mắt của chính cái sọ hắn trong Đêm Khép Cánh).
- Phần thân phải giống ảnh (đuôi trong Đuôi Xuyên Bóng dùng da và ngọn lửa của ảnh) và không bao giờ rời thân (cánh lớn mọc từ vai, mỗi bên một cánh).
- Âm: hai họng cùng lúc, cú chạm là khoảng không nổ trầm, méo rồi bị hút ngược vào. Không có tiếng gõ ngắn khô ("hai tiếng gỗ va vào nhau"): vì thế hắn tắt tiếng va chung (`silences`). Trước đòn lớn nhạc tắt hẳn (`hush:<ms>`).

## Dựng lại

- `build.sh <python có numpy, scipy, Pillow> <thư mục nháp> [project]`: cắt, rig, mọi tấm hiệu ứng, nén, chép vào game, ghi `attacks` vào `data/enemies.json` (`fx/wire.py`, nơi giữ nhịp, hệ số và hiệu ứng của từng đòn).
- Đổi hình thì chạy `clean.py` rồi `twin.py` trước. Đường xé đôi của Hai Nửa nằm trong `assets/shaders/rig_half.gdshader` (`seam`), phải khớp với `twin.py`.
- Tấm nào có `forms: true` thì có bản thứ hai `<tên>_twin`.
- Âm bảy chiêu: `tools/audio/synth_syzareth_skills.py <out> wire <project> [only <chiêu>]`; dáng, đổi dạng, ra sân: `synth_syzareth.py`. Đừng nối lại `syzareth_cues.json`, nó đưa tiếng chiêu cũ về. Bản thu ở `sound/` và `art_src/enemy_sounds/`. Đổi clip thì chỉnh lại cue.
- Chụp: `tools/rig/syzareth_attack_shot.gd` và các script cùng tên. Test: `tests/test_syzareth.gd`.

## Ra sân (Task 20.149, 2026-12-25): Hai lần bước qua nhật thực, 4,8 giây
Ánh sáng bị hút cạn; vầng nhật thực sau đầu hắn bén lửa, lớn như cánh cửa; hắn lao ra (0,98) và bay khỏi màn hình; sân trống; vầng ấy mở dưới nền (1,62), hắn phóng lên (1,98), vầng khóa sau sọ (2,42), đáp đất (2,62), gồng sức (2,84), hét (3,46 tới 4,30).
- `rig/tools/syzareth_enter.py` (mọi mốc giờ, `road()`), `fx/enter.py` (sheet `enter_*`), `tools/audio/synth_syzareth_enter.py` (`enter_scream.wav`). `corona` của rig bị ẩn tới `JOIN`.
- Cánh cổng phóng lớn từ chính `corona.png`: đổi hình vầng thì vẽ lại `enter_door`, `enter_pit`, `enter_rim`, `enter_lip`. Đổi tư thế lúc `JOIN` thì vẽ lại `enter_pit` (vầng bay tới `LAND`).
- Chủ dự án không nhận: chỉ đứng yên cho ánh sáng trở lại; phóng từ nhỏ thành to; bước chân qua cổng; cổng không phải vầng của hắn.
- Sheet phủ cả sân phải rộng 404 ô, không thì máy gập, máy tính bảng thấy khung vuông.
