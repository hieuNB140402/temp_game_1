# Kobold Mage — Bộ Tách Bộ Phận PNG, Atlas, Khung Xương JSON & VFX (Godot 4 Ready)

Tách hoàn chỉnh từ sprite gốc **64×64 pixel art** với **100% khớp pixel (0 sai số, 0 điểm thừa khi xếp ở rest pose)**, đã **vẽ bù đầy đủ phần khuất** bên dưới các lớp che nhau (cổ, vai, thân sau tay/tạp dề, thân gậy trong nắm tay, bệ lửa trong hốc gậy, gốc đuôi, cổ chân, gốc vây đầu, cổ tay), đóng gói thành atlas `256×256` kèm **45 frame VFX** và **6 animation hoàn chỉnh** sẵn sàng đưa thẳng vào **Godot 4.x**.

---

## 1. Cấu trúc thư mục

```text
kobold_mage_rig/
├── source/
│   └── kobold_mage_original.png      # Ảnh gốc 64×64
├── parts/                            # 15 PNG rời đã cắt gọn (tight crop) + vẽ bù phần khuất
├── parts_aligned_64x64/              # 15 PNG rời giữ nguyên canvas 64×64 (kéo thả Aseprite/PS khớp ngay)
├── overlays/                         # 4 biểu cảm mắt rời: blink, hurt, stun, dead
├── vfx/                              # 45 PNG VFX pixel-art (lửa gậy, charge, khói, sao stun, cầu lửa, sky orb, ring, nổ...)
├── atlas/
│   ├── kobold_mage_atlas.png         # Texture atlas 256×256 RGBA (padding 2px, nearest-neighbor)
│   └── kobold_mage_atlas.json        # Rect, UV, pivot, source_size, tags vfx_sequences
├── data/
│   └── kobold_mage_skeleton.json     # 17 bones, 16 slots, draw order, 6 animations + VFX & events
├── godot/
│   ├── kobold_mage.tscn              # Scene Godot 4.x dùng ngay
│   ├── kobold_mage.gd                # Runtime player (đọc thẳng JSON/atlas, phát signal, tự chạy VFX)
│   └── bake_godot_scene.gd           # EditorScript 1-click bake thành Skeleton2D + Bone2D + AnimationPlayer thật
├── previews/
│   ├── viewer.html                   # Trình xem tương tác (mở thẳng bằng trình duyệt, không cần server)
│   ├── preview_reconstruction_diff.png
│   ├── preview_parts_exploded.png
│   ├── preview_vfx_sheet.png
│   ├── preview_atlas_256x256.png
│   ├── preview_spritesheet_all.png
│   └── preview_*.gif                 # 6 GIF preview từng trạng thái
└── tools/                            # Script Python gốc để bạn tự chỉnh sửa & tái tạo
```

---

## 2. Danh sách 15 bộ phận rời (Draw Order từ sau → trước)

| Z | Tên file | Phần khuất đã vẽ bù |
|---:|---|---|
| 0 | `tail.png` | Kéo dài gốc đuôi có vảy vào dưới tà áo |
| 1 | `foot_back.png` | Cổ chân khuất dưới gấu áo |
| 2 | `foot_front.png` | Cổ chân khuất dưới gấu áo |
| 3 | `robe_lower.png` | Nếp áo đỏ thẫm sau tạp dề, phần eo dưới đai lưng, mép phải sau bàn tay trước |
| 4 | `tabard.png` | Mép trên giấu sau đai lưng |
| 5 | `arm_back.png` | Chỏm vai tròn sau khăn cổ/thân & cổ tay sau bàn tay cầm gậy |
| 6 | `staff.png` | Đoạn thân gỗ xuyên suốt qua nắm tay & lòng hốc gậy tối phía sau ngọn lửa |
| 7 | `staff_flame.png` | Ngọn lửa gốc (được thay bằng `vfx/staff_flame_0..3` khi chạy animation) |
| 8 | `hand_back_fingers.png` | Nắm tay vảy quấn phía trước thân gậy |
| 9 | `torso.png` | Cổ áo trong dưới khăn choàng & 2 sườn ngực sau 2 tay |
| 10 | `hand_front.png` | Cổ tay vảy nhét bên trong viền vàng ống tay áo |
| 11 | `arm_front.png` | Chỏm vai tròn sau khăn cổ & đường viền mặt trong ống tay |
| 12 | `head_crest.png` | Gốc vây nhọn ăn sâu vào trong mép mũ trùm |
| 13 | `head.png` | Cổ tròn có vảy khuất sau khăn cổ (kèm `overlays/eye_*.png` nằm trên mắt) |
| 14 | `hood_collar.png` | Khăn choàng vai nằm trên đầu & 2 vai |

---

## 3. 6 Trạng thái animation & VFX

| Trạng thái | Thời lượng | Loop | Mô tả & VFX kèm theo |
|---|---:|---|---|
| `idle` | `1.60s` | Có | Thở nhẹ, đuôi/tạp dề/vây đầu đung đưa, chớp mắt (`eye_blink`), lửa gậy bập bùng (`staff_flame_0..3`). |
| `hit` | `0.48s` | Không | Giật ngửa trúng đòn, chớp flash, nhắm mắt đau (`eye_hurt`), tia lửa va chạm (`hit_spark`) + bụi chân (`dust_puff`). |
| `stun` | `1.20s` | Có | Khom người lắc lư choáng váng, mắt xoáy vàng (`eye_stun`), 3 ngôi sao vàng xoay quanh đầu (`stun_star`). |
| `die` | `1.25s` | Không | Loạng choạng, rơi gậy nằm phẳng xuống đất, lửa tắt bốc khói (`staff_smoke`), mắt X (`eye_dead`), ngã nằm phẳng kèm `dust_puff`. |
| `attack_1hit` | `1.05s` | Không | Giơ gậy tụ năng lượng (`staff_flame_charge` + `charge_aura`), vung ngang bắn **1 cầu lửa** (`muzzle_flash` + `fireball`) bay thẳng về trước → nổ (`impact_burst`). |
| `attack_3hit` | `2.35s` | Không | Giơ gậy lên trời tụ lực, bắn **1 cầu lửa lớn thẳng lên trời** tạo quả cầu lửa treo (`sky_orb`), lần lượt hiện vòng báo (`sky_orb_ring`) và **bắn 3 phát liên tiếp** (2 phát `fireball_small` + phát cuối `fireball` cường hóa) kèm 3 vụ nổ (`impact_burst`). |

---

## 4. Cách import vào Godot 4.x

### Cách A — Dùng ngay (Khuyên dùng, có sẵn VFX & Signals)
1. Copy nguyên thư mục `kobold_mage_rig/` vào dự án Godot 4 (ví dụ `res://kobold_mage_rig/`).
2. Trong Godot, chọn ảnh `atlas/kobold_mage_atlas.png` → đảm bảo **Filter = Nearest** (script đã tự đặt `TEXTURE_FILTER_NEAREST`).
3. Kéo file `res://kobold_mage_rig/godot/kobold_mage.tscn` vào scene game.
4. Điều khiển bằng code:

```gdscript
@onready var mage: KoboldMageRig = $KoboldMage

func _ready() -> void:
    mage.projectile_fired.connect(_on_fire)
    mage.projectile_impact.connect(_on_impact)
    mage.animation_finished.connect(_on_anim_done)

    # Set vị trí mục tiêu thật (tùy chọn)
    mage.set_target_global_position(enemy.global_position)
    # Lật mặt: true = quay trái (mặc định), false = quay phải
    mage.set_facing_left(true)
    # Gọi trạng thái bất kỳ
    mage.play_state("attack_3hit")
```

Các trạng thái hợp lệ: `"idle"`, `"hit"`, `"stun"`, `"die"`, `"attack_1hit"`, `"attack_3hit"`.

### Cách B — Bake thành `Skeleton2D` + `Bone2D` + `AnimationPlayer` native trong Godot
1. Mở `res://kobold_mage_rig/godot/bake_godot_scene.gd` trong Script Editor của Godot 4.
2. Nhấn **File → Run** (`Ctrl+Shift+X`).
3. Godot sẽ tự tạo file scene native `res://kobold_mage_rig/godot/kobold_mage_baked.tscn` chứa đầy đủ cây `Skeleton2D`/`Bone2D`, `Sprite2D` (`AtlasTexture`) và `AnimationPlayer` để bạn chỉnh keyframe trực quan.

---

## 5. Xem trước nhanh
- Mở file `previews/viewer.html` bằng Chrome/Edge/Firefox để xem mượt cả 6 trạng thái, bật/tắt khung xương (bones), bật/tắt VFX, tua từng frame, lật trái/phải, xem 15 bộ phận rời và atlas `256×256`.
