# Gargoyle Spearman — Bộ phận PNG rời + Rig JSON + Godot 4 Scene + VFX

Tách từ sprite gốc 64×64 pixel art (`source_gargoyle.png`) với **0 pixel lệch** khi ghép lại ở tư thế nghỉ (Rest Pose), kèm vẽ bù phần khuất (inpaint) cho từng lớp, **14 sprite VFX pixel art**, file **JSON khung xương/atlas**, **Godot 4 scene `.tscn` mở chạy ngay**, script importer `@tool`, **6 GIF preview**, và **viewer tương tác HTML**.

---

## Cấu trúc thư mục

- `source_gargoyle.png` — Sprite gốc 64×64 RGBA
- `parts/` — **14 PNG bộ phận rời** (crop sát bounding box, pixel art 1:1, đã vẽ bù phần khuất)
- `parts_aligned/` — 14 PNG bộ phận giữ nguyên canvas 64×64 để tiện soi/chỉnh tay trong Aseprite/Photoshop
- `vfx/` — **14 PNG VFX pixel art rời** (đâm/thrust, chém chéo/slash, hit spark, stun stars & ring, dust puff)
- `atlas/`
  - `gargoyle_atlas.png` — Atlas 256×128 RGBA gom đủ 14 parts + 14 VFX (nearest-neighbor, padding 2px)
  - `gargoyle_atlas.json` — Tọa độ `rect`, `size`, `pivot_local`, `pivot_canvas`, `bbox_in_canvas`, `z_index`
- `gargoyle_skeleton.json` — File **JSON khung xương + slots + VFX + 6 animations** (nguồn dữ liệu chuẩn cho Godot)
- `godot/` — **Project Godot 4 chạy độc lập**
  - `project.godot` — Cấu hình Godot 4 (`default_texture_filter=0` cho pixel art nét căng)
  - `Gargoyle.tscn` — Scene hoàn chỉnh dựng sẵn (`Skeleton2D` + 15 `Bone2D` + 14 `Sprite2D` parts + 8 VFX slots + `AnimationPlayer` + 6 animation + `RESET`)
  - `GargoyleRig.gd` — Script điều khiển runtime (`play_idle`, `play_hit`, `play_stun`, `play_die`, `play_attack_1`, `play_attack_2`, `set_facing_right`)
  - `import_gargoyle_rig.gd` — `@tool EditorScript` tự đọc `gargoyle_skeleton.json` để build lại scene nếu bạn chỉnh JSON
  - `assets/` — Bản sao `atlas/`, `parts/`, `vfx/`, `gargoyle_skeleton.json` để mở riêng thư mục `godot/` vẫn đủ tài nguyên
- `preview.html` — Trình xem tương tác chạy trực tiếp trên trình duyệt (đã nhúng sẵn PNG & JSON, không cần server)
- `previews/` — Ảnh đối chiếu (`rest_compare.png`, `parts_sheet.png`, `vfx_sheet.png`, `atlas_preview.png`, `rig_bones_overlay.png`, `all_anims_sheet.png`, và 6 file `.gif` + `_strip.png`)

---

## 14 Bộ phận (Z-order từ sau ra trước)

| Z | Tên part | Mô tả | Phần khuất đã vẽ bù |
|---|---|---|---|
| 0 | `wing_right` | Cánh trái màn hình (cánh phải nhân vật) | Màng cánh & xương cánh sau lưỡi/cán giáo và vai |
| 1 | `wing_left` | Cánh phải màn hình (cánh trái nhân vật) | Gốc cánh & khớp vai sau khăn/lưng |
| 2 | `tail` | Đuôi | Gốc đuôi nối về hông sau chân & móng tay |
| 3 | `leg_right` | Chân sau | Đùi trên / khớp hông bo tròn dưới khố |
| 4 | `leg_left` | Chân trước | Đùi trên dưới khố + viền ngoài sau ngón tay |
| 5 | `torso` | Thân trên / ngực / bụng | Cổ, xương đòn, vai dưới khăn & vùng chậu dưới khố |
| 6 | `loincloth` | Khố vải nâu + dây thắt lưng vàng | Viền mép trên dây lưng |
| 7 | `arm_right_upper` | Bắp tay cầm giáo | Đầu vai dưới khăn + khớp khuỷu tay tròn |
| 8 | `spear` | Ngọn giáo đầy đủ | **Thân cán giáo liền mạch** xuyên qua bàn tay nắm |
| 9 | `arm_right_forearm` | Cẳng tay + nắm tay cầm giáo | Khớp khuỷu nối liền (nằm **trước** cán giáo) |
| 10 | `arm_left_upper` | Bắp tay trái tự do | Đầu vai dưới khăn + khớp khuỷu tay tròn |
| 11 | `arm_left_forearm` | Cẳng tay gai + bàn tay móng vuốt | Khớp khuỷu nối liền |
| 12 | `head` | Đầu có sừng & tai nhọn | Phần cổ đá dưới cằm (giấu gọn sau khăn) |
| 13 | `scarf` | Khăn choàng nâu rách | Phủ trên cổ & hai vai |

---

## 6 Trạng thái Animation & VFX đi kèm

| Phím demo | Tên Animation | Mô tả | Loop | Thời lượng | VFX |
|---|---|---|---|---|---|
| `1` | `idle` | Thở, phập phồng ngực, đập cánh nhẹ, vẫy đuôi, nhịp giáo | Có | 1.60s | — |
| `2` | `hit` | Giật người lùi (trúng đòn), nháy flash trắng/đỏ, cánh bật mở | Không | 0.48s | `vfx_hit_spark`, `vfx_dust` |
| `3` | `stun` | Khom người lảo đảo, lắc đầu, cánh & giáo xụ xuống | Có | 1.20s | `vfx_stun_ring` + 2 `vfx_stun_star` xoay vòng |
| `4` | `die` | Khựng lại, **giáo tuột tay rơi nằm ngang dưới đất**, ngã sấp/ngửa | Không | 1.25s | `vfx_hit_spark`, 2 `vfx_dust` |
| `5` | `attack_1_thrust` | Lấy đà kéo giáo ngang -> **đâm mạnh thẳng tới trái** | Không | 0.80s | `vfx_thrust` (3 frame), `vfx_hit_spark`, `vfx_dust` |
| `6` | `attack_2_combo` | **Hit 1: Đâm thẳng** -> giương giáo cao -> **Hit 2: Quẹt chéo từ trên xuống** | Không | 1.28s | `vfx_thrust`, `vfx_slash` (3 frame), `vfx_hit_spark`, `vfx_dust` |
| `F` | Flip Facing | Lật mặt sang phải / trái (`Skeleton2D.scale.x`) | — | — | — |

---

## Cách import vào Godot 4 (2 cách)

### Cách 1: Mở chạy ngay (Khuyên dùng)
1. Mở **Godot 4.2+**, chọn **Import** -> trỏ tới `godot/project.godot`.
2. Mở `res://Gargoyle.tscn` và nhấn **F5** để chạy thử! Dùng phím `1`–`6` để chuyển trạng thái, `F` để lật hướng.
3. Muốn đưa vào project Godot có sẵn của bạn: copy thư mục `godot/assets/`, `godot/Gargoyle.tscn`, và `godot/GargoyleRig.gd` vào thư mục gốc project (đảm bảo giữ đường dẫn `res://assets/...` hoặc re-assign đường dẫn texture).

### Cách 2: Tự build lại từ file JSON (`import_gargoyle_rig.gd`)
1. Nếu bạn sửa keyframe/pivot trong `godot/assets/gargoyle_skeleton.json`, hãy mở `godot/import_gargoyle_rig.gd` trong Script Editor của Godot 4.
2. Chọn **File -> Run** (`Ctrl+Shift+X`).
3. Script tự đọc JSON + Atlas PNG và xuất ra `res://Gargoyle_rebuilt.tscn`.

### Lưu ý khi dùng trong game
- Nhân vật gốc quay mặt sang **bên trái** (`"facing": "left"`). Gọi `rig.set_facing_right(true)` để quay sang phải.
- Root node nằm tại **tâm mặt đất giữa 2 bàn chân** (`(32.5, 59.5)` trên canvas gốc), tiện đặt thẳng lên sàn/collider.
- Giữ **Texture Filter = Nearest** để pixel art sắc nét, không bị mờ.
