# Vaelor, Kẻ Canh Giữ Vết Nứt — Pixel VFX Pack & GIF Demos

Bộ **14 hiệu ứng VFX pixel-art nền trong suốt** (phong cách dark fantasy hiện đại: lõi đen/tím hư không + rìa đỏ dung nham sắc nét, không dùng blur/glow mờ) kèm **8 GIF demo** bám sát toàn bộ kỹ năng và trạng thái của **Vaelor** (góc nhìn ngang phải → trái, game turn-based 1v1).

## 1. GIF Demo (`../demos/`)

| File | Nội dung |
| :--- | :--- |
| `00_vaelor_full_showcase.gif` | Bản tổng hợp đầy đủ 7 trạng thái & kỹ năng |
| `01_idle.gif` | **Đứng chờ**: thở nặng chậm, áo choàng bay trái → phải, rune/mắt sáng theo nhịp, tia lửa nhỏ ở mũi kiếm |
| `02_hit_hurt.gif` | **Trúng đòn**: giật lùi phải, tay trái che ngực, chớp trắng toàn thân (`hit-flash` 0.1s), văng vảy sắt & tia lửa |
| `03_stun.gif` | **Choáng**: khom người, gục đầu, kiếm chống đất, vai rung, rune tắt/chập chờn, 3 đốm lửa hồn vàng/tím xoay quanh sừng |
| `04_skill1_heavy_cleave.gif` | **S1 — Trảm Trọng Lực (1 hit)**: cày kiếm bắn đá/tia lửa → vung vòng cung đen viền đỏ → hit-stop + screen shake + nổ dung nham |
| `05_skill2_crimson_flurry.gif` | **S2 — Mưa Lưỡi Kiếm Đỏ (4 hit)**: 2 nhát chém ngang đỏ → 3 vết cào tím đen tay trái → đâm thẳng tạo sóng xung kích nón + máu chảy |
| `06_skill3_abyssal_wave.gif` | **S3 — Sóng Hư Không (2 hit)**: đập kiếm xuống đất → vết nứt đỏ lan ra → 2 cột gai đá lửa đen/đỏ trồi lên + mảnh vỡ bay |
| `07_skill4_draconic_roar.gif` | **S4 — Gầm Thét Long Tộc (3 hit)**: mắt/ngực rực sáng cam đỏ → 3 vòng sóng âm tím/đỏ bay sang trái → glitch/distortion + tro đen |

## 2. Sprite Sheets VFX nền trong suốt (`sheets/` + `vfx_metadata.json`)

Toàn bộ sheet xuất ở độ phân giải gốc khớp **1:1** với rig **128×128** của Vaelor (dùng `Texture Filter = Nearest` trong Godot 4):

- `heavy_cleave_arc_sheet.png` — `10f`, `118×120`, `15 fps` (`normal`)
- `lava_impact_burst_sheet.png` — `9f`, `64×64`, `15 fps` (`add`)
- `ground_drag_sparks_sheet.png` — `8f`, `48×32`, `14 fps` (`normal`)
- `crimson_slash_line_sheet.png` — `7f`, `96×36`, `16 fps` (`normal`)
- `claw_rake_violet_sheet.png` — `9f`, `68×64`, `15 fps` (`normal`)
- `thrust_shockwave_cone_sheet.png` — `9f`, `84×56`, `15 fps` (`normal`)
- `abyssal_fissure_sheet.png` — `12f`, `118×28`, `12 fps` (`normal`)
- `abyssal_spike_small_sheet.png` — `12f`, `48×56`, `14 fps` (`normal`)
- `abyssal_spike_large_sheet.png` — `12f`, `64×88`, `14 fps` (`normal`)
- `roar_shockwave_ring_sheet.png` — `8f`, `44×72`, `15 fps` (`normal`)
- `ash_ember_burst_sheet.png` — `8f`, `60×56`, `14 fps` (`normal`)
- `stun_wisps_sheet.png` — `12f`, `48×22`, `10 fps`, `loop` (`add`)
- `hit_armor_shards_sheet.png` — `8f`, `48×48`, `15 fps` (`normal`)
- `bleed_droplets_sheet.png` — `10f`, `40×44`, `12 fps` (`normal`)

Xem nhanh tất cả frame mẫu tại `vfx_preview_sheet.png`.

## 3. Shader gợi ý cho Godot 4

### Hit-Flash trắng (cho `Sprite2D` / `Node2D` khi trúng đòn 0.1s)
```glsl
shader_type canvas_item;
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
void fragment() {
    vec4 tex = texture(TEXTURE, UV);
    tex.rgb = mix(tex.rgb, vec3(1.0), flash_amount);
    COLOR = tex;
}
```

### Sonic Glitch / Heat Distortion (khi trúng `Draconic Roar`)
```glsl
shader_type canvas_item;
uniform float glitch_strength : hint_range(0.0, 1.0) = 0.0;
void fragment() {
    float band = floor(UV.y * 20.0);
    float shift = (fract(sin(band * 12.9898 + TIME * 40.0) * 43758.5453) - 0.5) * 0.06 * glitch_strength;
    vec2 uv = vec2(UV.x + shift, UV.y);
    float r = texture(TEXTURE, uv + vec2(0.015 * glitch_strength, 0.0)).r;
    vec4 base = texture(TEXTURE, uv);
    COLOR = vec4(mix(base.rgb, vec3(r, base.g, base.b), glitch_strength * 0.7), base.a);
}
```

### Thiết lập `AnimatedSprite2D` với `vfx_metadata.json`
- Đặt `Texture Filter = Nearest`.
- Với các VFX có `"blend_mode": "add"` (`lava_impact_burst`, `stun_wisps`), tạo `CanvasItemMaterial` đặt `Blend Mode = Add`.
- Đặt `Offset` theo `anchor_ratio` trong JSON để tâm hiệu ứng khớp chính xác mũi kiếm, miệng rồng hoặc mặt đất.
