# Hướng dẫn import Samurai Rig vào Godot 4

Bộ tài nguyên gồm **21 bộ phận PNG rời** (đã vẽ bù pixel phần khuất), **texture atlas `128×64`** (`atlas.png`), **file JSON atlas/skeleton**, **scene Godot 4 sẵn dùng** (`samurai_rig.tscn`), và **EditorScript tự động dựng lại từ JSON** (`build_samurai_rig.gd`).

## 1. Cấu trúc thư mục

- `parts/*.png` — 21 bộ phận ở kích thước gốc `64×64` (xếp chồng đúng vị trí).
- `parts_trimmed/*.png` — 21 bộ phận đã crop sát viền (khớp vùng trong `atlas.png`).
- `atlas.png` + `atlas.json` — Atlas `128×64` (padding `2px`, định dạng TexturePacker JSON Hash kèm `pivot` và `z_index`).
- `skeleton.json` — Phân cấp khung xương `22` bone (`root` + `21` bộ phận), tọa độ khớp local/global, `godot_sprite_offset`, `z_index`, và số pixel đã vẽ bù.
- `godot/samurai_rig.tscn` — Scene Godot 4 hoàn chỉnh (`Node2D` → `Skeleton2D` → `Bone2D` → `Sprite2D` dùng `AtlasTexture`).
- `godot/build_samurai_rig.gd` — EditorScript đọc trực tiếp `skeleton.json` + `atlas.png` để tạo lại scene.
- `preview/*.png` — Ảnh kiểm tra bộ phận, vẽ bù, diff ghép gốc (`0 / 4096`), sơ đồ xương, test pose, và atlas.
- `tools/build_samurai_rig.py` — Script nguồn để tái tạo toàn bộ hoặc tinh chỉnh thêm.

## 2. Cách import vào Godot 4

### Cách 1: Dùng ngay scene `.tscn` (nhanh nhất)
1. Copy các file sau vào thư mục gốc `res://` của dự án Godot 4:
   - `atlas.png`
   - `atlas.json`
   - `skeleton.json`
   - `samurai_rig.tscn`
   - *(tùy chọn)* `build_samurai_rig.gd`
2. Mở `res://samurai_rig.tscn` (nếu đặt trong thư mục con, ví dụ `res://samurai/`, hãy sửa dòng `path="res://atlas.png"` trong `.tscn` thành `path="res://samurai/atlas.png"`).
3. Node gốc `Samurai` đã đặt sẵn `texture_filter = 1` (`NEAREST`), nên pixel art hiển thị sắc nét ngay lập tức.

### Cách 2: Dựng tự động từ `skeleton.json` bằng `EditorScript`
1. Copy `atlas.png`, `skeleton.json`, và `build_samurai_rig.gd` vào `res://` (hoặc chỉnh 3 hằng số `SKELETON_PATH`, `ATLAS_PATH`, `SAVE_SCENE_PATH` ở đầu script nếu đặt trong thư mục con).
2. Mở `build_samurai_rig.gd` trong Script Editor của Godot 4.
3. Chọn **File → Run** (`Ctrl + Shift + X`). Script sẽ tự tạo `res://samurai_rig_rebuilt.tscn`.

## 3. Quy ước hệ tọa độ & đặt tên xương

- Gốc tọa độ (`root`): giữa hai bàn chân trên mặt đất `(35.5, 61.5)` trong ảnh gốc `64×64`.
- Trục: `+X` sang phải, `+Y` xuống dưới (chuẩn Godot 2D).
- Quy ước trái/phải theo **nhân vật**:
  - `_r`: tay/chân/giáp vai/tà váy **bên phải nhân vật** (bên **trái** màn hình, phía gần camera).
  - `_l`: tay/chân/giáp vai/tà váy **bên trái nhân vật** (bên **phải** màn hình, phía xa camera).
- Thứ tự vẽ dùng `z_index` tuyệt đối (`z_as_relative = false`) trên từng `Sprite2D` (`-20` cho `ponytail` tới `20` cho `head`).

## 4. Mẹo diễn hoạt rút kiếm / chém Katana

- Ở tư thế nghỉ (`rest`), bone `katana` (`z_index = 11`) là con của `scabbard` (`z_index = 12`). Toàn bộ lưỡi thép vẽ bù nằm gọn bên trong vỏ kiếm `scabbard`, chỉ để lộ `tsuba` vàng, `habaki` bạc và chuôi `tsuka`.
- Khi diễn hoạt **rút kiếm**: dịch chuyển `katana.position` theo hướng `(+0.918, -0.397)` để rút lưỡi kiếm ra khỏi vỏ.
- Khi **vung chém trước ngực**: đổi `$Skeleton2D/.../Sprite_katana.z_index = 17` (cao hơn `torso` = `8` và `scabbard` = `12`) hoặc reparent sang tay khi tấn công.
