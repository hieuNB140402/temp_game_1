shader_type canvas_item;
// Pixel pictures at any size (UiKit.crisp): grown, every art pixel keeps the same width with a clean edge; shrunk, the pixels are
// averaged instead of whole lines of them going missing. The texture filter must be linear.
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec2 px = UV / TEXTURE_PIXEL_SIZE;
	vec2 step_px = max(fwidth(px), vec2(0.0001));
	vec2 seam = floor(px + 0.5);
	px = seam + clamp((px - seam) / min(step_px, vec2(1.0)), -0.5, 0.5);
	vec2 half_px = max(step_px - 1.0, vec2(0.0)) * 0.25;   // four taps cover a shrunk pixel
	vec4 c = texture(TEXTURE, (px + half_px * vec2(-1.0, -1.0)) * TEXTURE_PIXEL_SIZE) + texture(TEXTURE, (px + half_px * vec2(1.0, -1.0)) * TEXTURE_PIXEL_SIZE)
		+ texture(TEXTURE, (px + half_px * vec2(-1.0, 1.0)) * TEXTURE_PIXEL_SIZE) + texture(TEXTURE, (px + half_px) * TEXTURE_PIXEL_SIZE);
	COLOR = c * 0.25 * tint;
}
