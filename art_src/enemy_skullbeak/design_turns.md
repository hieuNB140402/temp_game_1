# Skullbeak (Quạ Mỏ Sọ): hồ sơ theo lượt

Dữ liệu của chủ dự án: `~/Downloads/quai_vat_chim/` (chép vào `source/`): hai hình liền khối (mặt trước 2048 px, mặt sau 1408 px đã bị xoá
đầu) và `mota.md` (mô tả 2 chiêu). Không có bộ phận, khung xương hay clip sẵn.

## Quyết định của chủ dự án (2026-12-23)

- Tên Skullbeak, tiếng Việt "Quạ Mỏ Sọ". Quái thường hạng B, chia đều chỗ với 3 quái thường kia ở mọi nút thường, Trial, Abyss, Treasure.
- Chỉ số đã duyệt sau mô phỏng: 250 máu, 36 công, 10 thủ, Break 130 (lúc đầu tạm như Kobold Mage).
- Feather Fan (Quạt Lông Vũ): 2 đòn 0.6 + 0.8, cả 2 đỡ và né được.
- Skyfall Dive (Lao Từ Trời): 3 đòn 0.6 + 0.6 + 1.0, cả 3 đỡ và né được (chủ dự án chọn cho đỡ cả cú lao).
- Duyệt 4 lần, lần nào cũng ngay vòng đầu: rig và đứng thở; trúng đòn, choáng, gục; chiêu 1; chiêu 2.

## Làm lại động tác và hiệu ứng (2026-12-24, Task 20.56)

- Chất liệu: lông đen, khói và máu sẫm; không đốm sáng, không sao đỏ. Giữ dáng đứng thở, số đòn, nhịp chạm, sát thương; mọi đòn vẫn đỡ và né được.
- Trúng đòn, choáng, gục: duyệt ngay lần đầu.
- Feather Fan, 7 vòng: cánh phải vung cả cánh (cổ tay duỗi thẳng), không được gập xuống dưới thân ("như bị gãy"); cuối cùng là hai nhịp vỗ như chim
  thật, mỗi nhịp bắn đúng 1 lông nhỏ, bay thẳng.
- Skyfall Dive, 5 vòng: sà cào một chân, lượn lại cào hai chân, lùi lên góc phải màn hình (dưới hàng buff), rồi ép cánh như mũi giáo đâm chéo xuống.
  Không biến mất. Vệt gió ít nhưng dài và đúng logic: 3 vệt từ đuôi, đầu cánh và lưng, nằm trên đường nó vừa bay.
- Âm thanh: hai tiếng cào mới, tiếng lông là một con dao, các tiếng khác dời theo nhịp mới; duyệt ngay lần đầu.

## Rig

- `rig/tools/pixelize.py`: đưa hình về lưới pixel của chính nó (`python -I pixelize.py <png> 17.07 front_grid.png`): 108 x 95 ô, cỡ quái thường
  trên lưới 128 (4 px rig một ô, hiển thị 0.8271: 3.31 pt một ô).
- `cut_parts.py`: cắt 18 bộ phận bằng đa giác, vẽ bù phần khuất; ghép lại khớp hình gốc 0 px. `build_skullbeak.py`: khớp xoay và rig.json
  (khung 960, đủ chỗ bay lên). `skullbeak_pose.py`: chân hai đốt đặt cố định bàn chân, có scale. `skullbeak_anims.py`: 7 trạng thái.
- Trạng thái ở `skullbeak_states.py`; chiêu ở `rig/tools/wip/feather_fan.py`, `skyfall_dive.py` (biến `SKULLBEAK_EXTRA`, cách nhau bằng dấu hai chấm).
  `skullbeak_bake.py` nướng tư thế thành track 60 khung/giây, đầu cánh và đuôi trễ theo như lò xo; `"free"` là chân không bị ghim.
- Dựng: `SKULLBEAK_EXTRA=<3 file wip: feather_fan, skyfall_dive, landing> <venv python> -I rig/tools/build_skullbeak.py source <out>` ("0 px off", "parts 18 anims 14"), chép `rig.json` (và hình) vào
  `assets/sprites/units/enemy_skullbeak/rig/` trừ `_*.png`. Các dòng WARN "leg short" (tối đa 16 px) là chấp nhận được.
- Xem nhanh không cần game: `pose_sheet.py`; dưới sàn: `floor_check.py` (còn 2 đến 4 px, chưa tới một ô).

## Hiệu ứng (`fx/`)

- `plume.py` là bộ vẽ (lông, khói, màu), `flight.py` đọc vị trí thật của chim từ rig. `states.py <out>` vẽ các tấm của trạng thái;
  `fan.py <thư mục rig> <out>` và `dive.py <thư mục rig> <out> [tên]` vẽ hai chiêu, nên phải dựng rig trước.
- Vẽ xong chạy `art_src/enemy_veyrath/fx/pack.py assets/sprites/vfx/enemy_skullbeak` (78 còn 3 MB khi mở).
- `wire.py <project>/data/enemies.json` ghi lại hiệu ứng và đường bay (`path`) của 5 đòn. Đổi bảng `X` trong `skyfall_dive.py` thì dựng rig, vẽ lại, rồi chạy nó.

Âm thanh: `tools/audio/skullbeak_cues.json` + `synth_skullbeak.py` (17 tiếng, từ bản thu CC0). Quay demo: `tools/rig/skullbeak_{idle,hurt,stagger,death,attack}_shot.gd`,
có tiếng: `enemy_sound.gd`. Demo đã duyệt: `build/demo/enemy_review/skullbeak/`.

## Màn ra sân (duyệt 2026-12-25, bản 2 "lao nhanh hơn")

"Lướt xuống, đập cánh phanh", 1,3 giây: clip `enter` trong `rig/tools/wip/landing.py` (`WAY` đường bay, `TOUCH` lúc chạm đá, `CLAP` lúc hàm gõ), lông rơi `fx/landing.py <out dir>`, gió dùng lại
`lift_gust`. Demo `build/demo/entrance/beasts/4_qua_v2*`.

## Hiệu ứng và tiếng hai chiêu, đợt 2 (duyệt 2026-12-27, Task 20.182)

"Lông đen nặng như đinh", "chim lớn thật". Nhịp trúng và chỉ số không đổi; động tác Quạt Lông Vũ làm lại theo ý chủ dự án: lông bắn từ mặt đất quá gần, người chơi không kịp thấy.
- Quạt Lông Vũ (`wip/feather_fan.py`): đạp đất bay lên, lùi về góc phải, ngả người ra sau rồi vỗ hai cánh chéo xuống, hai lần, rồi đáp. Quãng ngang là `X` / `path(k)` (approach "path" như Lao Từ Trời). Lông bay 512 đến 533 điểm trong 0,47 giây.
  Lúc trúng quạ dạt vào một chút (`X` ở 1,14 s): bị đỡ sẽ bị đẩy lùi, để xa hơn thì nó văng khỏi mép màn hình.
- `fx/nail.py` là bộ vẽ chung: `nail` (lông cứng, cuống xương), `Down` (lông tơ bung), `tear` (vết cào rách), `threads` (vài sợi gió dài trên đường thật của cánh, vuốt). `fan.py`, `dive.py` vẽ lại đè lên tên cũ; tấm mới:
  `fan1_out`, `fan2_out`, `dive3_out` (ló ra sau lưng hero, chỉ khi trúng, vẽ phía sau), `ring_back`, `ring_front` (vòng lông cắm quanh hero, cả khi đỡ hay né được). Cả hai đọc clip: dựng rig trước, vẽ sau, `pack.py`, rồi `fx/wire.py`.
- Đốm sáng ở mắt khi bay đã bỏ: nó đứng yên một chỗ trong lúc chim bay đi.
- Tiếng (`synth_skullbeak.py`): `nail`, `rake`, `plunge`, `flap`; gần như không còn gì trên 3 kHz. Demo `build/demo/foe_fx_1/skullbeak/`.
