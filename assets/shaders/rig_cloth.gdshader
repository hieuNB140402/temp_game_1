shader_type canvas_item;
// A rig part that is cloth (RigCloth, rig.json "cloth"): waves run down it from its top edge, moved by whole art pixels, so the drawing stays pixel art.
// The dissolve is rig_dissolve.gdshader's, so a dying enemy's cloak comes apart with the rest of him.
uniform float cell = 6.0;        // texture px of one art px
uniform float top = 0.0;         // art px, from the top of the texture, where the cloth starts to move
uniform float rows = 32.0;       // ... and over how many rows it comes to its full sway
uniform float sway = 1.2;        // art px sideways at the hem
uniform float lift = 0.8;        // art px up and down at the hem
uniform float speed = 2.6;       // rad/s
uniform float phase = 0.0;
uniform float gust = 0.0;        // 0 still air; 1 a strong wind: bigger waves
uniform vec2 pull = vec2(0.0);   // art px the hem streams away
uniform float fade : hint_range(0.0, 1.0) = 0.0;
uniform float dtop = 360.0;
uniform float dbottom = 600.0;
uniform vec4 ash : source_color = vec4(0.35, 0.27, 0.23, 1.0);
uniform vec4 ember : source_color = vec4(0.88, 0.33, 0.18, 1.0);
varying vec4 tint;

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void vertex() { tint = COLOR; }

void fragment() {
	vec2 a = floor(UV / TEXTURE_PIXEL_SIZE / cell);
	float w = clamp((a.y - top) / rows, 0.0, 1.2);
	w = w * sqrt(w);
	float t = TIME * speed + phase;
	float big = 1.0 + gust * 1.6;
	float dx = w * (sway * big * (sin(a.y * 0.34 - t) + 0.45 * sin(a.y * 0.17 - t * 0.61 + 1.3)) + pull.x);
	float dy = w * (lift * big * sin(a.x * 0.42 - t * 0.8 + 0.6) + pull.y);
	vec2 s = (a - vec2(floor(dx + 0.5), floor(dy + 0.5)) + 0.5) * cell * TEXTURE_PIXEL_SIZE;
	vec4 c = (s.x < 0.0 || s.y < 0.0 || s.x > 1.0 || s.y > 1.0) ? vec4(0.0) : texture(TEXTURE, s) * tint;
	if (fade > 0.0) {
		vec2 cp = floor(FRAGCOORD.xy / cell);
		float yn = clamp((floor(FRAGCOORD.y / cell) * cell - dtop) / max(1.0, dbottom - dtop), 0.0, 1.0);
		float n = hash(cp) * 0.4 + yn * 0.6;
		float edge = fade * 1.15 - 0.08;
		if (n < edge) discard;
		c.rgb *= 1.0 - 0.35 * fade;
		if (n < edge + 0.10) c.rgb = mix(c.rgb, ash.rgb, 0.8);
		if (n < edge + 0.03) c.rgb = ember.rgb;
	}
	COLOR = c;
}
