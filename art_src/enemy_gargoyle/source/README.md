# Gargoyle 2D Rig — Godot 4 Export Package

Bộ tài nguyên tách lớp từ sprite pixel-art 64×64 gốc (đã vẽ bù đầy đủ phần khuất ở các khớp vai, khuỷu tay, hông, gối, cổ áo, gốc cánh, gốc đuôi và cán dao găm), kèm texture atlas, JSON khung xương + animation và project Godot 4.3+ mở chạy ngay.

## 1. Cấu trúc thư mục

```text
gargoyle_rig_package/
├── source/gargoyle_original.png      # Ảnh gốc 64x64
├── parts/                            # 16 bộ phận PNG rời (tight-crop, đã vẽ bù phần khuất)
├── parts_canvas64/                   # 16 bộ phận căn đúng tọa độ canvas 64x64 gốc
├── vfx/                              # 21 frame pixel-art VFX rời (5 nhóm)
├── atlas.png                         # Texture atlas 256x192 (padding 2px, filter Nearest)
├── atlas.json                        # Tọa độ region_rect, pivot, sourceSize, z_index
├── skeleton.json                     # Cây xương Bone2D, slots, vfx_nodes & 6 animation
├── parts_meta.json                   # Thông tin bbox, pivot & số pixel vẽ bù từng bộ phận
├── godot_project/                    # Project Godot 4.3+ mở trực tiếp được ngay
│   ├── project.godot
│   ├── assets/                       # Bản sao đầy đủ atlas + json + parts + vfx
│   ├── scenes/gargoyle.tscn          # Scene rig hoàn chỉnh (Skeleton2D + Bone2D + AnimationPlayer)
│   ├── scenes/demo_preview.tscn      # Scene test bấm phím 1-6 hoặc nút UI (F để lật hướng)
│   └── scripts/
│       ├── gargoyle_controller.gd    # API điều khiển trạng thái & signal hit_1 / hit_2
│       └── gargoyle_json_loader.gd   # @tool script tự dựng rig trực tiếp từ .json
└── previews/                         # Ảnh kiểm chứng tách lớp, atlas, VFX & GIF 6 trạng thái
```

## 2. Danh sách 16 bộ phận (theo thứ tự `z_index` từ sau ra trước)

| Z | Tên bộ phận | Vai trò / Phần đã vẽ bù |
|---|-------------|-------------------------|
| 0 | `wing_left` | Cánh phải màn hình (vẽ bù gốc màng cánh sau áo choàng) |
| 1 | `wing_right` | Cánh trái màn hình (vẽ bù gốc màng cánh sau đầu & áo choàng) |
| 2 | `tail` | Đuôi gai (vẽ bù gốc đuôi nối vào hông sau đùi) |
| 3 | `leg_left_shin` | Cẳng chân & bàn chân phải màn hình (vẽ bù chỏm đầu gối) |
| 4 | `leg_left_thigh` | Đùi phải màn hình (vẽ bù khớp hông, gối & cạnh trong) |
| 5 | `leg_right_shin` | Cẳng chân & bàn chân trái màn hình (vẽ bù chỏm đầu gối) |
| 6 | `leg_right_thigh` | Đùi trái màn hình (vẽ bù khớp hông, gối & cạnh trong) |
| 7 | `torso` | Thân ngực, thắt lưng đầu lâu (vẽ bù cổ, vai, hốc nách & hông sau khố) |
| 8 | `arm_left_upper` | Bắp tay vuốt (vẽ bù cầu vai & khớp khuỷu) |
| 9 | `arm_left_forearm` | Cẳng tay có gai & bàn tay vuốt |
| 10 | `arm_right_upper` | Bắp tay cầm dao (vẽ bù cầu vai & khớp khuỷu) |
| 11 | `mantle` | Khăn choàng rách (vẽ bù vòng cổ rỗng phía sau đầu) |
| 12 | `head` | Đầu có sừng, tai nhọn, mắt sáng & răng nanh |
| 13 | `loincloth` | Khố vải rách phía trước thắt lưng |
| 14 | `dagger` | Dao găm răng cưa (vẽ bù cán da liền mạch qua nắm tay) |
| 15 | `arm_right_forearm` | Cẳng tay & nắm đấm bọc trên cán dao |

*Sai lệch ảnh ghép ở tư thế nghỉ (rest pose) so với sprite 64×64 gốc: **0 / 4096 pixel**.*

## 3. 6 trạng thái Animation & 5 bộ VFX

| Tên animation | Thời lượng | Lặp | Sự kiện (`event`) | VFX đi kèm |
|---------------|------------|-----|-------------------|------------|
| `idle` | 1.20s | Có | — | — |
| `hit` (Trúng đòn) | 0.40s | Không | `vfx_hit_spark` (0.02s) | Chớp đỏ-trắng + `vfx_hit_spark` |
| `stun` (Choáng) | 1.00s | Có | — | `vfx_stun_star` xoay trên đầu |
| `die` (Chết) | 1.15s | Không | `vfx_hit_spark` (0.02s), `vfx_die_dust` (0.72s) | Chớp đỏ, ngã sấp, `vfx_die_dust`, tối màu |
| `attack_1` (Đâm) | 0.65s | Không | `hit_1` (0.22s), `vfx_thrust` (0.22s) | Tia đâm `vfx_thrust` + `vfx_hit_spark` |
| `attack_2` (Đâm → Quẹt chéo) | 1.15s | Không | `hit_1` (0.20s), `vfx_thrust` (0.20s), `hit_2` (0.62s), `vfx_slash` (0.62s) | `vfx_thrust` + vệt chém chéo `vfx_slash` + `vfx_hit_spark` |

## 4. Cách import vào Godot 4

### Cách 1: Mở thẳng project mẫu
1. Mở Godot 4.3+ → **Import** → chọn `godot_project/project.godot`.
2. Nhấn **F5** để chạy `scenes/demo_preview.tscn`.
3. Dùng phím **`1`–`6`** (hoặc các nút UI) để xem từng trạng thái, phím **`F`** để lật trái/phải.

### Cách 2: Gắn vào game Godot 4 có sẵn
1. Copy thư mục `assets/`, `scenes/gargoyle.tscn`, `scripts/gargoyle_controller.gd` vào project của bạn (giữ nguyên đường dẫn `res://assets/`, `res://scenes/`, `res://scripts/`).
2. Trong **Project Settings → Rendering → Textures → Canvas Textures → Default Texture Filter**, chọn **Nearest** để pixel sắc nét không bị mờ.
3. Instance `gargoyle.tscn` vào nhân vật/kẻ địch và gọi API:
```gdscript
$Gargoyle.play_attack_1()       # Đâm
$Gargoyle.play_attack_2()       # Combo đâm -> quẹt chéo
$Gargoyle.play_hit()            # Trúng đòn
$Gargoyle.play_stun()           # Choáng
$Gargoyle.play_die()            # Chết
$Gargoyle.play_idle()           # Đứng yên

# Nhận đúng frame gây sát thương:
$Gargoyle.hit_landed.connect(func(hit_index):
    print("Gây sát thương hit #", hit_index)
)
```

### Cách 3: Import động trực tiếp từ `.json`
Thêm node `Node2D`, gắn script `res://scripts/gargoyle_json_loader.gd`, trỏ tới `skeleton.json`, `atlas.json`, `atlas.png`, rồi bật tick **`Rebuild Now`** trong Inspector (hoặc để script tự dựng lúc `_ready()`).
