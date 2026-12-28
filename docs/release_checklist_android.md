# Checklist phát hành Android: Blade Pulse

Cập nhật lần cuối: 2026-12-17, theo tình trạng thật của project (preset, code, test, bot trên Pixel 3). Khung lấy ý từ
`/release-checklist` của Donchitos/Claude-Code-Game-Studios (MIT); phần Android và nội dung từng mục là của project này.

**Trạng thái:** ĐẠT · CHƯA (biết là chưa làm) · CẦN KIỂM (chưa thử, chưa biết) · CHƯA ĐÁNH GIÁ (thiếu ngân sách hoặc
thông tin để chấm). Mục nào chưa có bằng chứng thì không ghi ĐẠT.

## Kết luận hiện tại: CHƯA SẴN SÀNG

Các mục chặn phát hành:
1. Chưa có mua hàng và quảng cáo thật (chưa cài plugin), nên shop và nút xem quảng cáo không hoạt động trên điện thoại.
2. App icon, splash và 48 âm thanh vẫn là đồ tạm.
3. Chưa có chính sách bảo mật, Data safety, phân loại nội dung, trang cửa hàng.
4. Chưa build bản release bằng Gradle (AAB, ký bằng keystore release).
5. Chưa thử app xuống nền giữa trận rồi quay lại.
6. Hiệu năng trên Pixel 3 vượt ngân sách (khựng khi bấm ở Home, draw call, bộ nhớ đồ họa), xem mục 6.

## 1. Build và ký

| Mục | Trạng thái | Ghi chú | Ai làm |
|---|---|---|---|
| Build release bằng preset "Android" (Gradle) | CẦN KIỂM | Template Gradle 4.7.2 đã cài (`android/build`). 2026-12-28: build Gradle bản debug chạy được trên Pixel 3 với Java 21 (Java 25 thì hỏng); chưa ký bản release. | Claude |
| Định dạng AAB | CHƯA | Preset đang xuất APK (`gradle_build/export_format=0`). Play cần AAB: đổi thành 1. | Claude |
| Ký bằng keystore release, có bản sao lưu | CHƯA ĐÁNH GIÁ | Bạn tự tạo keystore và tự nhập mật khẩu trong editor (Claude không nhập). Nên bật Play App Signing. Mất keystore là không cập nhật được app. | Bạn |
| Target API 36 | ĐẠT | Preset "Android" = 36. Play yêu cầu API 36 cho app mới và bản cập nhật từ 31/8/2026 ([Play Console Help](https://support.google.com/googleplay/android-developer/answer/11926878?hl=en)). Preset "Android Debug" để trống (dùng mặc định), chỉ để thử. | — |
| Min SDK 24, có arm64-v8a | ĐẠT | Bật cả armeabi-v7a và arm64-v8a. | — |
| versionCode / versionName | CHƯA | Đang 1 / 1.0.0. Tăng versionCode mỗi lần tải lên Play. | Claude |
| Cỡ app | ĐẠT (ước tính) | Đo 2026-12-28 (Task 20.209), bản debug: APK 64-bit 96,5 MB; AAB tải lên 124,9 MB, một máy 64-bit tải khoảng 93,2 MB (tính từ nội dung gói). Bản phát hành nhẹ hơn khoảng 4 MB vì engine nhỏ hơn. Cần xem lại giới hạn tải về của Play lúc phát hành. | — |
| Không lộ công cụ test | ĐẠT | Nút QA chỉ hiện với cờ `qa`; `AutoplayRunner` tự tắt khi không có cờ `autoplay`. `art_src/` có `.gdignore` nên không vào APK. Lưu ý: không loại `tests/` khỏi bản release, vì autoload `AutoplayRunner` nằm trong `tests/autoplay/` (thư mục này chỉ khoảng 0,1 MB). | — |

## 2. Chất lượng

| Mục | Trạng thái | Ghi chú | Ai làm |
|---|---|---|---|
| Test tự động | ĐẠT | `test_karma`, `test_audio`, `test_battle_hud`, fuzz, `test_wire_cues.py`, validator dữ liệu: đều đạt ở lần chạy gần nhất. | Claude |
| Bot tự chơi trên máy | ĐẠT | `tools/android/autoplay.sh`: 15 phút trên Pixel 3, 0 lỗi, 0 vi phạm bất biến. | Claude |
| Chạy dài (soak) | CHƯA | Khung gốc đòi chơi liên tục từ 4 giờ. Bot mới chạy 15 phút mỗi lượt (`BUDGET_SEC` trong `AutoplayRunner.gd`). | Claude |
| Hiệu năng trong ngân sách | CHƯA | Vượt 5 trên 8 ngân sách, xem mục 6. | Claude |
| App xuống nền giữa trận rồi quay lại | CẦN KIỂM | Game không xử lý `NOTIFICATION_APPLICATION_PAUSED`: không tự tạm dừng trận, không lưu khi xuống nền. Nhịp đỡ đòn tính theo đồng hồ thật (`TimingController`), nên đòn địch đang đánh có thể bị tính là trúng khi quay lại. | Claude |
| Android tắt app khi đang ở nền | CẦN KIỂM | Tiến trình trong một chuyến expedition có được lưu không thì chưa thử. | Claude |
| Nút Back | CẦN KIỂM | Trong trận: mở hộp tạm dừng. Ở Home và các popup: chưa kiểm. | Claude |
| Nhiều cỡ màn hình, tai thỏ | CẦN KIỂM | Autoload `SafeArea` đo vùng an toàn theo cửa sổ và đo lại khi app quay về; mọi màn nằm trong cột giữa rộng tối đa 1080. `tests/test_layout.gd` kiểm 216 trạng thái màn ở 6 tỉ lệ (1:1 đến 21:9), có và không có tai thỏ giả lập: 0 lỗi. Pixel 3 không có tai thỏ, nên chưa thử trên máy có tai thỏ thật. | Bạn / Claude |
| Tràn viền (edge-to-edge) trên Android 15+ | CẦN KIỂM | Cả ba preset đã bật `screen/edge_to_edge` (cùng immersive), nên máy cũ cũng vẽ tràn viền như Android 15+; bố cục né vùng an toàn. Pixel 3 (Android 12) chạy bình thường. Chưa có máy Android 15+ để thử. | Bạn / Claude |

## 3. Nội dung

| Mục | Trạng thái | Ghi chú | Ai làm |
|---|---|---|---|
| Thay hết asset tạm | CHƯA | 48 âm thanh của samurai là âm tổng hợp tạm. App icon là `app_icon.png` (và bản 192), các ô launcher icon trong preset để trống. Splash là logo Godot mặc định. | Bạn (âm thanh) / Claude |
| Credit trong game | CHƯA | Font (giấy phép OFL) và pixelfx (MIT) mới ghi trong README và `CREDITS.txt`; file `.txt` không được đóng vào APK. Cần một màn Credits trong game. | Claude |
| Soát chữ hiển thị | CẦN KIỂM | UI tiếng Anh, tên chiêu tiếng Việt. Chuỗi đang viết thẳng trong code, chưa sẵn sàng để dịch. | Bạn / Claude |
| Mix âm thanh | CHƯA | Chờ âm thanh thật. | Bạn |

## 4. Mua hàng và quảng cáo

| Mục | Trạng thái | Ghi chú | Ai làm |
|---|---|---|---|
| Mua hàng (Google Play Billing) | BỎ | Từ 2026-12-21 game không có mua trong ứng dụng (IAP): không cần plugin `GodotGooglePlayBilling`, không có sản phẩm nào trên Play Console. | - |
| Quảng cáo có thưởng (AdMob) | CHƯA | Chưa cài plugin `PoingAdMob`: nút xem quảng cáo luôn thất bại trên điện thoại. Đây là nguồn thu duy nhất của game, nên cần cài (bản Gradle) trước khi phát hành. | Bạn chọn |
| Khôi phục giao dịch | BỎ | Game không còn mua trong ứng dụng (IAP) từ 2026-12-21: chỉ có quảng cáo có thưởng, nên không cần khôi phục giao dịch. | - |

## 5. Quyền và chính sách Play

| Mục | Trạng thái | Ghi chú | Ai làm |
|---|---|---|---|
| Quyền có lý do | CHƯA | VIBRATE: rung khi bấm nút, hợp lý. INTERNET và ACCESS_NETWORK_STATE đang bật nhưng game chạy offline và chưa có quảng cáo hay mua hàng: bỏ đi, hoặc giữ khi cài plugin. | Claude |
| Chính sách bảo mật (link) | CHƯA | Play Console cần một link chính sách bảo mật. | Bạn |
| Data safety | CHƯA | Hiện game offline, không tài khoản, không analytics. Khi có AdMob thì phải khai dữ liệu quảng cáo. | Bạn |
| Phân loại nội dung, đối tượng người dùng | CHƯA | Bảng câu hỏi IARC trong Play Console. | Bạn |
| Trang cửa hàng | CHƯA | Icon 512×512, ảnh nổi bật 1024×500, ảnh chụp màn hình, mô tả ngắn và dài. | Bạn / Claude |
| Thử kín trước khi lên chính thức | CẦN KIỂM | Tài khoản nhà phát triển cá nhân mới phải thử kín với ít nhất 12 người trong 14 ngày. Tùy loại tài khoản của bạn. | Bạn |

## 6. Hiệu năng trên Pixel 3

Ngân sách: `tests/autoplay/perf_budget.json` (bạn duyệt ngày 2026-12-17, là mục tiêu cho giai đoạn hiệu năng, không phải hiện trạng). Bot đo mỗi lần chạy
`tools/android/autoplay.sh` và ghi vào `build/autoplay/report.txt` (mục `== performance` và `== device memory`).

**Lượt đo gần nhất: 2026-12-22, sau đợt tối ưu đầu (Task 20.6)**, 15 phút bot, seed 777, 0 lỗi. Cùng seed nhưng hai lượt rẽ khác nhau sau vài trận đầu; Samurai không vào trận ở lượt sau.

| Chỉ số | Ngân sách | Trước | Sau | Trạng thái |
|---|---|---|---|---|
| Thời gian khung, p95 | ≤ 18 ms | 33,4 ms | 21,3 ms | OVER |
| Khung dài nhất lúc chuyển màn | ≤ 1500 ms | 1396 ms | 801 ms | OK |
| Khựng ≥ 100 ms ngoài lúc chuyển màn | ≤ 0,5 lần/phút | 11,1 | 2,0 | OVER |
| Draw call một khung | ≤ 400 | p95 2049 · đỉnh 2748 | p95 304 · đỉnh 426 | OVER (đỉnh) |
| Bộ nhớ đồ họa (video) | ≤ 256 MB | 335 MB | 169 MB | OK |
| Bộ nhớ app (PSS) | ≤ 450 MB | 556 MB | 435 MB | WARNING |
| Số node | ≤ 3000 | 1355 | 1323 | OK |

Các lượt cũ, để tham khảo:

Lượt 2026-12-17, 15 phút bot chơi (seed 91576: 10 trận, đủ 5 hero, 19 lần thắng), 0 lỗi.

| Chỉ số | Ngân sách | Đo được | Trạng thái |
|---|---|---|---|
| Thời gian khung, p95 | ≤ 18 ms | p50 16,5 · p95 26,0 · p99 59,8 ms | OVER |
| Khung dài nhất lúc chuyển màn | ≤ 1500 ms | 1373 ms (28 khung ≥ 100 ms) | WARNING |
| Khựng ≥ 100 ms ngoài lúc chuyển màn | ≤ 0,5 lần/phút | 302 lần, 20 lần/phút | OVER |
| Draw call một khung | ≤ 400 | p95 715 · đỉnh 847 | OVER |
| Bộ nhớ đồ họa (video) | ≤ 256 MB | đỉnh 401 MB | OVER |
| Bộ nhớ app (PSS, đo qua adb) | ≤ 450 MB | đỉnh 459 MB, cuối lượt khoảng 380 MB | OVER |
| Số node | ≤ 3000 | đỉnh 1101 | OK |

Những gì số đo cho thấy (đầu vào cho giai đoạn hiệu năng):
- **Khựng nằm ở Home, không nằm trong trận.** 225 trên 302 cú khựng xảy ra ngay sau khi bấm ở Home (đổi tab, đổi hero),
  57 sau khi mở popup ở Home, chỉ 1 sau khi ra chiêu. Mở tab SHOP lần đầu đứng hình 3,1 giây.
- **Chuyển màn** (vào trận, sang địch kế tiếp, về Home) mất 0,8 đến 1,4 giây cho một khung.
- **Bộ nhớ đồ họa tăng theo số hero đã xem:** 299 MB ở lượt xem ít hero, 401 MB ở lượt xem đủ 5 hero. Có thể do texture
  frame 512 px không được nén hay giải phóng; cần đo thêm.
- **Không thấy rò rỉ:** PSS giảm dần về khoảng 380 MB và số node ổn định, 0 node mồ côi.
- **Cách đọc:** bot bấm nhanh hơn người chơi nhiều, nên số lần khựng mỗi phút cao hơn thực tế. Nhưng mỗi cú khựng là
  có thật ở thao tác đó.

Lượt trước (seed 90498, chưa tách chuyển màn): p95 19,6 ms, draw call đỉnh 717, bộ nhớ đồ họa đỉnh 299 MB, PSS đỉnh 411 MB.
Lượt 2026-12-18 sau khi thêm Relic và Endless Abyss (Pixel 3, 15 phút, 1 lượt Abyss): 0 lỗi; p95 30,6 ms, giật ngoài chuyển màn 16 lần/phút (chủ yếu ở Home và popup), draw call p95 664 / đỉnh 808, bộ nhớ đồ họa đỉnh 373 MB, PSS đỉnh 472 MB. Vẫn OVER như trước; khác seed nên không so trực tiếp được.

Lượt 2026-12-18 sau khi thêm Cursed Expedition (Pixel 3, 15 phút, 1 lượt Cursed +55%, 1 lượt Abyss): 0 lỗi, 0 vi phạm; p95 29,0 ms, giật ngoài chuyển màn 13,8 lần/phút, draw call p95 684 / đỉnh 836, bộ nhớ đồ họa đỉnh 344 MB, PSS đỉnh 442 MB (lần này dưới 450). Vẫn OVER thời gian khung, giật, draw call và bộ nhớ đồ họa; chưa xử lý (giai đoạn hiệu năng).

Lượt 2026-12-18 sau khi thêm Trial Tower (Pixel 3, 20 phút; bot mở bảng tháp 2 lần, chưa vào trận tầng nào trên máy, các trận Trial đã chơi trên máy tính): 0 lỗi, 0 vi phạm, 0 node mồ côi; p95 26,0 ms, giật ngoài chuyển màn 12,5 lần/phút, draw call p95 668 / đỉnh 810, bộ nhớ đồ họa đỉnh 365 MB, PSS đỉnh 462 MB (ở 40-70 giây đầu, Home), sau đó về khoảng 320-380 MB. Vẫn OVER thời gian khung, giật, draw call, bộ nhớ đồ họa và PSS; dành cho giai đoạn hiệu năng.

Lượt 2026-12-18 sau khi thêm Treasure Hunt (Pixel 3, 20 phút; bot trên máy chưa mở Treasure Hunt, các bản đồ đã chơi trên máy tính: 3 lượt x 50 phút, 0 lỗi): 0 lỗi, 0 vi phạm, 0 node mồ côi; p95 24,3 ms, giật ngoài chuyển màn 10,3 lần/phút, khung dài nhất lúc chuyển màn 1.562 ms (ngân sách 1.500), draw call p95 396 / đỉnh 814, bộ nhớ đồ họa đỉnh 348 MB, PSS đỉnh 457 MB (ở 40-70 giây đầu, Home), sau đó về khoảng 290-350 MB. Vẫn OVER thời gian khung, giật, chuyển màn, draw call, bộ nhớ đồ họa và PSS; dành cho giai đoạn hiệu năng.

Lượt 2026-12-18 sau khi thêm Bounty Hunt (Pixel 3, 15 phút; bot mở bảng truy nã 1 lần và thử lại lệnh Medium 3 lần; trên máy tính 3 lượt x 40 phút, 0 lỗi, một lượt thử lại 22 lần): 0 lỗi, 0 vi phạm, 0 node mồ côi; p95 25,5 ms, giật ngoài chuyển màn 11,7 lần/phút, khung dài nhất lúc chuyển màn 1.468 ms (trong ngân sách 1.500), draw call p95 672 / đỉnh 812 (p95 thay đổi theo lượt: Trial 668, Treasure 396), bộ nhớ đồ họa đỉnh 335 MB, PSS đỉnh 467 MB (40-160 giây đầu), sau đó về khoảng 300 MB. Mở bảng truy nã lần đầu mất một khung 1.084 ms, ngang các bảng khác (mở Treasure 1.938 ms): thêm vào danh sách giật ở Home cho giai đoạn hiệu năng. Vẫn OVER thời gian khung, giật, draw call, bộ nhớ đồ họa và PSS.

Lượt 2026-12-18 sau khi thêm Boss Rush (Pixel 3, 15 phút; bot trên máy không chọn Boss Rush, các lượt Boss Rush đã chơi trên máy tính: 5 lượt x 10-15 phút, 0 lỗi, một lượt thua rồi chơi lại 6 lần): 0 lỗi, 0 vi phạm, 0 node mồ côi; p95 30,6 ms, giật ngoài chuyển màn 17,6 lần/phút (các lượt trước 10,3-12,5; tăng chủ yếu sau thao tác ở Home: 124 lần, lượt Bounty 62; bot bấm ở Home nhiều hơn: 190 lần so với 153), khung dài nhất 2.736 ms khi mở bảng CURSED lần đầu, khung dài nhất lúc chuyển màn 1.620 ms (ngân sách 1.500), draw call p95 652 / đỉnh 808, bộ nhớ đồ họa đỉnh 335 MB, PSS đỉnh 455 MB. Tab Modes giờ có thanh cuộn và 5 thẻ: cần đo riêng ở giai đoạn hiệu năng xem có góp vào giật ở Home không. Vẫn OVER thời gian khung, giật, chuyển màn, draw call, bộ nhớ đồ họa và PSS.

Lượt 2026-12-19 sau khi thêm Survival Arena (Pixel 3, 15 phút; bot trên máy chơi chiến dịch, chưa vào Survival; trên máy tính bot vào Survival 3 lần, qua mốc đợt 5, 0 lỗi): 0 lỗi, 0 vi phạm, 0 node mồ côi; p95 27,8 ms, giật ngoài chuyển màn 12,3 lần/phút, khung dài nhất lúc chuyển màn 1.333 ms (trong ngân sách 1.500), draw call p95 756 / đỉnh 844, bộ nhớ đồ họa đỉnh 337 MB, PSS đỉnh 449 MB (WARNING, sát ngân sách 450). Vẫn OVER thời gian khung, giật, draw call và bộ nhớ đồ họa như các lượt trước; chưa xử lý (giai đoạn hiệu năng).

## 7. Sau khi ra mắt

| Mục | Trạng thái | Ghi chú |
|---|---|---|
| Báo lỗi crash | CHƯA ĐÁNH GIÁ | Không có công cụ riêng. Play Console có sẵn Android vitals (crash, ANR). |
| Bản sửa nhanh | CHƯA ĐÁNH GIÁ | Play không cho hạ versionCode: sửa lỗi bằng một bản mới, không quay lại bản cũ được. |
