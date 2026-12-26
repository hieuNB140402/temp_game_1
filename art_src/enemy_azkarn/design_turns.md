# Azkarn, Người Giữ Giờ Chết: hồ sơ trùm 4-5

PLAN Task 20.110, duyệt từng phần cùng chủ dự án ngày 2026-12-25. id `enemy_azkarn`, rank S, tier BOSS. Hắn thay Ysmera ở trận cuối 4-5 (trước đó Vaelor giữ chỗ); Ysmera chỉ còn trong truyện. Truyện: `docs/story/monsters.md`.

## Ảnh và rig

- Nguồn: `source/azkarn.png`, ảnh của chủ dự án trên lưới 128. Giữ nguyên từng điểm ảnh; chỉ vẽ bù cán hái và phần bị che (`rig/tools/cut_parts.py`).
- G 4, `snap` (cả người trên một lưới). Vòng lửa sau lưng là chiếc đồng hồ: mỗi góc quay là một ảnh riêng (`halo_1` ...), không xoay ảnh, để khỏi răng cưa.
- Hắn lơ lửng, không đi bộ. Đứng thở 6,4 giây: khi cúi nhìn hero, đồng hồ nhích ba khắc rồi bị kéo về giờ cũ.
- Choáng: lịm đi, treo dưới vòng lửa như con rối. Gục: vòng lửa cháy tàn như ngòi nổ, vầng đen ở ngực mở ra thành mặt trời thật.

## Năm chiêu (bộ thứ hai; chủ dự án bỏ hết bộ đầu)

| Chiêu | Hệ số | Trả lời (B: cả hai, D: chỉ né) | Clip `rig/tools/`, hiệu ứng `fx/` |
|---|---|---|---|
| Lỡ Nhịp, A Missed Beat | 0.55 + 0.68 | B B | `azkarn_miss.py`, `beat.py` |
| Cuốn Sợi Sáng, Winding the Light | 0.42 + 0.48 + 0.72 | B B D | `azkarn_wind.py`, `skein.py` |
| Giờ Đông, The Frozen Hour | 0.34 + 0.34 + 0.36 + 0.7 | B B B D | `azkarn_frost.py`, `stopped.py` |
| Những Ngọn Đèn, The Lamps | 0.36 + 0.36 + 0.38 + 0.75 | B B B D | `azkarn_lamps.py`, `lantern.py` |
| Nhịp Thứ Chín Mươi, The Ninetieth Beat | 0.28 + 0.28 + 0.3 + 0.3 + 0.32 + 0.85 | B x 5, D | `azkarn_ninety.py`, `sun.py`; chỉ từ 50% máu, là đòn kế tiếp (`opener: 2`) |

- `"blink": true` trên một đòn (Lỡ Nhịp 2): đòn kết thúc sau lưng hero; bị hất ra hoặc hết lượt thì hắn về chỗ ngay, không trượt xuyên qua hero (`EnemyMoveDirector`, `UnitActor`).
- Chất hiệu ứng: than đen, viền nung đỏ, chỉ mép trước cháy vàng trắng (`fx/char.py`, `fx/cuts.py`). Khác bầu trời sao của Syzareth.

## Gu của chủ dự án

- Bộ chiêu đầu (Nhát Gặt, Bánh Xe Quầng Lửa...) bị bỏ vì hiệu ứng phẳng và lặp lại, động tác thiếu lực, ý tưởng chưa hay.
- Tiếng chém phải "ngọt, như chém một thứ làm đôi", và có lực: gió lướt liền vào, lưỡi trượt đều khoảng 0,15 giây từ sáng xuống trầm (`glide`), rồi hai nửa mới rơi phập, nặng (`halves`, `heavy`). Tiếng thép va ở đầu đòn thì "chói quá".
- Chuông: tang chung rất trầm, bị bóp nghẹt, chỉ vang trọn ở cú cuối và lúc gục.

## Số

816 / 52 / 24 / Break 200, `hpScale` 44, `atkScale` 9.35, 3 lớp khiên; Bounty 85% sau khi qua 4-5. Kết quả mô phỏng: `docs/ai_specs/11_combat_balance.md`, mục 7b.

## Dựng lại

`build.sh <venv python> <thư mục làm việc> [project]` (khoảng 2 phút), rồi `godot --headless --path <project> --import`. Âm thanh: `tools/audio/synth_azkarn.py <out> [id...]`, `tools/audio/wire_enemy_cues.py wire <out> --manifest tools/audio/azkarn_cues.json`, `python3 -I tools/audio/mono_import.py`. Quay phim: `tools/rig/azkarn_attack_shot.gd`, `azkarn_state_shot.gd`.

## Ra sân (Task 20.149, 2026-12-25): Đèn tắt, nhịp lặng, 2,6 giây
Năm ngọn đèn tắt dần, càng lúc càng nhanh (`OUT`), ánh sáng mỗi ngọn thắp một khắc của vòng giờ; vòng khép thì tắt (1,09), tối và im tới 1,36; giờ điểm, ông đã đứng đó bên lưỡi hái dựng đứng, rồi quét lưỡi hái qua phía trước về thế thủ (2,03).
- `rig/tools/azkarn_enter.py`, `fx/enter.py` (sheet `enter_lamps`, `enter_gather`, `enter_dark`, `enter_cut`). Tiếng đều là tiếng ông đã có. Duyệt ngay bản đầu.

## Than, tro và lửa thật (duyệt 2026-12-27, Task 20.186)
**Phần này thay hiệu ứng và âm thanh chiêu ghi ở trên; động tác, nhịp đánh, tên và chỉ số giữ nguyên.** Chủ dự án chê vết chém giống nhau, sợi sáng và lửa cứng, thiếu sức nặng và chi tiết; chọn "than và tro thật".
- **Chất chung:** `fx/cinder.py` (than vỡ mặt phẳng `lump`, tro `soot`, tàn lửa `Embers`, tượng tro `Statue`, vết nứt `Fissure`, vệt lưỡi hái `dragged`), `fx/shroud.py` (`Air`, mô phỏng chất lưu nhỏ), `lantern.py` `fire()`/`burn()` (lửa).
- **1 `beat` (cb_):** tượng tro đỏ sụp từng hạt, đường cắt âm ỉ rồi nứt như khúc than. **2 `skein` (cw_):** mười hai sợi có trọng lượng (Verlet), cuốn vào cán, đứt từng sợi. **3 `stopped` (ch_):** vụ nổ than bị dừng giữa chừng, nguội xám, rồi chạy tiếp. **4 `lantern` (cl_):** lồng sắt có xích, lửa thật, sắt mục thành tro; vết cắt cong cháy như bấc. **5 `sun` (cn_):** mặt trời bằng mảng than, quầng lửa mô phỏng, lặp không vết nối; một vết nứt lan rộng theo từng nhịp tim.
- Khựng hình (hit-stop) giữ sheet lại nhưng không giữ đồng hồ của các lớp: mặt trời ở nhịp 5 nằm ngay trong `cn_shade_5`, nếu tách ra thì đỡ đòn xong nó tắt mất một nhịp.
- **Âm thanh chiêu:** `python -I tools/audio/synth_azkarn_skills.py <ra> [clip] [wire <project>]`, hai file một clip (`azv_*`). Đừng nối lại `azkarn_cues.json` cho các chiêu. `lamps.py` cũ còn giữ vì màn ra sân dùng nó.
