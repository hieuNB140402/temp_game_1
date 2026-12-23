shader_type canvas_item;
render_mode unshaded;
// A body on fire (BodyBlaze), drawn over a rig's own picture (TEXTURE = its viewport). Every art pixel looks down for the body it could be burning from:
// flames leave the real outline of whatever pose he is in, rise, break up and cool; low tongues creep over the armour; its edges catch the light.
uniform float cells = 144.0;        // art pixels across the viewport
uniform float t = 0.0;
uniform float power : hint_range(0.0, 1.0) = 1.0;
uniform float flare : hint_range(0.0, 1.0) = 0.0;
uniform float lean = -0.25;         // cells sideways for each cell up: the wind, and his own speed
uniform vec2 skull = vec2(72.0, 40.0);   // the head keeps its own fire (OniHead)
uniform vec4 band0 : source_color;
uniform vec4 band1 : source_color;
uniform vec4 band2 : source_color;
uniform vec4 band3 : source_color;
uniform vec4 band4 : source_color;
uniform vec4 band5 : source_color;

float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float near_head(vec2 c) {   // the same, fading out round it: his body's flames sink into the mane instead of stopping at a line
	vec2 q = (c - skull - vec2(-7.0, -10.0)) / vec2(26.0, 19.0);
	return 1.0 - smoothstep(0.35, 1.0, dot(q, q));
}

float head(vec2 c) {   // 1 on the head and its mane
	vec2 q = (c - skull - vec2(-7.0, -8.0)) / vec2(24.0, 17.0);
	return step(dot(q, q), 1.0);
}

vec3 ramp(float h) {
	if (h > 0.86) return band5.rgb;
	if (h > 0.68) return band4.rgb;
	if (h > 0.50) return band3.rgb;
	if (h > 0.32) return band2.rgb;
	if (h > 0.15) return band1.rgb;
	return band0.rgb;
}

void fragment() {
	vec2 c = floor(UV * cells) + 0.5;
	if (abs(c.x - skull.x) > 50.0 || c.y < skull.y - 60.0 || c.y > skull.y + 74.0) discard;   // never that far from him: spare the phone
	float here = step(0.5, textureLod(TEXTURE, c / cells, 0.0).a);
	float wisp = noise(vec2(c.x * 0.34, c.y * 0.20 + t * 7.0));
	float fine = noise(vec2(c.x * 0.75 + 9.0, c.y * 0.42 + t * 11.0));
	float rag = 0.62 * wisp + 0.38 * fine;
	vec4 o = vec4(0.0);
	if (here < 0.5) {
		float h = 0.0;
		float bend = (noise(vec2(c.x * 0.16 + 31.0, c.y * 0.13 + t * 3.6)) - 0.5) * 7.0;
		for (int k = 0; k < 16; k++) {
			float d = k < 8 ? float(k) : 8.0 + float(k - 8) * 2.0;
			vec2 s = c + vec2(-lean * d + bend * min(1.0, 0.25 + d * 0.08), d + 0.5);
			float on = step(0.5, textureLod(TEXTURE, s / cells, 0.0).a) * (1.0 - head(s));
			if (on > 0.5) on = step(0.5, textureLod(TEXTURE, (s + vec2(0.0, 3.0)) / cells, 0.0).a);   // a body, not a spark or the edge of the blade
			float tall = noise(vec2(s.x * 0.27 + 5.0, t * 2.4 + s.y * 0.04));          // a tongue here is long, there short, and they take turns
			float len = (1.5 + 34.0 * tall * tall * tall) * power * (1.0 + 0.6 * flare);
			h = max(h, on * (1.0 - d / max(len, 0.01)));
		}
		if (h > 0.0) h = h * 0.86 - 0.85 * (rag - 0.36) * (1.15 - 0.6 * h);
		h -= 0.55 * near_head(c);
		if (h > 0.04) o = vec4(ramp(h), 1.0);
	} else if (head(c) < 0.5) {
		float side = 4.0 - texture(TEXTURE, (c + vec2(3.0, 0.0)) / cells).a - texture(TEXTURE, (c - vec2(3.0, 0.0)) / cells).a
				- texture(TEXTURE, (c + vec2(0.0, 4.0)) / cells).a - texture(TEXTURE, (c - vec2(0.0, 4.0)) / cells).a;
		float rim = 4.0 - texture(TEXTURE, (c + vec2(1.0, 0.0)) / cells).a - texture(TEXTURE, (c - vec2(1.0, 0.0)) / cells).a
				- texture(TEXTURE, (c + vec2(0.0, 1.0)) / cells).a - texture(TEXTURE, (c - vec2(0.0, 1.0)) / cells).a;
		// low tongues climbing the armour: long upright shapes, few, denser towards his edges
		float climb = 0.7 * noise(vec2(c.x * 0.30 + 60.0 - lean * c.y * 0.30, c.y * 0.085 + t * 2.1)) + 0.3 * wisp;
		float h = (climb - 0.68 + 0.055 * min(side, 2.0) + 0.16 * flare) * 3.4;
		if (h * power > 0.03) o = vec4(ramp(h), 1.0);
		else o = vec4(band3.rgb, power * (min(rim, 1.0) * 0.40 + 0.08 + 0.06 * wisp));   // the fire lights him
	}
	COLOR = o;
}
