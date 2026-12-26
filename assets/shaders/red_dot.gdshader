shader_type canvas_item;
render_mode blend_premul_alpha;
// The life of the red dot (RedDot.gd) on whole pixels: a red glow that swells and dies down, a gleam that crosses the stone, two sparks in turn.
uniform float side = 96.0;    // of this rect, in points
uniform float stone = 24.0;   // half the dot
uniform float px = 3.0;

float spark(vec2 p, float k) {   // four thin arms, longest at k = 1
	float arm = floor(k * 4.0 + 0.5);
	vec2 a = abs(p);
	if (arm < 1.0) return 0.0;
	if (min(a.x, a.y) < 0.5 && max(a.x, a.y) <= arm) return 1.0 - 0.16 * max(a.x, a.y);
	return (a.x < 1.5 && a.y < 1.5 && arm > 2.5) ? 0.5 : 0.0;
}

void fragment() {
	vec2 p = floor((UV - 0.5) * side / px + 0.5);
	float r = length(p) * px / stone;
	float swell = 0.5 + 0.5 * sin(TIME * 2.6);
	float glow = clamp(1.0 - (r - 0.7) / 1.15, 0.0, 1.0);
	glow = floor(glow * glow * 5.0 + 0.5) / 5.0 * (0.4 + 0.4 * swell);
	float t = mod(TIME, 2.4);
	float at = (t / 0.4) * 4.0 - 2.0;   // the gleam runs from the upper left to the lower right
	float gleam = r < 0.78 && abs((p.x + p.y) * px / stone - at) < 0.13 ? 0.42 : 0.0;
	float one = spark(p - floor(vec2(-0.38, -0.40) * stone / px + 0.5), max(0.0, sin((t - 0.35) / 0.9 * PI)) * step(0.35, t) * step(t, 1.25));
	float two = spark(p - floor(vec2(0.46, 0.34) * stone / px + 0.5), 0.75 * max(0.0, sin((t - 1.4) / 0.8 * PI)) * step(1.4, t) * step(t, 2.2));
	vec3 light = vec3(1.0, 0.16, 0.08) * glow * step(0.72, r) + vec3(1.0, 0.72, 0.62) * gleam + vec3(1.0, 0.95, 0.84) * (one + two);
	COLOR = vec4(light, (one + two) * 0.5) * COLOR.a;
}
