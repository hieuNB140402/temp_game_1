shader_type canvas_item;
render_mode unshaded;
// Daybreak over the whole field (KingReveal), on the hero's pixels: it runs out from the sun in ragged rays, in flat steps, and has no edge of its own.
uniform vec2 cells = vec2(480.0, 320.0);   // of the quad
uniform vec2 sun = vec2(240.0, 160.0);
uniform float level = 0.0;                 // 0 night, 1 day
uniform float t = 0.0;

float hash(vec2 p) { p = fract(p * vec2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }

float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 q = floor(UV * cells) + 0.5 - sun;
	float d = length(q);
	vec2 a = q / max(d, 0.5);
	float ray = noise(a * 5.0 + vec2(t * 0.16, 9.0)) * 0.65 + noise(a * 15.0 + vec2(40.0, t * 0.22)) * 0.35;
	ray += (noise(a * 34.0 + vec2(t * 0.5, 80.0)) - 0.5) * 0.22;
	float h = level * 2.0 - d / 200.0 + (ray - 0.5) * 0.85 * min(1.0, d / 40.0) + 0.05 * sin(t * 2.1 + d * 0.03);
	h += (hash(floor(UV * cells)) - 0.5) * 0.05;   // the steps melt into each other
	float al = clamp(floor(h * 7.0) / 7.0, 0.0, 1.45) * 0.33;
	if (al <= 0.0) discard;
	COLOR = vec4(mix(vec3(0.98, 0.62, 0.36), vec3(1.0, 0.91, 0.68), clamp(floor(h * 5.0) / 5.0, 0.0, 1.0)), al);
}
