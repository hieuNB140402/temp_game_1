shader_type canvas_item;
// One half of a middle part of Syzareth torn in two (RigHalves). The tear runs down his picture as it was drawn (x of the rest pose, rig px): this side of it is kept, a thread of
// it burns, and behind the thread the night shows in the open flesh.
uniform vec2 corner;          // of the part's picture in the rest pose, rig px
uniform vec2 sheet;           // the whole texture's size, px
uniform float frame_w;        // of one frame of a strip
uniform float side = 0.0;     // 0 keeps the hero's side (gold), 1 the other (silver)
uniform float cut = 1.0;      // 0 whole .. 1 torn: before it is through, only the glowing seam shows, from the ring outwards
uniform vec4 rim : source_color;
uniform vec4 glow : source_color;
uniform vec4 night : source_color;

float hash(float n) { return fract(sin(n * 127.1) * 43758.5453); }

float jag(float y) { float i = floor(y / 10.0), f = fract(y / 10.0); return mix(hash(i), hash(i + 1.0), f) * 18.0 - 9.0 + floor(hash(floor(y / 4.0) + 71.0) * 3.0) * 2.0; }

void fragment() {
	vec2 px = UV * sheet; px.x = mod(px.x, frame_w);
	vec2 p = floor((corner + px) / 2.0) * 2.0;
	vec4 c = texture(TEXTURE, UV);
	float d = p.x - 494.0 - jag(p.y);
	if (cut >= 1.0) {
		if (side < 0.5) d = -d;
		if (d < 0.0) discard;
		if (c.a > 0.5) {
			float wob = floor(sin(p.y * 0.23 + TIME * 5.0) * 1.5 + 1.5) * 2.0;
			if (d < 2.0) c.rgb = glow.rgb;
			else if (d < 4.0 + wob) c.rgb = rim.rgb;
			else if (d < 14.0 + wob * 2.0) c.rgb = mix(night.rgb, c.rgb, 0.18);
		}
	} else if (cut > 0.0 && c.a > 0.5 && abs(p.y - 576.0) < cut * 420.0) {
		float w = 1.0 + 7.0 * cut;
		if (abs(d) < w * 0.5) c.rgb = vec3(1.0, 0.97, 0.86); else if (abs(d) < w) c.rgb = d < 0.0 ? rim.rgb : vec3(0.78, 0.84, 0.98); else if (abs(d) < w * 2.4) c.rgb = mix(night.rgb, c.rgb, 0.4);
	}
	COLOR = c;
}
