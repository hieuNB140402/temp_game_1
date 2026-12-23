# THIẾT KẾ NHÂN VẬT: VALERIA VEYR (2D PIXEL ART 64×64)

## 1. Hồ sơ nhân vật

* **Tên nhân vật:** **Valeria Veyr** *(Biệt danh: **The Scarlet Executioner** – Đao Phủ Đỏ Thẫm)*
* **Vai trò:** Duelist / Breaker *(Đấu sĩ áp sát – Phá thế & Chảy máu)*
* **Tính cách:** Lạnh lùng, thực dụng, quyết đoán và mang nỗi ám ảnh với sự hoàn hảo trong từng nhát kiếm. Cô không tin vào lời cầu nguyện hay phép thuật màu mè; với Valeria, sinh mạng chỉ được đo bằng nhịp đập của mạch máu và độ sắc của lưỡi thép.
* **Bối cảnh (Dark Fantasy):**
  Từng là kỵ sĩ tinh nhuệ của **Dòng Tu Thánh Kiếm Đen**, Valeria bị chính giáo hội phản bội và đày ải xuống **Vực Tro Tàn (The Ashen Pit)** vì từ chối hiến tế đồng đội trong một nghi lễ hắc ám. Để sống sót qua hàng trăm cuộc tử chiến sinh tồn, cô khoác lên mình bộ giáp bạc nứt vỡ, nhuộm đỏ chiếc áo choàng rách bằng chính máu của kẻ thù và rèn luyện kiếm thuật *Crimson Edge* — môn kiếm kỹ không dùng để giết nhanh, mà để **cắt đứt gân mạch, ép kẻ thù quỳ gối rồi mới kết liễu**. Giờ đây, cô bước lên đấu trường không phải để tìm vinh quang, mà để truy sát những kẻ đứng sau lời nguyền của mình.
* **Tông màu VFX chủ đạo (đồng bộ asset 64×64):**
  * **Màu chính:** **Đỏ thẫm (Crimson)** và **Trắng bạc/Thép sắc (Steel White)** — hòa quyện hoàn hảo với thanh kiếm bản vừa và chiếc áo choàng đỏ.
  * **Điểm nhấn:** **Tia lửa Vàng kim (Gold Sparks)** khi kiếm va chạm hoặc kích nổ **Posture Break / Parry** (ăn khớp với viền giáp vàng của nhân vật).

---

## 2. Cơ chế cốt lõi & Nhịp năng lượng (Max 9)

* **Tài nguyên riêng: Huyết Ấn (*Crimson Mark*)**
  * Tối đa **5 tầng** tích trên người kẻ địch.
  * Mỗi tầng Huyết Ấn giúp kẻ địch nhận **Chảy Máu (Bleed)** nhẹ ở đầu lượt và là **chìa khóa liên kết** để kích hoạt sát thương cộng thêm, phá **Posture** hoặc hồi lại năng lượng cho các kỹ năng hạng nặng.
* **Cách hồi Năng lượng (EN - Max 9):**
  * Đánh thường: **+1 EN**
  * **Parry** thành công: **+1 EN** *(kèm +1 tầng **Huyết Ấn** lên địch và tăng mạnh thanh Posture/Stun của địch)*
  * Một số kỹ năng *Khởi thế / Kết nối* giúp hồi nhẹ hoặc hoàn trả EN khi tiêu thụ **Huyết Ấn**.
* **Phân bổ chi phí 12 kỹ năng (tối ưu cho nhịp đánh thường +1 / Parry +1):**
  * **4 kỹ năng Khởi Thế / Rẻ (1–2 EN):** Tích **Huyết Ấn**, cấu rỉa **Posture**, giữ nhịp liên hoàn.
  * **4 kỹ năng Trung Thế (3–4 EN):** Đa hit, phá giáp/phá thế mạnh, chuyển hóa trạng thái.
  * **4 kỹ năng Kết Liễu / Nặng (5–7 EN):** Tiêu thụ **Huyết Ấn** để bùng nổ sát thương và đẩy nhanh thanh **Stun**.
* **Quy ước di chuyển (Không xoay người / không lật lưng):**
  * Kết hợp **Lướt ngang (Dash)** thẳng tới áp sát địch rồi **Bật lùi nhanh (Backstep)** về vị trí cũ giữ nguyên mặt hướng về phía địch (side-profile), kết hợp **Phóng kiếm khí** ở một số chiêu trung/tầm xa.

---

## 3. Các hành động cơ bản (Animation 64×64)

| Hành động | Mô tả chuyển động (giữ nguyên hướng nhìn) | Hiệu ứng VFX & Cảm giác |
| :--- | :--- | :--- |
| **Idle** | Đứng thế thủ chân trước chân sau như ảnh gốc; ngực thở nhịp đều, mũi kiếm hơi nhấp nhô, tà áo choàng đỏ và đuôi tóc dài bay nhẹ về sau. | Không có VFX thừa; giữ silhouette gọn, rõ độ sắc của thanh kiếm. |
| **Hit (Trúng đòn)** | Thân trên khựng mạnh lùi ra sau 2–3 pixel, vai gồng lên, kiếm hạ thấp thoáng rung, áo choàng hất ngược về trước rồi giật lại. | Chớp sáng trắng/đỏ 1–2 frame trên thân, 3–4 tia lửa nhỏ văng ra theo hướng lực đòn. |
| **Dodge (Né đòn)** | Khuỵu nhẹ gối rồi **lướt lùi nhanh về sau** theo trục ngang (vẫn nhìn thẳng về địch), áo choàng duỗi thẳng nằm ngang, sau đó bước trượt lại vị trí cũ. | Để lại 2 bóng mờ (afterimage) màu xám đỏ và vệt bụi mỏng dưới mũi giày. |
| **Parry (Gạt đòn)** | Dựng chéo thanh kiếm lên trước ngực bằng hai tay, khựng cứng 2 frame khi va chạm, đẩy mũi kiếm hất nhẹ lên phía trước (không xoay người). | **Vòng sáng vàng kim + tia lửa chữ X** nổ tại điểm giao kiếm; kèm màn hình rung nhẹ (hit-stop) tạo cảm giác nặng tay. |
| **Die (Gục ngã)** | Mũi kiếm cắm xuống đất để chống đỡ trong 1 nhịp ngắn, đầu gục xuống, rồi cơ thể trượt ngã quỵ một gối và nằm sấp nhẹ sang bên, áo choàng phủ xuống che một phần giáp. | Các hạt tàn đỏ rơi chậm từ thanh kiếm xuống mặt đất. |

---

## 4. Đòn đánh thường & Ultimate

### Đánh thường: **Veyr Strike** *(Hồi +1 EN)*
* **Liên kết:** Tạo nền tảng năng lượng và mở nhịp áp sát.
* **Hành động & VFX (1 Hit):** Valeria lướt ngắn tới nửa bước, vung kiếm chém chéo từ trên phải xuống dưới trái bằng cả hai tay rồi thu kiếm lùi nhanh về thế thủ gốc.
* **Hiệu ứng:** Vệt chém hình lưỡi liềm mảnh màu **trắng bạc**, mép ngoài có viền **đỏ thẫm** rất nhẹ. Trúng đích nổ 3–4 tia lửa thép trắng.

### Ultimate: **Sovereign Execution** *(Mở khóa khi địch bị **STUN** | Tiêu hao 0 EN / toàn bộ Huyết Ấn)*
* **Liên kết:** Kết thúc chuỗi phá **Posture**, kích nổ toàn bộ **Huyết Ấn** trên người địch.
* **Hành động & VFX (4 Hits — giữ mặt hướng về địch):**
  * **Hit 1 (Lao xuyên):** Valeria hạ thấp trọng tâm rồi phóng vọt tới trước (dừng ngay trước mặt địch), kéo theo vệt kiếm ngang sắc lẹm cắt qua ngực địch. VFX: Đường chỉ **đỏ rực – trắng sáng** nằm ngang xé không gian.
  * **Hit 2 (Thượng trảm):** Hất mạnh thanh kiếm từ dưới lên trên bằng hai tay làm áo choàng tung cao. VFX: Sóng chém bán nguyệt **đỏ thẫm viền vàng kim** bắn thẳng lên trời.
  * **Hit 3 (Trọng kích):** Nhảy nhẹ tại chỗ rồi bổ thẳng thanh kiếm từ đỉnh đầu xuống đúng ngực địch. VFX: Cột kiếm khí dọc giáng xuống kèm **tia sét vàng kim** và chấn động mặt đất.
  * **Hit 4 (Huyết bạo & Thu thế):** Valeria **bật lùi xa** về vị trí ban đầu, cắm nhẹ mũi kiếm vào không trung rồi giật ngang. Toàn bộ **Huyết Ấn** trên địch đồng loạt phát nổ thành một chữ **X khổng lồ màu đỏ đen** kèm vụ nổ tàn máu và tia sáng vàng.

---

## 5. Bộ 12 Kỹ năng liên kết (Synergy)

### Nhóm A: Khởi Thế & Tích Huyết Ấn (1–2 EN)

#### 1. Crimson Nib *(1 EN | 1 Hit | +1 Huyết Ấn)*
* **Hành động:** Đứng tại chỗ đâm thẳng thanh kiếm về trước một nhịp nhanh gọn (lunge tại chỗ), vai nghiêng theo lưỡi kiếm.
* **VFX:** Mũi giáo khí sắc nhọn màu **bạc đỏ** phóng dài thêm nửa thân kiếm, để lại vết xước đỏ nhỏ trên địch.
* **Liên kết:** Chiêu rẻ nhất để duy trì và cộng dồn **Huyết Ấn**.

#### 2. Riposte Cut *(1 EN | 1 Hit | Phản công)*
* **Hành động:** Thu kiếm sát vai như lấy đà, sau đó chém ngang cực nhanh và hất tà áo choàng về sau.
* **VFX:** Vệt chém ngang **trắng bạc** cực gọn, nếu dùng ngay sau khi **Parry** thành công ở lượt trước sẽ lóe **tia sáng vàng kim**.
* **Liên kết:** Nếu vừa **Parry** thành công, chiêu này gây **gấp đôi sát thương Posture** và đặt thêm **+1 Huyết Ấn**.

#### 3. Scarlet Wave *(2 EN | 1 Hit | Tầm xa)*
* **Hành động:** Đứng yên tại chỗ, bước chân trước nhún nhẹ và vung kiếm chéo từ dưới lên để phóng kiếm khí bay thẳng về phía địch.
* **VFX:** Một lưỡi liềm kiếm khí màu **đỏ thẫm** có lõi **trắng bạc** bay ngang màn hình, kéo theo bụi tàn đỏ.
* **Liên kết:** Nếu địch đang có từ **2 Huyết Ấn** trở lên, sóng kiếm tự động gây **+15% sát thương Posture**.

#### 4. Tendon Slice *(2 EN | 2 Hits | Gây suy yếu)*
* **Hành động:** Lướt nhanh tới trước chân địch:
  * **Hit 1:** Chém sượt từ dưới thấp lên.
  * **Hit 2:** Kéo ngược lưỡi kiếm về ngang bụng rồi bật lùi ngay.
* **VFX:** Hai vệt chém chéo nhỏ hình **chữ V màu đỏ tươi** sát mặt đất kèm tia lửa thép va giáp.
* **Liên kết:** Đặt **+1 Huyết Ấn** và khiến địch bị giảm nhẹ lực đánh trong 1 lượt (hỗ trợ người chơi dễ **Parry** hơn).

---

### Nhóm B: Trung Thế – Đa Hit & Phá Thế (3–4 EN)

#### 5. Twin Fang *(3 EN | 2 Hits | Tăng nhịp)*
* **Hành động:** Lướt áp sát địch:
  * **Hit 1:** Bổ chéo từ vai phải xuống.
  * **Hit 2:** Chưa kịp thu kiếm đã hất ngược mũi kiếm chém chéo lên vai trái, sau đó lùi về.
* **VFX:** Tạo thành hai dải sáng **trắng thép + đỏ thẫm** giao nhau hình **chữ X**, điểm giao nhau lóe sáng vàng.
* **Liên kết:** Nếu địch đã có **Huyết Ấn**, **Hit 2** tự động hoàn trả **+1 EN** *(tối đa 1 lần/chiêu)*.

#### 6. Iron Breaker *(3 EN | 1 Hit | Phá Posture mạnh)*
* **Hành động:** Nắm chặt chuôi kiếm giơ cao ngang đỉnh đầu (tụ lực 3 frame), lao nửa bước rồi bổ thẳng một nhát nặng trĩu xuống trước mặt.
* **VFX:** Lưỡi kiếm bùng sáng **vàng kim + trắng**, khi chạm địch tạo vòng sóng xung kích vỡ đôi và 8–10 tia lửa vàng bắn tung tóe.
* **Liên kết:** Gây **sát thương Posture cực cao**. Rất hiệu quả để mở khóa **Stun** sau khi địch vừa hụt đòn.

#### 7. Bleeding Barrage *(4 EN | 3 Hits | Bào máu & Tích ấn)*
* **Hành động:** Đứng gần địch sau một cú dash:
  * **Hit 1:** Đâm thẳng vào ngực.
  * **Hit 2:** Rút kiếm chém ngang tầm hông.
  * **Hit 3:** Phóng kiếm khí ngắn đẩy nhẹ địch khựng lại rồi lùi về.
* **VFX:** Ba vệt cắt **đỏ thẫm** chồng lớp lên nhau; mỗi hit đều làm văng giọt tàn máu pixel lên không trung.
* **Liên kết:** Cộng dồn tối đa **+2 Huyết Ấn** trong một lượt nếu đủ cả 3 hit trúng đích.

#### 8. Crimson Lance *(4 EN | 2 Hits | Xuyên giáp)*
* **Hành động:** Đứng tại chỗ, thu kiếm sát ngang hông tụ khí, sau đó vung đẩy kiếm tới phóng ra một luồng năng lượng dài:
  * **Hit 1:** Đâm xuyên tạo xung kích.
  * **Hit 2:** Luồng khí nổ bung ngay sau lưng địch.
* **VFX:** Mũi thương ánh sáng màu **bạc – đỏ thẫm** dài xuyên suốt khung hình, đầu mũi tỏa tia **vàng kim**.
* **Liên kết:** Tiêu thụ **1 Huyết Ấn** (nếu có) để bỏ qua giáp của địch và cộng thêm **Posture Break**.

---

### Nhóm C: Kết Liễu & Tiêu Thụ Huyết Ấn (5–7 EN)

#### 9. Blood Harvest *(5 EN | 2 Hits | Hồi phục & Dồn sát thương)*
* **Hành động:** Lướt sát mặt địch:
  * **Hit 1:** Chém vòng cung rộng từ trên xuống.
  * **Hit 2:** Hất ngang lưỡi kiếm rút ngược về phía mình (như động tác thu hoạch) rồi bật lùi.
* **VFX:** Cung chém **đỏ đen** cực dày; sau Hit 2, các hạt ánh sáng đỏ từ người địch bay ngược về chạm vào kiếm Valeria giúp cô sáng viền nhẹ.
* **Liên kết:** Tiêu thụ tối đa **3 Huyết Ấn** để tăng sát thương trực tiếp và **hồi một phần HP** dựa trên số ấn đã tiêu thụ.

#### 10. Guillotine Edge *(5 EN | 1 Hit | Nặng đô)*
* **Hành động:** Nhảy lơ lửng nhẹ tại chỗ cao khoảng 1/3 thân người (mặt vẫn hướng thẳng địch), hai tay ghì chặt kiếm trên đầu rồi bổ sầm xuống mặt đất tạo chấn động.
* **VFX:** Quỹ đạo chém hình vòng cung lớn màu **đỏ thẫm rực lửa**, khi kiếm đập xuống nứt nhẹ nền đất kèm cột tia lửa **vàng kim**.
* **Liên kết:** Nếu địch có **≥ 3 Huyết Ấn**, chiêu này tăng mạnh khả năng **làm đầy thanh Stun** ngay lập tức.

#### 11. Scarlet Storm *(6 EN | 4 Hits | Liên kích đỉnh cao)*
* **Hành động:** Dash liên tục áp sát (không xoay người, dùng lực tay trước-sau liên hồi):
  * **Hit 1 & 2:** Hai nhát đâm nhanh liên tiếp vào giữa thân.
  * **Hit 3:** Một nhát hất dọc từ dưới lên làm áo choàng bay tung.
  * **Hit 4:** Giật kiếm chém ngang cực rộng phóng ra dải kiếm khí kết thúc rồi bật lùi.
* **VFX:** Bốn dải chém chồng chéo **trắng bạc – đỏ thẫm** sáng rực gần nửa màn hình, các mảnh tàn kiếm và tia **vàng kim** nổ liên hồi.
* **Liên kết:** Mỗi hit cộng dồn sát thương nhỏ dựa trên số **Huyết Ấn** hiện có mà **không làm mất Huyết Ấn** (giữ ấn để dồn cho **Ultimate** hoặc **Veyr's Judgment**).

#### 12. Veyr's Judgment *(7 EN | 3 Hits | Kích nổ tối thượng)*
* **Hành động:** Đứng tụ lực tại chỗ (kiếm lóe sáng đỏ-vàng 4 frame), sau đó phóng lướt cực nhanh xuyên qua khoảng cách trước mặt địch:
  * **Hit 1:** Nhát chém ngang xé gió ngay khi vừa áp sát.
  * **Hit 2:** Bật người lùi nửa bước đồng thời chém chéo ngược xuống.
  * **Hit 3:** Valeria dựng kiếm thẳng trước ngực khi đã về chỗ cũ; toàn bộ các vết cắt trên người địch đồng loạt phát nổ.
* **VFX:** Hai vệt kiếm khí **bạc – đỏ** sắc lẹm giữ nguyên trên màn hình cho đến Hit 3 mới nổ tung thành một **bông hoa/vòng sóng đỏ thẫm – vàng kim**, màn hình rung nhẹ và chớp trắng 1 frame.
* **Liên kết:** **Tiêu thụ TOÀN BỘ Huyết Ấn** trên người địch. Cứ mỗi tầng Huyết Ấn tiêu thụ sẽ khuếch đại cực lớn sát thương vụ nổ ở **Hit 3** và **đẩy thanh Posture của địch tăng vọt**, gần như chắc chắn mở khóa **STUN** cho lượt sau.

---

## 6. Gợi ý chuỗi Combo tối ưu trong trận

1. **Nhịp đầu (Tích EN & Huyết Ấn):** `Parry` (+1 EN, +1 Ấn) $\rightarrow$ **Riposte Cut** (1 EN, phá Posture x2) $\rightarrow$ Đánh thường (+1 EN) $\rightarrow$ **Twin Fang** (3 EN, hoàn +1 EN).
2. **Nhịp giữa (Ép Posture):** **Iron Breaker** (3 EN) $\rightarrow$ **Bleeding Barrage** (4 EN, lên 4–5 Ấn).
3. **Nhịp kết liễu (Mở khóa Ultimate):** **Veyr's Judgment** (7 EN, nổ toàn bộ 5 Ấn $\rightarrow$ Địch **STUN**) $\rightarrow$ **Sovereign Execution** (Ultimate).