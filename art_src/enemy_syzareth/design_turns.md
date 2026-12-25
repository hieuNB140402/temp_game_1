# Syzareth, Kẻ Khép Hai Vầng: hồ sơ trùm cuối (5-5)

Bản đầu: PLAN Task 20.72. **Làm lại toàn bộ: Task 20.75**, duyệt từng phần cùng chủ dự án ngày 2026-12-24. id `enemy_syzareth`, **rank SS** (hạng riêng của hắn, khung đỏ, từ 2026-12-25), tier BOSS. Truyện: `docs/story/monsters.md`.
Nguồn: hai ảnh của chủ dự án, `source/total.png` (Toàn Thực, thân đen) và `source/twin.png` (Song Thực, nửa vàng nửa bạc).

## Ảnh và rig

- File gốc 2048 x 2048, **điểm ảnh thật là 8 px, tức lưới 256 x 256** (lần đầu đo nhầm thành 128 và làm vỡ nét). Khi cao ngang Veyrath thì điểm ảnh của hắn mịn hơn của hero: chủ dự án đã chấp nhận.
- 34 bộ phận, cùng đường cắt và cùng khớp cho cả hai ảnh (`rig/tools/cut_parts.py`): `forms` trong rig.json, `form` trong clip `awaken` (`RigForm.wear`). Bộ ảnh thứ hai ở `rig/twin/`, nạp cùng trận (`FxWarm.enemy`).
- Phần bắp tay và mạn sườn bị che đã vẽ bù (`INNER`). Lửa ở tay, đuôi, sừng: `flames.py`, `RigFlicker`. Bóng tối sống quanh hắn: `DreadShroud`.

## Hai trạng thái

- Toàn Thực (đỏ than) tới 50% máu, rồi một lần duy nhất sang Song Thực (hổ phách và chàm). Đòn kế tiếp luôn là Syzygy (`opener: 2`), clip `awaken` (4,8 giây) chạy trong lúc chờ của nó (`prelude`, `holdMs` 4820): cuộn tròn, chìm vào hư không, nổ tung rồi bước ra.
- Song Thực: vàng chỉ đỡ được (`canDodge` false), bạc chỉ né được (`canParry` false). Luật này ở Hai Bàn Tay và Hai Nửa.

| Chiêu | Trạng thái | Hệ số | Trả lời (B: cả hai, P: chỉ đỡ, D: chỉ né) | Clip `rig/tools/`, hiệu ứng `fx/` |
|---|---|---|---|---|
| Bóng Săn, Hunting Shadow | Toàn Thực | 0.55 + 0.7 | B B | `syzareth_hunt.py`, `hunt.py` |
| Đuôi Xuyên Bóng, Tail Through the Dark | cả hai | 0.4 + 0.45 + 0.7 | B B D | `syzareth_through.py`, `through.py` |
| Nuốt Sáng, Devour the Light | cả hai | 0.4 + 0.4 + 0.75 | B B D | `syzareth_devour.py`, `devour.py` |
| Đêm Khép Cánh, The Closing Night | Toàn Thực | 0.35 + 0.35 + 0.45 + 0.8 | B B B D | `syzareth_closing.py`, `closing.py` |
| Hai Bàn Tay, The Two Hands | Song Thực | 0.35 + 0.35 + 0.4 + 0.5 + 0.7 | P D D P D | `syzareth_hands.py`, `hands.py`, `giant.py`, `claw.py` |
| Hai Nửa, Two Halves | Song Thực | 0.35 + 0.35 + 0.4 + 0.45 + 0.75 | D P D P D | `syzareth_halves.py`, `halves.py`, `RigHalves` |
| Nhật Nguyệt Hợp Thực, Syzygy | Song Thực | 0.25 x 5 + 0.35 + 1.2 | B x 6, D | `syzareth_eclipse.py`, `eclipse.py`, `skies.py`, `umbral.py`, `ending.py` |

## Số (mô phỏng, đã duyệt lại sau khi đổi chiêu)

- Gốc 816 / 52 / 24, Break 200. 5-5: `hpScale` 90, `atkScale` 16.5 (mạnh hơn khi lên SS; trước là 85 và 15). Không đỡ thì khoảng 4,5 chiêu là gục, nặng tay hơn mọi trùm khác (mục tiêu riêng của hạng SS trong `data/balance.json`). Bảng đo: spec 11 mục 7b. Bounty: 75% sức ở 5-5, spec 09.

## Gu của chủ dự án về hắn

- Uy nghi: đứng thở thì hông và chân **không nhúc nhích**; trúng đòn chân không lùi; chết không ngã mà bị vầng hợp thực ở ngực nuốt, rồi mặt trăng rời mặt trời thành một hơi bình minh.
- Không đi bộ. Đáng sợ nhờ tối và im lặng rồi vọt tới bất ngờ.
- Chất hiệu ứng: **bóng tối nuốt ánh sáng** (`umbra.py`): khoảng hư không có sao và tinh vân, viền cháy một phía. Mỗi trạng thái một màu. Không bị cắt bởi cạnh khung vuông.
- Đề tài là nhật thực và nguyệt thực, **không phải con mắt** (đã bỏ hết mắt lớn mắt nhỏ ở Syzygy, lúc gục và trong truyện; chỉ còn mắt của chính cái sọ hắn trong Đêm Khép Cánh).
- Phần thân phải giống ảnh (đuôi trong Đuôi Xuyên Bóng dùng da và ngọn lửa của ảnh) và không bao giờ rời thân (cánh lớn mọc từ vai, mỗi bên một cánh).
- Âm: hai họng cùng lúc, cú chạm là khoảng không nổ trầm, méo rồi bị hút ngược vào. Không có tiếng gõ ngắn khô ("hai tiếng gỗ va vào nhau"): vì thế hắn tắt tiếng va chung (`silences`). Trước đòn lớn nhạc tắt hẳn (`hush:<ms>`).

## Dựng lại

- `build.sh <python có numpy, scipy, Pillow> <thư mục nháp> [project]`: cắt, rig, mọi tấm hiệu ứng, nén, chép vào game, ghi `attacks` vào `data/enemies.json` (`fx/wire.py`, nơi giữ nhịp, hệ số và hiệu ứng của từng đòn).
- Tấm nào có `forms: true` thì có bản thứ hai `<tên>_twin`.
- Âm: `tools/audio/synth_syzareth.py` với `syzareth_cues.json`; bản thu ở `sound/` và `art_src/enemy_sounds/`. Đổi clip thì chỉnh lại cue.
- Chụp: `tools/rig/syzareth_attack_shot.gd` và các script cùng tên. Test: `tests/test_syzareth.gd`.
