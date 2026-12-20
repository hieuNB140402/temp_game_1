# Câu lệnh tạo asset đúng quy cách Malvok

Dùng cho AI tạo ảnh khác (Gemini...). Câu lệnh viết bằng tiếng Anh vì AI tạo ảnh làm theo tiếng Anh chính xác hơn.
Số liệu đo từ `full.png` của Malvok và hình Kragor đã duyệt (2026-12-19).

## Quy cách

| Mục | Số liệu |
|---|---|
| Khung ảnh | PNG 2048×2048, nền trong suốt. Tư thế cần nhiều chỗ (giơ tay quá đầu, lao dài, nằm) dùng 3072×2048. Nếu công cụ chỉ ra được 1024 thì dùng ô 8 px. |
| Lưới | 128×128 ô, mỗi ô 16×16 px một màu phẳng, bắt đầu từ góc trên trái. Không khử răng cưa, không mờ, không chuyển màu, không chấm nhỏ hơn một ô. |
| Màu | Kragor: đúng 16 màu trong `kragor_palette.png`. Kẻ địch mới: tối đa 16 màu. |
| Viền | Viền tối dày 1 ô quanh cả hình (`#100a0f` hoặc `#090707`). |
| Cỡ | Theo bảng kích thước bên dưới (Kragor 113 ô, Malvok 108 ô). Không bao giờ thu nhỏ nhân vật cho vừa khung. |
| Hướng | Quay sang trái, góc nghiêng 3/4 như hình mẫu. Hero đứng bên trái. |
| Mặt đất | Đáy bàn chân sau (bên phải) chạm hàng ô 119, tức y = 1920 px. Bàn chân trước (bên trái) cao hơn khoảng 6 ô vì góc nghiêng. Chừa trống 128 px dưới đáy. |
| Hiệu ứng | Không vẽ hiệu ứng: không vệt chém, nhòe chuyển động, máu bắn, bụi, tia lửa, phát sáng, chữ, logo. Game tự vẽ hiệu ứng. |

## Kích thước theo loại (chốt 2026-12-19)

Mọi nhân vật dùng chung khung 128×128 ô, mỗi ô 16 px trong ảnh 2048×2048. Kích thước khác nhau chủ yếu do số ô nhân vật chiếm
trong khung. Hệ số phóng trong game chỉ để tinh chỉnh, trong khoảng 0,83–1,1.

| Loại | Cao trong khung 128 | Hệ số phóng | Cao trên màn | 1 pixel |
|---|---|---|---|---|
| Địch thường | 90–100 ô | 0,83 | 300–330 điểm | 3,3 điểm |
| Elite (Malvok, Kragor) | 108–113 ô | 0,83 | 360–375 điểm | 3,3 điểm |
| Boss | 113–120 ô | 0,96–1,1 | 430–530 điểm | 3,8–4,4 điểm |

- Không phóng boss quá 1,1. Khi đó pixel của boss to hơn của elite khoảng 1/3, vẫn hợp với hero và hiệu ứng (lưới 4 điểm).
  Boss rất to, cỡ gấp đôi hero, thì dùng khung riêng 256 ô (2048 px, ô 8 px), không phóng hình 128 lên.
- Không thu nhỏ dưới khoảng 0,7: vuốt, răng, mắt sẽ mất.
- Tư thế cần chỗ thì nới khung (3072×2048, vẫn ô 16 px), không thu nhỏ nhân vật.
- Hero hiện là hình HD. Nếu sau này làm hero kiểu pixel thì dùng cùng khung, cao khoảng 85 ô.

Mình kiểm mỗi file bằng `check_asset.py`. Hình mẫu Kragor đạt 100%, `full.png` của Malvok đạt 86%, `mẫu.png` của Kragor chỉ đạt 39% (lý do Kragor phải làm sạch nhiều vòng).

## Lệnh 1: tư thế mới của Kragor

Đính kèm `kragor_ref_idle_2048.png` và `kragor_palette.png` (cùng thư mục với file này). Mỗi lần tạo một tư thế, và luôn đính kèm hình mẫu gốc, không dùng ảnh vừa tạo làm mẫu, để nhân vật không bị trôi dần. Thay `[POSE]` bằng một dòng trong danh sách bên dưới.

```text
Redraw the creature from the attached reference image (kragor_ref_idle_2048.png) in a new pose: [POSE]

Keep exactly the same character: same design, proportions, colours, outline and pixel style as the reference. Only the pose changes.
- Left arm (on the left of the image, nearer the hero): forearm wrapped in bone and rags, long bone claws with blood-red tips.
- Right arm (on the right of the image): rusted iron segmented gauntlet with a spike, long pale claws.
- Head crowned with bone spines, red eyes, jaw full of fangs, bone spines along the back, dark red torn loincloth, clawed digitigrade legs.

Strict format:
- PNG, 2048 x 2048 (use 3072 x 2048 only if the pose needs more room), fully transparent background. No floor, no shadow, no backdrop.
- True pixel art on a grid of 16 x 16 pixel blocks starting at the top-left corner: every block is one solid flat colour. No anti-aliasing, no blur, no soft edges, no gradients, no dithering, no detail smaller than one block.
- Use only these 16 colours (attached kragor_palette.png): #090707 #100a0f #0f0d0c #171410 #24171a #251f1b #3b1d1b #372e26 #612828 #4c3e32 #70563e #65594d #957d5f #d8c0a1 #e26046 #8c2420
- A dark outline one block wide (#100a0f or #090707) around the whole silhouette.
- Same scale as the reference: one block = 16 px, the creature is 113 blocks tall when standing. Never scale the creature down to fit; use the wider canvas instead. Keep at least 4 empty blocks around the body.
- Facing LEFT, the same 3/4 side view as the reference. The pose is drawn in place; the game moves him across the arena.
- Unless the pose is a jump, the sole of the right foot ends at y = 1920 px (block row 119) and the left foot sits about 6 blocks higher, as in the reference.
- No effects of any kind: no slash trails, motion blur, speed lines, blood spray, dust, sparks, glow, text or watermark.
```

### Danh sách tư thế

Đặt tên file đúng như cột đầu, ví dụ `tam_trao_2.png`. Mỗi chiêu bắt đầu và kết thúc ở tư thế đứng đã duyệt, nên không cần vẽ tư thế đứng.

**Trúng đòn**

| File | `[POSE]` |
|---|---|
| `trung_don_1` | struck in the chest: head and shoulders thrown back and up, jaw wide open in a pained roar, both arms flung out to the sides with claws spread, knees still bent, feet planted |
| `trung_don_2` | deepest recoil: torso leaning back to the right, head tilted back, both arms trailing behind to the right, left foot slid back a little |
| `trung_don_3` | recovering: torso coming forward again, head lowered toward the left, arms coming back in front, halfway between the recoil and the idle stance |

**Choáng**

| File | `[POSE]` |
|---|---|
| `choang_1` | dazed: chest open, both arms hanging wide and low, head lolling to one side, jaw slack, knees buckled, weight sunk low |
| `choang_2` | swaying: the same dazed pose leaning the other way, the left claws dragging on the floor |

**Chết** (tư thế 4 dùng khung 3072×2048)

| File | `[POSE]` |
|---|---|
| `chet_1` | fatal blow: arched backward, head thrown up, arms flung wide, the left knee giving way |
| `chet_2` | collapsing: dropping onto both knees, torso slumping forward, arms hanging |
| `chet_3` | falling forward: chest toward the floor, the left claws slammed on the floor in front on the left |
| `chet_4` | lying face down on the floor, sprawled, head to the left, claws spread on the ground, still |

**Tam Trảo Xé Thịt**

| File | `[POSE]` |
|---|---|
| `tam_trao_1` | windup: crouched low, the left arm pulled back across the body to the right at shoulder height, claws spread, head forward, snarling |
| `tam_trao_2` | horizontal slash: the left arm swept fully across to the left at chest height, claws pointing left, torso twisted left, left foot stepped forward |
| `tam_trao_3` | windup for the second strike: the left arm raised high above the head, claws pointing up, body rising onto the toes |
| `tam_trao_4` | vertical rip: the left arm brought down in front, claws pointing down at knee height, torso bent forward |
| `tam_trao_5` | held windup for the late third strike: both arms raised high above the head, claws spread, chest open, head thrown back roaring |
| `tam_trao_6` | X rip: lunging forward to the left in a low wide stance, both arms slashed down and crossed in front of the body in an X |

**Bổ Trực Vuốt Xiên** (4–5 là biến thể nện vuốt, 6–7 là biến thể đạp chân)

| File | `[POSE]` |
|---|---|
| `bo_truc_1` | windup: crouched very low like a sprinter, both claws pointing forward near the floor, weight on the right foot |
| `bo_truc_2` | lunging stab: full lunge to the left, the left arm thrust straight forward with the claws held together like a spear, body almost horizontal |
| `bo_truc_3` | rising hook: the right arm (iron gauntlet) swung up from below to above the head in front, body rising |
| `bo_truc_4` | windup for the claw slam: both arms raised above the head, claws together |
| `bo_truc_5` | claw slam: both claws slammed into the floor in front on the left, body bent deeply forward |
| `bo_truc_6` | windup for the stomp: the right leg raised high with the knee up, arms spread for balance |
| `bo_truc_7` | stomp: the right foot stamped down hard in front, knees bent, arms low |

**Huyết Tế Nghiền Xương**

| File | `[POSE]` |
|---|---|
| `huyet_te_1` | floor rake: crouched, the right claws raking along the floor in front, leaning back to gather momentum |
| `huyet_te_2` | leap: airborne high above the floor, knees tucked, both arms raised over the head (the feet do not touch the ground line) |
| `huyet_te_3` | crash landing: landed with both claws smashing into the floor in front, knees deeply bent |
| `huyet_te_4` | ploughing drag: the left claws dragged through the floor toward the left, body low and forward |
| `huyet_te_5` | windup for the fan: standing tall, both arms swung back behind the body, chest out, roaring |
| `huyet_te_6` | blood fan: both arms swept forward and outward in a wide fan at chest height, claws spread |

**Liên Trảm Bão Vuốt** (nhát 1–4 dùng xen kẽ tư thế 1–4)

| File | `[POSE]` |
|---|---|
| `lien_tram_1` | fast slash with the left claws, the left arm swept from upper right to lower left |
| `lien_tram_2` | fast slash with the right claws (iron gauntlet), the right arm swept across the body to lower left, body twisted |
| `lien_tram_3` | rising slash with the left claws, from low on the left up to above the head |
| `lien_tram_4` | rising slash with the right claws, from low up to above the head |
| `lien_tram_5` | windup for the spinning slam: body twisted far to the right, both arms wound behind, the back spines toward the viewer |
| `lien_tram_6` | spinning slam: spun back to the left, both claws brought down together in front on the left, low stance |

**Hàm Xé Rung Trời** (chỉ khi bạn muốn làm lại cho đồng bộ với các chiêu khác)

| File | `[POSE]` |
|---|---|
| `ham_xe_1` | windup for the roar: head pulled back, chest swelling, arms low |
| `ham_xe_2` | roar: head thrust forward, jaw wide open roaring toward the left, claws spread low |
| `ham_xe_3` | windup for the bite: crouched and coiled to spring, jaw open |
| `ham_xe_4` | bite lunge: lunging forward to the left, jaw snapping shut at head height, arms reaching forward |

## Lệnh 2: kẻ địch mới, như bộ Malvok

Gồm một ảnh tổng và một tấm bộ phận, kèm file hồ sơ như `mo_ta.md`. Đính kèm `full.png` của Malvok làm mẫu cỡ ô.

**Ảnh tổng** (thay `[HEIGHT]` theo bảng kích thước: địch thường 90–100, elite 108–113, boss 113–120):

```text
Pixel art game enemy for a dark fantasy side-view battle: [DESCRIBE THE ENEMY].
Match the pixel size and finish of the attached reference (full.png): true pixel art on a grid of 16 x 16 pixel blocks starting at the top-left corner, every block one flat colour, no anti-aliasing, no blur, no gradients, no dithering, no detail smaller than one block.
PNG 2048 x 2048, fully transparent background, no floor, no shadow, no text.
At most 16 colours, with a dark outline one block wide around the whole silhouette.
Standing idle pose, facing LEFT in a 3/4 side view, [HEIGHT] blocks tall ([HEIGHT x 16] px), soles of the rear foot at y = 1920 px, at least 4 empty blocks on every side.
No effects: no glow, sparks, smoke, blood spray or motion lines.
```

**Tấm bộ phận** (đính kèm ảnh tổng vừa duyệt):

```text
Split the character in the attached image into separate body parts for a cut-out animation rig, laid out on one PNG sheet, 2048 x 2048, transparent background.
- Same scale: each part exactly the size it has in the attached image, on the same 16 x 16 pixel block grid, the same colours and outline.
- Each part complete: also draw the areas hidden behind other parts in the full image, and extend each limb about 4 blocks past its joint so it overlaps its neighbour.
- At least 3 empty blocks between parts. No labels, no text, no arrows.
- Parts: [head, jaw, chest, belly, pelvis, loincloth, left upper arm, left forearm, left hand with claws, right upper arm, right forearm, right hand with claws, left thigh, left shin, left foot, right thigh, right shin, right foot, back spines in 3 pieces, weapon, cloth and straps].
```

## Lệnh 3: khi AI làm sai

Gửi tiếp trong cùng cuộc trò chuyện:

- Mờ hoặc ô không đều: `The pixels are blurry and the blocks are uneven. Redraw with hard 16 x 16 blocks of flat colour only, aligned to the top-left corner, no anti-aliasing.`
- Sai màu: `Some colours are outside the palette. Use only the 16 colours of kragor_palette.png.`
- Bị thu nhỏ hoặc phóng to: `The creature changed size. Keep it exactly the size of the reference, 113 blocks tall; use a 3072 x 2048 canvas if it needs more room.`
- Có hiệu ứng: `Remove every effect (trails, blood, dust, glow). Only the creature on a transparent background.`
- Đổi thiết kế: `The design changed. Keep the head, claws, gauntlet, spines and loincloth exactly as in the reference; only change the pose.`

## Gửi cho mình

Để các file vào `~/Downloads/Game/Kragor – Huyết Trảo Gỉ Sét/poses/`, đặt tên như trong bảng. Mình kiểm từng file bằng `check_asset.py`,
nắn về lưới và bảng màu, rồi gửi bạn ảnh các tư thế đặt cạnh nhau để duyệt (bước 1), sau đó ráp thành chiêu trong trận (bước 2).
