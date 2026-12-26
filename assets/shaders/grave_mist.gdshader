shader_type canvas_item;
// Mưa Khí Mộ Địa's grave mist (VeyrathGraveFx.Mist): black-violet smoke rolling over the arena floor, drawn into a small SubViewport (one of
// the hero's pixels per texel) and scaled up with nearest filtering. Pixel clouds: rows of round billows, one row before the other, each in
// four flat tones (a lit rim, light, body, shade), stepping along 12 times a second. It rolls in from the right (front: the column its edge
// has reached, the crest standing up behind it) and sinks into the floor (dens 1 -> 0). layer 0 is the bank behind the fighters, 1 the low
// billows before their feet.

uniform vec2 cells = vec2(216.0, 50.0);
uniform float floor_row = 31.0;    // the row of the fighters' feet
uniform float front = 999.0;       // the mist covers the columns >= front (it comes from the right)
uniform float crest = 1.0;         // the billow on the front edge (0: flattened)
uniform float dens = 1.0;          // 1..0: the billows shrink away
uniform float layer = 0.0;
uniform vec4 c_dark : source_color = vec4(0.035, 0.024, 0.051, 1.0);
uniform vec4 c_mid : source_color = vec4(0.075, 0.051, 0.098, 1.0);
uniform vec4 c_light : source_color = vec4(0.129, 0.090, 0.161, 1.0);
uniform vec4 c_rim : source_color = vec4(0.298, 0.173, 0.376, 1.0);

float hash(float p) { return fract(sin(p * 127.1) * 43758.5453); }

// One row of billows standing on row `base`: how deep the pixel is under the top of the billow it belongs to (< 0: outside), and how far to its shaded side.
vec2 row_at(vec2 c, float base, float size, float speed, float seed, float t) {
	float x = c.x + floor(t * speed);
	float gap = size * 0.85;
	vec2 best = vec2(-1.0, 0.0);
	for (int k = -2; k <= 2; k++) {
		float i = floor(x / gap) + float(k);
		float h = hash(i + seed);
		float middle = (i + 0.5) * gap + (h - 0.5) * gap * 0.5;
		float at = middle - floor(t * speed);                       // its column on the screen
		if (at < front - size * 0.4) continue;
		float wall = max(0.0, 1.0 - (at - front) / 34.0) * crest;    // it heaps up behind the front
		float r = size * (0.45 + 0.85 * h * h) * (1.0 + 0.9 * wall) * dens;
		r += floor(sin(t * 2.0 + h * 40.0) * 1.3);                    // breathing by whole pixels
		vec2 d = vec2(x - middle, (c.y - base) * 1.25);
		float depth = r - length(d);
		if (depth > best.x) best = vec2(depth, d.x + d.y);
	}
	return best;
}

void fragment() {
	vec2 c = floor(UV * cells);
	float t = floor(TIME * 12.0) / 12.0;
	vec4 col = vec4(0.0);
	for (int n = 0; n < 2; n++) {
		float f = float(n);
		float base = (layer < 0.5) ? floor_row + f * 6.0 : floor_row + 13.0 + f * 6.0;
		float size = (layer < 0.5) ? 15.0 - f * 3.0 : 11.0 - f * 2.0;
		vec2 q = row_at(c, base, size, 5.0 + f * 4.0, f * 17.0 + layer * 53.0, t);
		if (q.x < 0.0 || c.y > base + 7.0) continue;
		if (q.x < 1.0) col = (q.y < -5.0) ? c_rim : c_light;           // only the shoulders turned to the upper left are lit
		else if (q.x < 3.2 && q.y < -5.0) col = c_light;
		else if (q.y > 3.0 || c.y > base) col = c_dark;
		else col = c_mid;
	}
	COLOR = col;
}
