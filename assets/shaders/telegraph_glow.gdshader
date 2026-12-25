shader_type canvas_item;

uniform vec4 outline_color : source_color = vec4(1.0, 0.91, 0.54, 1.0);
uniform float outline_width : hint_range(0.0, 10.0) = 0.0;
uniform float outline_intensity : hint_range(0.0, 3.0) = 1.6;
uniform float pulse_speed : hint_range(0.0, 24.0) = 11.0;
uniform vec4 flash_color : source_color = vec4(1.0, 1.0, 1.0, 1.0);
uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
uniform vec4 rim_tint : source_color = vec4(1.0, 0.91, 0.54, 1.0);
uniform float rim_amount : hint_range(0.0, 1.0) = 0.0;

// RigView "snap": over 0, the picture is shown on one grid of so many cells a side, so the turned parts of a rig keep the pixels of one drawing.
instance uniform float cells = 0.0;

void fragment() {
	vec2 at = cells > 0.5 ? (floor(UV * cells) + 0.501) / cells : UV;
	vec4 base = texture(TEXTURE, at);
	vec2 px = cells > 0.5 ? vec2(step(0.01, outline_width) / cells) : TEXTURE_PIXEL_SIZE * outline_width;

	float neighbor_alpha = 0.0;
	if (outline_width > 0.01) {
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(px.x, 0.0)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(-px.x, 0.0)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(0.0, px.y)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(0.0, -px.y)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(px.x, px.y)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(-px.x, px.y)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(px.x, -px.y)).a);
		neighbor_alpha = max(neighbor_alpha, texture(TEXTURE, at + vec2(-px.x, -px.y)).a);
	}

	float pulse = 0.85 + 0.35 * sin(TIME * pulse_speed);
	float outline_mask = clamp(neighbor_alpha - base.a, 0.0, 1.0);
	vec3 tinted_body = mix(base.rgb, rim_tint.rgb, rim_amount * 0.2);   // a light wash; 0.45 hid the sprite details during counters
	vec3 body_rgb = mix(tinted_body, flash_color.rgb, flash_amount);
	vec4 body_col = vec4(body_rgb, base.a);
	vec4 glow_col = vec4(outline_color.rgb * outline_intensity * pulse, outline_mask * outline_color.a);

	COLOR = mix(glow_col, body_col, base.a);
}
