shader_type canvas_item;
// A long skirt on a hero's rig (RigDrape): moved by whole art pixels, so the drawing stays pixel art. The ash is rig_ash.gdshader's.
uniform float cell = 6.0;        // texture px of one art px
uniform float top = 0.0;         // art px, from the top of the texture, where the cloth is held
uniform float rows = 28.0;       // ... and over how many rows it comes to its full sway
uniform float sway = 1.3;        // art px sideways at the hem
uniform float lift = 0.9;        // art px up and down at the hem
uniform float speed = 2.4;       // rad/s
uniform float phase = 0.0;
uniform float side = 0.0;        // which way a draught blows it: -1 left, 1 right, 0 both ways from `mid`
uniform float mid = 30.0;
uniform float half_w = 20.0;
uniform vec2 pull = vec2(0.0);   // art px the hem is left behind
uniform float open = 0.0;        // 0..1 a draught from below
uniform float gust = 0.0;
uniform float still = 0.0;       // 1: hair: neither a draught nor the floor lifts it
uniform float sunk = 0.0;        // art px the lowest hem would be under the floor
uniform float amount = 0.0;      // the ash
uniform float ash_top = 0.0;
uniform float ash_bottom = 864.0;
uniform vec4 edge_0 : source_color = vec4(1.0);
uniform vec4 edge_1 : source_color = vec4(1.0);
uniform vec4 edge_2 : source_color = vec4(1.0);
varying vec2 at;
varying vec4 tint;

void vertex() { tint = COLOR; at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

float bayer2(vec2 a) {
	a = floor(a);
	return fract(a.x / 2.0 + a.y * a.y * 0.75);
}

void fragment() {
	vec2 a = floor(UV / TEXTURE_PIXEL_SIZE / cell);
	float w = clamp((a.y - top) / rows, 0.0, 1.15);
	w = w * sqrt(w);
	float free = 1.0 - still;
	float t = TIME * speed + phase;
	float big = 1.0 + gust * 1.1;
	float out_x = side != 0.0 ? side : clamp((a.x - mid) / half_w, -1.0, 1.0);
	float dx = w * (sway * big * (sin(a.y * 0.30 - t) + 0.5 * sin(a.y * 0.15 - t * 0.57 + 1.3)) + pull.x + open * 6.0 * out_x * free);
	float dy = w * (lift * big * sin(a.x * 0.34 - t * 0.8 + 0.6) + pull.y - free * open * 5.0 * (0.5 + 0.5 * abs(out_x)) - free * max(0.0, sunk + pull.y));
	vec2 s = (a - vec2(floor(dx + 0.5), floor(dy + 0.5)) + 0.5) * cell * TEXTURE_PIXEL_SIZE;
	COLOR = (s.x < 0.0 || s.y < 0.0 || s.x > 1.0 || s.y > 1.0) ? vec4(0.0) : texture(TEXTURE, s) * tint;
	if (amount > 0.0) {
		vec2 c = floor(at / cell);
		float d = bayer2(c * 0.5) * 0.25 + bayer2(c);
		float left = (ash_bottom - c.y * cell) / (ash_bottom - ash_top) + d * 0.3 - amount * 1.56;
		if (left < 0.0) COLOR.a = 0.0;
		else if (COLOR.a > 0.5 && left < 0.26) {
			float r = fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453);
			COLOR.rgb = r < 0.3 ? edge_0.rgb : (r < 0.62 ? edge_1.rgb : edge_2.rgb);
		}
	}
}
