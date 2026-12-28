shader_type canvas_item;
render_mode unshaded, blend_premul_alpha;
// The whole light of a chest opening (ChestShow): the night over the Shop, the column over a chest that is about to give way, the rays out of its mouth and the
// black sun behind an SSS piece. One layer, in blocks of `cell` points and few tones, the steps between them dithered.
uniform vec2 area = vec2(1080.0, 1920.0);
uniform float cell = 6.0;
uniform float night = 0.0;
uniform vec2 mouth = vec2(540.0, 1200.0);
uniform float column = 0.0;    // 0..1: the light over the shut chest
uniform float rays = 0.0;      // 0..1.2
uniform vec2 spot = vec2(540.0, 500.0);
uniform float halo = 0.0;      // a soft light behind the piece
uniform float sun = 0.0;       // the radius of the black sun, 0 = none
uniform float gilt = 0.0;      // 1: a sun of gold instead of the black one (SS)
uniform float wave_at = -1.0;  // the radius of the wave of light the lid throws out, under 0 = none
uniform float wave_on = 0.0;
uniform float flare = 0.0;     // how far its fire reaches, 0..1
uniform float clock = 0.0;
uniform vec3 deep : source_color = vec3(0.2, 0.0, 0.0);
uniform vec3 mid : source_color = vec3(0.9, 0.2, 0.1);
uniform vec3 hot : source_color = vec3(1.0, 0.8, 0.6);

float hash(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float wave(float x) { float i = floor(x); float f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(hash(i), hash(i + 1.0), f); }
float bayer(vec2 c) {
	ivec2 q = ivec2(mod(c, 4.0));
	int v = ((q.x ^ q.y) & 1) * 8 + (q.y & 1) * 4 + (((q.x ^ q.y) >> 1) & 1) * 2 + ((q.y >> 1) & 1);
	return (float(v) + 0.5) / 16.0;
}
vec3 tone(float l) { return l < 0.45 ? mix(vec3(0.0), mix(deep, mid, l / 0.45), min(1.0, l * 3.6)) : (l < 0.8 ? mix(mid, hot, (l - 0.45) / 0.35) : mix(hot, vec3(1.0, 0.98, 0.92), min(1.0, (l - 0.8) / 0.25))); }

void fragment() {
	vec2 c = floor(UV * area / cell);
	vec2 p = (c + 0.5) * cell;
	float d4 = bayer(c) - 0.5;
	float l = 0.0;
	float air = 0.0;   // what hangs round it, smooth: no pattern over the dark page
	vec2 d = p - mouth;
	float dist = length(d);
	if (rays > 0.01) {
		float a = atan(d.x, -d.y);
		float beam = 0.0;
		for (int i = 0; i < 9; i++) {   // nine shafts, each of its own width and strength, swaying a little
			float n = float(i);
			float at = (n - 4.0) * 0.285 + (hash(n + 3.0) - 0.5) * 0.12 + sin(clock * (0.5 + 0.25 * hash(n)) + n * 2.1) * 0.022;
			float wide = 0.05 + 0.055 * hash(n + 17.0);
			float x = (a - at) / wide;
			beam = max(beam, exp(-x * x) * (0.55 + 0.45 * hash(n + 31.0)) * (0.86 + 0.14 * sin(clock * 3.1 + n * 4.0)));
		}
		beam *= 0.9 + 0.2 * wave(a * 34.0 + 90.0 - clock * 0.4);
		// fine threads between the shafts, drifting the other way
		float thread = pow(wave(a * 27.0 + 60.0 + clock * 0.55), 5.0) * 0.8 + pow(wave(a * 11.0 + 20.0 - clock * 0.3), 4.0) * 0.45;
		beam = max(beam, thread * smoothstep(1.35, 0.85, abs(a)) * (0.55 + 0.45 * hash(floor(clock * 7.0) + floor(a * 9.0))));
		float core = exp(-abs(a) * 5.5) * 0.55;
		float far = 1.0 - min(1.0, dist / (area.y * 0.85));
		l += rays * (beam * (0.32 + 0.9 * far * far) + core * (0.4 + 0.6 * far) + 0.05 * far) * smoothstep(1.6, 0.95, abs(a));
		l += rays * 1.05 * exp(-dist / 120.0);
		// motes of light that stream up inside the shafts
		vec2 q = vec2(floor(a * 72.0), floor(dist / 24.0 - clock * 18.0));
		l += rays * 0.55 * step(0.965, hash(q.x * 3.7 + q.y * 17.3)) * smoothstep(0.12, 0.5, beam) * far * smoothstep(1.4, 1.0, abs(a));
		air += rays * 0.55 * exp(-dist / 640.0);
	}
	if (wave_on > 0.01) {   // flattened: it runs over the floor and up the walls
		float ring = length(d * vec2(1.0, 1.35));
		float edge = (ring - wave_at) / 46.0;
		l += wave_on * (exp(-edge * edge * 2.6) * 0.95 + 0.3 * smoothstep(-6.0, 0.0, edge) * step(edge, 0.0));
	}
	if (column > 0.01) {
		float up = -d.y;
		float tongue = 210.0 + 420.0 * column * wave(floor(p.x / 18.0) * 0.83 + floor(clock * 9.0) * 0.31);
		float body = exp(-pow(d.x / 105.0, 2.0)) * smoothstep(-60.0, 20.0, up) * (1.0 - smoothstep(0.0, tongue, up));
		l += column * (body * 0.66);
		// it already breaks out between lid and body
		float sa = atan(d.x, -d.y * 1.6);
		l += column * column * 0.62 * pow(wave(sa * 5.0 + 30.0 + floor(clock * 10.0) * 0.37), 3.0) * exp(-dist / 260.0) * smoothstep(150.0, 210.0, dist) * smoothstep(1.7, 1.2, abs(sa));
		air += column * 0.34 * exp(-dist / 360.0);
	}
	vec2 s = p - spot;
	float sd = length(s);
	if (halo > 0.01) l += halo * 0.5 * exp(-sd / 150.0);
	float a_out = night;
	float fire = 0.0;
	if (sun > 1.0) {
		float g = atan(s.y, s.x);
		float lick = 0.0;
		for (int i = 0; i < 9; i++) {   // tongues of fire, sharp, of unequal length
			float n = float(i);
			float at = n * 0.698 + hash(n + 5.0) * 0.5 + sin(clock * 0.6 + n * 1.7) * 0.05;
			float x = abs(mod(g - at + 3.14159, 6.28318) - 3.14159) / (0.13 + 0.16 * hash(n + 23.0));
			lick = max(lick, pow(max(0.0, 1.0 - x), 1.5) * (0.3 + 0.7 * hash(n + 41.0)) * (0.88 + 0.12 * sin(clock * 5.0 + n * 3.0)));
		}
		float reach = sun * (0.12 + flare * (0.1 + 1.35 * lick));
		fire = (1.0 - smoothstep(0.0, reach, sd - sun)) * 1.12 + 0.42 * flare * exp(-max(0.0, sd - sun) / (sun * 0.7));
		if (sd < sun) {
			fire = 0.0;
			l = gilt * (0.34 + 0.42 * smoothstep(0.55, 1.0, sd / sun));
			a_out = 1.0;
		}
		else { l = max(l, fire); }
		if (sd < sun) air = 0.0;
	}
	l = floor(max(0.0, l) * 9.0 + 0.5 + d4 * 0.95) / 9.0;
	vec3 light = max(tone(l), deep * air * 1.15);
	COLOR = vec4(light, max(a_out, clamp(l * 0.9, 0.0, 1.0)));
}
