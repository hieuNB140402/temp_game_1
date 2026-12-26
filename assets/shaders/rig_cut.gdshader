shader_type canvas_item;
// A rig's picture on its own pixel grid, drawn on one side of a line only (KingReveal: the arm that comes out of a chest), with the sun on its upper edge.
uniform float cells = 250.0;
uniform vec2 at = vec2(0.0);       // a point of the line, in the world
uniform vec2 out_dir = vec2(-1.0, 0.0);
varying vec2 world;

void vertex() { world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy; }

void fragment() {
	if (dot(world - at, out_dir) < 0.0) discard;
	vec2 c = floor(UV * cells) + 0.5;
	COLOR = texture(TEXTURE, c / cells);
	if (COLOR.a < 0.5) discard;
	COLOR.rgb = COLOR.rgb * 1.25 + vec3(0.03, 0.018, 0.0);
	float open_sky = min(texture(TEXTURE, (c + vec2(0.0, -1.0)) / cells).a, texture(TEXTURE, (c + vec2(-1.0, 0.0)) / cells).a);   // the morning on its upper edge
	if (open_sky < 0.5) COLOR.rgb = mix(COLOR.rgb, vec3(1.0, 0.72, 0.32), 0.78);
}
