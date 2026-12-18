shader_type canvas_item;
// Pixel dissolve of an enemy rig (EnemyRigFx "fade"): art-pixel cells turn to ash, glow for a moment and drop out, from the top of the body down.
uniform float fade : hint_range(0.0, 1.0) = 0.0;
uniform float cell = 4.0;
uniform float top = 360.0;      // viewport y where the dissolve starts (above the kneeling body) ...
uniform float bottom = 600.0;   // ... and where it ends (the ground)
uniform vec4 ash : source_color = vec4(0.35, 0.27, 0.23, 1.0);
uniform vec4 ember : source_color = vec4(0.88, 0.33, 0.18, 1.0);

float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

void fragment() {
	vec4 c = COLOR;   // in Godot 4 the fragment COLOR already holds texture * modulate
	if (fade > 0.0) {
		vec2 cp = floor(FRAGCOORD.xy / cell);
		float yn = clamp((floor(FRAGCOORD.y / cell) * cell - top) / max(1.0, bottom - top), 0.0, 1.0);
		float n = hash(cp) * 0.4 + yn * 0.6;
		float edge = fade * 1.15 - 0.08;
		if (n < edge) discard;
		c.rgb *= 1.0 - 0.35 * fade;
		if (n < edge + 0.10) c.rgb = mix(c.rgb, ash.rgb, 0.8);
		if (n < edge + 0.03) c.rgb = ember.rgb;
	}
	COLOR = c;
}
