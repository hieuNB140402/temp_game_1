shader_type canvas_item;
render_mode unshaded;
// The dark around Syzareth (DreadShroud), on the hero's pixels: his shadow, a torn pool on the floor that crawls towards the hero and burns at a few places of its
// edge, and the air behind him, from which the light runs into his chest. Three flat steps, ragged edges.
uniform vec2 cells = vec2(200.0, 150.0);   // of the quad
uniform vec2 feet = vec2(100.0, 118.0);
uniform vec2 heart = vec2(100.0, 62.0);
uniform float t = 0.0;
uniform float dark = 1.0;                  // 0 none, 1 standing, more in a move
uniform float reach = 0.0;                 // 0..1: the shadow stretched towards the hero
uniform float ground = 1.0;                // 0: he is in the air and has no shadow under him
uniform float dawn = 0.0;                  // his end: for one breath it is morning
uniform vec4 rim_l : source_color;         // the burning edge, towards the hero and away from him
uniform vec4 rim_r : source_color;
uniform vec4 pool_l : source_color;        // the shadow and the air, on either side of him
uniform vec4 pool_r : source_color;
uniform vec4 air_l : source_color;
uniform vec4 air_r : source_color;

float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float pool(vec2 p) {   // over 0 = in the shadow; p from the feet, the floor seen flat
	float side = p.x < 0.0 ? 1.0 + 1.9 * reach : 1.0;
	float r = length(vec2(p.x / (46.0 * side), p.y / 8.6));
	float crawl = noise(vec2(p.x * 0.055 + t * 0.55, p.y * 0.62 + 7.0)) * 0.7 + noise(vec2(p.x * 0.17 + t * 0.9, p.y * 1.1 + 31.0)) * 0.3;
	return (0.34 + 0.34 * dark) * (0.62 + 0.95 * crawl) - r;
}

void fragment() {
	vec2 c = floor(UV * cells) + 0.5;
	vec2 p = c - feet;
	float mid = step((noise(vec2(c.y * 0.16, t * 0.5)) - 0.5) * 16.0, p.x);   // where one side meets the other
	float s = pool(p) * step(0.01, ground);
	if (ground < 1.0) s -= (1.0 - ground) * 1.6;
	if (s > 0.0 && p.y > -12.0) {
		float lit = noise(vec2(c.x * 0.09 - t * 0.7, c.y * 0.3 + 3.0));
		bool edge = min(min(pool(p + vec2(1.0, 0.0)), pool(p - vec2(1.0, 0.0))), min(pool(p + vec2(0.0, 1.0)), pool(p - vec2(0.0, 1.0)))) <= 0.0;
		vec3 rim = p.x < 0.0 ? rim_l.rgb : rim_r.rgb;
		vec3 deep = mix(pool_l.rgb, pool_r.rgb, mid);
		float vein = noise(vec2(c.x * 0.07 + t * 0.35, c.y * 0.42 - 9.0));   // slow light inside it
		COLOR = vec4(edge && lit > 0.52 ? rim * (lit > 0.64 ? 1.0 : 0.6) : deep * (abs(vein - 0.5) < 0.035 ? 2.6 : (vein > 0.5 ? 1.0 : 0.62)), edge && lit <= 0.52 ? 0.6 : 0.9);
	} else {
		vec2 q = (c - heart) / vec2(64.0, 54.0);
		float d = length(q);
		float a = atan(q.y, q.x);
		float run = noise(vec2(a * 7.0 + 30.0, d * 1.5 + t * 0.35)) * 0.55 + noise(vec2(a * 19.0 + 80.0, d * 2.6 + t * 0.7)) * 0.45;   // streaks that slide inwards
		float h = (1.12 - d) * (0.50 + 0.55 * dark) + (run - 0.5) * 0.80 * d;
		h *= smoothstep(1.15, 0.8, d) * smoothstep(6.0, -14.0, p.y) * smoothstep(0.0, 0.35, dark);
		float al = h > 0.56 ? 0.52 : (h > 0.38 ? 0.40 : (h > 0.22 ? 0.27 : (h > 0.08 ? 0.14 : 0.0)));
		if (dawn > 0.0 && al <= 0.14) {
			vec2 w = (c - vec2(heart.x, feet.y - 14.0)) / vec2(98.0, 104.0);
			float ray = noise(vec2(atan(w.y, w.x) * 9.0 + 70.0, t * 0.15)) * 0.7 + noise(vec2(atan(w.y, w.x) * 25.0 + 9.0, t * 0.2)) * 0.3;
			float g = (dawn * 1.08 - length(w)) + (ray - 0.5) * 0.55 * length(w);
			g *= smoothstep(-2.0, -14.0, p.y - 10.0) * smoothstep(1.02, 0.8, abs(w.x));
			float la = g > 0.62 ? 0.80 : (g > 0.42 ? 0.62 : (g > 0.24 ? 0.42 : (g > 0.08 ? 0.20 : 0.0)));
			if (la <= 0.0) discard;
			COLOR = vec4(g > 0.42 ? vec3(1.0, 0.90, 0.66) : vec3(0.98, 0.70, 0.44), la * min(1.0, dawn * 1.6));
		} else {
			if (al <= 0.0) discard;
			COLOR = vec4(mix(air_l.rgb, air_r.rgb, mid), al);
		}
	}
}
