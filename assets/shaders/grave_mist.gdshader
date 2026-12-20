shader_type canvas_item;
// Mưa Khí Mộ Địa's grave mist (VeyrathGraveFx.Mist): a low violet-grey fog over the arena floor, drawn into a small SubViewport (one fog
// cell per texel) and scaled up with nearest filtering, so every cell is one hard-edged pixel. Three flat tones and a lit rim, ordered
// (Bayer) dithering instead of soft alpha. It rolls in from the right (front: the cell column its edge has reached, a crest of thick
// billow riding on it) and clears by dithering away (dens 1 -> 0). layer 0 is the bank behind the fighters, 1 the thin skin in front.

uniform vec2 cells = vec2(216.0, 50.0);
uniform float floor_row = 31.0;    // the cell row of the fighters' feet
uniform float front = 999.0;       // the mist covers the columns >= front (it comes from the right)
uniform float crest = 1.0;         // the billow on the front edge (0: flattened)
uniform float dens = 1.0;          // 0..1: clears by dithering out
uniform float layer = 0.0;
uniform vec4 c_dark : source_color = vec4(0.22, 0.20, 0.28, 1.0);
uniform vec4 c_mid : source_color = vec4(0.36, 0.33, 0.44, 1.0);
uniform vec4 c_light : source_color = vec4(0.55, 0.51, 0.63, 1.0);
uniform vec4 c_rim : source_color = vec4(0.74, 0.69, 0.84, 1.0);
uniform vec4 c_glow : source_color = vec4(0.78, 0.60, 0.91, 1.0);

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float fbm(vec2 p) {
	float v = 0.0;
	float a = 0.5;
	for (int k = 0; k < 3; k++) {
		v += a * noise(p);
		p = p * 2.07 + vec2(11.0, 5.0);
		a *= 0.5;
	}
	return v;
}

float b2(vec2 p) { p = mod(p, 2.0); return mod(2.0 * p.x + 3.0 * p.y, 4.0); }

float bayer(vec2 c) {   // the 4 x 4 ordered dither threshold, 0..1
	return (4.0 * b2(c) + b2(floor(c / 2.0)) + 0.5) / 16.0;
}

void fragment() {
	vec2 c = floor(UV * cells);
	float t = TIME;
	float back = 1.0 - layer;
	// the bank's top above the feet line, in cells: rounded billows (two octaves of slow noise) drifting left, taller behind the fighters
	float lump = fbm(vec2(c.x * 0.045 + t * 0.12, layer * 9.0)) * 1.4 + fbm(vec2(c.x * 0.13 + t * 0.25, 3.0 + layer * 5.0)) * 0.5;
	float h = mix(2.0, 6.0, back) + lump * mix(5.0, 10.0, back);
	// the rolling wall on the front: a steep face, a long back slope (cells behind the front edge)
	float d = c.x - front;
	float wall = (d < 0.0) ? 0.0 : min(1.0, d / 2.5) * pow(max(0.0, 1.0 - d / 30.0), 0.7);
	h += wall * crest * mix(12.0, 22.0, back);
	float edge = front + (fbm(vec2(c.y * 0.35, t * 1.2)) - 0.5) * 5.0;   // a ragged front edge
	float top = floor_row - h;
	float depth = c.y - top;
	float wisp = fbm(vec2(c.x * 0.09 - t * 0.45, c.y * 0.55));   // strands just above the bank
	bool in_bank = c.x >= edge && depth >= 0.0;
	bool in_wisp = c.x >= edge && depth < 0.0 && depth > -4.0 && wisp > 0.62 + (-depth) * 0.05;
	float body = fbm(vec2(c.x * 0.10 - t * 0.3, c.y * 0.22 + t * 0.08));
	// how much of the cell is mist (the ordered dither cuts it): solid under the rim, thinning toward the camera so the floor shows
	float keep = dens * mix(0.6, 1.0, back);
	keep *= 0.6 + 0.4 * smoothstep(0.0, 3.0, depth);
	keep *= 0.7 + 0.45 * body;
	keep *= 1.0 - 0.55 * smoothstep(floor_row + 2.0, cells.y, c.y);
	keep *= smoothstep(-1.0, 2.0, c.x - edge);
	if (in_wisp) keep = dens * 0.45 * back;
	vec4 col = c_mid;
	if (in_wisp) col = c_light;
	else if (depth < 1.0) col = (wall > 0.3) ? c_glow : c_rim;
	else if (depth < 2.5 || body > 0.68) col = c_light;
	else if (body < 0.38) col = c_dark;
	float a = ((in_bank || in_wisp) && bayer(c) <= keep) ? mix(0.62, 0.9, back) : 0.0;
	COLOR = vec4(col.rgb, a);
}
