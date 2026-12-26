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

## Skill effects and sounds, second round (Task 20.182, approved 2026-12-27, each skill at the first showing)
His fire is the dead who follow the lantern. `fx/dead.py` holds it: the palette `SOUL` (cold, in one family with the blue of the lantern in the owner's picture; a greyer one sank into the background), a flame eaten
into rags (`heat`), starved screaming faces (`FACES`), hands hooked over an edge (`HANDS`), `ghost` (one of them flying), `wound` (a claw mark). `grasp.py`, `imps.py` and `gate.py` import it after `soulfire.py`, so
everything they draw burns with it; `lamp.py`, `states.py` and `procession.py` keep the old fire. The demons, clips, hit times and numbers did not change.
- Demon Grasp: faces in the fire that runs over the floor, a pit with the hands of the dead round its lip instead of the magic circle, four souls wrung out when the hand shuts.
- Imp Rush: three torn marks, black inside, instead of the shiny ones. Hellgate: the dead climb out past the horns; the breath is a river of them that breaks on the hero.
- First faces were round and pale like cartoon ghosts: they must be gaunt, long in the jaw, without an outline, and end in threads.
- Draw: `<venv python> -I fx/grasp.py <out>`, the same with `imps.py` and `gate.py`, then `fx/pack.py <out>`.
- Sounds: `synth_warlock.py` (`dead`: a crowd dragged down and heard through a wall; `cold`, `flesh`); nearly nothing over 3 kHz. A cue leads its blow as before (crush 120 ms, claw 150, quake 100, breath 240).
