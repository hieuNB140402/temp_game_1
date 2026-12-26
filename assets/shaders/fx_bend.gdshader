shader_type canvas_item;
// A sheet that bends the arena instead of painting on it (FxFlip: sheet.json meta "bend"; drawn by art_src/enemy_syzareth/fx/bend.py). Its palette holds two kinds of colour: a full one is
// painted as it is; one of half alpha says where the light of this cell comes from: r, g = the way there in cells (128 = none), b = how much of it (32 = as it is).
uniform sampler2D palette : filter_nearest;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
varying vec4 tint;

void vertex() { tint = COLOR; }

void fragment() {
	vec4 p = texelFetch(palette, ivec2(int(texture(TEXTURE, UV).r * 255.0 + 0.5), 0), 0);
	if (p.a > 0.25 && p.a < 0.75) {
		vec2 size = vec2(textureSize(TEXTURE, 0));
		vec2 cell = vec2(1.0) / max(vec2(length(vec2(dFdx(UV.x), dFdy(UV.x))), length(vec2(dFdx(UV.y), dFdy(UV.y)))) * size, vec2(0.0001));   // one cell in screen pixels
		vec2 middle = (floor(UV * size) + 0.5 - UV * size) * cell;
		vec2 way = floor(p.rg * 255.0 + 0.5) - 128.0;
		vec2 uv = SCREEN_UV + (middle + way * cell) * SCREEN_PIXEL_SIZE;
		COLOR = vec4(texture(screen, clamp(uv, vec2(0.002), vec2(0.998))).rgb * p.b * 255.0 / 32.0, 1.0) * tint;
	} else {
		COLOR = p * tint;
	}
}
