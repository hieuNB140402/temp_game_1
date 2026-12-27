# Veyrath – Sứ Giả Hắc Dực: hồ sơ đổi sang trận theo lượt

**Quyết định đợt 1 (chủ dự án, 2026-12-20):** Elite chương 1 màn 6 đến 10; giữ cỡ như ảnh trong trận (display 0.8271);
trạng thái theo cách A (gọn); bỏ luật không vòng tròn, được dùng vòng tròn và trăng khuyết (cả hiệu ứng có sẵn trong gói).
Đỡ / né từng nhát trong bảng dưới vẫn là đề xuất, chốt theo demo của từng chiêu.

Nguồn: `~/Downloads/Veyrath — Sứ Giả Hắc Dực/` (gói do chủ dự án gửi ngày 2026-12-20): ảnh gốc `source/demon_128.png`, 25 bộ phận
`parts_128x128/`, khung xương `atlas/demon_skeleton.json`, hồ sơ chiêu `atlas/veyrath_skills.json`, keyframe `atlas/veyrath_animations.json`,
15 tấm hiệu ứng `vfx/sheets/`. Hồ sơ viết cho trận nhiều mục tiêu, có kháng Hắc Ám, chính xác, năng lượng và thứ tự lượt; game này là 1 đấu 1,
theo lượt, mỗi nhát có cửa sổ đỡ và né. Mọi chỗ ghi **đề xuất** chờ chủ dự án chọn. Hệ số sát thương lấy từ hồ sơ làm điểm xuất phát;
số chốt sau khi chạy mô phỏng bằng bot và được duyệt.

## Kiểm tra ảnh (2026-12-20)

- Ảnh gốc là pixel art 128 x 128 thật (1 px = 1 ô), nền trong suốt, quay sang trái. `check_asset.py` trên bản phóng x16: 100% pixel đúng ô.
  (Dòng "faces: RIGHT" của công cụ là báo nhầm: hàng trên cùng là đôi cánh nằm bên phải.)
- 25 bộ phận ráp lại theo `draw_order` khớp ảnh gốc 0 px lệch. Phần bị che đã được vẽ bù (thân 486 px, đuôi 263, cánh 133 đến 207...).
- Cỡ: cao 105 ô kể cả cánh (Malvok 108), thân không tính cánh 93 ô (hàng 26 đến 118), đáy chân ở hàng 118 như Malvok.
  Độ tương phản gần Malvok (độ sáng p5 / p50 / p95: 20 / 35 / 112, Malvok 18 / 36 / 105). 3.576 màu.
- Ảnh trong trận: `build/demo/veyrath_co/so_sanh_co.png` (Veyrath đặt vào chỗ Malvok, cùng cỡ pixel, display 0.8271).
- Hiệu ứng: 7 trên 15 tấm có dạng tròn (tail_whip_slam, dark_wind_vortex, soul_chain lúc nổ, gem_shockwave, abyss_explosion,
  soul_bone_shield, tu_khi_mark), 3 tấm hình trăng khuyết (slash_arc_pink, slash_arc_dark, spectral_scythe). Dùng được ngay: claw_rake,
  eye_beam_twin, grave_spikes, x_slash_cross, wing_spike_barrage.
- Keyframe và GIF của gói chỉ dùng làm mẫu nhịp và tư thế. Rig trong game dựng lại bằng quy trình Malvok (cắt từ bộ phận, khung xương riêng,
  động tác viết trong công cụ của mình, quét lỗ hở từng động tác).

## Vai trò (đã chọn)

**Đổi (2026-12-20, sau khi port):** ngang hàng Malvok. Từ chương 1 màn 6 trở đi, nút Elite nào là Malvok hoặc Veyrath sẽ bốc ngẫu nhiên một trong hai (`enemyPool`); trong các chế độ Veyrath đứng cạnh Malvok. Đoạn dưới là lựa chọn ban đầu.

Elite ở các nút Elite chương 1 màn 6 đến 10 (hiện là Obsidian Arbalest; Arbalest vẫn ở nút thường). Malvok giữ chương 1 màn 1 đến 5.
Thẻ tên: "VEYRATH", phụ đề "Abyssal Reaper".

## Nội tại

- **Tử Khí (cốt lõi):** ấn trên hero, tối đa 5 tầng, mất sau 4 lượt của hero không nhận thêm tầng. Mỗi tầng: hero chịu thêm sát thương từ
  Veyrath (hồ sơ: giảm kháng 6% + tăng sát thương Hắc Ám 8%; game không có hệ nên gộp thành một số, đề xuất +8% mỗi tầng). Nhát 6 của
  Đêm Tàn Cánh Rách tiêu hết tầng, mỗi tầng +25% sát thương nhát đó. HUD: hàng ấn dưới chân hero như hàng Xuất Huyết.
- **Hút Hồn:** một số nhát hồi máu cho Veyrath theo phần sát thương gây ra (bảng dưới). Nhát bị đỡ hoặc né thì không hồi.
- **Lá Chắn Hồn Cốt:** sau Loạn Trảm Oan Hồn, Veyrath có lá chắn theo số nhát trúng (hồ sơ: 4% máu tối đa mỗi nhát), giữ 2 lượt của hắn.

## Trạng thái lên hero: hai cách

**Cách A, gọn (đã chọn):** giữ 6 trạng thái, gộp hoặc bỏ phần còn lại.

| Hồ sơ | Trong game |
|---|---|
| Chảy Máu | Xuất Huyết có sẵn (của Malvok). Nhát 3 Tử Trảo kích nổ: gây ngay phần sát thương còn lại. |
| Lao Đảo, Tê Liệt | Gộp thành Lao Đảo: hero mất 1 AP ở lượt kế. Bỏ yếu tố may rủi (45 đến 55%) của Tê Liệt: trong game đỡ và né, may rủi làm người chơi thấy bất công. |
| Phá Giáp, Xé Giáp | Phá Giáp: phòng thủ hero giảm 25% trong 2 lượt. Xé Giáp: nhát 5 Loạn Trảm bỏ qua 35% phòng thủ nếu hero có từ 2 Tử Khí. |
| Mù Mờ | Game không có độ chính xác. Đổi thành: ở lượt kế của Veyrath, dấu hiệu báo đòn mờ và trễ như Sương Mù chương 3. |
| Cấm Hồi Phục | Hồi máu của hero x0.15 trong 2 lượt (dùng hệ giảm hồi máu có sẵn của Rỉ Sét). |
| Suy Yếu | Sát thương của hero giảm 20% trong 2 lượt. |
| Ăn Mòn | Gộp vào Tử Khí (hai thứ cùng là "chịu thêm sát thương Hắc Ám"). |
| Sợ Hãi | Gộp: phòng thủ -20% như Phá Giáp, cộng mất 1 AP như Lao Đảo. |
| Xoá bùa lợi, rút ngắn bùa lợi | Giữ: xoá 1 bùa lợi đang có của hero (bùa từ chiêu của hero), hoặc rút 1 lượt của mọi bùa lợi. |
| Đẩy lùi lượt, đánh cả đội | Bỏ: 1 đấu 1 không có thứ tự lượt và không có đội. |

**Cách B, đủ:** làm đủ 12 trạng thái như hồ sơ, trừ phần không thể có (đẩy lùi lượt, đánh cả đội, độ chính xác đổi thành báo đòn mờ).
Nhiều mã hơn, hàng trạng thái dưới chân hero dài hơn, và nhiều số phải mô phỏng hơn.

## Bộ chiêu (7 chiêu, 27 nhát; đề xuất đỡ / né)

Nhịp: hồ sơ cho nhát đầu ở 0.36 đến 0.58 s và các nhát cách nhau 0.2 đến 0.4 s, quá nhanh cho cửa sổ đỡ của game. Giữ thứ tự và nhịp
tương đối, kéo dài khoảng 2 đến 2.5 lần (Malvok: nhát đầu 0.8 đến 1.6 s, các nhát cách nhau khoảng 1 s). Số chốt theo từng động tác khi làm.

| Chiêu | Nhát | Sát thương | Đỡ / né | Ghi chú |
|---|---|---|---|---|
| 1 Lưỡi Hái Đôi Hắc Khí (thường) | 1 Chém xéo xuống | 0.55x | đỡ, né | 1 Tử Khí |
| | 2 Móc ngược lên | 0.65x | đỡ, né | 1 Tử Khí. Cả 2 nhát trúng thì hồi chiêu của chiêu kế giảm 1 lượt. |
| 2 Tử Trảo & Vĩ Gai | 1 Quào vuốt | 0.45x | đỡ, né | Xuất Huyết |
| | 2 Quất đuôi ngang ngực | 0.5x | đỡ, né | Lao Đảo |
| | 3 Đập đuôi xuống đất | 0.7x | chỉ né | Kích nổ Xuất Huyết, Phá Giáp |
| 3 Vũ Dực Hắc Phong | 1 Gió cánh | 0.45x | chỉ né | Mù Mờ |
| | 2 Gió xoáy hút ngược | 0.5x | chỉ né | Mù Mờ. Lốc xoáy (dark_wind_vortex) và tro xương. |
| | 3 Bổ nhào lưỡi hái | 0.75x | đỡ, né | Xoá 1 bùa lợi |
| 4 Nhãn Hồn Phệ Mệnh | 1, 2 Tia mắt | 0.3x, 0.32x | đỡ, né | Nhát 1 Cấm Hồi Phục, nhát 2 Suy Yếu. Đỡ: lưỡi kiếm gạt tia. |
| | 3 Xích hồn | 0.38x | chỉ né | Né hoàn hảo thì xích trượt, nhát 4 bị huỷ. |
| | 4 Siết xích nổ | 0.65x | không né được nếu xích đã trói, chỉ đỡ | Hút Hồn 35% |
| 5 Loạn Trảm Oan Hồn | 1 Đâm gai | 0.3x | đỡ, né | Nhịp nhanh |
| | 2, 3, 4 Móc, xoay, tạt hông | 0.34x, 0.4x, 0.44x | đỡ, né | Hồ sơ có tỉ lệ chí mạng tăng dần; đề xuất bỏ, giữ sát thương tăng dần. |
| | 5 Nhảy bổ dọc | 0.72x | chỉ né | Xé Giáp. Sau chiêu: Lá Chắn Hồn Cốt theo số nhát trúng. |
| 6 Mưa Khí Mộ Địa | 1 Sương phủ sân | 0.35x | chỉ né | Ăn Mòn (cách A: thêm 1 Tử Khí) |
| | 2, 3 Gai mộ trồi lên | 0.4x, 0.42x | chỉ né | Nhát 2: 1 Tử Khí. Nhát 3: rút 1 lượt bùa lợi. |
| | 4 Lưỡi hái ảo ảnh quét ngang | 0.68x | đỡ, né | 1 Tử Khí |
| 7 Đêm Tàn Cánh Rách (Pha 2, dưới 50% máu) | 1 Ngọc đỏ bùng | 0.35x | chỉ né | Mỗi nhát Hút Hồn 15%. Xung kích ngọc (gem_shockwave). |
| | 2, 3 Chém chéo, chém chữ X | 0.45x mỗi nhát | đỡ, né | |
| | 4 Mưa gai cánh | 0.5x | đỡ, né | |
| | 5 Lao móc hất | 0.55x | đỡ, né | |
| | 6 Bổ đôi trời đen | 1.15x | chỉ né | Tiêu hết Tử Khí (+25% mỗi tầng), Sợ Hãi. Hero dưới 30% máu thì bỏ qua phòng thủ. |

## AI (đề xuất)

- Hồi chiêu tính theo lượt của Veyrath như hồ sơ: chiêu 1 không hồi, chiêu 2: 2, chiêu 3: 3, chiêu 4: 3, chiêu 5: 4, chiêu 6: 4, chiêu 7: 6.
- Đêm Tàn Cánh Rách mở ở Pha 2 và dùng ngay lượt đầu của Pha 2 (như Gầm của Malvok), sau đó theo hồi chiêu.
- Chọn chiêu theo trọng số như Malvok; ưu tiên Đêm Tàn khi hero có 4 đến 5 Tử Khí.

## Hiệu ứng

- Luật không vòng tròn đã bỏ (2026-12-20). Dùng 15 tấm của gói khi hợp mắt trong trận (gồm vòng xung kích, lốc xoáy, khiên hồn cốt,
  nổ cuối, ấn Tử Khí, trăng khuyết lưỡi hái); tấm nào nhỏ hoặc nhòe so với lưới 4 điểm của game thì vẽ lại bằng code cùng dáng.
- Màu từ hồ sơ: `#c84bff`, `#e04a8c`, `#9450d8`, `#d440ff`, `#ff4d9b`, `#b442e8`, `#ff245b`.

## Thứ tự làm (theo BAN_GIAO.md, từng thứ một, demo trong bản sao dự án)

1. Đợt 1 (bản này): kiểm ảnh, đặt vào trận, đổi hồ sơ sang trận theo lượt.
2. Đợt 2: dựng rig từ 25 bộ phận, khung xương riêng, đứng thở, quét lỗ hở. **Đứng thở đã duyệt (2026-12-20)**, demo
   `build/demo/veyrath_dung_tho/` (mới ở bản sao, chưa đưa vào game).
3. Đợt 3: trúng đòn, choáng, chết, rồi từng chiêu 1 đến 7, mỗi chiêu một demo có hiệu ứng, cơ chế và âm thanh tạm.
   **Trúng đòn đã duyệt (2026-12-20)**, demo `build/demo/veyrath_trung_don/` (bản sao).
   **Choáng đã duyệt (2026-12-20)**: stagger, stunned (lặp), hurt_stunned, recover; demo `build/demo/veyrath_choang/`. Cần mang
   cơ chế rig choáng (bản demo) sang game thật khi port (UnitActor rest_pose / set_staggered, CutoutRig "next", CombatMechHud).
   **Chết đã duyệt (2026-12-20)**: defeated 2.8 s (khuỵu, cắm hái, gục, tan thành bụi tím, mắt tím), demo
   `build/demo/veyrath_chet/`. Cần mang theo màu mắt và màu tro riêng cho rig (EnemyRigFx đọc `eye_colors`, `ash_colors`).
   **Chiêu 1 Lưỡi Hái Đôi Hắc Khí đã duyệt (2026-12-20, bản 2)**: 2 clip `atk_scythe_1` (trúng 0.64 s) và `atk_scythe_2` (trúng 0.36 s),
   trúng ở 950 và 1820 ms, tầm 240; khựng ở đỉnh có tia lóe tím, rung màn hình khi trúng, mũi hái cắm đất (đá vụn), vệt trăng khuyết
   của gói (px 4.2). Tử Khí chạy trong bản sao: mỗi nhát trúng +1, tối đa 5, +8% mỗi tầng (số tạm), hàng MIASMA dưới chân hero.
   Âm thanh tạm `tools/audio/veyrath_cues.json` + `synth_veyrath.py`. Demo `build/demo/veyrath_chieu1/` (bản 1 trong `ban1/`).
   Chiêu 2, 3, 4 làm song song bằng 3 agent con (`art_src/enemy_veyrath/AGENT_BRIEF.md`).
   **Chiêu 4 Nhãn Hồn Phệ Mệnh đã duyệt (2026-12-20, bản 1, agent)**: 4 clip `atk_souleye_1..4` + `atk_souleye_break`, trúng ở
   900 / 1590 / 2560 / 3560 ms, đứng tại chỗ (approach none). Cấm Hồi Phục x0.15 và Suy Yếu -20%, 2 lượt; xích trói thì nhát 4 chỉ đỡ;
   né hoàn hảo xích thì huỷ nhát 4; Hút Hồn 35%. Xích vẽ bằng code (tấm soul_chain quá ngắn). Mã trong bản sao `ag_s4/game`
   (VeyrathSoulEye*.gd, test_souleye.gd), clip `rig/tools/wip/skill4.py`, demo `build/demo/veyrath_chieu4/`. Tự đặt chưa hỏi: weight 20,
   intentIcon CURSE; chưa có hồi chiêu 3 lượt (EnemyMoves chưa hỗ trợ hồi chiêu).
   **Chiêu 3 Vũ Dực Hắc Phong đã duyệt (2026-12-20, bản 1, agent)**: 3 clip `atk_gale_1..3`, trúng ở 1000 / 2000 / 3160 ms;
   gió (đẩy 90) và lốc xoáy (kéo 70) chỉ né, gây Mù Mờ (status BLIND, lượt sau báo đòn x0.6 và mất màu, "BLINDED: LISTEN");
   bổ nhào (dash, tầm 240) đỡ và né, xé 1 bùa lợi (A Tu La > Hỏa Thân > khiên lửa > bùa chiêu). Mã trong bản sao `ag_s3/game`
   (VeyrathGale*.gd; móc vào CombatMech, HudCues, EnemyMoveDirector: approach / reach / push theo từng nhát), clip `wip/skill3.py`,
   demo `build/demo/veyrath_chieu3/`. Tự đặt chưa hỏi: weight 20, COMBO_3; chưa có hồi chiêu.
   Chiêu 2 Tử Trảo & Vĩ Gai bản 1 (agent): chủ dự án yêu cầu sửa 3 điểm: lùi ra (tầm khoảng 230, không đè hero), đuôi sáng và rõ
   hơn, Phá Giáp đổi thành hero chịu thêm sát thương +15% trong 2 lượt (số tạm). Bản 1 cất ở `build/demo/veyrath_chieu2/ban1/`.
   **Chiêu 2 Tử Trảo & Vĩ Gai đã duyệt (2026-12-20, bản 2, agent)**: 3 clip `atk_rend_1..3`, trúng ở 1000 / 1880 / 2950 ms, tầm 230;
   Xuất Huyết 0.14 x công 2 lượt (src rend), Lao Đảo -1 AP lượt sau, đập đuôi chỉ né: nổ Xuất Huyết + Phá Giáp (chịu thêm 15%
   sát thương 2 lượt). Viền sáng đuôi `EnemyRigRim.gd` (clip mang "rims"). Mã trong bản sao `ag_s2/game` (VeyrathRend*.gd), clip
   `wip/skill2.py`, demo `build/demo/veyrath_chieu2/`. Weight 22, COMBO_3, heavy; chưa có hồi chiêu 2 lượt.
   **Chiêu 5 Loạn Trảm Oan Hồn đã duyệt (2026-12-20, bản 1, agent)**: 5 clip `atk_frenzy_1..5`, trúng ở 800 / 1280 / 1860 / 2340 /
   3320 ms; Lá Chắn Hồn Cốt 4% máu tối đa mỗi nhát trúng, 2 lượt (101 ở nút elite 1-6: cần mô phỏng). **Xé Giáp đổi** (chủ dự án
   chọn): nhát 5 gây thêm 15% sát thương khi hero có từ 2 Tử Khí, thay cho bỏ qua 35% phòng thủ (chỉ +7%); sửa lúc port. Mã trong bản
   sao `ag_s5/game` (VeyrathFrenzy*.gd), clip `wip/skill5.py`, demo `build/demo/veyrath_chieu5/`. Lưu ý mô phỏng: 4 lần đỡ hoàn hảo
   gần đầy thanh Break (128/140) trước nhát 5. Weight 18, COMBO_3; chưa có hồi chiêu 4 lượt.
   **Chiêu 6 Mưa Khí Mộ Địa đã duyệt (2026-12-20, bản 1, agent)**: 4 clip `atk_grave_1..4`, trúng ở 1000 / 1920 / 2890 / 4150 ms,
   đứng tại chỗ bay lơ lửng; sương phủ sàn (shader `grave_mist.gdshader`, 2 SubViewport nhỏ: đo trên Pixel 3), gai mộ, lưỡi hái ảo
   (sheet tự sinh `tools/fx/veyrath_grave_sheets.py`); né kiểu riêng `graveDodge` hop / leap. Mã trong bản sao `ag_s6/game`
   (VeyrathGrave*.gd), clip `wip/skill6.py`, demo `build/demo/veyrath_chieu6/`. Weight 20, CURSE; chưa có hồi chiêu 4 lượt.
   **Chiêu 7 Đêm Tàn Cánh Rách đã duyệt (2026-12-20, bản 1, agent)**: 6 clip `atk_nightfall_1..6`, trúng ở 1350 / 2120 / 2850 /
   3700 / 4550 / 5660 ms; `"opener": 2, "phase": 2` (mở Pha 2 như Gầm của Malvok, chưa có hồi chiêu nên chỉ dùng lúc mở); trời tối
   0.4; Hút Hồn 15% mỗi nhát; nhát 6 ăn hết Tử Khí (+25% mỗi ấn, thay cho +8% của ấn), Sợ Hãi (chịu thêm 15% 2 lượt, -1 AP), hero
   dưới 30% máu thì bỏ qua phòng thủ. Trúng hết: hero mất 258/450 (cần mô phỏng). Mã trong bản sao `ag_s7/game`
   (VeyrathNightfall*.gd), clip `wip/skill7.py`, demo `build/demo/veyrath_chieu7/`. HEAVY.
4. **Đã gộp (2026-12-20)** 7 chiêu vào một bản sao chung (sao lưu `build/demo/veyrath_integ/`, xem README ở đó): test, validator,
   bot và chụp lại từng chiêu đều ổn. Còn lại (bản cũ của mục này):
   gộp 7 chiêu vào một bản sao chung (3 chiều với `$S/veyrath_base`), gộp cơ chế trùng (hút hồn 4 và 7; xé bùa 3 và rút lượt
   bùa 6; approach / reach / push theo nhát 3 và 7; ignoreDefRatio 5 và 7; Phá Giáp 2 và Sợ Hãi 7), sửa Xé Giáp thành +15%, thêm
   hồi chiêu cho AI, sửa validate_data (deathMiasma, sự kiện âm thanh mới), mô phỏng số và trình chủ dự án, rồi mới port.
4. Đợt 4: mô phỏng máu, sát thương, nội tại. Đợt 5: đưa vào game thật, test, bot, Pixel 3.

## Làm lại từng mục (duyệt 2026-12-23, Task 20.21)

Đứng thở giữ nguyên. Dựng: `python -I rig/tools/build_veyrath.py source <out>` (không cần `VEYRATH_EXTRA`; `wip/` và `veyrath_moves.py` là bản cũ). `veyrath_solve.py` giải dáng từng khung, `veyrath_states.py` các trạng thái, `veyrath_attacks.py` bảy chiêu,
`veyrath_fly.py` cú lướt bằng một nhịp cánh, `veyrath_tail.py` đuôi liền một dải (không gai), `veyrath_hand.py` bàn tay vuốt, `veyrath_clean.py` vá khớp.
Hiệu ứng (`fx/`): `states`, `ground` và `trail` (chiêu 1 và vệt hái chung), `rend` (2), `gale` (3), `soul` (4), `frenzy` (5), `grave` (6), `night` (7). Vẽ xong phải chạy `pack.py <thư mục vfx>`: 518 MB khi mở còn 38 MB.
Hắn là boss nên được vẽ to hơn 1,16 lần. Gu của chủ dự án cho hắn: khói đen, viền tím sẫm, sọ gào, tay người chết, hồng chỉ là điểm nhấn; từ chiêu 6 dùng điểm ảnh cỡ hero (4,96), 3 đến 4 tông phẳng. Demo `build/demo/enemy_review/veyrath/`.

## Đêm Tàn Cánh Rách, không còn mặt trời đen (duyệt 2026-12-25, Task 20.138)

Veyrath không gây ra Nhật Thực (`docs/story/canon.md`), nên chiêu này không vẽ mặt trời hay nhật thực nữa. Màn đêm là **chính đôi cánh gốc của hắn** lớn lên 2,6 lần và ngả tím, linh hồn hắn đã nuốt nhìn ra từ các lỗ rách; xong chiêu cánh thu về đôi cánh cũ.
- Hình: `python -I fx/great.py <thư mục rig> <thư mục rig>` phóng to ba tấm cánh của rig (nửa trái màu tím, nửa phải màu gốc) thành `great_<tấm>.png`. Đổi tấm cánh của rig thì chạy lại.
- Trong trận: `VeyrathWings.gd` vẽ chúng bằng chính khớp của rig, nên cánh to đập đúng theo clip; cánh thường ẩn trong lúc đó. `"skyWings": true` ở chiêu bật nó.
- `night.py`: `night_knot` (khối linh hồn viên ngọc ném, thay mặt trời nhỏ), `night_souls` (nhát cuối linh hồn văng ra), `night_burst` (linh hồn bắn tứ phía).
- Chủ dự án không nhận: đôi cánh vẽ mới, dù chi tiết ("muốn đôi cánh gốc được phóng to"); và hai đôi cánh cùng lúc. Demo ở `build/demo/veyrath_story/`.

## Ra sân, sửa nhịp (Task 20.194, 2026-12-27): 3,6 giây
Thay phần đáp và gầm của mục dưới, bố cục giữ nguyên. Chủ dự án: đáp nhanh và lực hơn, chờ một chút mới gầm.
- Bật cao thêm một chút (1,47), cắm xuống trong 0,07 s, chạm đất ở 1,56 như cũ; sụp sâu, ngẩng nhìn hero, thở một nhịp, gầm ở 2,38. `WAIT = 0.5` trong `veyrath_enter.py` là độ dài nhịp chờ: đổi nó thì phải đổi `t` của `hunt_roar_*` (gầm trừ 0,02) và `delayMs` của `veyrath_enter_roar` (gầm trừ 250 ms).
- `hunt_land_*` vẽ lại: phiến đá cao hơn, vết nứt dài nằm tới lúc gầm. Tiếng đáp riêng `enter_land.wav`: `synth_veyrath_enter.py <thư mục> land` (chạm ở 0,15 s trong file).

## Ra sân (Task 20.149, 2026-12-25): Săn mồi trên không, 3,1 giây
Một linh hồn chạy ngang trời; hắn bổ nhào từ góc phải (0,26 s), đớp gọn (0,56), lượn một vòng, rơi xuống (1,56), lấy hơi rồi gầm (1,88, khoảng 0,8 s), sóng khói rách có gai tỏa ra mọi phía.
- `rig/tools/veyrath_enter.py` (mọi mốc giờ, đường bay), `fx/hunt.py` (sheet `hunt_*`), `tools/audio/synth_veyrath_enter.py` (`enter_roar.wav`).
- Chủ dự án không nhận: kén cánh đứng yên ("có cánh" thì phải bay lượn); hơi gầm chỉ hướng về phía trước. Tiếng gầm phải vang, ma mị, đáng sợ.
- Vòng sóng trơn trông như cái vành: phải rách và có gai.

## Bớt bóng, bảy chiêu bằng khói đen và người chết (duyệt 2026-12-27, Task 20.184)
**Phần này thay các hiệu ứng và âm thanh chiêu ghi ở trên; động tác, nhịp đánh, chỉ số và tên giữ nguyên.** Các script cũ (`ground trail rend gale soul frenzy grave night states`) chỉ còn giữ làm tư liệu, trừ `pit_*`, `chain_parts`, `rend_claw` và `hunt_*` vẫn dùng.
- **Bớt bóng:** `rig/tools/veyrath_matte.py`, `LEVEL = 1` (mức nhẹ, chủ dự án chọn trong ba mức). Sau khi dựng lại rig: `fx/great.py`, chân dung THƯ KHỐ (`tools/rig/archive_portraits.gd`, `art_src/ui_archive/make_portraits.py`), rồi `art_src/ui_modes/home_posters.py` và `posters.py`.
- **Chất chung:** `fx/shroud.py` (`Air`: khói bằng mô phỏng chất lưu nhỏ; `face`: sọ gào; `arm`: tay xương có khớp), `fx/solid.py` (khối đặc: quan tài, bia mộ, tử thần). 60 khung một giây, ô 4,96.
- **Script theo chiêu:** 1 `reaper` (sh_, rp_), 2 `talon` (rc_), 3 `blackwind` (bw_), 4 `souleye` (se_), 5 `wronged` và `coffin` (vf_), 6 `graveyard`, `tomb`, `death` (gy_), 7 `nightwing` (ne_). Chạy: `python -I fx/<script>.py <thư mục rig> <ra> [tên sheet]`, rồi `pack.py`, rồi `wire_shroud.py` (cách dùng ở đầu file).
- **Âm thanh:** `tools/audio/synth_veyrath_skills.py`, mỗi clip một file `vn_*`. Đừng nối lại `veyrath_cues.json`: nó mang tiếng chiêu cũ về.
- **Chủ dự án không nhận:** tay xương vẽ sơ sài; nhiều tay che hero; hồn hero dang hai tay (phải cụp vào thân); cái sọ khổng lồ ở chiêu 5, cả khi vẽ kỹ (đổi thành quan tài sắt).
