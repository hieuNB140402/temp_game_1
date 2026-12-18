shader_type canvas_item;
// Blind Fog over the battlefield (CombatMechHud): wide low banks of fog drifting sideways, thicker near the floor. Drawn into a small SubViewport (a quarter of the
// screen) and scaled up with nearest filtering, so each fog cell is a 4 px game pixel and the alpha is stepped like the rest of the pixel art. No circles: bands only.

uniform vec4 tint : source_color = vec4(0.80, 0.84, 0.90, 1.0);
uniform float density = 0.85;
uniform vec2 cells = vec2(270.0, 480.0);   // the SubViewport size: one cell per texel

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
	for (int k = 0; k < 4; k++) {
		v += a * noise(p);
		p = p * 2.03 + vec2(17.0, 3.0);
		a *= 0.5;
	}
	return v;
}

void fragment() {
	vec2 c = floor(UV * cells);
	vec2 q = c / vec2(90.0, 26.0);   // banks: wide and low
	float n = fbm(q + vec2(TIME * 0.06, 0.0)) * 0.62 + fbm(q * 1.6 - vec2(TIME * 0.10, TIME * 0.01)) * 0.48;
	float bank = 0.22 + 0.78 * smoothstep(0.32, 0.72, n);   // a thin haze everywhere, thick banks drifting through it
	float floor_mist = smoothstep(0.26, 0.46, UV.y);   // thicker over the arena floor
	float a = density * bank * (0.40 + 0.60 * floor_mist) * (1.0 - smoothstep(0.52, 0.58, UV.y));   // gone below the arena (the skill panel)
	a = floor(a * 5.0 + 0.5) / 5.0;
	COLOR = vec4(tint.rgb, a);
}
