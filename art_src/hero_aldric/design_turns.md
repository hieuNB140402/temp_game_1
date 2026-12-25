# Aldric Veyr, Bức Tường Nhật Thực (The Eclipse Bastion): hồ sơ theo lượt

Nhân vật người chơi thứ hai. Bộ dữ liệu của chủ: `~/Downloads/aldric_veyr_eclipse_bastion_godot4_pack/dark-knight-rig/` (chép vào
`source/`: 22 bộ phận, atlas, `godot/aldric_veyr_rig.json` có khung xương 21 xương, 19 clip và khối `combat`, `godot/..._vfx_events.json`,
hồ sơ thiết kế `docs/aldric_veyr_b_c_t_ng_nh_t_th_c.md`, 38 GIF). Không chép và không chạy `scripts/*.py`, `godot/*.gd`, `*.tscn`.
Hồ sơ thiết kế là nguồn: lối chơi, 6 trạng thái, 5 hành động cơ bản, đánh thường, 12 kỹ năng 4 nhánh, tuyệt kỹ, 3 bộ build.

## Quyết định của chủ (2026-12-20)

- Mở khóa: miễn phí tạm thời (unlockType FREE); giá tính sau. Hàng chọn nhân vật ở tab Hero hiện lại khi có 2 hero.
- Cơ chế theo hồ sơ, NL = AP của game (tối đa 9; đánh thường +1, đỡ +1). 6 trạng thái đúng hồ sơ: Giảm giáp (+20% sát thương nhận),
  Chảy máu (theo lượt, tối đa 5 tầng), Yếu ớt (-25% sát thương địch), Giáp ảo (% máu tối đa), Tăng công (+20..30% ATK), Phản đòn
  (trúng đòn hoặc đỡ: chém trả 70% ATK + 12 Break). Tuyệt kỹ Phán Quyết Thành Lũy = đòn Execution khi địch bị Break. Số lấy từ hồ sơ,
  mô phỏng sau.
- Cây kỹ năng 4 nhánh x 3 như samurai (mở bằng Hell Ember + Gold, giá như samurai), chọn 6 ô; 3 bộ build của hồ sơ làm gợi ý.
- Duyệt tuần tự, không dùng agent: đợt 1 nền (rig, đứng thở, trúng đòn, né, đỡ, ngã, đánh thường, hàng chọn nhân vật), rồi từng kỹ
  năng một.
- Cỡ: lưới 64 như samurai, x1.5 (G 6, scale 0.8271: 4.96 pt một ô).

## Đợt 1 (duyệt 2026-12-20)

Rig `rig/tools/build_aldric.py` + `aldric_anims.py` (+ `aldric_pose.py`, `floor_check.py`): 21 xương của gói, 23 phần (hông và khiên là
khớp trống; khiên có 3 mặt là 3 phần con, mỗi lúc hiện một bằng scale 1/0; kiếm là phần "blade"), rest ghép lệch 101 px so với ảnh gốc
(chỉ viền chỗ ghép: gói đã vẽ bù phần khuất). Clip gói (12 khung/giây, khung không có khóa = về rest) đặt lên nhịp game, lấy mẫu 4 lần
mỗi khung; thân được nâng khi bàn chân xuyên sàn, kiếm xoay ít nhất ở cổ tay khi mũi xuyên sàn (lúc ngã cho cắm 2 ô).
- idle 2.0 s; telegraph 0.34 s (rút kiếm ra sau, vung qua đầu, bổ xuống tới nhát chém đúng lúc game tính trúng, 340 ms); strike 0.58 s
  (theo đà, lùi về, cắt cứng từ telegraph); hurt 0.46 s; parry_dodge 0.5 s (trượt lùi, bằng 1/3 của gói); parry 0.62 s (khiên chính
  diện ở 0.08 s); counter 0.78 s (từ khiên đỡ sang kiếm giơ, nhát chém 0.26 s); defeated 1.7 s.
- Cú vung của gói nhảy từ sau vai sang phía trước trong 1 khung: tay đi vòng qua đầu (`LONG_WAY`), không lướt dưới đất.
- Mã game: `RigZ.gd` (thứ tự vẽ theo thời gian "zt" cho tay trái khi giơ khiên; "hidden" giữ 2 mặt khiên kia ẩn), 1 dòng trong
  `CutoutRig.evaluate`; `HeroShowcase` đọc `showcaseScale` (Aldric 0.82: cao hơn samurai, khỏi mất đầu trên thẻ).
- Vệt chém bạc của đánh thường: `fx/make_slash.py` (trăng khuyết thép trắng bạc, 3 khung), lớp `vfx_aldric_basic` trong karma_fx.json.
- Chỉ số tạm (chủ giữ): 520 máu, 48 công, 30 thủ, chí mạng 12% x1.6, đỡ 140 ms, né 185 ms; đánh thường 1.0x, 8 Break, +1 AP; phản kích
  khi đỡ trọn đòn 2.05x, 52 Break (như samurai); Execution tạm 3.2x cho tới khi làm Phán Quyết Thành Lũy.
Demo: `build/demo/aldric_dot1/`.

## Kế hoạch cơ chế (2026-12-20, đang làm)

`scenes/battle/BastionCombat.gd`, tạo khi hero có `mechanic: "bastion"`, do `CombatMech` giữ (`fsm.mech.hero`), không đụng `fsm.karma`
(của samurai). Dữ liệu từng kỹ năng ở khối `"bastion"` trong skills.json.
- Debuff lên địch (đếm lượt ở đầu lượt địch): ARMOR_BREAK (địch nhận +20%), BLEED (dùng status BLEED chung: damagePerTurn, tối đa 5
  tầng), WEAK (địch gây -25%).
- Buff lên Aldric (đếm ở đầu lượt hero): SHIELD (lớp máu chặn đòn, % máu tối đa), ATK_UP (+20..30%), COUNTER (bị trúng hoặc đỡ: chém trả
  ngay 70% ATK + 12 Break, có tia lửa và chữ).
- Móc: `mech.boost` (nhân sát thương: Giảm giáp, Tăng công, điều kiện của kỹ năng), một dòng `mech.after_skill` trong PlayerActionResolver
  (gây trạng thái, hoàn AP), `mech.incoming` gộp vào dòng karma.modify_incoming của BattleFSM (Yếu ớt, Giáp ảo), `mech.on_defense`
  (Phản đòn), đầu lượt (đếm lượt).
- HUD: hàng trạng thái dưới địch và dưới hero (`BastionHud.gd`), chữ báo khi gây/nổ.
- Test `tests/test_aldric.gd`.

## Cơ chế và kỹ năng 1 (duyệt 2026-12-20)

- `BastionCombat.gd` (fsm.mech.hero) + `BastionHud.gd` (hàng dưới địch: ARMOR BREAK n | BLEED xn | WEAK n; dưới Aldric qua HeroRows
  "bastion": SHIELD | ATK +p% n | COUNTER n; chữ báo) đã làm đủ 6 trạng thái; số trong heroes.json mechanicConfig (armorBreakTaken 0.2,
  weakDealt 0.25, counterMult 0.7, counterBreak 12, bleedMax 5, bleedPctAtk 0.08 tạm, bleedTurns 3). Móc: CombatMech (on_enemy, boost,
  on_defense, on_player_turn, on_turn_end, after_skill, incoming), 1 dòng PlayerActionResolver, dòng incoming của BattleFSM (vẫn 293).
- Kỹ năng 1 Lưỡi Cắt Rách Giáp `sk_aldric_rend`: 1 AP, 0.95x, 10 Break, motion lunge (impact 440, coil 160, stopPx 230), clip
  `skill_rend` (gói skill_01: kiếm kéo thấp qua lúc gồng và lao, hất chéo lên đúng lúc trúng), "bastion": {"armorBreak": 2}. Hiệu ứng
  (`fx/make_fx.py`): slash_rend (trăng khuyết hất lên viền vàng), sparks_fan, chips_iron, icon_armor (khiên nứt), lớp vfx_aldric_rend.
  Trong trận: kỹ năng 41, đánh thường có Giảm giáp 51, hết thì 43. Âm thanh: tiếng mặc định (làm sau). Demo `build/demo/aldric_skill01/`.
- Tạm: heroes.json skillIds = các kỹ năng đã làm (cây 4 nhánh làm khi đủ kỹ năng).
- Kỹ năng 2 Mũi Kiếm Xẻ Thịt `sk_aldric_pierce` (duyệt 2026-12-20): 2 AP, 0.65x x 2 nhát, 12 Break, lunge (impact 440, finish 420, stopPx
  260), clip `skill_pierce` (đâm 0.44 s, rạch kéo ngược 0.74 s), "bastion": {"bleed": 2, "bleedIfArmorBreak": 1}; hiệu ứng thrust_cone,
  sparks_fan, tear_blood. Chảy máu 8% ATK mỗi tầng mỗi lượt địch (chủ giữ tạm), 3 lượt, tối đa 5. Một số sát thương cho cả hai nhát (như
  samurai). Trong trận: 56 (67 khi Giảm giáp, thêm 3 tầng), Chảy máu -8 (2 tầng) / -20 (5 tầng). Demo `build/demo/aldric_skill02/`.
- Kỹ năng 3 Đập Cạnh Khiên Đè Thế `sk_aldric_shieldslam` (duyệt 2026-12-20): 3 AP, 0.75x x 2, 20 Break, lunge (stopPx 280), clip
  `skill_shieldslam` (húc khiên 0.44 s, kiếm vòng qua đầu giáng xuống 0.74 s, LONG_WAY), "bastion": {"weak": 2, "refreshBleed": true,
  "breakIfBleed": 10}; hiệu ứng ring_flat, sparks_fan, x_impact, ground_crack, chips_iron; chữ "WEAK -n" khi Yếu ớt cắt đòn địch. Trong
  trận: 64; đòn địch khi Yếu ớt 17 -> 13, 29 -> 22. Nhánh 1 xong. Demo `build/demo/aldric_skill03/`.
- Rig: `_refine` thêm khóa giữa ở chỗ cú vung nhanh làm kiếm xuyên sàn (rig.json ~1 MB với 11 clip).
- Kỹ năng 4 Húc Thuẫn Đoạt Nhịp `sk_aldric_ram` (duyệt 2026-12-20): 1 AP, 0.8x, 24 Break, lunge (coil 200, stopPx 270, dashGhost xám),
  clip `skill_ram`, "bastion": {"apOnHit": 1, "apIfDebuffed": 2}; hiệu ứng ring_flat (px 8: vòng lớn), 2 sparks_fan, ground_crack,
  chips_iron; chữ "+n AP". Trong trận: 34 và +1 AP; khi Giảm giáp 41 và +2 AP. Demo `build/demo/aldric_skill04/`.
- Kỹ năng 5 Liên Kích Cán & Mũi `sk_aldric_combo` (duyệt 2026-12-20): 3 AP, 0.5833x x 3, 34 Break, lunge (finish 650, stopPx 300), clip
  `skill_combo` (đốc kiếm 0.44 s, mép khiên 0.66 s, đâm 0.9 s), "bastion": {"breakIfWeak": 12, "apIfWeak": 1}; hiệu ứng ring_flat nhỏ,
  sparks_fan, slash_basic nhỏ, thrust_cone lớn, ring_flat sau vai, x_impact, ground_crack. Trong trận 75. Demo `build/demo/aldric_skill05/`
  (bản sao lưu mã đầy đủ đến kỹ năng 5 ở đó). Kịch bản chụp có "AP9:" (nạp đầy AP trước đòn, chỉ cho demo).
- Kỹ năng 6 Chấn Địa Phá Sơn `sk_aldric_quake` (duyệt 2026-12-20): 4 AP, 1.05x x 2, 48 Break, lunge (finish 620, stopPx 300), clip
  `skill_quake` (dộng khiên 0.44 s, bổ dọc qua đầu 0.82 s, LONG_WAY), "bastion": {"breakPctIfDebuffs": [2, 0.25], "apOnBreak": 1}; hiệu
  ứng stone_chunks, ring_flat nằm, ground_crack, slash_vertical, crack_star, sparks_fan + nhịp màn hình (FxLayers mới nhận lớp "flash",
  "shake", "hitStop"). Trong trận: 90; lần sau (Giảm giáp + Chảy máu) 130, Break +25%, vỡ Break, +1 AP. Nhánh 2 xong.
  Demo `build/demo/aldric_skill06/` (kịch bản chụp: tham số máu địch cho demo).
- Kỹ năng 7 Lập Trận Thành Lũy `sk_aldric_bulwark` (duyệt 2026-12-20): 2 AP, 0.6x, 12 Break, lunge (finish 560, stopPx 250), clip
  `skill_bulwark` (đẩy khiên 0.44 s, ghim khiên 0.7 s), "bastion": {"shieldPct": 0.3, "shieldTurns": 2, "shieldPctIfParried": 0.15,
  "atkUp": [0.2, 1]}; Giáp ảo giờ có hạn (shield_turns, hết theo lượt địch) và cờ parried_last; hiệu ứng ring_flat, sparks_fan, vòng bụi
  thấp, glint_cross. Trong trận: Giáp ảo 234 sau một lần đỡ, chặn đòn 29, đánh thường 51. Demo `build/demo/aldric_skill07/`.
- Kỹ năng 8 Giáp Sắt Phản Đòn `sk_aldric_ironwall` (duyệt 2026-12-20): 3 AP, 0.9x, 16 Break, lunge (finish 500, stopPx 270), clip
  `skill_ironwall`, "bastion": {"counter": 2, "shieldPct": 0.15, "shieldTurns": 2}; Phản đòn tính theo lượt địch (counter_turns = n);
  mỗi lần chém trả: vệt slash_basic nhỏ trên địch + chữ "COUNTER -n" lệch sang phải. Trong trận: 3 lần chém trả 30 (trúng, đỡ, lượt sau
  trúng), rồi hết. Demo `build/demo/aldric_skill08/`.
- Kỹ năng 9 Khí Thế Chiến Trường `sk_aldric_warcry` (duyệt 2026-12-20): 4 AP, 0.9x x 2, 26 Break, lunge (coil 300: gõ kiếm lên khiên tại
  chỗ, finish 520, stopPx 290), clip `skill_warcry` (gõ 0.2 s, húc 0.44 s, bổ chéo qua đầu 0.7 s, LONG_WAY), "bastion": {"atkUp": [0.3, 2],
  "apPerDefBuff": 2, "weakIfShield": 1}; hiệu ứng glint_cross, sparks_fan, ring_flat lớn, slash_heavy (mới), vòng bụi. Tăng công giờ đếm
  lượt của Aldric sau lượt dùng (atk_fresh); hàng trạng thái của Aldric thấp hơn hàng của địch 40 px. Nhánh 3 xong.
  Demo `build/demo/aldric_skill09/`.
- Kỹ năng 10 Song Trảm Đổ Sập `sk_aldric_collapse` (duyệt 2026-12-20): 6 AP, 1.6x x 2, 40 Break, lunge (finish 740, stopPx 320), clip
  `skill_collapse` (khiên búa 0.44 s, bổ sập qua đầu 0.84 s, LONG_WAY), "bastion": {"dmgIfArmorBreak": 0.35, "detonateBleed": 1}; hiệu ứng:
  nền tối 20% (FxLayers lớp "dim" mới: tấm tối sau BattleAtmosphere, dưới nhân vật, như ExecutionVfx), 2 ring_flat, sparks_fan,
  slash_heavy px 7, 2 khung chớp trắng/đen, stone_chunks, crack_star. Demo `build/demo/aldric_skill10/`.
- Kỹ năng 11 Phá Thiết Tam Liên `sk_aldric_triple` (duyệt 2026-12-20): 7 AP, 1.3x x 3, 55 Break, lunge (finish 960, stopPx 340, dashGhost
  xám đen), clip `skill_triple` (đâm 0.44 s, móc khiên 0.7 s, bổ ghim sàn qua đầu 1.06 s, LONG_WAY), "bastion": {"atkUpMult": 1.5,
  "shieldToDamage": 0.15}; nền tối 30%, thrust_cone px 9, slash_vertical ngược (cột khí) và px 9, 2 chớp, 2 ring_flat nằm, stone_chunks,
  crack_star. Trong trận: 167; lần sau 217 + 23 (Giáp ảo 156). Demo `build/demo/aldric_skill11/`.
- Kỹ năng 12 Vong Binh Thiết Trảm (tên cũ: Thiên Tru Thiết Trảm) `sk_aldric_heaven` (duyệt 2026-12-20): 9 AP, 1.8667x x 3, 75 Break, lunge (finish 1000, stopPx 340,
  dashGhost), clip `skill_judgment` (khiên 0.44 s, hất 0.68 s, nhảy bổ 1.06 s; khung 0.92 s của gói thay bằng điểm giữa cú bổ qua đầu:
  OVERRIDE), "bastion": {"ignoreDefIfArmorBreak": 0.2, "dmgIfBleed": 0.19 (40% của nhát 3), "breakIfWeak": 20, "dmgIfAtkUp": 0.2}; nền tối
  50%, 3 vòng sóng, 3 chớp. Hàng trạng thái dưới địch giữ trong màn hình. Trong trận: 240; đủ 3 debuff 420. 12 kỹ năng xong.
  Demo `build/demo/aldric_skill12/`.
- Tuyệt kỹ Phán Quyết Thành Lũy `sk_aldric_execute` (duyệt 2026-12-20, bản 4): EXECUTE khi địch bị Break, 0 AP, 1.7x x 4 (680% theo hồ sơ,
  chủ nhân chọn giữ), bỏ qua 30% thủ, motion mới "assault" (SkillMotion: lao tới lúc 0.55 s, đứng đánh 4 nhát, về sau 1.85 s), clip
  `skill_ultimate` (theo gói tới cú hất 1.48 s; nhát 4 do chủ nhân đổi: nhảy nâng kiếm mũi chúc xuống rồi cắm thẳng đứng vào đá lúc
  1.9 s, `_plunge` IK hai khúc), "bastion": {"dmgPerDebuff": [0.15, 0.45], "armorBreak": 2 (lượt mất của địch bị choáng ăn 1),
  "shieldPct": 0.15, "shieldTurns": 2}. Hiệu ứng: nền tối 65%, mặt trời đen (eclipse_sun), smear_flat, thanh kiếm khổng lồ
  `giant_sword` lấy từ `source/parts/sword_vertical.png` (lật mũi xuống, 2 x 2, px 8.5, hào quang 1 px, rơi 0.16 s, cắm sau lưng địch:
  FxLayers "behind": "enemy", ctx "enemy_node"). Chân dung thẻ máu `rig/portrait.png`. Demo `build/demo/aldric_ultimate/` (ban1..3 cũ).

## Cây kỹ năng (duyệt 2026-12-20)

`data/skill_tree.json` "hero_aldric_veyr": 4 nhánh theo hồ sơ (PHAGIAP Mở Thế & Phá Giáp, DOATNHIP Tích Năng & Phá Choáng, THANHLUY Thủ
Thế & Phản Kích, KETLIEU Kết Liễu Trọng Lực), 3 bậc mỗi nhánh, mở từ trên xuống; Lưỡi Cắt Rách Giáp miễn phí; giá = cách tính của samurai,
3 Hell Ember + 110 Gold mỗi AP (tổng 132 + 4840). `SkillTreePopup` tự thu hẹp cột (và chữ 19) khi có 4 nhánh; cây samurai không đổi.
Ảnh `build/demo/aldric_tree/cay_ky_nang.png`.

## Vòng 3 (duyệt 2026-12-23 và 24, PLAN Task 20.37): thay toàn bộ động tác và hiệu ứng ở trên

Giữ hình 64 x 64. Demo `build/demo/aldric_v3/` (`00_` đến `20b_` là hình, `21d_` đến `36_` là tiếng; số lớn nhất của mỗi mục là bản duyệt).

| Script trong `fx/` | Vẽ gì |
|---|---|
| `states3.py`, `cuts3.py` | trạng thái, đòn thường, phản đòn, các vệt chém và cú trúng, dãy núi của Quake (vệt lấy từ `tip(t)` của module động tác; `tips.json`) |
| `castle.py` | thành trì của Raise the Bulwark |
| `phalanx.py` | tường khiên và giáo của Ironwall Counter |
| `men.py` rồi `host.py` | đoàn hiệp sĩ của Battlefield Warcry: `men.py <thư mục rig>` chụp hình Aldric thành `men.npz` |
| `ruin.py`, `forge.py`, `sky.py` | lâu đài đổ (Twin Collapse); lò rèn, đe, búa (Triple Ironbreaker); kiếm của người đã ngã và đại kiếm (Iron Judgment of the Fallen) |
| `giant.py` rồi `bastion.py` | tuyệt kỹ: `giant.py <thư mục rig>` phóng Aldric to gấp ba thành `giant.npz`; chạy lại nếu dáng `skill_judgment` đổi |

Mỗi script: `python -I <script>.py <assets/sprites/vfx/hero_aldric> <tên...>`. Vẽ xong thì chạy `python -I art_src/enemy_veyrath/fx/pack.py <assets/sprites/vfx/hero_aldric>` (cắt viền trống, một byte mỗi điểm ảnh; hình không đổi, 349 MB còn 51 MB khi mở).
`make_fx.py` và `smooth.py` là của vòng trước, chỉ còn vài tấm dùng.

## Vòng cốt truyện (duyệt 2026-12-25, PLAN Task 20.139): không có phép thuật, chỉ có quân đoàn đã ngã

Demo `build/demo/aldric_story/` (số lớn nhất của mỗi chiêu là bản duyệt; bản cũ trong `backup_old_aldric.tgz`). Dấu hiệu chung: tro tím rời giáp, lắng từng khối thành tường và người, rồi vỡ thành tro bay về giáp. Không ánh vàng, không trời, không mặt trời.

- `ash.py`: `RAMP` (sáu tông tro), `Body` (một hình và lúc từng khối của nó đến, đi), `still` (lính là hình của chính Aldric chìm trong tro; `kind` = dáng tay không trong `unarmed.npz`: guard, kneel, lift, haul), `fly` (hạt tro), `pool` (tro bò trên nền), `run`.
- `men.py <thư mục rig>` giờ ghi cả `men.npz` (khung cao hơn, kiếm giơ không bị cắt) và `unarmed.npz`.
- `sky.py`: `blades` (kiếm mọc lên như bia mộ, lính cúi nắm chuôi), `heaven_sword`. `bastion.py`: `ash_snow`, `bastion` (thành, người trèo chồng lên nhau rồi thành khổng lồ; `CROWD` là người trong thân), `bastion_near`, `verdict_fall`. `greatsword.py`: kiếm của khổng lồ, vẽ từng điểm theo trục của nó nên góc nào cũng sạch.
- Vẽ xong: `python -I art_src/hero_althea/fx/few.py <vfx/hero_aldric> <tên...>` (256 màu), rồi `pack.py`.
- Tranh kỹ năng: `calm_spec.py` có thêm `back` (làm dịu mọi thứ không phải hero; cần phim SOLO=1) và `own` (bỏ hạt rời).

## Màn ra sân (duyệt 2026-12-25, PLAN Task 20.141)

Demo `build/demo/entrance/aldric/` (v3 là bản duyệt). Clip `enter`, 2,12 giây: tro lắng thành hàng lính khiên, hai người giữa tách ra, ông bước hai bước nặng, cả hàng dộng khiên cùng lúc với ông rồi vỡ thành tro bay về giáp.

- `rig/tools/aldric_enter.py`: động tác, đường đi (`X`, `Y`), `march` cho vải; các mốc `OPEN, STEP1, STEP2, POUND, DUR`. Đổi mốc thì vẽ lại `muster.py` và sửa `t` của lớp `state_hero_aldric_veyr_enter`, `delayMs` của tiếng.
- `fx/muster.py`: `muster` (mọi người đứng sau ông), `muster_gate` (hai người che trước ông tới `PASS`). Vẽ xong chạy `few.py` rồi `pack.py` như trên.
- Gu: tay cầm kiếm không bao giờ xoay vòng; không giơ kiếm chào, kiếm thấp bên hông suốt.
