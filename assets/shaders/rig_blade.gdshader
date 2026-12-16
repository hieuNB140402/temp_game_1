shader_type canvas_item;
// Katana heat for the cut-out rig: the baked orange blade is re-mapped through a colour ramp (fire or blood) behind a heat front that
// travels from the hilt to the tip; ahead of the front the blade is dark steel. Dark outline pixels are left untouched.

uniform vec2 hilt_px = vec2(0.0);       // hilt position inside the texture, in px (may lie outside it)
uniform vec2 axis = vec2(1.0, 0.0);     // unit vector hilt -> tip
uniform float blade_len = 160.0;
uniform float heat : hint_range(0.0, 1.0) = 0.0;
uniform vec3 hot[6];
uniform vec3 steel[4];

void fragment() {
	vec4 src = texture(TEXTURE, UV);
	vec2 px = UV * vec2(textureSize(TEXTURE, 0));
	float t = dot(px - hilt_px, axis) / blade_len;
	float lum = dot(src.rgb, vec3(0.3, 0.59, 0.11));
	float k = clamp((lum - 0.28) / 0.62, 0.0, 1.0);
	int hi = int(floor(k * 4.99)) + 1;
	int si = int(floor(k * 3.99));
	vec3 col_hot = hot[hi];
	vec3 col_steel = steel[si];
	float front = heat * 1.12;
	float h = smoothstep(t - 0.03, t + 0.03, front);
	vec3 col = mix(col_steel, col_hot, h);
	if (lum < 0.24) {
		col = src.rgb;
	}
	COLOR = vec4(col, src.a);
}
