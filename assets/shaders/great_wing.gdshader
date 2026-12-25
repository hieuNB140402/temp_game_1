shader_type canvas_item;
// Veyrath's great wings (VeyrathWings): the left half of the picture is violet, the right half his own colours; `turn` goes from his own (0) to the violet (1),
// clump of pixels by clump of pixels. A pixel (1, 0, phase) is the eye of a soul in a hole: it glows, and shuts now and then.
uniform float turn = 1.0;
void fragment() {
	vec2 cell = floor(UV / TEXTURE_PIXEL_SIZE / 2.0);
	float grain = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
	COLOR = grain < turn ? texture(TEXTURE, UV) : texture(TEXTURE, UV + vec2(0.5, 0.0));
	if (COLOR.r > 0.99 && COLOR.g < 0.01) COLOR.rgb = fract(TIME * 0.55 + COLOR.b) < 0.8 ? vec3(0.94, 0.42, 0.74) : vec3(0.035, 0.02, 0.06);
}
