# Câu lệnh tạo asset đúng quy cách Malvok

Dùng cho AI tạo ảnh khác (Gemini...). Câu lệnh viết bằng tiếng Anh vì AI tạo ảnh làm theo tiếng Anh chính xác hơn.
Số liệu đo từ `full.png` của Malvok (2026-12-19); bộ Veyrath của chủ dự án (lưới 128 gốc) đạt đúng quy cách.

## Quy cách

| Mục | Số liệu |
|---|---|
| Khung ảnh | PNG 2048×2048, nền trong suốt. Tư thế cần nhiều chỗ (giơ tay quá đầu, lao dài, nằm) dùng 3072×2048. Nếu công cụ chỉ ra được 1024 thì dùng ô 8 px. |
| Lưới | 128×128 ô, mỗi ô 16×16 px một màu phẳng, bắt đầu từ góc trên trái. Không khử răng cưa, không mờ, không chuyển màu, không chấm nhỏ hơn một ô. |
| Màu | Tối đa 16 màu (hoặc đúng bảng màu được đính kèm, nếu có). |
| Viền | Viền tối dày 1 ô quanh cả hình. |
| Cỡ | Theo bảng kích thước bên dưới (Malvok 108 ô). Không bao giờ thu nhỏ nhân vật cho vừa khung. |
| Hướng | Quay sang trái, góc nghiêng 3/4 như hình mẫu. Hero đứng bên trái. |
| Mặt đất | Đáy bàn chân sau (bên phải) chạm hàng ô 119, tức y = 1920 px. Bàn chân trước (bên trái) cao hơn khoảng 6 ô vì góc nghiêng. Chừa trống 128 px dưới đáy. |
| Hiệu ứng | Không vẽ hiệu ứng: không vệt chém, nhòe chuyển động, máu bắn, bụi, tia lửa, phát sáng, chữ, logo. Game tự vẽ hiệu ứng. |

## Kích thước theo loại (chốt 2026-12-19)

Mọi nhân vật dùng chung khung 128×128 ô, mỗi ô 16 px trong ảnh 2048×2048. Kích thước khác nhau chủ yếu do số ô nhân vật chiếm
trong khung. Hệ số phóng trong game chỉ để tinh chỉnh, trong khoảng 0,83–1,1.

| Loại | Cao trong khung 128 | Hệ số phóng | Cao trên màn | 1 pixel |
|---|---|---|---|---|
| Địch thường | 90–100 ô | 0,83 | 300–330 điểm | 3,3 điểm |
| Elite (Malvok, Veyrath) | 108–113 ô | 0,83 | 360–375 điểm | 3,3 điểm |
| Boss | 113–120 ô | 0,96–1,1 | 430–530 điểm | 3,8–4,4 điểm |

- Không phóng boss quá 1,1. Khi đó pixel của boss to hơn của elite khoảng 1/3, vẫn hợp với hero và hiệu ứng (lưới 4 điểm).
  Boss rất to, cỡ gấp đôi hero, thì dùng khung riêng 256 ô (2048 px, ô 8 px), không phóng hình 128 lên.
- Không thu nhỏ dưới khoảng 0,7: vuốt, răng, mắt sẽ mất.
- Tư thế cần chỗ thì nới khung (3072×2048, vẫn ô 16 px), không thu nhỏ nhân vật.
- Hero hiện là hình HD. Nếu sau này làm hero kiểu pixel thì dùng cùng khung, cao khoảng 85 ô.

Mình kiểm mỗi file bằng `check_asset.py`. `full.png` của Malvok đạt 86%, bộ Veyrath đạt 100%; ảnh lệch lưới (dưới khoảng 50%) phải làm sạch nhiều vòng.

## Lệnh 1: kẻ địch mới, như bộ Malvok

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

## Lệnh 2: khi AI làm sai

Gửi tiếp trong cùng cuộc trò chuyện:

- Mờ hoặc ô không đều: `The pixels are blurry and the blocks are uneven. Redraw with hard 16 x 16 blocks of flat colour only, aligned to the top-left corner, no anti-aliasing.`
- Sai màu: `Some colours are outside the palette. Use at most 16 colours (only the colours of the attached palette, if one is given).`
- Bị thu nhỏ hoặc phóng to: `The creature changed size. Keep it exactly the size of the reference, [HEIGHT] blocks tall; use a 3072 x 2048 canvas if it needs more room.`
- Có hiệu ứng: `Remove every effect (trails, blood, dust, glow). Only the creature on a transparent background.`
- Đổi thiết kế: `The design changed. Keep every part exactly as in the reference; only change the pose.`

## Gửi cho mình

Để các file vào `~/Downloads/Game/<tên kẻ địch>/`. Mình kiểm từng file bằng `check_asset.py`, nắn về lưới và bảng màu, rồi gửi
bạn ảnh trong trận để duyệt cỡ (bước 1), sau đó dựng rig và từng chiêu (bước 2).
