shader_type canvas_item;
render_mode unshaded;
// The dark breath of a corrupted hero (AbyssAura), drawn behind a rig's own picture (TEXTURE = its viewport), on its art pixels. Every free pixel looks
// down for the body or the blade it could be rising from: black smoke with violet and blood in its root, a few long tongues that take turns, torn off at the
// top into rags that drift away. Flat tones, no see-through ones.
uniform float cells = 144.0;        // art pixels across the viewport
uniform float t = 0.0;
uniform float power : hint_range(0.0, 1.0) = 1.0;
uniform float lean = -0.25;         // cells sideways for each cell up: the wind, and her own speed
uniform vec2 heart = vec2(72.0, 100.0);   // the middle of her, in cells
uniform vec4 tone0 : source_color;  // the smoke
uniform vec4 tone1 : source_color;
uniform vec4 tone2 : source_color;
uniform vec4 tone3 : source_color;  // the root

float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float body(sampler2D pic, vec2 s) { return step(0.5, textureLod(pic, s / cells, 0.0).a); }

void fragment() {
	vec2 c = floor(UV * cells) + 0.5;
	if (abs(c.x - heart.x) > 58.0 || c.y < heart.y - 66.0 || c.y > heart.y + 40.0 || body(TEXTURE, c) > 0.5) discard;   // spare the phone
	float rag = 0.62 * noise(vec2(c.x * 0.26, c.y * 0.13 + t * 4.6)) + 0.38 * noise(vec2(c.x * 0.62 + 9.0, c.y * 0.33 + t * 7.4));
	float bend = (noise(vec2(c.x * 0.10 + 31.0, c.y * 0.085 + t * 2.3)) - 0.5) * 11.0;
	float h = 0.0;
	for (int k = 0; k < 15; k++) {
		float d = k < 5 ? float(k) : 5.0 + float(k - 5) * 3.2;
		vec2 s = c + vec2(-lean * d + bend * min(1.0, 0.10 + d * 0.05), d + 0.5);
		if (body(TEXTURE, s) < 0.5 || body(TEXTURE, s + vec2(0.0, 2.0)) < 0.5) continue;   // a body, not a loose spark
		float tall = noise(vec2(s.x * 0.17 + 5.0, t * 1.5 + s.y * 0.03));
		float len = (3.0 + 62.0 * tall * tall * tall) * power;
		h = max(h, 1.0 - d / max(len, 0.01));
	}
	if (h > 0.0) h = h * 0.92 - 0.95 * (rag - 0.34) * (1.10 - 0.55 * h);
	if (h <= 0.05) discard;
	COLOR = vec4(h > 0.72 ? tone3.rgb : (h > 0.50 ? tone2.rgb : (h > 0.25 ? tone1.rgb : tone0.rgb)), 1.0);
}
