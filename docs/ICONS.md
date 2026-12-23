# Danh sách icon của project

Tổng cộng khoảng **54 icon**, chia làm 5 nhóm.

Toàn bộ icon được cắt từ sheet pixel `art_src/icons_hd/icon_sheet.png` (bản v2, được duyệt ngày 2026-12-20) bằng `art_src/icons_hd/run.sh`. Script bỏ nền và chữ, chỉ giữ lại hình icon trên nền trong suốt. Mỗi icon được phóng to theo bội số nguyên (nearest), sau đó thu về kích thước ô, để khối pixel vẫn sắc. Khi hiển thị dùng filter `UiKit.ICON_FILTER` (linear + mipmap). Sheet v1 (ảnh HD có khung) và script của nó được lưu trong `art_src/icons_hd/v1/`.

## 1. Atlas icon UI — `assets/sprites/ui/home_icons.png` (43 icon, 96×96; 17 ô từ bộ icon của bạn, `art_src/ui_icons/`, 2026-12-23)

Code lấy icon theo tên qua `UiKit.icon()` / `UiKit.icon_rect()` (`scenes/ui/UiKit.gd`, hằng `ICON_NAMES`). Atlas 602×602 px, 6 cột, padding 2 px, mỗi ô cách nhau 100 px (`ICON_SIZE` 96, `ICON_STEP` 100).

| # | Tên | Mục đích |
|---|---|---|
| 1 | `coin` | Tiền Gold: chip trên top bar, giá Temper Blade, phần thưởng cuối expedition, hiệu ứng loot bay |
| 2 | `gem` | Tiền Gems; ô AP trong HUD Karma; thẻ thưởng "gainAp" |
| 3 | `key` | Chìa Standard/Golden (Golden được tô vàng); chip trên top bar, giá mở rương |
| 4 | `gear` | Nút Settings trên top bar |
| 5 | `gift` | Nút DAILY (phần thưởng đăng nhập) ở Home |
| 6 | `scroll` | Nút QUESTS; nhiệm vụ chưa hoàn thành trong popup Quests |
| 7 | `ad` | Nút FREE ADS, popup thưởng xem quảng cáo, mục quảng cáo trong Shop |
| 8 | `bag` | Nút PACKS (IAP); tiêu đề INVENTORY; túi loot trong expedition |
| 9 | `chest` | Nút AFK; rương thường trong Shop; kết quả mở rương |
| 10 | `shop` | Tab SHOP ở thanh nav dưới; tiêu đề RELIQUARY |
| 11 | `helmet` | Tab HERO; hero đã mở khoá trong Hero/Gear |
| 12 | `torii` | Tab HOME (tab nổi ở giữa) |
| 13 | `swords` | Tab MODES; tiêu đề TRIAL MODES; chỉ số PARRY; skill đánh nhiều hit |
| 14 | `star` | Tab TALENTS; nút/thẻ Skill Tree; chỉ số CRIT; số blessing; icon mặc định của thẻ thưởng |
| 15 | `skull` | Tag BOSS; thẻ DAILY BOSS; cạnh thanh HP của địch; skill phá giáp nặng |
| 16 | `sword` | Slot WEAPON; chỉ số ATK; thẻ TEMPER BLADE; skill chém thường; nút mặc định của InfoCard |
| 17 | `drop` | Tag POISON; skill hút máu hoặc tốn HP; thẻ thưởng lifesteal |
| 18 | `fog` | Tag FOG (màn có sương) ở Home |
| 19 | `heart` | Cạnh thanh HP của hero (đập theo nhịp khi máu thấp); chỉ số HP; thẻ thưởng máu/hồi máu |
| 20 | `shield` | Chỉ số DEF; cạnh thanh Break của địch; skill buff/không gây sát thương |
| 21 | `lock` | Hero chưa mở khoá |
| 22 | `armor` | Slot ARMOR; tiêu đề EQUIPPED |
| 23 | `ring` | Slot RING |
| 24 | `talisman` | Slot TALISMAN |
| 25 | `chest_gold` | Rương vàng trong Shop; popup rương AFK; thẻ ENDLESS ABYSS |
| 26 | `bolt` | Chỉ số DODGE; skill xuyên giáp; thẻ thưởng breakMult |
| 27 | `close` | Có trong atlas nhưng **chưa được dùng ở đâu** |
| 28 | `check` | Ngày đã nhận trong Daily Login; nhiệm vụ đã xong |
| 29 | `stone` | Tiền Upgrade Stones (phần thưởng expedition) |
| 30 | `music` | Thanh trượt âm lượng nhạc trong Settings |
| 31 | `sound` | Thanh trượt âm lượng hiệu ứng trong Settings |
| 32 | `hourglass` | Bộ đếm lượt trong SkillDeck; thẻ thưởng tăng thời gian parry |

Thứ tự icon trong atlas theo `UiKit.ICON_NAMES`. Lỗ giữa của icon `ring` và các nhẫn trang bị được làm trong suốt. Bộ icon pixel 24 px cũ vẫn còn nguồn trong `art_src/pixel-art-mcp/`, nhưng game không dùng nữa.

## 2. Icon tiền tệ Hell Ember — `assets/sprites/items/`

| Tên | Mục đích |
|---|---|
| `icon_hell_ember.png` (64×64) | Hòn than Hell Ember, bản tĩnh |
| `icon_hell_ember_idle.png` (4 frame 64×64, bước 68 px, phát xuôi rồi ngược; sheet chỉ có 1 hình than đang cháy, 4 frame được tạo bằng cách tăng độ sáng và đẩy lửa lên 1–2 px) | Icon động có lửa lập loè (`scenes/ui/EmberIcon.gd`): top bar, ví trong Skill Tree, `UiKit.currency_icon("hellEmber")` |

## 3. Icon trang bị: `assets/sprites/items/eq_<kind>.png` (16 icon, 128×128)

Mỗi loại món một hình, dùng chung cho cả 5 hạng (viền ô theo màu hạng). Hiển thị trong `scenes/ui/GearCell.gd`. Cắt từ `trang_bi.png` của bạn bằng `art_src/ui_icons/cut_gear.py`.

| File | Tên trong game | Tiếng Việt | Slot |
|---|---|---|---|
| `eq_sword` | Bloodcore Longsword | Trường Kiếm Huyết Tinh | WEAPON |
| `eq_katana` | Crimson Moon Katana | Katana Huyết Nguyệt | WEAPON |
| `eq_grimoire` | Violet Flame Grimoire | Ma Thư Tử Diễm | WEAPON |
| `eq_spear` | Thornspire Spear | Thương Gai Huyết Kỳ | WEAPON |
| `eq_ruby_ring` | Blood Ruby Ring | Nhẫn Huyết Ngọc | RING |
| `eq_sapphire_ring` | Azure Star Ring | Nhẫn Lam Tinh | RING |
| `eq_pendant` | Abyss Pendant | Dây Chuyền Vực Thẳm | RING |
| `eq_bracelet` | Thornveil Bracelet | Vòng Tay Gai Tím | RING |
| `eq_seal` | Fury Seal | Bùa Cuồng Nộ | TALISMAN |
| `eq_scroll` | Breaker Scroll | Quyển Trục Phá Thế | TALISMAN |
| `eq_soulstone` | Soulflame Stone | Đá Hồn Hỏa | TALISMAN |
| `eq_taiji` | Yin Yang Charm | Ngọc Bội Thái Cực | TALISMAN |
| `eq_plate` | Bloodguard Plate | Giáp Huyết Vệ | ARMOR |
| `eq_cloak` | Nightveil Cloak | Áo Choàng Dạ Ảnh | ARMOR |
| `eq_vestment` | Sanctum Vestment | Thánh Bào Hoàng Kim | ARMOR |
| `eq_warplate` | Dreadspike Warplate | Chiến Giáp Gai Quỷ | ARMOR |

## 4. Icon pause / dot / chevron — `assets/sprites/ui/` (64×64)

Trước đây ba icon này được vẽ bằng code, giờ là file ảnh.

| File | Ở đâu | Mục đích |
|---|---|---|
| `icon_pause.png` | `PauseMenu` (`UiKit.PAUSE_PATH`) | Nút tạm dừng trong trận |
| `icon_dot.png` | `UiKit.dot_texture()` | Chấm thông báo trên `HomeIconButton` |
| `icon_chevron.png` (hướng phải) | `UiKit.chevron(dir)`, hướng trái lật ảnh | Mũi tên trái/phải |

## 5. Icon app

- `assets/sprites/app_icon.png` (512×512) là icon app trong `project.godot` (`config/icon`).
- `assets/sprites/app_icon_192.png` là `launcher_icons/main_192x192` của cả 3 preset Android. Các ô adaptive icon (foreground/background/monochrome) vẫn để trống.

## Không tính vào danh sách

- Frame 9-slice `ui_btn`, `ui_btn_hot`, `ui_btn_press`, `ui_chip`, `ui_nav_active`, `ui_panel` (khung nút/panel, không phải icon).
- Các bản copy trong `art_src/vfx_demo/` (bản demo).
