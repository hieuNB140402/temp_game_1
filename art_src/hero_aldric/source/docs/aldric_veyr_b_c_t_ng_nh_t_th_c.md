# Aldric Veyr – Bức Tường Nhật Thực
*(Tên gốc tiếng Anh gợi ý: **Aldric Veyr – The Eclipse Bastion**)*

---

## 1. Câu chuyện & Mô tả Nhân vật

* **Phe phái & Xuất thân:** Chính diện mang nét phản anh hùng. Aldric từng là đội trưởng tiên phong của Quân Đoàn Thành Lũy Cổ trong đêm **Nhật Thực Đen** — thảm họa khiến cả đội cận vệ gục ngã dưới tro tàn và bóng tối. Ông là người hiếm hoi sống sót bước ra khỏi đống đổ nát, không phải nhờ ma thuật, mà nhờ ý chí thép và bộ giáp hộ vệ chưa từng gãy vụn.
* **Ý nghĩa "Nhật Thực U Ám":** Sắc tím than bám trên cặp giáp vai gai và mặt khiên không phải nguồn năng lượng hắc ám để bắn phép, mà là **dấu tro ám của lời nguyền Nhật Thực** nhuốm chết vào thép khi ông gánh chịu đòn sấm sét thay cho đồng đội cũ. Dù mang vẻ ngoài đáng sợ như một tử kỵ sĩ, Aldric vẫn trung thành tuyệt đối với lời thề bảo vệ kẻ yếu — chiến đấu thuần túy bằng sức nặng của sắt thép, khiên chắn và sức mạnh cơ bắp.
* **Phong cách chiến đấu:** Đấu sĩ hạng nặng cận chiến (*Heavy Bruiser / Counter Tank*). Trọng tâm là kiên nhẫn đỡ đòn bằng **Parry**, ép góc với **Giảm giáp / Chảy máu / Yếu ớt**, kiểm soát thanh **Break** và dồn năng lượng lên **6–9 điểm** để trút những nhát chém nặng tựa thiên thạch.

### Khối Neo Ngoại Hình Chuẩn *(Dùng làm Base Prompt cố định cho AI tạo sprite/animation)*
Để AI không đảo tay cầm vũ khí, không đổi màu giáp hay xoay nhân vật khi sinh ảnh/frame, hãy giữ cố định các mô tả sau trong mọi prompt:
* **Phong cách & Góc nhìn:** Pixel art sắc nét (crisp pixel clusters, dark outline, no soft blur, no anti-aliasing gradient), góc nhìn ngang 2D đặt nhân vật bên **trái**, **luôn quay mặt 3/4 về phía phải** (hướng về kẻ địch).
* **Trang bị cố định:**
  * Mũ sắt tròn màu thép xám sẫm, **2 sừng đồng cong lên**, sống mũi/che mặt chữ T bằng đồng, khe mắt tối.
  * Giáp vai lớn màu **tím sẫm có gai ngắn** và viền đồng; cẳng tay/găng thép sẫm viền đồng.
  * Áo phủ thân (*tabard*) **vải màu kem nhạt**, thắt lưng da nâu khóa tròn bằng đồng.
  * Giáp gối, ống chân và giày thép màu **đồng sẫm**.
* **Phân định tay cầm bắt buộc:**
  * **Tay phải (gần camera / phía trái thân trên ảnh):** Cầm **đại kiếm thép bản rộng** (chuôi gỗ bọc da nâu, chuôi tròn và đốc kiếm chữ thập bằng đồng, lưỡi thép xám sáng có mũi nhọn), bình thường hướng chéo xuống bên phải.
  * **Tay trái (xa camera / phía phải thân trên ảnh):** Mang **khiên lớn dáng dài** (*kite/heater shield*), **viền đồng dày**, **mặt phẳng tím than**.
* **Quy ước VFX thuần vật lý điện ảnh (Pixel Art):** Chỉ dùng hiệu ứng va chạm cơ học — *tia lửa thép* (trắng–vàng–cam sắc cạnh hình vuông/pixel dài), *vệt chém đặc* (pixel smear arc trắng bạc–xám khói), *sóng khí nén* (vòng tròn bậc thang màu trắng kem), *mảnh đá/gạch vỡ* (hạt pixel nâu xám văng tung tóe), *bụi mù pixel cuộn tròn*. Khi dùng đòn nặng (6–9 NL) và Ultimate, có thể hạ tối nền trời/cảnh vật (*dimmed eclipse lighting*) và chèn *impact frame* đen–trắng 1–2 khung hình để tăng lực điện ảnh, tuyệt đối không dùng phép thuật tím hay phóng kiếm khí tầm xa.

---

## 2. Cơ chế Cốt lõi & Trạng thái sử dụng

*Các chỉ số sát thương (% ATK), điểm **Break** (tham chiếu trên giả định thanh Break chuẩn của kẻ địch = 100 điểm), **Giáp ảo** (% HP tối đa) và **Hitstop** (tính theo chuẩn 60 FPS) là mốc ước lượng để bạn dễ cân bằng.*

* **Năng lượng (Tối đa 9):** Không tự hồi đầu lượt; **Dodge** thành công không hồi năng lượng. Nguồn hồi cơ bản gồm **Đánh thường (+1 NL)**, **Parry thành công (+1 NL)** và một số hiệu ứng liên kết của kỹ năng Nhánh 2–3.
* **Kỹ năng:** Tổng cộng 12 kỹ năng (**không có Cooldown**, chỉ giới hạn bằng mức năng lượng từ 1–9). Trước trận người chơi **chọn lắp 6 slot cố định** từ bộ 12 kỹ năng.
* **Điều kiện Stun & Ultimate:** Mọi đòn đánh thường, Parry và kỹ năng đều cộng điểm vào thanh **Break** của kẻ địch. Khi thanh Break đạt đầy, địch rơi vào **Stun** và mở khóa **Ultimate (0 NL)**.
* **Bộ 6 trạng thái cơ bản dùng chung:**
  * *Debuff lên địch:* **Giảm giáp** (+20% sát thương vật lý nhận vào) | **Chảy máu** (gây sát thương theo lượt, cộng dồn tối đa 5) | **Yếu ớt** (-25% sát thương địch gây ra).
  * *Buff lên Aldric:* **Giáp ảo** (lớp HP chặn đòn) | **Tăng công** (+20% đến +30% ATK) | **Phản đòn** (bị đánh trúng hoặc Parry sẽ lập tức đánh trả bằng 1 nhát chém 70% ATK + 12 Break).

---

## 3. Bộ 5 Hành động Cơ bản *(Không biến thể phụ, luôn giữ mặt hướng 3/4 phải)*

### 1. Idle *(Đứng chờ)*
* **Chuyển động nhân vật:** Hai chân dạng rộng ngang vai vững chãi, gối hơi chùng giữ trọng tâm thấp. Thân trên nhô lên – hạ xuống nhịp thở chậm rãi và nặng nề. Tay phải buông đại kiếm chéo thấp về phía phải (mũi kiếm dao động lên xuống rất nhẹ). Tay trái ôm sát chiếc khiên lớn phía trước/sườn phải. Đuôi áo vải kem khẽ đung đưa về phía sau bên trái như có gió nhẹ lùa qua.
* **VFX Pixel Art:** Tối giản — vài hạt bụi pixel nhỏ lững lờ trôi ngang nền đất cạnh đế giày đồng. Không có hào quang hay hiệu ứng phát sáng ma thuật.
* **SFX:** Tiếng thở trầm vang trong mũ sắt, tiếng kim loại khẽ cọ kẽo kẹt khi vai giáp dịch chuyển.

### 2. Trúng đòn *(Hit / Hurt)*
* **Chuyển động nhân vật:** Bị đẩy giật lùi ngắn về bên trái khoảng nửa bước chân. Thân trên hơi ngả ngửa ra sau, mũ sừng đồng giật ngược lên. Tay trái bị chấn bật chếch ra ngoài nhưng vẫn giữ khiên gắn sát cẳng tay. Tay phải giữ đại kiếm hơi chúc sâu xuống phía sau bên trái để giữ thăng bằng. Gót giày đồng trượt nhẹ trên sàn.
* **VFX Pixel Art:** 1 khung chớp trắng-đỏ nhạt phủ lên silhouette thân giáp (*damage flash*). Tại điểm chạm ngực/giáp vai bung ra 6–10 pixel tia lửa sắt màu trắng–vàng kèm đám bụi mảnh nhỏ bay bật về bên phải/trái. Dưới đế giày đồng trượt để lại 2–3 cụm bụi pixel xám.
* **Game Feel:** Hitstop 3–4 khung | Rung màn hình nhẹ ngang 1 nhịp | **SFX:** Tiếng va thép nặng chát chúa + tiếng thở hắt trầm.

### 3. Né đòn *(Dodge — Lùi nhanh về sau)*
* **Chuyển động nhân vật:** Chân sau (phía trái) đạp bật mạnh, cả thân người **trượt nhanh thẳng về bên trái** giữ thấp trọng tâm, lưng hơi ngả ngược để thu hẹp vùng va chạm nhưng mặt vẫn nhìn chằm chằm về phía phải (không quay lưng chạy). Khiên tay trái kéo ép sát che ngang ngực, đại kiếm tay phải thu chéo kéo sát hông/mặt đất. Đáp xuống bằng thế ghì vững chân trụ, đầu gối chùng lại.
* **VFX Pixel Art:** 2–3 bóng mờ dư ảnh (*afterimage*) màu xám xanh đơn sắc mờ dần phía sau lộ trình lùi. Một dải bụi mù pixel hình nêm dài cuốn sát mặt đất kéo theo từ vị trí đứng cũ sang vị trí mới. Vệt gió mỏng ngang màu trắng-xám lướt trước mũi khiên.
* **Game Feel:** Không hitstop | **SFX:** Tiếng gió rít nhanh (*whoosh*) hòa với tiếng đế giày sắt cà ken két trên mặt đá.

### 4. Parry *(Gạt đòn)*
* **Chuyển động nhân vật:** Đúng khoảnh khắc đòn địch chạm tới, Aldric xoay nhẹ cẳng tay trái đưa **mặt khiên lớn màu tím than viền đồng chắn thẳng vuông góc phía trước phải**, đồng thời chân sau ghì cắm sâu xuống đất chống lực. Cánh tay phải gập giữ đại kiếm tựa ngang phía sau bụng/sườn sẵn sàng phản thế. Cả người khựng lại chịu lực va rồi hất ngược nhẹ cổ tay trái đẩy trượt đòn đánh của địch lệch lên trên.
* **Cơ chế:** Chặn 100% sát thương, hồi **+1 Năng lượng**, gây khoảng **18 điểm Break** lên kẻ địch *(nếu có buff **Phản đòn**, tự nối sang nhát chém phản công)*.
* **VFX Pixel Art:** Tại mặt ngoài tấm khiên nổ bùng một **dấu sao/chữ thập ánh kim sắc nét màu trắng–vàng rực rỡ** (*pixel flare*). 1 khung *impact frame* trắng–đen chớp lóe quanh điểm chạm. Một vòng sóng khí nén pixel hẹp bật tỏa ngược sang phía kẻ địch, kèm chùm 15–20 tia lửa sắt vàng-cam văng hình rẻ quạt hướng lên trên và sang phải. Mặt đất dưới mũi giày sau nứt nhẹ vài vết pixel.
* **Game Feel:** Hitstop 7–9 khung (rất đã tay) | Rung màn hình sắc gọn kiểu giật ngang | **SFX:** Tiếng *"KENG!"* chuông đồng – thép dày vang dài chói tai.

### 5. Die *(Ngã gục)*
* **Chuyển động nhân vật:** Giữ nguyên góc nhìn 3/4 hướng phải. Chân trước khụy xuống đột ngột, Aldric **quỳ sụp cả hai gối** xuống nền đất. Tay phải buông lỏng khiến mũi đại kiếm cắm chống thẳng xuống sàn đá trước mặt để đỡ thân trên trong 1 khoảnh khắc ngắn trước khi trượt ra ngoài và ngã ngang nằm sát mặt đất. Tay trái buông nặng tấm khiên úp nghiêng về phía trước phải chạm nền. Mũ sắt gục cúi thấp nhìn xuống đất, vai thõng xuống bất động.
* **VFX Pixel Art:** Đám bụi pixel dày màu xám–nâu bùng thấp lan sang hai bên khi giáp đầu gối và cạnh khiên va xuống sàn đá. Vài tia lửa vụn yếu ớt tóe ra nơi mũi kiếm cọ xát mặt đất rồi tắt hẳn. Toàn bộ mảnh áo vải kem trải phẳng bất động.
* **Game Feel:** Hitstop 5 khung ở nhịp gục gối | Rung màn hình trầm đục | **SFX:** Tiếng giáp sắt đổ ầm xuống đá (*clatter–thud*) vang vọng rồi im bặt.

---

## 4. Đòn Đánh Thường *(0 NL | 1 Hit | Hồi +1 NL)*

### **Trảm Thiết Căn Bản**
* **Thông số & Liên kết:** **0 NL** | 1 hit | **100% ATK** | **8 Break** | Hồi **+1 Năng lượng** | Không Cooldown. Dùng để duy trì nhịp năng lượng mở các nhánh kỹ năng.
* **Chi tiết hành động (1 hit):**
  * **Hit 1 (Đại kiếm):** Aldric bước nhanh 1 nhịp ngắn áp sát về phải, cánh tay phải nâng kiếm ngang vai rồi bổ chéo xuống hướng sang phải vào thân trên địch, trong khi tay trái giữ khiên ép chặt bên mạn sườn giữ thăng bằng. Sau va chạm thu chân lùi gọn về vị trí ban đầu.
* **VFX Pixel Art:** Một vệt chém lưỡi liềm sắc nét (*pixel slash arc*) màu trắng–bạc lướt gọn đúng đường kiếm. Ngay điểm trúng bùng 6–8 pixel tia lửa thép màu trắng–vàng bắn chếch sang phải và vệt bụi mỏng dưới mũi giày trước.
* **Game Feel:** Hitstop 3 khung | Rung nhẹ 1 nhịp | **SFX:** Tiếng xé gió gọn (*swish*) + tiếng thép cắt kim loại/giáp (*clang*).

---

## 5. Bộ 12 Kỹ Năng Liên Kết *(4 Nhánh x 3 Kỹ Năng — Cooldown = 0)*

### Bảng tổng quan nhanh 12 kỹ năng

| # | Tên kỹ năng | Nhánh | NL | Hit | Sát thương | Break | Hiệu ứng chính & Vai trò nối chuỗi |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :--- |
| 1 | Lưỡi Cắt Rách Giáp | 1. Mở thế | 1 | 1 | 95% | 10 | Gây **Giảm giáp** (2 lượt) |
| 2 | Mũi Kiếm Xẻ Thịt | 1. Mở thế | 2 | 2 | 130% | 12 | Gây **Chảy máu** (2 stack); thêm +1 nếu địch **Giảm giáp** |
| 3 | Đập Cạnh Khiên Đè Thế | 1. Mở thế | 3 | 2 | 150% | 20 | Gây **Yếu ớt** (2 lượt); làm mới **Chảy máu** |
| 4 | Húc Thuẫn Đoạt Nhịp | 2. NL & Break | 1 | 1 | 80% | 24 | Hoàn **+2 NL** nếu địch dính **Giảm giáp / Yếu ớt** |
| 5 | Liên Kích Cán & Mũi | 2. NL & Break | 3 | 3 | 175% | 34 | Địch **Yếu ớt**: +12 Break & hoàn **+1 NL** |
| 6 | Chấn Địa Phá Sơn | 2. NL & Break | 4 | 2 | 210% | 48 | +25% Break nếu địch dính 2+ debuff; +1 NL nếu gây vỡ Break |
| 7 | Lập Trận Thành Lũy | 3. Thủ & Phản | 2 | 1 | 60% | 12 | Nhận **Giáp ảo** (30% HP) + **Tăng công** (+20%) |
| 8 | Giáp Sắt Phản Đòn | 3. Thủ & Phản | 3 | 1 | 90% | 16 | Nhận **Phản đòn** (2 lượt) + **Giáp ảo** (15% HP) |
| 9 | Khí Thế Chiến Trường | 3. Thủ & Phản | 4 | 2 | 180% | 26 | **Tăng công** (+30%, 2 lượt) + hồi NL theo buff thủ (tối đa +2) |
| 10 | Song Trảm Đổ Sập | 4. Kết liễu | 6 | 2 | 320% | 40 | +35% DMG khi địch **Giảm giáp**; kích nổ 1 stack **Chảy máu** |
| 11 | Phá Thiết Tam Liên | 4. Kết liễu | 7 | 3 | 390% | 55 | **Tăng công** x1.5; đổi **Giáp ảo** thành sát thương cộng thêm |
| 12 | Thiên Tru Thiết Trảm | 4. Kết liễu | 9 | 3 | 560% | 75 | Cộng hưởng toàn bộ **Giảm giáp, Chảy máu, Yếu ớt, Tăng công** |

---

### NHÁNH 1: Mở Thế & Phá Giáp *(Gieo Debuff nền tảng)*

#### Kỹ năng 1: **Lưỡi Cắt Rách Giáp** *(1 NL | 1 Hit)*
* **Thông số & Liên kết:** **95% ATK** | **10 Break** | Gây **Giảm giáp** (2 lượt — địch nhận +20% sát thương vật lý). *Kỹ năng rẻ nhất để mở màn mọi chuỗi tấn công.*
* **Diễn biến hành động & VFX (1 hit):**
  * **Hit 1 (Đại kiếm — Hất chéo lên):** Aldric bước dấn áp sát, hạ thấp đại kiếm tay phải sát nền đất phía trước đùi rồi **chém hất sắc lẹm chéo lên trên-phải** dọc theo sườn giáp địch, khiên tay trái khép sát thân bảo vệ trọng tâm. *VFX:* Vệt chém lưỡi liềm pixel mảnh, gắt màu trắng bạc có viền vàng rực ma sát thép. Tại điểm cắt văng tung 10–12 tia lửa thép dài và 3–4 mảnh vụn sắt xám văng chéo lên không; icon khiên nứt màu cam hiện nhanh trên người địch.
* **Game Feel:** Hitstop 4 khung | Rung nhẹ chéo lên | **SFX:** Tiếng kim loại rạch xoẹt sắc lạnh (*screech–slash*).

#### Kỹ năng 2: **Mũi Kiếm Xẻ Thịt** *(2 NL | 2 Hits)*
* **Thông số & Liên kết:** **130% ATK** *(60% + 70%)* | **12 Break** | Gây **Chảy máu** (2 cộng dồn, 3 lượt). *Liên kết:* Nếu địch đang dính **Giảm giáp**, **Hit 2** đặt thêm **+1 cộng dồn Chảy máu** (tổng 3).
* **Diễn biến hành động & VFX (2 hits):**
  * **Hit 1 (Đại kiếm — Đâm thẳng):** Bước đạp mạnh chân sau lao tới, tay phải duỗi thẳng **phóng mũi đại kiếm đâm xuyên ngang ngực** sang phải (mặt và vai giữ nguyên góc 3/4). *VFX:* Một hình nón luồng khí nén trắng xám bọc dọc lưỡi kiếm kèm mũi chớp sắc nhọn màu trắng–vàng ở đầu mũi kiếm xuyên vào thân địch.
  * **Hit 2 (Đại kiếm — Rạch kéo ngược):** Giữ nguyên khoảng cách sát, cổ tay phải gồng mạnh **giật kéo lưỡi kiếm rút chéo xuống dưới**, xé rạch ngang thân mục tiêu để tạo vết thương hở. *VFX:* Dải vệt xé màu trắng pha vệt đỏ sẫm dạng hạt pixel văng ngang theo đường rút kiếm, nối liền với bụi mịn bùng lên quanh chân trụ trước khi Aldric lùi về chỗ đứng.
* **Game Feel:** Hitstop 3 khung (Hit 1) / 5 khung (Hit 2) | Rung ngang sắc | **SFX:** *Thud–pierce* đâm sâu nối tiếp tiếng *rip–scrape* kim loại xé rách.

#### Kỹ năng 3: **Đập Cạnh Khiên Đè Thế** *(3 NL | 2 Hits)*
* **Thông số & Liên kết:** **150% ATK** *(65% + 85%)* | **20 Break** | Gây **Yếu ớt** (2 lượt — giảm 25% sát thương địch). *Liên kết:* Nếu địch đang có **Chảy máu**, làm mới toàn bộ thời lượng Chảy máu và cộng thêm **+10 Break**.
* **Diễn biến hành động & VFX (2 hits):**
  * **Hit 1 (Khiên — Húc cạnh dưới):** Aldric bước xông thẳng vào cự ly sát sườn, nâng tấm khiên tay trái nghiêng góc rồi **tống mạnh cạnh dưới viền đồng vào ngực/bụng địch** để dập tan thế đứng. *VFX:* Một vòng sóng khí nén dẹt màu trắng-xám nổ ngay giữa khe chạm giữa cạnh khiên và ngực địch, hất tung chùm hạt tia lửa vàng nhỏ và bụi nền.
  * **Hit 2 (Đại kiếm — Đập phẳng đè vai):** Ngay khi địch hơi khom lại, tay phải giơ đại kiếm lên cao rồi **giáng ngang mặt bản kiếm xuống đè mạnh lên vai/vũ khí địch** (đòn nặng đầm lực). *VFX:* Một tia chớp *pixel impact* hình chữ X màu trắng–cam kèm luồng bụi vỡ vụn hắt tỏa sang hai bên vai mục tiêu và 2 vết nứt nhỏ dưới đế giày địch.
* **Game Feel:** Hitstop 5 khung (Hit 1) / 6 khung (Hit 2) | Rung dọc xuống mạnh | **SFX:** Tiếng đập khiên trầm chắc (*boom–clang*) nối tiếp cú dội thép nặng đục.

---

### NHÁNH 2: Tích Năng Lượng & Phá Choáng *(Động cơ Break & Tempo)*

#### Kỹ năng 4: **Húc Thuẫn Đoạt Nhịp** *(1 NL | 1 Hit)*
* **Thông số & Liên kết:** **80% ATK** | **24 Break** | *Liên kết:* Hồi ngay **+1 Năng lượng** khi đánh trúng; nếu địch đang dính **Giảm giáp** hoặc **Yếu ớt**, hồi **+2 Năng lượng** (thực lãi +1 NL — động cơ nuôi năng lượng cực nhanh!).
* **Diễn biến hành động & VFX (1 hit):**
  * **Hit 1 (Khiên — Xung kích thẳng):** Giữ đại kiếm thấp ngang hông sau, Aldric đạp gót lao vọt ngang một đoạn ngắn về phải, dùng **toàn bộ mặt ngoài tím than viền đồng của khiên lớn húc thẳng** vào chính diện ngực địch như mũi xe phá thành. *VFX:* Vệt dư ảnh pixel xám mờ theo sau giáp lưng khi lao; tại mặt khiên va chạm bùng ra **vòng tròn khí nén lớn bậc thang màu trắng kem**, chùm tia lửa thép nổ tròn từ mép viền đồng và một dải đá vụn/bụi dài cày rạch dưới hai đế giày đồng.
* **Game Feel:** Hitstop 6 khung | Rung ngang giật mạnh | **SFX:** Tiếng va rầm trầm đục của cả tấm khiên sắt dày kèm âm thanh hồi năng lượng sắc gọn (*clack–chime*).

#### Kỹ năng 5: **Liên Kích Cán & Mũi** *(3 NL | 3 Hits)*
* **Thông số & Liên kết:** **175% ATK** *(40% + 55% + 80%)* | **34 Break** | *Liên kết:* Nếu địch đang dính **Yếu ớt**, cộng thêm **+12 Break** và hoàn trả **+1 Năng lượng**.
* **Diễn biến hành động & VFX (3 hits):**
  * **Hit 1 (Đốc kiếm đồng — Thúc cự ly gần):** Áp sát sườn địch, tay phải kéo sát cổ tay giơ **đốc chắn chữ thập bằng đồng (crossguard)** của thanh kiếm thúc thẳng ngang về phải vào mạn sườn địch *(giữ nguyên tay cầm, không lật ngược kiếm)*. *VFX:* Chùm tia lửa nhỏ sắc trắng và vòng chấn động li ti màu trắng kem ngay tại đốc đồng.
  * **Hit 2 (Cạnh trước khiên — Quẹt đập ngang):** Tay trái lập tức **đẩy ngang mép viền đồng phía trước tấm khiên** đập dập thẳng vào ngực địch đẩy hơi lùi nửa nhịp. *VFX:* Vệt quét đặc màu xám trắng theo cung ngắn, nổ tung hạt tia lửa vàng rời rạc.
  * **Hit 3 (Mũi kiếm — Đâm sâu kết chuỗi):** Dồn toàn bộ trọng lực chân sau đạp thẳng, tay phải **phóng mũi đại kiếm đâm cực mạnh** sâu về phải vào điểm vừa bị mở toang. *VFX:* Đường chớp mũi kiếm dài sắc bén màu trắng rực, 1 khung impact frame đen-trắng chớp tắt cực nhanh, sóng khí nén hình nón bung tỏa ngang ra phía sau vai địch kèm bụi mặt đất cuộn mạnh.
* **Game Feel:** Hitstop 3 khung (Hit 1–2) / 6 khung (Hit 3) | Rung liên hoàn tăng dần | **SFX:** Ba nhịp rõ rệt *bụp – rầm – PHẬP!* dứt khoát.

#### Kỹ năng 6: **Chấn Địa Phá Sơn** *(4 NL | 2 Hits)*
* **Thông số & Liên kết:** **210% ATK** *(80% + 130%)* | **48 Break** | *Liên kết:* Tăng **+25% điểm Break** nếu địch đang dính từ 2 debuff trở lên (**Giảm giáp / Chảy máu / Yếu ớt**). Nếu kỹ năng này làm **vỡ thanh Break (gây Stun)**, hồi ngay **+1 Năng lượng**.
* **Diễn biến hành động & VFX (2 hits):**
  * **Hit 1 (Khiên — Dộng đất cận chiến):** Lao sát tới ngay mũi chân kẻ địch, tay trái nhấc cao khiên lớn quá ngực rồi **dộng mạnh cạnh dưới viền đồng thẳng đứng xuống nền đá ngay sát chân địch** *(không phóng sóng xa — chấn động nổ ngay tại chỗ tiếp giáp cận chiến)*. *VFX:* Mặt đá pixel dưới chân địch vỡ tung thành 8–12 mảnh khối vuông màu xám–nâu bắn ngược lên đùi và ngực địch, bọc trong đám bụi cuộn đặc và vòng sóng nứt trên sàn.
  * **Hit 2 (Đại kiếm — Bổ dọc nghiền nát):** Tận dụng khoảnh khắc địch chới với giữa đám đá bụi, tay phải kéo đại kiếm thẳng đứng quá vai rồi **giáng bổ cực nặng thẳng xuống giữa đầu/ngực địch**. *VFX:* Vệt kiếm pixel dày bản màu trắng–bạc pha cam ma sát chạy dọc từ đỉnh đầu xuống sàn; **1 khung impact frame đen–trắng** toàn thân; mặt sàn nứt sâu hình sao, bụi mù và tia lửa vàng–trắng bắn cao quá đầu cả hai nhân vật.
* **Game Feel:** Hitstop 5 khung (Hit 1) / 8 khung (Hit 2) | Rung dọc cực nặng | **SFX:** Tiếng đập đất đá vỡ rầm trời nối tiếp nhát bổ sấm sét của lưỡi thép.

---

### NHÁNH 3: Thủ Thế & Phản Kích *(Sinh tồn, Giáp ảo & Phản đòn)*

#### Kỹ năng 7: **Lập Trận Thành Lũy** *(2 NL | 1 Hit)*
* **Thông số & Liên kết:** **60% ATK** | **12 Break** | Nhận **Giáp ảo** (30% HP tối đa, 2 lượt) + **Tăng công** (+20% ATK, 1 lượt). *Liên kết:* Nếu lượt trước vừa **Parry thành công**, nhận thêm **+15% Giáp ảo**.
* **Diễn biến hành động & VFX (1 hit):**
  * **Hit 1 (Khiên — Đẩy ngắn khóa thế):** Aldric nhích tới nửa bước **đẩy mặt khiên va gọn 1 nhịp** để đẩy địch giữ cự ly an toàn, rồi lập tức thu nửa bước chân **dập mạnh cạnh dưới khiên chạm chắc mặt sàn đá**, hạ thấp trọng tâm sau tấm khiên tím than viền đồng, đại kiếm giơ chếch sẵn sàng phía sau hông phải. *VFX:* Tại điểm đẩy có cụm khí nén trắng và vài tia lửa nhỏ; khi cạnh khiên ghim xuống đất, một **vòng sóng áp lực bụi thấp** lan sát quanh chân Aldric kèm đường viền ánh kim trắng–đồng lóe dọc mép tấm khiên (biểu thị lớp Giáp ảo vật lý đã dựng vững).
* **Game Feel:** Hitstop 3 khung | Rung trầm ngắn lúc dậm khiên | **SFX:** Tiếng đẩy khiên gọn nối tiếp tiếng cắm thép nặng xuống nền đá (*thump–lock*).

#### Kỹ năng 8: **Giáp Sắt Phản Đòn** *(3 NL | 1 Hit)*
* **Thông số & Liên kết:** **90% ATK** | **16 Break** | Nhận **Phản đòn** (2 lượt — mỗi khi bị đánh trúng hoặc Parry sẽ lập tức chém phản công 70% ATK + 12 Break) + **Giáp ảo** (15% HP tối đa).
* **Diễn biến hành động & VFX (1 hit):**
  * **Hit 1 (Cạnh khiên — Gạt đập khiêu khích):** Bước ngắn áp sát, tay trái **quẹt mạnh cạnh trước viền đồng tấm khiên** đập ngang vào phần tay/thân trước địch để phá nhịp, sau đó rút về tư thế nghiêng khiên nửa người trước ngực, tay phải đặt đại kiếm dọc sườn chĩa mũi sắc về phía trước sẵn sàng đâm trả. *VFX:* Vệt thép va lóe lên dọc mép đồng tấm khiên tạo chùm tia lửa dài trắng–vàng; ngay quanh viền lưỡi đại kiếm lóe 1 tia ánh thép mảnh sắc lạnh (*glint pixel star* hình chữ thập trắng) báo hiệu thế sẵn sàng phản công.
* **Game Feel:** Hitstop 4 khung | Rung ngang sắc | **SFX:** Tiếng kim loại cọ chát (*shing!*) đầy sắc bén.

#### Kỹ năng 9: **Khí Thế Chiến Trường** *(4 NL | 2 Hits)*
* **Thông số & Liên kết:** **180% ATK** *(80% + 100%)* | **26 Break** | Nhận **Tăng công** (+30% ATK, 2 lượt). *Liên kết:* Hồi ngay **+1 Năng lượng** cho mỗi trạng thái **Giáp ảo** hoặc **Phản đòn** đang tồn tại trên Aldric *(tối đa +2 NL)*. Nếu còn **Giáp ảo**, gây thêm **Yếu ớt** (1 lượt).
* **Diễn biến hành động & VFX (2 hits):**
  * *Nhịp mở ngắn:* Trước khi bước, tay phải khẽ đập mặt phẳng đại kiếm 1 nhịp dồn lực vào mặt khiên lóe chớp tia lửa vang dội.
  * **Hit 1 (Khiên — Húc ức dồn lực):** Lao nhanh tới áp sát, **đẩy cả mặt khiên lớn đập mạnh vào chính diện ngực địch** làm mục tiêu ngả vai. *VFX:* Một vòng khí nén pixel lớn trắng-kem bung tỏa rộng ép bẹp màn bụi trước mặt kèm tiếng vang áp suất không khí dồn dập.
  * **Hit 2 (Đại kiếm — Bổ chéo ép sàn):** Ngay nối nhịp húc, tay phải vung đại kiếm **chém chéo cực nặng từ trên xuống** ép thẳng vào vai/vũ khí địch, rồi ghì vững chân trụ. *VFX:* Vệt chém dày đặc màu trắng bạc viền vàng nóng bùng lên theo đường chéo; khi va chạm nổ 1 chùm tia lửa rực cam–trắng bay ngược sang phải và vòng gió bụi cuộn tròn dưới gót chân Aldric.
* **Game Feel:** Hitstop 4 khung (Hit 1) / 6 khung (Hit 2) | Rung mạnh chéo xuống | **SFX:** Tiếng gõ khiên *BOONG* vang rền như chuông trận nối tiếp cú húc thép + tiếng bổ rầm rộ.

---

### NHÁNH 4: Kết Liễu Trọng Lực *(6–9 Năng Lượng — Đòn điện ảnh cực mạnh)*

#### Kỹ năng 10: **Song Trảm Đổ Sập** *(6 NL | 2 Hits)*
* **Thông số & Liên kết:** **320% ATK** *(110% + 210%)* | **40 Break** | *Liên kết:* Gây thêm **+35% sát thương** nếu địch đang bị **Giảm giáp**. Nếu địch đang có **Chảy máu**, lập tức kích nổ sát thương còn lại của 1 cộng dồn Chảy máu ngay trên Hit 2.
* **Diễn biến hành động & VFX (2 hits):**
  * *Ánh sáng điện ảnh:* Nền màn hình hơi tối xuống (~20%) làm nổi bật đường viền kim loại đồng và thép của Aldric.
  * **Hit 1 (Khiên — Húc búa ngang):** Dồn toàn thân lao mạnh áp sát, tay trái **vung ngang mặt khiên nặng tựa búa tạ** từ sát ngực đẩy thẳng tới trước (phía phải) đập trực diện khiến thân địch chao đảo gập người. *VFX:* Vệt khói chuyển động hình nêm dày chạy theo rìa khiên; điểm va nổ **2 vòng sóng khí nén pixel xếp lớp**, tia lửa vàng-cam phun xối xả và bụi đất văng rộng hai bên.
  * **Hit 2 (Đại kiếm — Bổ chéo đổ sập):** Aldric ghì trụ chân trước, cánh tay phải kéo rộng đại kiếm ra phía sau vai phải lấy đà rồi **bổ chéo sầm xuống toàn lực**, chém sâu từ trên vai địch xuống tận mặt sàn đá. *VFX:* Vệt kiếm pixel cực rộng màu trắng rực viền xám khói; **2 khung impact frame đen–trắng** chớp gắt; tảng sàn đá pixel ngay dưới chân địch nứt vỡ tung thành hàng chục mảnh vuông sắc cạnh bay lên cao kèm cột bụi nâu xám dày đặc.
* **Game Feel:** Hitstop 6 khung (Hit 1) / 10 khung (Hit 2) | Rung màn hình mạnh toàn trục | **SFX:** Tiếng *RẦM!* xé gió trầm sâu kết hợp tiếng gạch đá sụp đổ vang vọng.

#### Kỹ năng 11: **Phá Thiết Tam Liên** *(7 NL | 3 Hits)*
* **Thông số & Liên kết:** **390% ATK** *(100% + 120% + 170%)* | **55 Break** | *Liên kết:* Hiệu ứng buff **Tăng công** được nhân **1.5 lần** cho chiêu này. Nếu Aldric đang có **Giáp ảo**, có thể hy sinh toàn bộ Giáp ảo để cộng thẳng **15% lượng Giáp ảo đó thành sát thương vật lý** vào Hit 3.
* **Diễn biến hành động & VFX (3 hits):**
  * *Ánh sáng điện ảnh:* Nền trời hạ tối (~30%) tạo tương phản sắc bén với sắc sáng thép trắng và lửa ma sát cam rực.
  * **Hit 1 (Đại kiếm — Đâm xuyên giáp):** Lao thành vệt dư ảnh pixel xám đen cắt nhanh qua mặt đất, tay phải **phóng mũi đại kiếm đâm thẳng cực mạnh** ngang ức địch. *VFX:* Mũi giáo khí nén pixel dài gấp đôi thân kiếm xuyên qua điểm chạm kèm chùm tia lửa bắn vọt ra phía sau kẻ địch.
  * **Hit 2 (Khiên — Húc ngược hất lên):** Rút kiếm về hông đồng thời tay trái hạ thấp khiên lớn rồi **húc tung cạnh trên & mặt khiên hất chéo từ dưới lên** như cú móc thép (*uppercut shield bash*) làm địch khẽ nhấc khỏi mặt đất. *VFX:* Vệt bụi và luồng khí đẩy dọc màu trắng xám dựng thẳng lên trời, mảnh tia lửa sắt vàng tỏa thành hình phễu hướng lên trên.
  * **Hit 3 (Đại kiếm — Bổ thẳng đứng ghim sàn):** Không xoay người, Aldric đạp bước chồm mạnh về trước, giơ cao đại kiếm thẳng đứng quá đầu rồi **bổ chẻ thẳng xuống** xuyên qua thân địch cắm mũi kiếm xuống mặt đá. *VFX:* Dải chém dọc khổng lồ trắng–bạc phủ đặc màn hình; **2 khung impact frame đen–trắng**; sóng xung kích kép tỏa tròn dưới đất bắn văng mảnh đá pixel cao quá vai cùng cơn gió bụi cuộn mù mịt.
* **Game Feel:** Hitstop 4 (Hit 1) / 5 (Hit 2) / 11 khung (Hit 3) | Rung mạnh theo nhịp đánh | **SFX:** Chuỗi 3 âm *PHẬP – BÙM – ĐOÀNG!* dồn dập kéo dài tiếng rung thép.

#### Kỹ năng 12: **Thiên Tru Thiết Trảm** *(9 NL | 3 Hits — Kỹ năng 9 NL tối thượng)*
* **Thông số & Liên kết:** **560% ATK** *(120% + 170% + 270%)* | **75 Break** | *Liên kết cộng hưởng toàn diện cả 4 nhánh:*
  * Địch dính **Giảm giáp** -> Bỏ qua thêm **20% phòng thủ cơ bản**.
  * Địch dính **Chảy máu** -> **+40% sát thương** riêng cho Hit 3.
  * Địch dính **Yếu ớt** -> **+20 Break** *(gần như đảm bảo làm vỡ Break nếu địch đã mất chút thanh trước đó, mở thẳng **Ultimate**!)*.
  * Aldric có **Tăng công** -> **+20% tổng sát thương** và khuếch đại VFX mảnh vỡ/lửa thép.
* **Diễn biến hành động & VFX (3 hits):**
  * *Ánh sáng điện ảnh (Pixel Art):* Nền cảnh hạ tối sâu (~50%) với hiệu ứng hạt bụi bay ngược nhẹ do lực gió trước khi lao, làm nổi bật ánh sáng trắng-đồng sắc nét viền quanh giáp sừng đồng và lưỡi đại kiếm thép.
  * **Hit 1 (Khiên — Đóng cọc nghiền trụ):** Phóng mình lao vút sát kẻ địch (3 bóng mờ dư ảnh pixel xám nối đuôi nhau), tay trái nhấc cao chiếc khiên lớn nghiêng góc rồi **dộng cả mặt phẳng và cạnh dưới chiếc khiên sầm xuống** vai/ngực và ghim trượt xuống nền đá sát mũi chân địch. *VFX:* Vòng chấn động dẹp khổng lồ cày vỡ cả mảng sàn đá pixel ngay dưới thân địch, 1 khung impact frame lóe sáng và chùm mảnh gạch văng tứ phía.
  * **Hit 2 (Đại kiếm — Hất trảm phá không):** Giữ nguyên chân trụ vững chãi, tay phải quét đại kiếm xuống sát mặt đất rồi **chém hất cực mạnh theo đường vòng cung ngược từ dưới lên trên-phải**, cuốn theo toàn bộ lực ma sát. *VFX:* Một dải lưỡi liềm pixel khổng lồ màu trắng bạc viền lửa ma sát cam–vàng rực cháy xé dọc màn hình lên tận mép trên, tung lên hàng chục hạt tia lửa sắt và mảnh đá vụn bay lơ lửng theo đường chém.
  * **Hit 3 (Đại kiếm — Thiết Trảm Thiên Lôi / Búa rìu hành quyết):** Mượn đà hất ngược, Aldric nhún gối **bật nhảy thẳng thấp về phía trước** *(giữ nguyên hoàn toàn hướng mặt 3/4 quay phải, tuyệt đối không xoay hay lộn vòng; khiên tay trái vẫn ôm sát bên sườn xa)*, tay phải vươn cao đại kiếm thẳng đứng quá đầu, rồi rơi tự do với toàn bộ sức nặng giáp thép **giáng bổ thẳng đứng** xuống thân địch cắm lút lưỡi kiếm xuống lòng đất! *VFX Đỉnh điểm:* **3 khung impact frame đen–trắng** chớp giật với các tia rạn nứt *lửa thép và khí nén* răng cưa trắng–vàng tỏa ra hình sao; **3 vòng sóng xung kích pixel nhiều tầng** bung lan khắp chiều ngang đấu trường; mặt đất vỡ thành các mảng đá pixel lớn–nhỏ bắn tung lên trời; đám mây bụi đất nâu–xám bùng cao che nửa khung hình trước khi từ từ lắng xuống để lộ Aldric rút nặng đại kiếm đứng thẳng thở dốc.
* **Game Feel:** Hitstop 6 (Hit 1) / 7 (Hit 2) / 14 khung (Hit 3) | Rung màn hình dữ dội có độ trễ giảm dần | **SFX:** Tiếng gió rít nặng nề + tiếng *RẦM – XOẠC – BÙMMMM!* vang dội sâu như tiếng sấm kim loại nổ ngay trong lồng ngực.

---

## 6. Ultimate *(Chỉ mở khi kẻ địch bị Stun | 0 NL | 4 Hits)*

### **Tuyệt Kỹ: Phán Quyết Thành Lũy** *(Bastion's Judgment)*
* **Thông số & Liên kết:** **0 NL** (yêu cầu địch đang **Stun**) | **4 Hits** | **680% ATK** *(110% + 130% + 160% + 280%)* | Bỏ qua 30% phòng thủ cơ bản. Mỗi loại debuff hiện có trên địch (**Giảm giáp / Chảy máu / Yếu ớt**) tăng thêm **+15% sát thương** (tối đa +45%). Sau khi kết thúc chiêu, địch thoát **Stun**, nhận **Giảm giáp** (1 lượt) và Aldric nhận **Giáp ảo** (15% HP tối đa).
* **Đoạn cắt cảnh điện ảnh Pixel Art (Trước Hit 1):** Màn hình zoom nhẹ vào Aldric và hạ tối toàn bộ hậu cảnh xuống tông xám-đen sâu như bầu trời giữa thời khắc **Nhật Thực** *(hình khối mặt trời đen với viền ánh sáng trắng–đồng mảnh phía xa chỉ mang tính ẩn dụ ánh sáng điện ảnh, không tạo tia phép thuật)*. Một đường sáng ánh thép hẹp lóe dọc cặp sừng đồng và sống lưỡi đại kiếm khi Aldric siết chặt quai khiên và ghì chân chuẩn bị xung phong.
* **Diễn biến hành động & VFX chi tiết từng hit (4 hits — luôn giữ hướng 3/4 phải, không xoay người):**
  * **Hit 1 — Xung Kích Phá Trụ (Khiên):** Aldric đạp vỡ cả tảng đá dưới chân trụ, phóng vút ngang qua sân đấu thành chuỗi 4 dư ảnh pixel trắng–xám, **đâm sầm mặt trước chiếc khiên lớn viền đồng** trực diện vào ngực kẻ địch đang bị Stun. *VFX:* Mặt đất sau lưng để lại dải vết cày dài; điểm chạm nổ bung vòng khí nén pixel màu trắng–kem rộng ngang nửa màn hình kèm chùm tia lửa thép cam–trắng rực rỡ và 1 khung chớp đen–trắng ngắn.
  * **Hit 2 — Hoành Trảm Cắt Gió (Đại kiếm):** Ghì chặt bàn chân sát trước mặt địch, tay phải kéo đại kiếm thấp sát hông rồi **quét chém ngang hết biên độ** từ trái–dưới qua phải–ngang thân địch bằng toàn bộ lực xoay khớp vai *(thân và mặt vẫn hướng sang phải, không xoay người!)*. *VFX:* Một dải pixel smear phẳng sắc lạnh trắng–bạc pha viền nóng cam rạch ngang qua cả khung hình, để lại dải bụi khí cắt ngang màn hình và 2 khung impact frame chớp gắt làm bật tung chùm tia lửa sắt dài sang bên phải.
  * **Hit 3 — Khai Sơn Đẩy Đá (Khiên dộng + Kiếm hất):** Tay trái **dộng mạnh cạnh dưới khiên xuống đất ngay trước mũi chân địch** hất văng đất đá lên cao; tích tắc sau, tay phải lập tức kéo đại kiếm **chém chéo ngược cực mạnh từ dưới lên trên**, hất thân kẻ địch bật nhấc nhẹ lên khỏi mặt đất giữa cơn mưa đá vỡ. *VFX:* Cột đá pixel vụn màu xám–nâu và đám bụi đặc bắn tung thẳng đứng lên mép trên khung hình; dải vệt kiếm ngược màu trắng rực lướt cắt qua giữa đám mảnh đá bắn tung tóe tia lửa.
  * **Hit 4 — Trảm Phán Quyết (Kết liễu bằng Đại kiếm):** Aldric nhún mạnh bật nhảy thẳng chếch lên không trung ngay phía trước kẻ địch *(ngực/mặt luôn quay 3/4 phải)*, giơ thẳng đại kiếm cao quá đỉnh đầu ngang đường viền mặt trời Nhật Thực phía xa, rồi **rơi bổ thẳng xuống giáng toàn bộ trọng lượng cơ thể và sức thép** xuyên qua người kẻ địch ghim thẳng lưỡi đại kiếm ngập xuống lòng nền đá! *VFX Đỉnh điểm:* Zoom-in 1 nhịp đúng khoảnh khắc va chạm; **4 khung impact frame đen–trắng** tương phản cực mạnh có hình bóng chữ thập ánh kim lóe trắng tại mũi kiếm; **3 vòng sóng xung kích pixel đồng tâm lớn dần** ép rạt toàn bộ bụi đất phủ kín hai bên mép màn hình; mặt đất dưới chân địch nổ tung thành những mảng khối đá pixel lớn văng tản ra tứ phía, kèm cơn mưa tia lửa thép cam–vàng rực rỡ rơi chậm xuống khi ánh sáng bầu trời dần hồi phục lại bình thường. Aldric từ từ nhổ thanh đại kiếm lên khỏi rãnh nứt đá, giật nhẹ bụi khỏi tấm khiên tím than và thu về tư thế *Idle*.
* **Game Feel:** Hitstop 5 (Hit 1) / 6 (Hit 2) / 7 (Hit 3) / **16 khung cực dài** (Hit 4) | Rung màn hình tăng dần đến cực đại ở Hit 4 kèm giật dọc mặt đất | **SFX:** Bắt đầu bằng tiếng trầm tĩnh lặng khi nền tối lại → tiếng rít xung kích *VÚT–RẦM* → tiếng lưỡi thép rạch gió sắc chói → tiếng đá nổ + chém dọc *BOOOOOM–KENG!* vang rền rồi tan dần theo tiếng sỏi rơi lách tách.

---

## 7. Gợi ý 3 Bộ Build 6 Slot Cố Định *(Để kiểm chứng độ liên kết của bộ 12 kỹ năng)*

* **Bộ 1 — Phá Giáp & Kết Liễu 9 NL *(Dồn sát thương tối đa)*:**
  `[1] Lưỡi Cắt Rách Giáp` · `[2] Mũi Kiếm Xẻ Thịt` · `[3] Đập Cạnh Khiên Đè Thế` · `[4] Húc Thuẫn Đoạt Nhịp` · `[9] Khí Thế Chiến Trường` · `[12] Thiên Tru Thiết Trảm`
  *Vòng lặp:* Phủ đủ 3 debuff (1–2–3) → dùng *(4)* nuôi năng lượng rẻ + Parry → bật *(9)* lấy Tăng công → xả *(12)* ăn trọn cả 4 hiệu ứng cộng hưởng và nối thẳng sang **Ultimate** nếu vỡ Break.
* **Bộ 2 — Thiết Bích Phản Công *(Bền bỉ, cực mạnh trước boss đánh nhiều hit)*:**
  `[1] Lưỡi Cắt Rách Giáp` · `[4] Húc Thuẫn Đoạt Nhịp` · `[7] Lập Trận Thành Lũy` · `[8] Giáp Sắt Phản Đòn` · `[9] Khí Thế Chiến Trường` · `[11] Phá Thiết Tam Liên`
  *Vòng lặp:* Dựng **Giáp ảo** & **Phản đòn** (7–8) → Parry liên tục để tích NL và bào Break ngoài lượt → kích *(9)* đổi buff thành thêm NL & Tăng công → hiến tế **Giáp ảo** dồn vào *(11)*.
* **Bộ 3 — Phá Choáng Tốc Độ *(Ép Stun nhanh để spam Ultimate)*:**
  `[1] Lưỡi Cắt Rách Giáp` · `[3] Đập Cạnh Khiên Đè Thế` · `[4] Húc Thuẫn Đoạt Nhịp` · `[5] Liên Kích Cán & Mũi` · `[6] Chấn Địa Phá Sơn` · `[10] Song Trảm Đổ Sập`
  *Vòng lặp:* Gieo Giảm giáp & Yếu ớt (1–3) → xoay vòng (4–5) lấy hoàn NL và nhồi Break cực nhanh → kết thúc bằng *(6)* lấy cú Break +1 NL mở **Ultimate**, hoặc xả *(10)* khi địch sắp gục.