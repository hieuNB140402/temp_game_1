# 10 nền trận: mô tả cho AI vẽ ảnh

Gửi lại 10 file PNG (chương 4 và 5 là nền 7 đến 10), đặt tên đúng như bên dưới, để trong một thư mục (ví dụ `~/Downloads/Game/backgrounds/`).

**Đã có (2026-12-24):** nền chương 2, 3, 4, 5 (ảnh 3, 5, 7, 9). Còn thiếu: chương 1 và năm nền trùm.

## Yêu cầu chung

- Khổ dọc 1080 x 1920 (tỉ lệ 9:16). Lớn hơn cũng được, miễn đúng tỉ lệ.
- Bảng chiêu che từ khoảng 55% chiều cao trở xuống. Mọi thứ đáng xem phải nằm ở **nửa trên**.
- Chân nhân vật đứng ở khoảng **50% chiều cao**. Mặt đất phẳng bắt đầu ở khoảng 42% và kéo xuống hết ảnh.
- Hai bên thoáng, giữa ảnh ít chi tiết và ít tương phản, để nhân vật nổi lên.
- Dải trên cùng (0 đến 15%) tối và đơn giản, vì có thanh máu và tên.
- Không có người, quái vật, chữ, khung viền hay giao diện.

Dán đoạn này vào **đầu mỗi mô tả**:

> Dark fantasy pixel art game battle background, portrait 9:16, 1080x1920, crisp visible square pixels, limited muted palette, side view arena, flat walkable ground plane starting at 42 percent of the height and filling everything below, important scenery only in the upper half, open uncluttered middle, dark simple sky at the very top, moody volumetric light, no characters, no creatures, no text, no UI, no frame.

## Từng nền

1. `bg_ch1.png`, chương 1, nhà thờ đổ nát (màn 1-1 đến 1-9)
   > Ruined gothic cathedral courtyard at dusk, broken pointed arches and leaning spires, drifting ash, cracked flagstones, a few dying embers in iron braziers at the far sides, cold grey blue stone with small warm orange accents.

2. `bg_ch1_boss.png`, trận boss 1-10, Sanctum of the Warden
   > Vast cathedral sanctum interior, a colossal shattered rose window glowing blood red behind a black altar, towering pillars, hanging chains and torn banners, a carved circular seal on the floor, a total eclipse seen through the collapsed roof, deep crimson and black with thin gold light.

3. `bg_ch2.png`, chương 2, đầm lầy ám khí (màn 2-1 đến 2-4)
   > Poisoned swamp at night, twisted dead trees with hanging moss, half sunken gravestones and a crooked wooden shrine, shallow reflecting water beside a firm muddy stone path, sickly green mist, faint floating spores, murky green and brown with pale yellow glow.

4. `bg_ch2_boss.png`, trận boss 2-5, Altar of Pestilence
   > Giant rotting tree grown around a stone plague altar, bulging roots, bronze censers pouring violet and green smoke, bone piles, a sick yellow moon behind the branches, wet cracked stone floor, toxic green against deep violet shadow.

5. `bg_ch3.png`, chương 3, cõi sương mù (màn 3-1 đến 3-4)
   > Endless stone causeway floating in a sea of pale fog, silhouettes of drowned bell towers and broken lantern posts fading into the distance, a few ghostly blue lanterns, thin moonlight, desaturated silver blue and slate.

6. `bg_ch3_boss.png`, trận boss 3-5, Sanctum of Mist
   > Circular ruined temple above a bottomless abyss of swirling mist, an enormous cracked moon low behind it, a giant suspended broken bell, ghostly violet and cyan flames in stone bowls at the far sides, polished dark stone floor with faint glowing runes, indigo, violet and icy white.

Ở chương 4 và 5, game tự vẽ mặt trăng và mặt trời đen giữa hai nhân vật, nên **ảnh nền không vẽ trăng hay mặt trời**. Khi có ảnh, bốn file này thay cho
`bg_ch4.png` và `bg_ch5.png` tạm (nền cũ đổi màu) ở `assets/sprites/backgrounds/`, trường `background` trong `data/stages.json`.

7. `bg_ch4.png`, chương 4, Thánh Vực Tàn Nguyệt (màn 4-1 đến 4-4)
   > Moon sanctuary of scholars on a mountain at night, broad stone stairs, tall broken observatory arches, shelves of slowly burning books at the far sides, a still black pool in the distance, cold violet stone, empty dark sky with no moon, desaturated purple and silver.

8. `bg_ch4_boss.png`, trận trùm 4-5
   > Interior of a round moon temple with its doors chained shut, a huge open oculus in the dome showing an empty black sky, rows of empty scholar seats curving away on both sides, silver inlaid floor with worn lunar circles, thin pale light, deep violet and black, no moon.

9. `bg_ch5.png`, chương 5, con đường trong Vết Nứt (màn 5-1 đến 5-4)
   > A road floating in a torn red-black sky, paved with doors, well rims and broken roof tiles, fragments of houses hanging upside down far away, tattered legion banners at the far sides, burnt black and dark red with faint ember light, no sun.

10. `bg_ch5_boss.png`, trận trùm 5-5, bàn thờ
   > A vast nameless altar hanging inside a crack in the sky, tiers of velvet pews with leather straps fading into the dark, many black swords standing in the stone floor at the far sides, dried dark stains, black, tarnished gold and dark red, no sun.
