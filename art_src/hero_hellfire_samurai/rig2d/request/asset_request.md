# Hellfire Samurai 2D: tài sản cần chuẩn bị

Samurai sẽ được làm lại như Malvok: một rig 2D ghép bộ phận trên bộ xương riêng, dùng ảnh bạn tạo bằng AI. Bạn gửi hai ảnh và phần mô tả động tác; mình cắt bộ phận, dựng xương, làm động tác, kiểm lỗ hở ở khớp, rồi gửi demo pilot để bạn duyệt trước khi đưa vào game.

Hai tấm mẫu nằm cùng thư mục với file này:
- `full_pose_guide.png`: khung cho ảnh đứng (lưới 128×128, đường đất, chiều cao, hướng nhìn). Hình mờ là samurai cũ ở chiều cao mới, chỉ để xem cỡ và góc, không phải thiết kế.
- `parts_sheet_template.png`: danh sách và cách xếp các bộ phận, giống tấm bộ phận Malvok.

## 1. Hai ảnh cần gửi (giống bộ Malvok)

| File | Nội dung |
|---|---|
| `full.png` | Nhân vật đứng đủ dáng trong thế thủ, đúng góc trận |
| `parts.png` | Cùng nhân vật, tách thành từng bộ phận trên một tấm |

Cả hai đều 2048×2048, là ảnh pixel 128×128 phóng 16 lần (mỗi pixel là một ô vuông 16×16 sắc nét), giống `full.png` của Malvok. Đặt chung một thư mục, ví dụ `~/Downloads/Game/Hellfire Samurai/`, rồi báo mình.

## 2. Ảnh đứng (`full.png`)

- **Hướng:** quay sang phải, về phía địch, góc 3/4 như samurai cũ (thấy ngực và cả hai tay).
- **Chiều cao:** khoảng 100 pixel tính tới đỉnh sừng, hai chân chạm hàng 119 (như Malvok). Ở cỡ này samurai cao hơn bản cũ khoảng 20% như đã chốt, cùng mật độ pixel với Malvok (Malvok cao 108 pixel).
- **Thế đứng:** thế thủ thấp. Hai chân dang vừa phải, gối hơi khuỵu. Tay gần cầm kiếm, lưỡi chĩa xuống và ra trước. Tay xa nắm hờ cạnh hông.
- **Ít che nhau:** kiếm không vắt qua mặt hay ngực, tay không che nhiều thân. Chỗ bị che càng ít thì rig càng ít phải vẽ bù.
- **Kiếm:** lưỡi có thể sáng cam ở mép nhưng **không vẽ lửa**. Lửa trên kiếm và quanh người là hiệu ứng trong game nên phải chuyển động riêng. Vết nứt dung nham trên giáp thì vẽ bình thường.
- **Nền:** trắng trơn hoặc trong suốt. Không bóng dưới chân, không chữ.

## 3. Tấm bộ phận (`parts.png`)

NEAR là bên gần người xem (tay cầm kiếm), FAR là bên khuất sau thân. Nhãn tiếng Anh để AI hiểu, viết nhỏ cạnh mỗi bộ phận, không chạm vào hình.

| Nhãn | Gồm | Ghi chú |
|---|---|---|
| HEAD | mũ kabuto, sừng, mặt nạ | cổ thừa xuống dưới |
| TORSO | ngực và bụng | không có tay, không giáp vai |
| PELVIS | đai lưng, huy hiệu lửa | |
| SKIRT FRONT | vạt giáp trước | |
| SKIRT BACK | vạt giáp sau | |
| CAPE | áo choàng rách phía sau | vẽ đủ phần bị thân che |
| SASH TAILS | dải vải | không bắt buộc |
| NEAR-SHOULDER, FAR-SHOULDER | giáp vai | |
| NEAR-UPPER ARM, FAR-UPPER ARM | bắp tay | |
| NEAR-FOREARM, FAR-FOREARM | cẳng tay, gồm cả găng | |
| NEAR-HAND GRIP | bàn tay nắm, có lỗ cho chuôi kiếm | |
| FAR-HAND GRIP | bàn tay xa nắm chuôi | cho các đòn cầm kiếm hai tay |
| FAR-HAND OPEN | bàn tay xa mở, ngón duỗi | cho vuốt kiếm, kết ấn, hút lửa |
| NEAR-THIGH, FAR-THIGH | đùi | |
| NEAR-KNEE & SHIN, FAR-KNEE & SHIN | gối và cẳng chân | |
| NEAR-FOOT, FAR-FOOT | bàn chân | |
| KATANA | chuôi, chắn kiếm, lưỡi | lưỡi thẳng, không tay, không lửa |

## 4. Quy tắc chung

1. **Cùng cỡ pixel:** mỗi bộ phận trên tấm phải đúng bằng cỡ của nó trong ảnh đứng, cùng bảng màu và cùng nét viền.
2. **Vẽ đủ phần bị che:** ví dụ phần bắp tay xa nằm sau thân, phần áo choàng sau lưng. AI thường chỉ vẽ phần nhìn thấy; nếu vậy cứ gửi, mình sẽ tự vẽ bù như đã làm với đùi sau của Malvok.
3. **Đầu khớp tròn, thừa ra 3–4 pixel:** ở cổ, vai, khuỷu, cổ tay, hông, gối, cổ chân (các chấm đỏ trong tấm mẫu). Như vậy khi bộ phận xoay sẽ không lộ khe hở.
4. **Cách nhau ít nhất 4 pixel**, không chạm mép ảnh.
5. **Ánh sáng cùng hướng** ở ảnh đứng và tấm bộ phận.
6. **Thiết kế giữ nguyên giữa hai ảnh.** Nếu AI đổi chi tiết ở tấm bộ phận (màu, số gai, hình sừng), nên tạo lại.

## 5. Gợi ý prompt cho AI

Prompt viết bằng tiếng Anh vì AI tạo ảnh hiểu tốt hơn. Đính kèm ảnh theo đúng thứ tự ghi trong prompt.

**Ảnh đứng.** Đính kèm theo thứ tự: (1) bản vẽ turnaround của bạn `art_src/hero_hellfire_samurai/blender/ref/turnaround_v3.png`, (2) `full.png` của Malvok, (3) `full_pose_guide.png`.

```
Pixel art sprite of an original demon samurai, the Hellfire Samurai, with the design of the first attached
image: horned kabuto helmet, red oni mask with glowing eyes, black lamellar armour with glowing orange lava
cracks, spiked layered shoulder guards, tattered dark cloak, katana. Same pixel-art style, palette depth and
pixel size as the second attached image. Full body, facing right toward the enemy in a 3/4 view, in a low
battle guard: feet apart on one ground line, knees slightly bent, the near hand holds the katana low and
forward with the blade pointing down toward the ground in front of him, the far hand in a loose fist beside
the hip, not covering the chest. The sword does not cross the face or the chest. The blade has a glowing
orange edge but no flames. Draw on a 128 x 128 pixel grid, every pixel a sharp square, upscaled 16x to
2048 x 2048 with nearest neighbour: no anti-aliasing, no blur, about 16 colours, dark 1-pixel outline.
The character is about 100 pixels tall to the tip of the horns and stands on row 119, as in the third
attached guide. Plain white background, no shadow on the ground, no text, no flames around the body.
```

**Tấm bộ phận.** Đính kèm theo thứ tự: (1) ảnh đứng vừa duyệt, (2) `path.png` (tấm bộ phận Malvok), (3) `parts_sheet_template.png`.

```
Split the character of the first attached image into separate parts for a 2D cut-out skeleton rig, laid out
on one sheet like the second attached image and in the order of the third attached template. Use exactly the
same pixel size, palette and outline as the first image: every part is the same size as in the full pose.
Draw every part whole, including the areas that other parts cover in the full pose. Round the end of every
limb at its joints and extend it 3 to 4 pixels past the joint so the parts overlap when assembled.
Parts: HEAD (helmet, horns and mask), TORSO (chest and belly, no arms, no shoulder guards), PELVIS (belt),
SKIRT FRONT, SKIRT BACK, CAPE, SASH TAILS, NEAR-SHOULDER, FAR-SHOULDER, NEAR-UPPER ARM, NEAR-FOREARM,
NEAR-HAND GRIP (closed fist with a hole for the hilt), FAR-UPPER ARM, FAR-FOREARM, FAR-HAND GRIP,
FAR-HAND OPEN (palm open, fingers straight), NEAR-THIGH, NEAR-KNEE & SHIN, NEAR-FOOT, FAR-THIGH,
FAR-KNEE & SHIN, FAR-FOOT, KATANA (straight: hilt, guard and blade, no hand, no flames).
At least 4 pixels of empty space between parts, a small label beside each part that never touches it.
2048 x 2048, a 128 x 128 grid upscaled 16x, plain white background.
```

## 6. Mô tả động tác

Cột "Hiện tại" là động tác samurai đang có trong game. Ở cột "Bạn muốn", viết **giữ** nếu giữ nguyên, hoặc mô tả cách mới: người làm gì, kiếm đi hướng nào, có giữ nhịp ở đâu. Số nhát và thời điểm trúng đòn đã cố định trong trận, mình giữ nguyên. Việc lao tới địch và quay về do game làm; động tác chỉ cần tả thân người.

| Động tác | Hiện tại | Bạn muốn |
|---|---|---|
| Đứng thủ (lặp) | Thở nhẹ, kiếm giữ thế thủ | |
| Giơ kiếm chuẩn bị | Kiếm giơ ra sau đầu, hai tay đưa lên | |
| Song Trảm Vô Vỏ (đòn thường, 2 nhát) | Từ thế giơ kiếm, chém mạnh xuống, người nhoài tới | |
| Đỡ | Hất kiếm lên dựng đứng trước ngực, chạm kiếm địch tóe lửa; đà kiếm hất vũ khí địch sang bên, kết thúc giơ kiếm qua đầu | |
| Né | Ngả người lùi ra sau, kiếm thu về | |
| Bị đánh | Giật ngửa ra sau, đầu bật | |
| Phản Kích Địa Ngục | Từ thế giơ kiếm sau khi đỡ: gồng, ưỡn lưng, nhón gót sau, rồi một nhát chém trên đầu rất lớn, người hạ xuống thế tấn | |
| Ngã | Giật lùi, khuỵu gối, quỳ một gối, kiếm nằm đất, cúi đầu | |
| Diêm La Trảm (kết liễu) | Ngồi thấp, kiếm kéo ra sau vai, nhảy cao về trước, treo trên không một nhịp, chém rơi xuống kéo cả người xuống | |
| Xích Hỏa Liên Trảm (3 nhát) | Chém bổ xuống, chém ngược lên, lao tới chém quét ngang | |
| Huyết Hỏa Đao Khí | Đứng tại chỗ, kéo kiếm ra sau, giữ một nhịp, quét ngang rất nhanh và dậm chân tới để phóng đao khí | |
| Địa Ngục Xung Kích | Ngồi thấp, kiếm rút thấp sau lưng, lao xuyên qua địch với một nhát rút kiếm ngang | |
| Thiên Hỏa Phần Thành (5 đợt lửa) | Hai tay giơ kiếm, ưỡn người ra sau (giữ), vung qua đầu cắm mũi kiếm xuống đất trước mặt, cúi trên kiếm rung lên trong lúc cột lửa dâng | |
| Thế Thủ Luyện Ngục | Xoay kiếm đặt ngang trước ngực, mũi quay về phía tay kia; tay kia đặt lên giữa lưỡi, vuốt ra mũi kiếm, lửa lạnh chạy theo, rồi nhấc tay hất ra | |
| Tàn Tro Hấp Thụ | Tay kia vươn xa về phía địch, lòng bàn tay mở, nắm lại giật về ngực, ưỡn người hít lửa vào, kiếm buông thấp phía sau | |
| Nghịch Lân Phản Trảm | Hạ người rất thấp, kiếm kéo xuống phía sau, chém ngược lên chéo dữ dội, hất kiếm qua vai | |
| Bất Diệt Hỏa Thân | Giơ kiếm, cắm xuống trước mặt, dang rộng hai tay, ưỡn người gầm lên khi lửa bao thân, rồi rút kiếm | |
| Hỏa Ngục Dấu Ấn | Tay kia đưa lên trước ngực kết ấn, kiếm chĩa thấp ra trước (giữ), rồi lao tới đâm thẳng | |
| U Minh Bộ | Thụp người xuống, kiếm thu sát (biến mất), hiện ra sau lưng địch, đâm ngang | |
| Đoạn Hồn Trảm | Đứng thẳng bất động, kiếm dựng trước mặt (giữ lâu), lướt qua địch với một nhát chém ngang cực mạnh, rảy kiếm | |
| Khai Mở: A Tu La Giới | Ngồi sâu, nhảy cao, hai tay cầm kiếm lộn ngược trên đầu (treo), cắm mạnh xuống đất, quỳ trên kiếm cúi đầu | |

5 động tác của các chiêu cũ đã thay (Cinder Brand, Grudge Slash, Blood Oath, Burning Ward, Hellfire Eruption) không cần làm lại.

## 7. Mình làm gì khi nhận được

1. Cắt bộ phận từ chính ảnh đứng, để tư thế nghỉ khớp ảnh gốc đúng từng pixel; tấm bộ phận dùng để biết hình phần bị che.
2. Vẽ bù phần bị che, đặt điểm xoay ở khớp, dựng bộ xương.
3. Pilot trong bản sao dự án: đứng thủ, đánh thường, đỡ, né, bị đánh và Xích Hỏa Liên Trảm. Quét lỗ hở ở khớp trong mọi khung trước khi gửi.
4. Gửi GIF và ảnh để bạn duyệt. Duyệt xong mới làm các động tác còn lại và đưa vào game.
