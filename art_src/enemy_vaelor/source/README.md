# Dragon Knight 2D Rig — Godot 4 Export

Bộ phận PNG tách rời (đã vẽ bù phần bị khuất theo đúng bảng màu & outline gốc) kèm **atlas** và **`.json` khung xương** sẵn sàng import vào **Godot 4**.

> **Lưu ý về độ phân giải gốc (128×128):**
> Ảnh tải lên (2000×2000) là pixel art gốc **128×128** được phóng to `15.625×` (sai lệch mỗi ô pixel chỉ ~1.04/255). Toàn bộ PNG, atlas, tọa độ khớp xương và offset trong bộ export này được trích chuẩn theo lưới pixel **128×128** sắc nét. Trong Godot 4, bạn chỉ cần để **Texture Filter = Nearest** và chỉnh `scale` của node gốc (ví dụ `Vector2(4, 4)` hoặc `Vector2(16, 16)`) — vừa sắc nét tuyệt đối vừa nhẹ VRAM.

## Cấu trúc thư mục

- `parts/` — **19 file PNG nền trong suốt** đã crop sát, vẽ bù đầy đủ phần bị khuất (áo choàng, ngực, vai, bắp tay/đùi, chuôi kiếm, cổ chân, gáy đầu...).
- `atlas.png` — Sprite sheet gom toàn bộ 19 bộ phận (`256×128`, padding `2px` chống lem màu khi xoay).
- `skeleton_atlas.json` — File dữ liệu chính:
  - `meta`: thông tin canvas, kích thước atlas, hệ tọa độ Godot (`+X` phải, `+Y` xuống, góc xoay theo chiều kim đồng hồ).
  - `draw_order`: thứ tự layer từ sau ra trước (`z_index` từ `-20` đến `14`).
  - `bones`: cây khung xương **20 xương** (`root`, `pelvis`, `loincloth`, `torso`, `cape`, `head`, `arm_back_upper`, `pauldron_back`, `arm_back_forearm`, `sword`, `arm_front_upper`, `pauldron_front`, `arm_front_forearm`, `hand_front`, `leg_back_thigh`, `leg_back_shin`, `leg_back_foot`, `leg_front_thigh`, `leg_front_shin`, `leg_front_foot`) kèm `parent`, `local_position`, `world_position`, `length`, `bone_angle_deg`.
  - `atlas_frames`: vùng cắt trên `atlas.png` (`x`, `y`, `w`, `h`), đường dẫn PNG rời (`file`), `canvas_pos`, `pivot_in_part`, `offset_from_bone`, `bone`, `z_index`.
  - `animations`: 3 animation mẫu (`idle`, `walk`, `attack_slash`).
- `godot_import.gd` — `@tool EditorScript` tự động dựng scene `dragon_knight.tscn` (`Node2D` → `Skeleton2D` → `Bone2D` → `Sprite2D` + `AtlasTexture` + `AnimationPlayer`) trong Godot 4.
- `preview/` — Ảnh đối chiếu kiểm chứng:
  - `01_compare_rest.png`: so sánh ảnh gốc, rig ghép lại ở rest pose và sơ đồ khung xương 20 khớp.
  - `02_parts_sheet.png`: xem cả 19 bộ phận PNG rời kèm dấu thập tâm xoay (`pivot`).
  - `03_inpainting_before_after.png`: so sánh trước/sau khi vẽ bù phần khuất trên 8 bộ phận chính.
  - `04_pose_tests.png`: kiểm thử tư thế (`REST`, `WALK STRIDE`, `ATTACK WIND-UP`, `SLASH FOLLOW-THROUGH`).
  - `05_atlas_preview.png`: ảnh preview `atlas.png` đã phóng to có khung giới hạn từng vùng.

## Cách import vào Godot 4 (tự động)

1. Chép cả thư mục `dragon_knight_rig/` vào dự án Godot tại `res://dragon_knight_rig/`.
2. Chờ Godot import xong `atlas.png` (khuyến nghị đặt mặc định dự án hoặc `Sprite2D`: `Texture Filter = Nearest`).
3. Mở file `res://dragon_knight_rig/godot_import.gd` trong **Script Editor** của Godot 4.
4. Nhấn **`File → Run`** (hoặc `Ctrl + Shift + X`).
5. Script sẽ tự động tạo và lưu **`res://dragon_knight_rig/dragon_knight.tscn`** đầy đủ `Skeleton2D`, 20 `Bone2D`, 19 `Sprite2D` (gắn `AtlasTexture` & `z_index` sẵn) cùng `AnimationPlayer` có 3 animation mẫu (`idle`, `walk`, `attack_slash`).

## Gợi ý khi dùng thủ công với PNG rời

Nếu muốn tự kéo thả từng file trong `parts/` thay vì dùng `atlas.png`:
- Tắt `Centered` trên `Sprite2D`.
- Đặt `Offset = Vector2(offset_from_bone[0], offset_from_bone[1])` lấy từ `atlas_frames[part_name]` trong `skeleton_atlas.json`.
- Đặt `Z Index = z_index` và tắt `Z As Relative` (`false`).
- Gắn `Sprite2D` làm con của `Bone2D` tương ứng với trường `bone`.
