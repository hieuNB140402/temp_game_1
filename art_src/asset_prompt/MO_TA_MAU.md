# <Tên tiếng Việt> *(<Tên tiếng Anh>, <phụ đề tiếng Anh cho thẻ tên>)*

> Mẫu hồ sơ cho một nhân vật của Blade Pulse. Có thể đưa cả file này cho AI và nhờ điền.
> Game: trận theo lượt, màn hình dọc. Hero bên trái, kẻ địch bên phải. Lượt địch gồm các nhát đánh;
> mỗi nhát có cửa sổ đỡ (Parry) và né (Dodge) theo thời gian thật, đỡ hoặc né hoàn hảo có thưởng.
> Không có di chuyển tự do, nhảy, khoảng cách hay hitbox như game màn ngang.

## 1. Tổng quan

- **Loại:** địch thường / elite / boss. **Chương:** 1 / 2 / 3.
- **Cỡ:** cao bao nhiêu ô trong khung 128 (địch thường 90–100, elite 108–113, boss 113–120).
- **Cảm giác chuyển động:** 3 từ khoá, vd. "nặng, bất ngờ, tàn bạo".
- **Bảng màu hiệu ứng:** 3–5 mã màu và dùng cho gì, vd. `#6B1D26` máu khô (xuất huyết, phát sáng gai).
- **Không muốn:** những thứ tuyệt đối không có, vd. "không phép thuật màu xanh", "không đòn bay lên trời".

## 2. Nội tại

Mỗi nội tại: tên, điều kiện kích hoạt tính theo lượt hoặc theo nhát, tác dụng, cách người chơi nhận biết trên màn hình.

| Nội tại | Khi nào | Tác dụng | Người chơi thấy gì |
|---|---|---|---|
| | | | |

## 3. Trạng thái

| Trạng thái | Tư thế (tên file trong `poses/`) | Chuyển động | Hiệu ứng | Âm thanh |
|---|---|---|---|---|
| Đứng thở | `full.png` | | | |
| Trúng đòn | `trung_don_1..3` | | | |
| Choáng | `choang_1..2` | | | |
| Chết | `chet_1..4` | | | |

## 4. Chiêu

Mỗi chiêu một bảng. Thứ tự chiêu là thứ tự làm.

### Chiêu 1: <tên>

- **Dùng khi nào:** vd. "lượt đầu", "khi hero còn nhiều AP", "chỉ ở pha 2".
- **Ý đồ:** người chơi phải học điều gì để chống lại chiêu này.

| Nhát | Tư thế chuẩn bị | Tư thế lúc trúng | Báo trước (ngắn / vừa / dài) | Đỡ / né (đỡ được / chỉ né / phá thủ) | Sát thương (nhẹ / vừa / nặng) | Hiệu ứng ra đòn | Hiệu ứng trúng | Âm thanh | Ghi chú |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `<chieu>_1` | `<chieu>_2` | | | | | | | |
| 2 | | | | | | | | | |

- **Mẫu tham khảo:** tên file trong `ref/` và cần lấy gì từ nó.

## 5. Âm thanh

Giọng (gầm, thở, rít), chất liệu khi đánh (kim loại, xương, thịt), và tiếng nào phải nghe rõ để canh thời điểm đỡ.
