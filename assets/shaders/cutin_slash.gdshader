shader_type canvas_item;
// The slash across the sky with the hero's eyes in it as his ultimate begins (UltimateCut). VERTEX is in its own units: x along the cut, y across it, 0 in the middle.
// Each hero tears it out of another stuff (kind): 0 iron plate, 1 ink that burns, 2 the moon's limb, 3 stone that cracks, 4 stone the dark seeps out of.

uniform sampler2D pic : source_color, filter_linear_mipmap;
uniform vec2 pic_size = vec2(1000.0, 500.0);
uniform vec2 face = vec2(500.0, 250.0);     // of the picture, what stands at `face_at`
uniform vec2 face_at = vec2(100.0, 0.0);    // in the slash
uniform vec2 eye_a = vec2(480.0, 240.0);    // of the picture
uniform vec2 eye_b = vec2(520.0, 240.0);
uniform float scale = 1.3;                  // units a pixel of the picture takes
uniform vec2 turn = vec2(1.0, 0.0);         // cos and sin of the slash: the face in it stays upright
uniform vec2 half_size = vec2(600.0, 122.0);
uniform float bow = 34.0;                   // how far the blade is bent upwards
uniform float front = 0.0;                  // how far the cut has run, 0 to 1
uniform float open = 0.0;                   // 0 a closed cut, 1 wide open
uniform float gather = 0.0;                 // the closed cut draws in to the eyes
uniform float glint = 0.0;                  // the light in the eyes
uniform float age = 0.0;
uniform int kind = 0;
uniform vec4 rim : source_color = vec4(1.0, 0.5, 0.2, 1.0);
uniform vec4 dust : source_color = vec4(0.6, 0.5, 0.7, 1.0);

varying vec2 p;

void vertex() { p = VERTEX; }

float hash(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float hash2(vec2 v) { return fract(sin(dot(v, vec2(127.1, 311.7))) * 43758.5453); }
float soft(float x) { float i = floor(x); float f = fract(x); return mix(hash(i), hash(i + 1.0), f * f * (3.0 - 2.0 * f)) - 0.5; }
float sharp(float x) { float i = floor(x); return mix(hash(i), hash(i + 1.0), fract(x)) - 0.5; }
float cloud(vec2 v) {
	vec2 i = floor(v); vec2 f = fract(v); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), f.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), f.x), f.y);
}

// Half the width at u (0 its start, 1 its point): a blade that swells to the eyes and runs out in a long point.
float width_at(float u) {
	float grow = mix(0.40, 1.0, smoothstep(0.0, 0.58, u));
	float run = clamp((u - 0.60) / 0.40, 0.0, 1.0);
	return half_size.y * grow * pow(max(0.0, 1.0 - pow(run, 1.7)), 0.9);
}

void fragment() {
	float u = (p.x + half_size.x) / (2.0 * half_size.x);
	float m = 2.0 * u - 1.0;
	float y = p.y + bow * (0.5 - m * m);
	float side = step(y, 0.0);                      // 1 above the middle
	float seed = side * 57.0;
	float thin = smoothstep(1.0, 0.72, u);          // everything on the edge runs out with the point
	float r = 0.0;
	if (kind == 0) {                                // torn plate: teeth that hang over one way
		float t = p.x / 104.0 + sharp(p.x / 230.0 + seed) * 1.5 + seed; float i = floor(t); float f = fract(t);
		r = (pow(f, 1.6) - 0.4) * (6.0 + 44.0 * hash(i) * hash(i + 4.0)) + sharp(p.x / 34.0 + seed) * 13.0 + sharp(p.x / 9.0 + seed) * 3.0;
	} else if (kind == 1) { r = soft(p.x * 0.012 + seed) * 20.0 + soft(p.x * 0.05 + seed) * 7.0; }
	else if (kind >= 3) { r = sharp(p.x / 63.0 + seed) * 36.0 + sharp(p.x / 21.0 + seed) * 8.0; }
	float w = width_at(clamp(u, 0.0, 1.0)) * open;
	float e = w - abs(y) + r * open * mix(0.15, 1.0, thin);         // how deep inside the cut
	float o = -e;

	// the face
	vec2 d = p - face_at;
	vec2 q = face + vec2(d.x * turn.x - d.y * turn.y, d.x * turn.y + d.y * turn.x) / scale;
	vec3 c = texture(pic, q / pic_size).rgb * mix(0.30, 1.0, smoothstep(0.0, 34.0, e)) * mix(0.45, 1.0, smoothstep(0.0, 0.30, u)) * smoothstep(0.1, 0.7, open);
	for (int i = 0; i < 2; i++) {
		vec2 v = q - (i == 0 ? eye_a : eye_b);
		float glow = exp(-(v.x * v.x / 130.0 + v.y * v.y / 34.0)) * 0.55 + exp(-(v.x * v.x / 1500.0 + v.y * v.y / 5.0)) * 0.26;
		c += mix(rim.rgb, vec3(1.0), 0.12) * glow * glint;
	}
	vec4 col = vec4(c, smoothstep(0.0, 1.5, e));

	// what it is torn out of; `lay` puts a colour under what is there already
	vec4 under = vec4(0.0);
	float in_lip = 0.0;
	if (kind == 0) {
		in_lip = (1.0 - smoothstep(2.0, 4.0, e)) * step(0.0, e);
		float band = (11.0 + 16.0 * cloud(vec2(p.x * 0.016, seed))) * open * thin;
		float grain = 0.75 + 0.5 * cloud(p * vec2(0.03, 0.22));
		float a = step(0.0, o) * (1.0 - smoothstep(band - 1.5, band, o));
		under = vec4(mix(vec3(0.27, 0.25, 0.31), vec3(0.06, 0.055, 0.075), clamp(o / max(band, 1.0), 0.0, 1.0)) * grain, a);
	} else if (kind == 1) {
		float hair = cloud(vec2(p.x * 0.007, y * 0.32 + seed));     // the hairs of the brush
		float band = (10.0 + 26.0 * hair) * open * mix(0.25, 1.0, thin);
		float ink = step(0.0, o) * (1.0 - smoothstep(band - 2.0, band, o));
		float lick = cloud(vec2(p.x * 0.030 + seed, (o * 0.030 - age * 3.4))) * 0.65 + cloud(vec2(p.x * 0.075, o * 0.07 - age * 5.5)) * 0.35;
		float far = clamp((o - band * 0.7) / (66.0 * open * thin + 0.01), 0.0, 1.0);
		float fire = step(0.0, o) * smoothstep(far * 0.8 + 0.14, far * 0.8 + 0.30, lick) * (1.0 - far);
		vec3 hot = mix(vec3(0.34, 0.02, 0.02), rim.rgb, smoothstep(0.30, 0.75, lick * (1.2 - far)));
		under = vec4(mix(hot, vec3(0.022, 0.014, 0.016), ink), max(ink, fire * 0.95));
		in_lip = (1.0 - smoothstep(1.0, 3.5, e)) * step(0.0, e) * (0.45 + 0.55 * cloud(vec2(p.x * 0.05 - age * 2.0, seed)));
	} else if (kind == 2) {
		float limb = pow(max(0.0, sin(3.14159 * clamp(u, 0.0, 1.0))), 1.4);
		float thick = mix(19.0, 4.0, side) * limb * open + 1.0;
		float a = step(0.0, o) * (1.0 - smoothstep(thick - 1.5, thick, o));
		float halo = step(0.0, o) * pow(1.0 - clamp(o / (62.0 * open * mix(1.0, 0.45, side) + 0.01), 0.0, 1.0), 2.2) * 0.42 * limb;
		float maria = smoothstep(0.52, 0.70, cloud(p * vec2(0.020, 0.09)));
		under = vec4(mix(rim.rgb * 0.85, mix(vec3(0.93, 0.92, 1.0), vec3(0.66, 0.62, 0.80), maria * 0.8), a), max(a, halo));
		in_lip = (1.0 - smoothstep(1.0, 2.5, e)) * step(0.0, e) * 0.8;
	} else {
		float band = (9.0 + 15.0 * hash(floor(p.x / 63.0 + seed))) * open * thin;
		float a = step(0.0, o) * (1.0 - smoothstep(band - 1.5, band, o));
		float grain = 0.7 + 0.6 * cloud(p * 0.11);
		vec3 stone = (kind == 3 ? vec3(0.36, 0.34, 0.33) : vec3(0.13, 0.04, 0.05)) * grain * mix(1.0, 0.45, clamp(o / max(band, 1.0), 0.0, 1.0));
		under = vec4(stone, a);
		float i = floor(p.x / 63.0 + seed);                             // a crack runs out from every other corner
		float run = o / ((26.0 + 74.0 * hash(i + 3.0)) * open * thin + 0.01);
		float lean = (hash(i + 7.0) - 0.5) * 1.3;
		float at = (i - seed + 0.5) * 63.0 + lean * o + sharp(o / 15.0 + i * 9.0) * 15.0;
		float crack = step(0.0, o) * step(run, 1.0) * step(0.35, hash(i + 11.0)) * (1.0 - smoothstep(2.6 * (1.0 - run) + 0.2, 2.6 * (1.0 - run) + 1.4, abs(p.x - at)));
		if (kind == 4) {
			float far = clamp(o / (92.0 * open * thin + 0.01), 0.0, 1.0);
			float seep = cloud(vec2(p.x * 0.017 + seed, o * 0.024 - age * 0.9)) * 0.6 + cloud(vec2(p.x * 0.05, o * 0.05 - age * 1.5)) * 0.4;
			float dark = step(0.0, o) * smoothstep(far * 0.9, far * 0.9 + 0.22, seep) * (1.0 - far);
			under = mix(vec4(mix(vec3(0.24, 0.010, 0.025), vec3(0.03, 0.0, 0.012), smoothstep(0.0, 0.35, seep - far * 0.9)), dark), under, a);
		}
		if (crack > 0.01 && a < 0.5) under = mix(under, vec4(kind == 3 ? vec3(0.03, 0.026, 0.026) : rim.rgb * 0.85, 1.0), crack);
		in_lip = (1.0 - smoothstep(1.5, 3.5, e)) * step(0.0, e);
	}
	// ash, sparks or splinters that leave the edge, in the arena's own pixels
	for (int l = 0; l < 2; l++) {
		float cell = l == 0 ? 44.0 : 31.0;
		vec2 v = vec2(p.x - age * (38.0 + 30.0 * float(l)), y + (side * 2.0 - 1.0) * age * (46.0 + 26.0 * float(l)));
		vec2 g = floor(v / cell); float h = hash2(g + float(l) * 19.0);
		vec2 at = (g + 0.25 + 0.5 * vec2(hash2(g + 5.0), hash2(g + 9.0))) * cell;
		float size = (h > 0.80 ? 4.96 : 2.48) * (kind == 2 ? 0.75 : 1.0);
		float near = 1.0 - clamp(o / 105.0, 0.0, 1.0);
		float there = step(kind == 1 ? 26.0 : 3.0, o) * step(1.0 - near * (kind == 2 ? 0.40 : 0.72), h) * step(abs(v.x - at.x), size) * step(abs(v.y - at.y), size) * open * thin;
		if (there > 0.3) under = mix(under, vec4(dust.rgb * (0.65 + 0.6 * hash2(g + 2.0)), 1.0), there * (0.45 + 0.55 * near));
	}
	col.rgb = mix(col.rgb, rim.rgb, in_lip);
	col = vec4(mix(under.rgb, col.rgb, col.a), max(col.a, under.a));

	// the cut before it opens and after it has closed: a line, brightest in its middle
	float eye_u = (face_at.x + half_size.x) / (2.0 * half_size.x);
	float from = mix(0.0, eye_u - 0.02, gather); float to = mix(front, eye_u + 0.02, gather);
	float along = clamp((u - from) / max(to - from, 0.001), 0.0, 1.0);
	float fat = 5.5 * pow(sin(3.14159 * mix(along, pow(along, 2.0), step(front, 0.999))), 0.5) * (1.0 - open);
	float seam = (1.0 - smoothstep(fat * 0.5, fat + 0.5, abs(y))) * step(0.05, 1.0 - open);
	col = mix(col, vec4(mix(rim.rgb, vec3(1.0, 0.98, 0.95), 1.0 - smoothstep(0.0, fat * 0.55 + 0.1, abs(y))), 1.0), seam);
	COLOR = vec4(col.rgb, col.a * step(from, u) * step(u, to) * step(0.001, front));
}
