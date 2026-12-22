# Hồ sơ Thiết kế Nhân vật: Althea Cineris (2D Pixel Art 64×64)

> **Tài liệu tham chiếu:** Game 1vs1 Turn-Based • Dark Fantasy • Tốc độ animation tham chiếu **12 FPS** (~83 ms/frame).  
> Các con số %, EN và số frame là mức đề xuất chuẩn để dễ tinh chỉnh khi đưa vào engine.

---

## 1. Hồ sơ nhân vật & Cốt truyện

* **Tên đầy đủ:** **Althea Cineris**
* **Danh hiệu:** *The Amethyst Warden* (Người Gác Thành Trì Thạch Anh Tím)
* **Vai trò & Phe phái:** Chính diện — Học giả cổ tự kiêm Pháp sư bảo hộ cuối cùng của *Sanctum of the Waning Moon* (Thánh điện Trăng Khuyết).
* **Bối cảnh (Lore):**
  Khi *Nguyệt Thực Đen* (*The Hollow Eclipse*) nuốt chửng thánh điện và biến toàn bộ ma lực thành tà hỏa thiêu rụi lý trí con người, Althea không chọn bỏ chạy mà thực hiện nghi thức cấm: **nuốt và phong ấn lõi ngọn lửa nguyền vào chính bàn tay trái cùng viên ngọc trong trượng lưỡi liềm**. Bề ngoài cô mang dáng vẻ của một phù thủy bóng đêm lạnh lùng, nhưng ngọn lửa tím trên tay cô (*Cinderfire*) thực chất là "lửa gạn đục" — chỉ thiêu cháy tha hóa và tà niệm. Althea giờ đây một mình canh giữ biên giới thành trì đã đổ nát, dùng kỷ luật của một học giả và sự tĩnh lặng tuyệt đối để gạt bỏ từng đòn chí mạng của kẻ địch, từng bước trả lại ánh sáng cho bầu trời nứt vỡ.
* **Tính cách & Khí chất:** Trầm tĩnh, nghiêm cẩn, quyết đoán; ít nói nhưng sẵn sàng lấy thân mình chắn trước hiểm họa. Trong chiến đấu, cô không bao giờ hoảng loạn hay xoay sở thừa thãi — mọi chuyển động đều gọn, sắc và đúng nhịp như một nghi thức.
* **Mô tả ngoại hình (khớp chặt asset pixel art):**
  * **Vị trí & hướng nhìn:** Luôn đứng bên trái màn hình, hướng mặt sang phải (dạng 3/4 nhìn ngang).
  * **Mũ chóp rộng (Cowl of the Crimson Horizon):** Tông tím đậm viền vàng, **lòng vành mũ đỏ thẫm/hồng cánh sen** phát ánh sáng bùa chú bảo hộ khi vận phép; đỉnh mũ treo **bùa kim cương tím** (*Sealing Charm*) dùng để đo độ ổn định của phong ấn.
  * **Tay phải (phía sau/trái ảnh) — Trượng trăng khuyết (*Astrolabe Staff*):** Thân gỗ/kim loại đen viền vàng, đầu gậy là **lưỡi liềm vàng** ôm chặt **ngọc cầu thạch anh tím**; chuôi gậy vót nhọn nạm bùa. Dùng để **Parry**, dựng khiên, gọi cổ tự và khai triển phép lớn.
  * **Tay trái (phía trước/phải ảnh) — Hỏa diễm tím (*Cinderfire*):** Lòng bàn tay luôn nâng một đốm lửa tím hồng lơ lửng — nguồn ra đòn nhanh tầm xa.
  * **Trang phục & bảng màu VFX gợi ý (xấp xỉ từ asset):**
    * Tím đêm: `#2A1744` (bóng & áo)
    * Tím ngọc: `#8F2BFF` (lõi phép)
    * Hồng cánh sen: `#C91F62` (nội lực vành nón & chiêu hồi phục/cảnh giới)
    * Vàng cổ: `#E6B84C` (viền giáp, cổ tự, tia Parry)
    * Trắng ánh trăng: `#F6EEFF` (điểm sáng va chạm/flash)

---

## 2. Cơ chế cốt lõi & Hệ thống liên kết

Vì kẻ địch **không có Parry/Dodge**, toàn bộ nhịp phòng thủ thuộc về người chơi (dùng **Parry** gạt đòn để tích EN và đẩy thanh Stun nhanh nhất, hoặc **Dodge** lùi lại né đòn khó). Bộ 12 kỹ năng vừa chơi mượt ngay khi mới mở 1–2 chiêu, vừa tạo chiều sâu khi người chơi tự chọn tối đa **6 slot** mang vào trận:

* **Năng lượng (Energy — Max 9):** Khởi đầu trận với **2 EN** (màn khó có thể đặt 3 EN). Đánh thường **`+1 EN`**, **Parry thành công `+1 EN`**, Dodge `0 EN`, **Ultimate `0 EN`** (chỉ kích hoạt khi địch đang `Stunned`).
* **Cơ chế Stun / Break:** Thanh Stun của địch đầy chủ yếu nhờ **Parry thành công** (nguồn chính, gợi ý ~25%–35%/lần tùy chiêu địch), kết hợp thêm **điểm Stun (Break Value)** từ các kỹ năng đánh dấu phá thế của Althea để chủ động "chốt" ngưỡng Stun.
* **Tài nguyên riêng trên Althea (Self-Stack):**
  * **`Moonwick`** *(tối đa 5 tầng)*: Tích tụ tàn lửa tím quanh tay và gậy. Mỗi tầng giữ lại tăng nhẹ sát thương phép (~4%/tầng); một số skill cao (`S06`, `S10`, `S12`, `ULT`) sẽ **tiêu hao `Moonwick`** để thêm hit, tăng Heal/Shield hoặc bùng nổ sát thương Stun.
* **Trạng thái tương thích với hệ thống game:**
  * *DoT:* **`Hexburn`** (tối đa 3 tầng, đốt máu đầu/cuối lượt địch trong 2–3 lượt).
  * *Synergy Debuff:* **`Moonmark`** (tối đa 1 tầng, dấu ấn trăng 3 lượt — kích nổ bởi `S08` hoặc `S12` để burst sát thương + Stun + hồi EN).
  * *Debuff chỉ số:* **`Enfeeble`** (giảm ATK địch), **`Fracture`** (giảm DEF địch).
  * *Shield:* **`Ward`** (khiên hấp thụ sát thương).
  * *Buff chỉ số:* **`Astral Might`** (tăng ATK bản thân), **`Iron Veil`** (tăng DEF bản thân).
  * *Counter:* **`Spellmirror`** (kéo dài 2 lượt, tối đa 2 lần kích hoạt — khi bị đánh trúng sẽ tự phản đòn 1 tia ngọc tím; **đặc biệt nếu Parry thành công khi đang giữ `Spellmirror`, tia phản công sẽ mạnh hơn và cộng điểm Stun cao**).
  * *Hồi phục:* **Heal** trực tiếp (`S06`, `ULT`) và **Lifesteal** hút máu từ sát thương gây ra (`S09`).

---

## 3. Quy tắc hoạt ảnh & 5 hành động cơ bản (64×64, không xoay nhân vật)

**Nguyên tắc khóa trục:** Chân Althea luôn neo trên mặt phẳng đứng bên trái hướng sang phải; **tuyệt đối không quay lưng, xoay 360° hay nhào lộn**. Chuyển động chỉ dùng: nâng/hạ 2 cánh tay, kéo trượng ra trước ngực (giữ mặt phẳng 2D), gập nhẹ đầu gối, trượt ngang theo trục X (khi Dodge/Hurt), bay lơ lửng thẳng đứng 2–5 px và dao động của tóc/váy/vành mũ/lửa tím.

1. **`Idle` (Đứng chờ — vòng lặp 6–8 frame, ~0.65–0.8s/chu kỳ):**
   * *Động tác:* Ngực phồng nhẹ theo nhịp thở (thân trên nhún 1 px), tóc tím dài và tà áo bay lượn chậm sang trái như có gió lạnh. Tay phải giữ trượng đứng vững, ngọc tím ở đầu gậy nhịp sáng tối; ngọn lửa tím trên tay trái bập bùng thành 2–3 đốm pixel nhỏ bay lên rồi tan. Nếu đang giữ **`Moonwick`**, mỗi tầng hiển thị 1 đốm lửa nhỏ lơ lửng quanh vành mũ/bờ vai.
2. **`Hurt` (Trúng đòn — 4 frame, ~0.33s):**
   * *Động tác:* Toàn thân giật lùi ~4–5 px sang trái theo trục X (không quay người), vai co nhẹ, trượng kéo sát về phía sau, mặt nhíu mắt; ngọn lửa tay trái chớp tắt mất 1 nhịp.
   * *VFX / Phản hồi:* Frame 1 lóe chớp trắng/tím nhạt trên thân sprite, 2–3 hạt pixel vàng-tím bung ra trước ngực; hitstop ~45 ms, rung màn hình nhẹ theo trục ngang. Frame cuối trượt trả về vị trí `Idle`.
3. **`Dodge` (Né đòn — 5–6 frame, ~0.42–0.5s):**
   * *Động tác:* Gập nhẹ gối, tay cầm trượng ép gọn sát hông, **trượt nhanh về sau ~14–18 px theo trục X** (đầu mũ hơi chúi thấp để né đòn trên cao, luôn nhìn thẳng về phía địch), lơ lửng nhẹ 1–2 px khỏi mặt đất rồi hãm phanh và trượt êm về chỗ cũ.
   * *VFX:* Để lại 2 bóng mờ tím sẫm (`afterimage` giảm dần opacity 60% → 25%) cùng dải bụi pixel tím/hồng ở gót giày. Khi né hụt đòn lớn: không có hitstop.
4. **`Parry` (Gạt đòn — 6 frame, ~0.5s; cửa sổ gạt chuẩn ở frame 2–3):**
   * *Động tác:* Tay phải **kéo cây trượng lưỡi liềm lên đặt chéo thẳng đứng ngay trước ngực** (bề mặt cong của lưỡi liềm hướng ra phía địch), tay trái khép gần chuôi gậy đỡ lực; thân hơi chùng xuống dồn trọng tâm. Khi gạt thành công, trượng giật nảy lên ~2 px theo lực va chạm.
   * *VFX:* Khi **Parry thành công**, tại đúng đỉnh lưỡi liềm bùng nổ một **vòng sóng vàng kim viền trắng + tia lửa hình chữ thập** (6–8 pixel tia xẹt ngang), ngọc tím lóe sáng đẩy ra 1 luồng khí ép ngược. Hitstop ~80–100 ms, rung màn hình mạnh kèm âm thanh kim loại–pha lê vang (*clang-chime*), hiển thị pop-up `+1 EN` và `+Stun` lên địch.
5. **`Die` (Gục ngã — 8 frame, giữ nguyên frame cuối, ~0.85–1.0s):**
   * *Động tác:* Giữ đúng mặt 3/4 nhìn phải (không xoay ngã ngửa ra sau). Frame 1–3: hai đầu gối khuỵu dần xuống đất, đầu cúi gằm để vành mũ rộng che khuất mắt. Frame 4–6: thân người sụp hẳn theo phương thẳng đứng xuống tà áo xòe ra thành vũng tối; tay phải nới lỏng để trượng trượt nghiêng cắm mũi xuống đất. Frame 7–8: bất động, đầu gục dưới vành nón.
   * *VFX:* Ngọn lửa tím tay trái rũ nhỏ rồi vỡ thành 5–6 đốm tro tím bay tan lên cao; viên ngọc trên trượng tối dần từ tím sáng sang tím than rồi tắt hẳn.

---

## 4. Tổng quan 1 Đánh thường + 12 Kĩ năng + 1 Ultimate

| Mã | Tên (English) | EN | Hit | Mở khóa | Vai trò / Trạng thái chính | Liên kết (`Moonwick` / Debuff) |
| :--- | :--- | :---: | :---: | :--- | :--- | :--- |
| **BA** | `Wick Flick` | 0 | 1 | Mặc định | Đánh thường hồi **`+1 EN`** | Giữ nhịp, không tốn tài nguyên |
| **S01** | `Warden's Spark` | 1 | 1 | **Mặc định #1** | DoT / Tích stack | Gắn **`Hexburn`** (2 lượt), **`+1 Moonwick`** |
| **S02** | `Gilded Aegis` | 2 | 0 | **Mặc định #2** | Shield / Phòng thủ | Tạo **`Ward`** + **`Iron Veil`** (2 lượt), **`+1 Moonwick`** |
| **S03** | `Moonmark Bolt` | 2 | 2 | Sớm | Đánh dấu / Stun nhẹ | Gắn **`Moonmark`** (3 lượt) |
| **S04** | `Cinder Lash` | 3 | 3 | Sớm | Multi-hit / Nuôi DoT | Địch có `Hexburn` → bonus dmg & làm mới thời gian |
| **S05** | `Searing Shackle` | 3 | 2 | Sớm | Debuff / Stun TB | Gắn **`Enfeeble`** + **`Fracture`** (2 lượt) |
| **S06** | `Crimson Mend` | 4 | 0 | Giữa | Hồi máu (`Heal`) | Tiêu tối đa 2 `Moonwick` → tăng Heal + thêm `Ward` nhẹ |
| **S07** | `Mirror of the Vigil` | 4 | 1 | Giữa | Mở đòn / Counter | Cấp **`Spellmirror`** (2 lượt), **`+1 Moonwick`** |
| **S08** | `Rift Execution` | 5 | 4 | Giữa | Burst / Kích nổ | Kích nổ **`Moonmark`** → bonus dmg + Stun + hoàn **`+1 EN`** |
| **S09** | `Sanctum Renewal` | 5 | 1 | Giữa–Muộn | Hút máu / Buff ATK | **Lifesteal** + **`Astral Might`** (3 lượt) + khuếch đại `Hexburn` |
| **S10** | `Astral Judgement` | 6 | 3 (+tối đa 3) | Muộn | Burst / Phá Stun | Gắn **`Fracture`**; tiêu tối đa 3 `Moonwick` → +1 hit phụ/tầng |
| **S11** | `Eclipse Crucible` | 7 | 5 | Muộn | Áp DoT + Debuff + Shield | Áp 2 tầng **`Hexburn`**, làm mới `Enfeeble`/`Fracture`, thêm `Ward` nhẹ |
| **S12** | `Sovereign Crescent` | 9 | 6 | Đỉnh cao | Nuke tối đa EN | Tiêu **toàn bộ `Moonwick`**, kích nổ cả `Hexburn` & `Moonmark`, Stun lớn, tự tạo `Ward` + `Astral Might` |
| **ULT** | `Sanctum of the Waning Moon` | 0\* | 7 | Khi địch Stun | Kết liễu (Finisher) | Tiêu tối đa 5 `Moonwick` tăng dmg; hồi HP nhẹ + `Ward` khi xong |

*\*`ULT` tốn 0 EN và chỉ sáng nút kích hoạt khi địch ở trạng thái `Stunned`.*

---

## 5. Mô tả chi tiết hành động (từng hit) & VFX

### Đòn đánh thường (Basic Attack)

* **`Wick Flick` | 0 EN | 1 Hit | +1 EN**
  * *Anticipation (2f, ~165 ms):* Tay trái hạ nhẹ về gần vai, ngọn lửa tím co gọn thành 1 hạt sáng trắng-tím.
  * *Cast (1f, ~83 ms):* Althea búng nhẹ cổ tay trái thẳng về phía trước (vai giữ nguyên, áo choàng lay nhẹ).
  * *Hit 1:* Một **tia lửa tím hình giọt nước** kèm đuôi pixel đỏ hồng bay ngang thẳng sang ngực địch. Khi va chạm, nổ thành 1 vòng sáng nhỏ 8–10 px và 4 tia bụi tím; hitstop ~35 ms, rung màn hình rất nhẹ, SFX tiếng búng lửa (*fwoosh-pop*).
  * *Recovery (2f, ~165 ms):* Tay trái thu về tư thế nâng lửa `Idle`, hồi `+1 EN`.

---

### Nhóm 1: Khởi đầu & Nền tảng (`S01`–`S05`)

* **`S01 — Warden's Spark` | 1 EN | 1 Hit | Mặc định #1**
  * *Vai trò:* Mở combo đốt máu rẻ nhất, luôn tích **`+1 Moonwick`** và gắn **`Hexburn`** (2 lượt, cộng dồn tối đa 3 tầng).
  * *Anticipation (3f, ~250 ms):* Tay trái giương cao hơn `Idle` một chút, ngọn lửa tím phồng to gấp rưỡi, vành mũ đỏ thẫm phản quang nhẹ.
  * *Cast (2f, ~165 ms):* Đẩy thẳng bàn tay mở ra phía trước, phóng 1 quả cầu lửa rỗng lõi hồng sáng kèm vòng tàn tro bay theo.
  * *Hit 1:* Quả cầu **đập vào địch rồi tách thành 3 mảnh tàn lửa bám quanh thân địch** tạo hiệu ứng **`Hexburn`** (nhấp nháy ngọn lửa tím nhỏ dưới chân/vai mục tiêu). Hitstop ~45 ms, SFX tiếng lửa bùng rát (*whoosh-crackle*).
  * *Recovery (3f, ~250 ms):* Hạ tay về `Idle`, 1 đốm lửa phụ tự bay lên nhập vào quanh vai Althea (`+1 Moonwick`).

* **`S02 — Gilded Aegis` | 2 EN | 0 Hit (Self-Buff) | Mặc định #2**
  * *Vai trò:* Tạo **`Ward`** (khiên hấp thụ dmg) + **`Iron Veil`** (tăng DEF 2 lượt) + **`+1 Moonwick`**.
  * *Anticipation (3f, ~250 ms):* Tay phải dựng thẳng cây trượng trước mặt, chuôi gậy gõ nhẹ 1 nhịp xuống mặt đất (bụi vàng bung ra tại điểm chạm).
  * *Cast / Active (5f, ~415 ms):* Ngọc tím trên đầu gậy sáng chói và phóng ra 3 **viên bùa kim cương viền vàng** quay ngang xung quanh Althea theo vòng elip (không xoay nhân vật, chỉ bùa xoay quanh trên lớp foreground/background). Sau đó vòng bùa dẹt lại thành **một mặt khiên bán nguyệt mỏng màu tím trong suốt viền vàng kim** phía trước người cô.
  * *VFX / Phản hồi:* Khi khiên khép xong có 1 tia sáng dọc quét từ đỉnh nón xuống gót chân báo hiệu **`Iron Veil`**, 1 đốm lửa bay quanh vai (`+1 Moonwick`). SFX tiếng chuông pha lê (*chime-hum*).
  * *Recovery (2f, ~165 ms):* Đưa trượng về vị trí gốc, mặt khiên mờ dần về dạng viền mảnh để không che nhân vật.

* **`S03 — Moonmark Bolt` | 2 EN | 2 Hits | Mở khóa sớm**
  * *Vai trò:* Tạo dấu ấn **`Moonmark`** (3 lượt) để dành kích nổ, kèm sát thương Stun nhẹ.
  * *Anticipation (3f, ~250 ms):* Tay phải nghiêng trượng hướng mũi lưỡi liềm ra trước, **2 bùa kim cương tím** hiện lơ lửng ngay phía trên và dưới đầu ngọc.
  * *Hit 1 (t+0 ms):* Bùa trên lao xéo theo đường cung cao xuống vai địch, nổ ra **nét chém sáng hình bán nguyệt ngược màu tím trắng** (`~10 px`). Hitstop ~35 ms, SFX (*zip-ting*).
  * *Hit 2 (t+250 ms, ~3f sau):* Bùa dưới lao vút theo đường ngang thấp trúng ngực địch, hai nét sáng ghép khít thành **biểu tượng trăng khuyết lồng kim cương (`Moonmark`)** nằm mờ trên thân mục tiêu. Hitstop ~50 ms, rung màn hình nhẹ, SFX (*crystallize*).
  * *Recovery (3f, ~250 ms):* Hơi thu gậy lại, tà áo phất nhẹ do dư chấn.

* **`S04 — Cinder Lash` | 3 EN | 3 Hits | Mở khóa sớm**
  * *Vai trò:* Đòn multi-hit tầm xa chủ lực đầu game; **nếu địch đang dính `Hexburn`**, mỗi hit cộng thêm sát thương nổ tím và **làm mới thời gian `Hexburn`**.
  * *Anticipation (3f, ~250 ms):* Tay trái kéo ngang trước ngực gom lửa tím thành một dải ruy-băng xoáy dài; thân hơi ngả ra sau ~2 px.
  * *Hit 1 (t+0 ms):* Búng cổ tay phóng **dải sóng lửa tầm thấp** quét ngang chân địch, bùng tia hồng cánh sen. Hitstop ~35 ms.
  * *Hit 2 (t+250 ms, ~3f sau):* Đẩy tay lên cao phóng **dải lửa tầm trung** cắt chéo từ dưới lên qua thân địch (đậm màu tím neon). Hitstop ~35 ms.
  * *Hit 3 (t+250 ms, ~3f sau):* Mở rộng cả bàn tay giải phóng **luồng sóng lửa hình liềm rộng nhất** phủ toàn bộ khung địch; nếu địch có `Hexburn`, tại Hit 3 xuất hiện thêm 1 vòng nổ nhỏ màu vàng-hồng đánh dấu gia hạn DoT. Hitstop ~60 ms, rung màn hình vừa, SFX 3 nhịp lửa vút (*whip-whip-BOOM*).
  * *Recovery (3f, ~250 ms):* Thu bàn tay lại, khói tím tản ra ở phía trước.

* **`S05 — Searing Shackle` | 3 EN | 2 Hits | Mở khóa sớm**
  * *Vai trò:* Kiểm soát chỉ số — gắn **`Enfeeble`** (ATK Down 2 lượt) + **`Fracture`** (DEF Down 2 lượt) + điểm Stun trung bình.
  * *Anticipation (4f, ~330 ms):* Hai tay cùng tham gia: tay phải nâng cao trượng làm sáng rực viên ngọc, tay trái ấn lòng bàn tay hướng xuống đất tạo vệt cổ tự đỏ hồng dưới chân địch.
  * *Hit 1 (t+0 ms):* Một **cổng không gian nhỏ** mở ngay dưới chân địch, phóng **2 sợi xích ma pháp màu vàng đen bốc lửa tím** quấn chéo ngang eo/tay địch rồi giật căng ra (`Enfeeble`). Hitstop ~55 ms, rung màn hình nhẹ, SFX tiếng xích kim loại giật (*clank-rattle*).
  * *Hit 2 (t+330 ms, ~4f sau):* 2 đầu xích lóe trắng rồi siết chặt vỡ vụn thành mảnh thủy tinh tím và bùa vàng vỡ (`Fracture`), cộng sát thương Stun trung bình. Hitstop ~70 ms, SFX (*chain-shatter*).
  * *Recovery (3f, ~250 ms):* Althea hạ cả hai tay về tư thế `Idle`, dư âm vòng cổ tự dưới chân địch mờ dần.

---

### Nhóm 2: Trung cấp — Sinh tồn, Phản đòn & Kích nổ (`S06`–`S09`)

* **`S06 — Crimson Mend` | 4 EN | 0 Hit (Heal) | Mở khóa giữa**
  * *Vai trò:* Hồi HP; **tự động tiêu hao tối đa 2 tầng `Moonwick`** — mỗi tầng tăng lượng hồi máu và tặng thêm 1 lớp **`Ward`** mỏng.
  * *Anticipation (3f, ~250 ms):* Althea khép mắt thanh thản, tay phải kéo đầu trượng sát gần trước vành mũ đỏ hồng, tay trái ép nhẹ lên ngực.
  * *Active / VFX (6f, ~500 ms):* Từ **vành mũ màu đỏ thẫm** tỏa xuống 1 vòng sáng hồng cánh sen kết hợp với dải hạt sáng vàng lơ lửng quanh chân. Dải hạt chảy xoáy ngược lên quanh thân cô; nếu có `Moonwick` bị tiêu hao, các đốm lửa tím quanh vai chuyển thành màu **hồng–trắng ấm** nhập vào lồng ngực để bùng thêm 1 vòng sóng `Ward` vàng mỏng. Pop-up `+HP` màu xanh ngọc/vàng sáng, SFX hợp âm harp–chuông trầm ấm.
  * *Recovery (3f, ~250 ms):* Mở mắt, hạ tay về `Idle`, vài hạt hồng còn vương nhẹ.

* **`S07 — Mirror of the Vigil` | 4 EN | 1 Hit + Counter | Mở khóa giữa**
  * *Vai trò:* Đánh phủ đầu nhanh + kích hoạt **`Spellmirror`** (2 lượt, tối đa 2 lần phản đòn). **Phản công khi bị đánh trúng hoặc Parry thành công** (khi Parry, tia phản trả gây thêm bonus dmg + Stun cao!).
  * *Anticipation (2f, ~165 ms):* Tay phải đẩy trượng chéo ra trước giống thế `Parry`, nhưng viên ngọc phát ánh sáng trắng tím tạo thành một **tấm gương phẳng lơ lửng** hình thoi viền vàng phía trước người.
  * *Hit 1 (t+0 ms):* Tấm gương nháy sáng rồi **bắn thẳng 1 tia laser tím mảnh** xé gió trúng ngực địch. Hitstop ~45 ms, SFX (*glass-zap*).
  * *Hiệu ứng duy trì (`Spellmirror`):* Phía sau vai/trước ngực Althea luôn giữ **1 viền gương thoi vàng mờ**. Mỗi khi bị đánh hoặc **Parry thành công** (nhất là Parry!), gương bật mở và bắn trả ngay lập tức 1 tia ngọc tím tức thì vào mặt địch (nhịp 0–1 hit ngắn, hitstop ~55 ms) kèm vụn gương văng.
  * *Recovery (3f, ~250 ms):* Đưa trượng về, `+1 Moonwick` bay lên quanh vai.

* **`S08 — Rift Execution` | 5 EN | 4 Hits | Mở khóa giữa**
  * *Vai trò:* Chiêu kích nổ chủ lực — mở 4 cổng không gian vây quanh địch. **Nếu địch có `Moonmark`**, Hit 4 kích nổ dấu ấn gây burst sát thương lớn + Stun cao + **hoàn `+1 EN`**.
  * *Anticipation (4f, ~330 ms):* Althea nâng nhẹ 2 px rời mặt đất; tay phải giương trượng vẽ 1 vòng sáng mỏng phía trên đầu, tay trái chỉ ngang về phía địch. Trong chớp mắt **4 khe nứt không gian dọc màu đen–hồng cánh sen** mở quanh 4 góc trên/dưới/trước/sau địch.
  * *Hit 1 (t+0 ms):* Từ khe nứt trái–trên phóng **1 mảnh trăng vàng** cắm chéo xuống vai địch. Hitstop ~35 ms.
  * *Hit 2 (t+165 ms, ~2f sau):* Từ khe nứt phải–dưới phóng **1 bùa kim cương tím lớn** lao ngược lên. Hitstop ~35 ms.
  * *Hit 3 (t+165 ms, ~2f sau):* Hai khe nứt trên cùng bắn đồng thời **2 lưỡi dao ánh sáng tím hồng** khép hình chữ X vào giữa mục tiêu. Hitstop ~45 ms.
  * *Hit 4 (t+250 ms, ~3f sau):* Khe nứt lớn nhất sau lưng địch nổ bung thành cột tia tím. **Nếu có `Moonmark`:** dấu ấn trăng khuyết trên thân địch sáng trắng lóa rồi **nổ tung thành vòng trăng vỡ màu vàng–tím** (rung màn hình mạnh, hitstop ~90 ms, cộng `+1 EN` bay về thanh năng lượng của Althea). SFX 3 tiếng xé không gian (*slash-zip*) kết bằng tiếng vỡ pha lê trầm (*SHATTER-BOOM*).
  * *Recovery (4f, ~330 ms):* Hạ người chạm đất êm ái, các khe nứt khép lại.

* **`S09 — Sanctum Renewal` | 5 EN | 1 Hit | Mở khóa giữa–muộn**
  * *Vai trò:* Vừa tấn công hút máu (**Lifesteal**), vừa tự buff **`Astral Might`** (tăng ATK 3 lượt), đồng thời khuếch đại/làm mới mọi tầng `Hexburn` đang có trên địch.
  * *Anticipation (4f, ~330 ms):* Tay trái đẩy ngược ra sau, tay phải hướng thẳng đầu trượng sang địch; một vòng tròn **cổ tự vàng mảnh** xoay chậm sau lưng Althea (mặt phẳng đứng song song màn hình, không xoay nhân vật).
  * *Hit 1 (t+0 ms):* Từ viên ngọc trên trượng phóng ra **một làn sóng xung kích bán nguyệt hồng–tím** quét xuyên qua địch. Ngay khi va chạm (t+120 ms), **3 dòng năng lượng hồng–vàng mảnh chảy ngược thành hình cung** từ ngực địch bay vút về ngọc trên gậy Althea để hồi máu (**Lifesteal**) và thắp sáng đường viền vàng trên áo cô (`Astral Might`). Hitstop ~65 ms, SFX (*pulse-siphon*).
  * *Recovery (4f, ~330 ms):* Hạ tay về `Idle`, để lại vầng hào quang vàng rất mờ dưới gót giày báo hiệu buff ATK.

---

### Nhóm 3: Cuối game & Đỉnh cao năng lượng (`S10`–`S12`)

* **`S10 — Astral Judgement` | 6 EN | 3 Hits (+ tối đa 3 hit phụ) | Mở khóa muộn**
  * *Vai trò:* Gọi thiên thạch mảnh trăng phá giáp (**`Fracture`**) & tích Stun lớn. **Tiêu hao tối đa 3 tầng `Moonwick`**: mỗi tầng chuyển hóa thành **+1 hit mảnh trăng phụ** xuyên qua địch!
  * *Anticipation (5f, ~415 ms):* Althea bay lơ lửng ~4 px lên không trung, tay phải dựng trượng thẳng lên trời, tay trái mở rộng gom các đốm lửa `Moonwick` lại rồi bắn thẳng lên khỏi đỉnh khung hình. Phía trên đầu địch xuất hiện **3 vòng tròn cổ tự tím–vàng** (chớp sáng càng rộng nếu tiêu thêm `Moonwick`).
  * *Hit 1 (t+0 ms):* **Thiên thạch đá tím viền vàng** đầu tiên rơi thẳng đứng, nổ bụi mặt đất cao. Hitstop ~45 ms, rung màn hình dọc.
  * *Hit 2 (t+250 ms, ~3f sau):* Thiên thạch thứ hai rơi chéo 15° từ góc trên trái xuống. Hitstop ~45 ms.
  * *Hit 3 (t+250 ms, ~3f sau):* Khối **thiên thạch trăng khuyết lớn nhất** dội xuống giữa địch gây nổ lan màu vàng–trắng và gắn **`Fracture`**. Hitstop ~75 ms, rung mạnh.
  * *Hit phụ (nếu có tiêu `Moonwick` — 1 đến 3 hit, cách nhau ~165 ms/2f):* Mỗi tầng `Moonwick` bị tiêu hóa tạo thành **1 mảnh trăng trắng–hồng** lao xéo cực nhanh nối tiếp ngay sau Hit 3, đẩy thanh Stun vọt mạnh. SFX tiếng thiên thạch rít từ cao (*whistle-CRASH* lặp dồn dập).
  * *Recovery (4f, ~330 ms):* Althea hạ xuống mặt đất, bụi sao tím rơi lả tả.

* **`S11 — Eclipse Crucible` | 7 EN | 5 Hits | Mở khóa muộn**
  * *Vai trò:* Chiêu nghi thức đa dụng cuối trận — áp ngay **2 tầng `Hexburn`**, làm mới `Enfeeble` & `Fracture`, đồng thời tự tạo 1 lớp **`Ward`** mỏng khi hoàn tất.
  * *Anticipation (6f, ~500 ms):* Tông nền chiến trường tối sầm lại ~25% như nhật thực; tay phải cắm nhẹ chuôi gậy xuống đất, **một vòng cổ tự lớn đỏ hồng–vàng** loang rộng dưới chân địch.
  * *Hit 1 (t+0 ms):* **4 sợi xích ma pháp** phóng thẳng từ 4 mép vòng cổ tự khóa chặt quanh mục tiêu. Hitstop ~40 ms.
  * *Hit 2 (t+200 ms):* Cột lửa tím thấp bùng cháy quanh mắt cá chân địch. Hitstop ~35 ms.
  * *Hit 3 (t+200 ms):* Cột lửa bốc cao ngang thắt lưng, chuyển sắc hồng rực (`Hexburn` tầng 1). Hitstop ~35 ms.
  * *Hit 4 (t+200 ms):* Cột lửa tím đen xoáy bùng qua đỉnh đầu địch, các ký tự vàng bay ra vỡ tung (`Hexburn` tầng 2 + làm mới `Enfeeble`/`Fracture`). Hitstop ~50 ms.
  * *Hit 5 (t+330 ms, ~4f sau):* Vòng cổ tự dưới đất **khép gập lại lên không trung thành quả cầu hắc–tím rồi bùng nổ** trong ánh chớp trắng–hồng. Từ vụ nổ, 1 dải sáng vàng mỏng chảy ngược về phía Althea dựng lên **`Ward`**. Hitstop ~90 ms, rung màn hình mạnh, SFX (*bass-drop + ritual-detonate*).
  * *Recovery (5f, ~415 ms):* Bầu trời sáng lại, tay trái lại bốc lên ngọn lửa `Idle`.

* **`S12 — Sovereign Crescent` | 9 EN | 6 Hits | Tối thượng**
  * *Vai trò:* Đỉnh cao tốn trọn thanh năng lượng — **tiêu hao TOÀN BỘ `Moonwick`**, **kích nổ tức thì cả `Hexburn` lẫn `Moonmark`** (tính sát thương cộng thêm cho mỗi tầng nổ), gây Stun khổng lồ, và tự cấp **`Ward` + `Astral Might`** (2 lượt) sau khi đánh.
  * *Anticipation (7f, ~580 ms):* Màn hình tối đi ~40%, Althea lơ lửng ~5 px rời đất, tóc dài và tà áo cuộn bay ngược sang trái. Tay phải nâng cao trượng tối đa hướng lên; **một vầng trăng lưỡi liềm khổng lồ màu vàng–tím** (dài bằng ~1.5× chiều cao nhân vật) hiện sừng sững sau lưng cô như hào quang; tay trái tụ toàn bộ `Moonwick` vào ngọc đầu gậy khiến nó rực trắng–tím.
  * *Hit 1 (t+0 ms):* 1 cơn mưa kim cương tím vụn chém xéo xuống địch dọn đường. Hitstop ~30 ms.
  * *Hit 2 (t+165 ms):* Cơn sóng lửa hồng cánh sen quét dọc từ dưới đất lên. Hitstop ~30 ms.
  * *Hit 3 (t+165 ms):* 2 mảnh trăng vàng chéo nhau cắt ngang mục tiêu (nhá chớp màn hình nhẹ). Hitstop ~40 ms.
  * *Hit 4 (t+200 ms):* **Kích nổ `Hexburn`** (nếu có): toàn bộ lửa trên thân địch co lại rồi nổ thành vòng tròn hồng rực. Hitstop ~50 ms.
  * *Hit 5 (t+200 ms):* **Kích nổ `Moonmark`** (nếu có): dấu ấn trăng nổ ra các tia sáng vàng xuyên góc. Hitstop ~60 ms.
  * *Hit 6 (t+415 ms, ~5f sau):* Althea vung mạnh tay phải hạ chéo trượng xuống — **vầng trăng lưỡi liềm khổng lồ phía sau tách ra, phóng ngang qua toàn màn hình** chẻ đôi vùng không gian quanh địch kèm đường chém trắng–vàng sắc lẹm và vụ nổ nhật thực. Hitstop ~110 ms, rung màn hình tối đa, SFX (*eclipse-slash + cathedral-bell*).
  * *Recovery (6f, ~500 ms):* Dải ánh sáng vàng còn lại cuộn quanh Althea tạo `Ward` & `Astral Might`, cô đáp nhẹ chân xuống nền và thu trượng về `Idle`.

---

### Ultimate (Chỉ kích hoạt khi địch `Stunned`)

* **`ULT — Sanctum of the Waning Moon` | 0 EN | 7 Hits | Finisher**
  * *Vai trò:* Phần thưởng khi bạn tích đủ Stun (chủ yếu bằng **Parry**). **Tiêu hao tối đa 5 tầng `Moonwick`** (mỗi tầng tăng mạnh sát thương Hit 7 cuối cùng); kết thúc đòn tự **hồi nhẹ HP và tạo lớp `Ward` bảo vệ**.
  * *Anticipation (7f, ~580 ms):* Đèn nền sân khấu tắt phụt xuống sắc xanh–đen đêm thẳm, chỉ còn **vành mũ đỏ hồng, ngọc gậy tím và ánh viền vàng** trên người Althea phát sáng nổi bật. Hai cánh tay dang mở ngang (luôn quay mặt phải): tay phải nâng trượng lên ngang trán, tay trái đẩy lửa tím bay cao biến thành **vầng nhật thực thu nhỏ** ngay phía trên địch. Toàn bộ `Moonwick` bay thẳng vào vầng nhật thực.
  * *Hit 1 (t+0 ms):* Một sợi xích ánh trăng rơi cắm thẳng khóa địch ở tâm màn hình. Hitstop ~35 ms.
  * *Hit 2–5 (4 hit liên hoàn, cách nhau ~125 ms / ~1.5f):* 4 **cánh hoa bùa kim cương tím–hồng–vàng** phóng ra từ 4 hướng chụm vào ngực địch (mỗi hit nháy flash tím/trắng xen kẽ, tạo nhịp chém cực đã mắt).
  * *Hit 6 (t+250 ms, ~3f sau):* Vầng nhật thực phía trên bắn **1 chùm tia cột sáng tím đặc (laser cổ tự)** dội thẳng xuống mặt đất bao trùm mục tiêu. Hitstop ~70 ms, rung dọc liên hồi.
  * *Hit 7 — Finisher (t+415 ms, ~5f sau):* Althea hạ mạnh bàn tay trái xuống — **một vầng trăng khuyết vàng kim khổng lồ khép lại ngang cổ/giữa màn hình**, cắt xuyên chùm sáng khiến toàn bộ cột tia **vỡ tan thành màn sao bụi trắng–hồng–vàng** phủ kín khung ảnh. (Cường độ chớp nổ tỉ lệ theo số `Moonwick` đã tiêu). Hitstop ~130 ms, flash trắng 1 frame, rung màn hình tối đa, SFX tiếng chuông nhà thờ ngân sâu hòa âm vỡ pha lê (*REQUEM-SHATTER*).
  * *Recovery (6f, ~500 ms):* Althea đứng lại vững vàng trên nền đất đang sáng dần, vài tia vàng từ vụ nổ bay về ngực hồi nhẹ HP và dựng lên vòng khiên `Ward` mỏng.

---

## 6. Gợi ý 3 cách phối bộ trang bị (tối đa 6 Slot mang vào trận)

Vì người chơi mang tối đa **6 trong 12 kĩ năng**, có thể tự chọn lối đánh theo boss:

* **Bộ khởi đầu & kiểm soát cân bằng (An toàn):** `S01 Warden's Spark` + `S02 Gilded Aegis` + `S03 Moonmark Bolt` + `S04 Cinder Lash` + `S05 Searing Shackle` + `S06 Crimson Mend` — nuôi `Hexburn`, hạ công/giáp địch, có đủ khiên & hồi máu để làm quen nhịp Parry.
* **Bộ Thợ săn Parry & Phá Stun (`Counter Break`):** `S02 Gilded Aegis` + `S03 Moonmark Bolt` + `S05 Searing Shackle` + `S07 Mirror of the Vigil` + `S08 Rift Execution` + `S10 Astral Judgement` — tận dụng `Spellmirror` phản đòn khi Parry + kích nổ `Moonmark` lấy lại EN + dồn `Moonwick` phá Stun tung `ULT` liên tục.
* **Bộ Hỏa ngục & Nổ 9 EN (`Eclipse Burst`):** `S01 Warden's Spark` + `S04 Cinder Lash` + `S06 Crimson Mend` + `S09 Sanctum Renewal` + `S11 Eclipse Crucible` + `S12 Sovereign Crescent` — trụ đường dài bằng Lifesteal/Heal + dồn tối đa `Hexburn` & `Moonwick` để kết thúc bằng pha 6 hit của `S12`.