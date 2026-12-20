# Aldric Veyr – Bức Tường Nhật Thực *(The Eclipse Bastion)* — Full 19-Animation Godot 4 Rig Pack

Đã tái hiện **đầy đủ 100% hành động trong file thiết kế `aldric_veyr_b_c_t_ng_nh_t_th_c.md`**:
- **Bộ 5 hành động cơ bản:** `idle`, `hit`, `dodge`, `parry`, `die`
- **Đánh thường (0 NL):** `attack` (*Trảm Thiết Căn Bản*)
- **Đủ 12 kỹ năng liên kết (4 nhánh × 3):** `skill_01` → `skill_12`
- **Ultimate (0 NL, địch Stun):** `ultimate_phan_quyet_thanh_luy` (*Phán Quyết Thành Lũy — Bastion's Judgment*)

Tất cả đều giữ cố định hướng **3/4 phải**, dùng **khiên phẳng tím than viền đồng dày**, và **VFX thuần vật lý điện ảnh** (không ma thuật tím / hào quang / chưởng xa).

## Danh sách 19 animation (`gifs/` — có kèm `*_transparent_1x.gif`)

### Cơ bản & đánh thường
| File | Tên | Chi tiết |
| :--- | :--- | :--- |
| `idle.gif` | Đứng chờ | Thở giáp nặng, áo kem lay nhẹ, bụi mịn |
| `hit.gif` | Trúng đòn | Giật lùi nửa bước, chớp trắng-đỏ nhạt, tia lửa & bụi |
| `dodge.gif` | Né (lùi sau) | 3 bóng mờ xám xanh, bụi hình nêm & vệt gió |
| `parry.gif` | Gạt đòn | Impact frame đen–trắng, sao ánh kim, sóng khí nén, 18 tia lửa & nứt đất |
| `die.gif` | Ngã gục | Quỳ 2 gối, kiếm cắm sàn rồi sụp xuống, khiên úp nghiêng |
| `attack.gif` | Trảm Thiết Căn Bản | 0 NL · 1 Hit · 100% ATK · 8 Break · +1 NL |

### Bộ 12 kỹ năng liên kết (4 nhánh)
| # | File | Tên kỹ năng | NL | Hit | Hiệu ứng VFX nổi bật |
| :-: | :--- | :--- | :-: | :-: | :--- |
| 1 | `skill_01_luoi_cat_rach_giap.gif` | Lưỡi Cắt Rách Giáp | 1 | 1 | Chém hất viền vàng, tia lửa thép, mảnh sắt & icon khiên nứt |
| 2 | `skill_02_mui_kiem_xe_thit.gif` | Mũi Kiếm Xẻ Thịt | 2 | 2 | Nón khí nén đâm xuyên + rạch kéo ngược tung giọt đỏ sẫm |
| 3 | `skill_03_dap_canh_khien.gif` | Đập Cạnh Khiên Đè Thế | 3 | 2 | Húc cạnh dưới khiên + đập phẳng kiếm chữ X trắng–cam |
| 4 | `skill_04_huc_thuan_doat_nhip.gif` | Húc Thuẫn Đoạt Nhịp | 1 | 1 | Dư ảnh lao thẳng + vòng sóng khí nén + đá vụn |
| 5 | `skill_05_lien_kich_can_mui.gif` | Liên Kích Cán & Mũi | 3 | 3 | Thúc đốc đồng → quẹt mép khiên → đâm sâu + B/W impact |
| 6 | `skill_06_chan_dia_pha_son.gif` | Chấn Địa Phá Sơn | 4 | 2 | Dộng khiên vỡ đá + bổ dọc nghiền sàn + B/W impact |
| 7 | `skill_07_lap_tran_thanh_luy.gif` | Lập Trận Thành Lũy | 2 | 1 | Đẩy khiên → ghim sàn tạo sóng bụi & ánh kim lóe viền đồng |
| 8 | `skill_08_giap_sat_phan_don.gif` | Giáp Sắt Phản Đòn | 3 | 1 | Quẹt cạnh khiên → rút thế phản đòn với tia lóe dọc lưỡi kiếm |
| 9 | `skill_09_khi_the_chien_truong.gif` | Khí Thế Chiến Trường | 4 | 2 | Gõ kiếm lên khiên tóe lửa → húc ngực → bổ chéo viền vàng |
| 10 | `skill_10_song_tram_do_sap.gif` | Song Trảm Đổ Sập | 6 | 2 | Nền tối 20%, húc búa 2 vòng sóng → bổ sập 2 B/W impact & vỡ đá |
| 11 | `skill_11_pha_thiet_tam_lien.gif` | Phá Thiết Tam Liên | 7 | 3 | Nền tối 30%, đâm xuyên → hất móc khiên → bổ dọc 2 B/W impact |
| 12 | `skill_12_thien_tru_thiet_tram.gif` | Thiên Tru Thiết Trảm | 9 | 3 | Nền Nhật Thực tối 50%, 3 dư ảnh, đóng khiên → hất trảm lửa ma sát → nhảy bổ 3 vòng sóng |

### Ultimate
| File | Tên tuyệt kỹ | Điều kiện | Chi tiết VFX |
| :--- | :--- | :--- | :--- |
| `ultimate_phan_quyet_thanh_luy.gif` | Phán Quyết Thành Lũy | 0 NL · Địch Stun · 4 Hits | Nền Nhật Thực tối 65% + mặt trời đen, ánh thép lóe sừng & kiếm → 4 dư ảnh húc khiên → hoành trảm ngang → dộng đá hất chéo → nhảy bổ 3 B/W impact + 3 vòng sóng + mưa tia lửa rơi chậm |

## Import vào Godot 4
1. Copy thư mục vào `res://dark-knight-rig/`.
2. Bật **Project Settings → Rendering → Textures → Canvas Textures → Default Texture Filter = Nearest**.
3. Mở `res://dark-knight-rig/godot/AldricVeyr.tscn` (có sẵn 21 xương + 19 animation) **hoặc** gắn `godot/import_aldric_veyr_godot4.gd` lên `Node2D` rồi bật `rebuild_now`.

## Script nguồn
- `scripts/build_parts_and_rig.py` — Tách 22 PNG rời, vẽ bù phần khuất, tái tạo khiên phẳng tím than viền đồng, đóng gói `atlas/aldric_veyr_atlas.png`.
- `scripts/skills_defs.py` — Toàn bộ keyframe cho 12 kỹ năng & Ultimate.
- `scripts/build_animations_and_godot.py` — Render 38 GIF (19 showcase + 19 transparent 1×), xuất `godot/aldric_veyr_rig.json` v3.0 và `godot/AldricVeyr.tscn`.
