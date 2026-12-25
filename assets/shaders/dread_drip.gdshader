shader_type canvas_item;
render_mode unshaded;
// The night that leaks out of Syzareth's wings (DreadShroud), behind his own picture (TEXTURE = the rig's viewport): every free cell looks up for the wing it could
// be running from; long threads and rags that sink, thin out and are torn off. Flat tones.
uniform float cells = 250.0;
uniform float t = 0.0;
uniform float dark = 1.0;
uniform float lean = 0.18;                 // cells back for each cell down
uniform vec4 zone = vec4(6.0, 20.0, 244.0, 205.0);   // where it may run, in cells

uniform float middle = 125.0;             // cells: left of it the one colour, right of it the other
uniform vec4 drip_l : source_color;
uniform vec4 drip_r : source_color;

float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

// A macro, not a function: the compiler refuses TEXTURE handed to one ("custom_samplers").
#define BODY(s) step(0.5, textureLod(TEXTURE, (s) / cells, 0.0).a)

void fragment() {
	vec2 c = floor(UV * cells) + 0.5;
	if (c.x < zone.x || c.x > zone.z || c.y < zone.y || c.y > zone.w || BODY(c) > 0.5) discard;
	float bend = (noise(vec2(c.x * 0.07 + 11.0, c.y * 0.06 - t * 0.9)) - 0.5) * 9.0;
	float h = 0.0;
	for (int k = 0; k < 14; k++) {
		float d = 1.0 + float(k) * 3.4;
		vec2 s = c + vec2(-lean * d + bend * min(1.0, d * 0.04), -d);
		if (BODY(s) < 0.5) continue;
		float slow = noise(vec2(s.x * 0.30 + 3.0, t * 0.28)) * 0.7 + noise(vec2(s.x * 0.83 + 40.0, t * 0.5)) * 0.3;
		float len = 62.0 * slow * slow * slow * slow * dark + 1.0;
		h = max(h, 1.0 - d / len);
	}
	h -= 0.75 * noise(vec2(c.x * 0.55, c.y * 0.11 - t * 1.6)) * (1.0 - 0.5 * h);
	vec2 rim = min(c - zone.xy, zone.zw - c);   // thins out before the border of his picture, or it would be cut straight
	h -= 0.9 * (1.0 - smoothstep(0.0, 26.0, min(rim.x, rim.y) + 12.0 * (noise(c * 0.4) - 0.5)));
	if (h <= 0.02) discard;
	vec3 col = c.x + 26.0 * (noise(vec2(c.y * 0.055 + 3.0, t * 0.3)) - 0.5) + 15.0 * (noise(vec2(c.y * 0.33 + 60.0, c.x * 0.05 + t * 0.6)) - 0.5) < middle ? drip_l.rgb : drip_r.rgb;
	COLOR = vec4(h > 0.34 ? col : col * 0.55, 1.0);
}
