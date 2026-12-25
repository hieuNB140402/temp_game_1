# Hai trùm mới: mô tả cho AI vẽ (chương 4 Ysmera, chương 5 Morvane)

**2026-12-24: không cần vẽ Morvane nữa** (trùm 5-5 là Syzareth, `art_src/enemy_syzareth/`). 
**2026-12-25: cũng không cần vẽ Ysmera nữa** (trùm 4-5 là Azkarn, `art_src/enemy_azkarn/`). Giữ file này làm mẫu câu lệnh.

Mỗi trùm cần **3 ảnh PNG 2048 x 2048, nền trong suốt**, đặt trong `~/Downloads/Game/ysmera/` và `~/Downloads/Game/morvane/`:
`full.png` (dáng đứng), `parts.png` (tấm bộ phận rời), `phase2.png` (dáng giai đoạn 2). Quy cách lưới và câu sửa lỗi: xem `PROMPT.md`.

Làm theo thứ tự: tạo `full.png`, chọn ảnh ưng ý, rồi **đính kèm chính ảnh đó** khi xin `parts.png` và `phase2.png`. Đính kèm thêm `full.png` của Veyrath
hoặc Malvok làm mẫu cỡ ô. Không vẽ hiệu ứng (lửa bay, vệt chém, phát sáng): game tự vẽ.

## Đoạn chung, dán vào đầu mỗi lệnh "full"

```text
Pixel art game boss for a dark fantasy side-view battle. Match the pixel size and finish of the attached reference: true pixel art on a grid of 16 x 16 pixel blocks starting at the top-left corner, every block one flat colour, no anti-aliasing, no blur, no gradients, no dithering, no detail smaller than one block.
PNG 2048 x 2048, fully transparent background, no floor, no shadow, no text. At most 16 colours, with a dark outline one block wide around the whole silhouette.
Standing idle pose, facing LEFT in a 3/4 side view, 116 blocks tall (1856 px), lowest point at y = 1920 px, at least 4 empty blocks on every side.
No effects: no glow, sparks, smoke, blood spray or motion lines. Gaunt, angular, layered shapes with sharp edges; never round, smooth or tube-like.
```

## 1. Ysmera, Viện Chủ Trăng Tàn

**full.png**

```text
A tall, gaunt undead abbess who floats just above the ground, no feet visible, the torn hem of her robe hanging in long ragged points. Ash violet and near-black ceremonial robe in stiff layered folds, tarnished silver trim. Her chest is open like an iron lantern: bare ribs form the bars, and behind them sits a small pale waning crescent moon. A tall black headdress shaped like a crescent moon with its horns pointing up; a heavy dark veil hides her whole face. Four long thin arms: the upper pair folded in prayer in front of her throat, the lower pair spread low, each hand holding a curved silver sickle with the blade pointing forward.
Palette: near black, ash violet, dusty purple, bone, tarnished silver, one pale moon white used only inside the ribs and on the sickle edges.
```

**parts.png**

```text
Split the character in the attached image into separate body parts for a cut-out animation rig, laid out on one PNG sheet, 2048 x 2048, transparent background.
- Same scale: each part exactly the size it has in the attached image, on the same 16 x 16 pixel block grid, the same colours and outline.
- Each part complete: also draw the areas hidden behind other parts, and extend each limb about 4 blocks past its joint so it overlaps its neighbour.
- At least 3 empty blocks between parts. No labels, no text, no arrows.
- Parts: head with veil, bare skull-like face without the veil, crescent headdress, neck, rib cage with nothing inside, crescent moon alone, back of the torso, waist, robe front panel, robe left panel, robe right panel, robe back panel, 3 loose hem strips, upper left arm, upper left forearm, upper left praying hand, upper right arm, upper right forearm, upper right praying hand, one upper hand open with spread claw-like fingers, lower left arm, lower left forearm, lower left hand gripping, lower right arm, lower right forearm, lower right hand gripping, sickle one, sickle two.
```

**phase2.png**

```text
The same character as the attached image, same scale, same grid, same palette, second phase: the veil is burnt away to scorched rags and shows a hollow, exhausted face with a wide open mouth; the ribs are bent outwards like an opened cage and the crescent moon inside is thinner; the praying hands are torn apart, all four arms raised and spread, both sickles high.
```

## 2. Morvane, Kẻ Đứng Sau Bàn Thờ

**full.png**

```text
A tall, heavy, upright high priest. Black ceremonial vestments with tarnished gold trim, worn and burnt at the edges, a tall stiff collar. Over the shoulders a mantle made of dozens of leather binding straps with iron buckles, hanging in uneven lengths. His face is smooth grey skin with no eyes and no nose, only a wide mouth, calmly open as if speaking. Behind his head, like a halo, a large flat black disc with a thin jagged rim of white and dark red. His right hand rests on a huge black ceremonial greatsword, point down in front of him, broad blade with worn engraved gold lines. His left arm ends in a gauntlet of charred bone with long fingers, held out palm up.
Palette: near black, charcoal, tarnished gold, dried blood red, ember orange, bone grey, one white used only on the rim of the disc and the teeth.
```

**parts.png**: dùng cùng đoạn "Split the character..." ở trên, đổi dòng Parts thành:

```text
- Parts: head with closed mouth, head with open mouth, black disc with its rim, collar, chest, waist, back of the torso, vestment front panel, vestment left panel, vestment right panel, vestment back panel, strap mantle left, strap mantle right, 4 loose straps, right upper arm, right forearm, right hand gripping, left upper arm, left bone forearm, left bone hand open, left bone hand closed as a fist, left thigh, left shin, left boot, right thigh, right shin, right boot, greatsword.
```

**phase2.png**

```text
The same character as the attached image, same scale, same grid, same palette, second phase: the black disc behind his head has split open across the middle like an eyelid and shows one huge pale eye with a vertical slit pupil; the mouth is torn wider; the strap mantle is lifted as if pulled upwards; the greatsword is raised in the right hand and the bone hand is clenched.
```

**Thêm một ảnh nhỏ** `valeria_sword.png` (cho chiêu Kiếm Của Người Từ Chối), 1024 x 1024, cùng lưới 16 px:

```text
One clean, unused ceremonial longsword on a transparent background, straight pale steel blade, simple dark guard with a small red stone, black leather grip, point up, 60 blocks long, pixel art on a 16 x 16 pixel block grid, dark outline one block wide, no effects.
```
