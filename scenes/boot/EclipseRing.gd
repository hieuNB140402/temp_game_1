class_name EclipseRing
extends ColorRect
## The Black Eclipse of the splash screen: a dead disc with a thin rim of coal, along which the fire runs round, clockwise from the top, as far as `part` (0..1) says.
## One quad on the background's pixel grid (4 pt); the fire is noise that flows outwards, in five flat tones.

const ART: float = 232.0       # its side, in art pixels
const PX: float = 4.0
const CODE: String = """
shader_type canvas_item;
uniform float art = 232.0;
uniform float radius = 58.0;
uniform float part = 0.0;
uniform float flare = 0.0;
float cell(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float mist(vec2 p, float wrap) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	float x0 = mod(i.x, wrap); float x1 = mod(i.x + 1.0, wrap);
	return mix(mix(cell(vec2(x0, i.y)), cell(vec2(x1, i.y)), f.x), mix(cell(vec2(x0, i.y + 1.0)), cell(vec2(x1, i.y + 1.0)), f.x), f.y);
}
void fragment() {
	vec2 p = floor(UV * art) + 0.5 - art * 0.5;
	float r = length(p);
	float turn = atan(p.x, -p.y) / TAU;          // 0 at the top, clockwise
	turn = turn < 0.0 ? turn + 1.0 : turn;
	float t = floor(TIME * 14.0) / 14.0;
	float out_by = r - radius;
	float a = turn + out_by * 0.0011;            // the tongues lean back a little as they leave the rim
	float n = 0.55 * mist(vec2(a * 22.0, out_by * 0.10 - t * 1.7), 22.0) + 0.45 * mist(vec2(a * 54.0, out_by * 0.17 - t * 2.9), 54.0);
	float big = mist(vec2(a * 7.0, t * 0.35), 7.0);
	float lit = smoothstep(part + 0.004, part - 0.05, turn) * step(0.001, part);
	lit = part >= 0.999 ? 1.0 : lit * smoothstep(0.0, 0.03, turn);
	float head = part < 0.999 ? exp(-pow((turn - part + 0.012) / 0.016, 2.0)) * step(0.001, part) : 0.0;   // where it is burning on
	float reach = (6.0 + 26.0 * big * big + 10.0 * head + 16.0 * flare) * lit;
	float heat = reach > 0.5 ? (1.0 - out_by / reach) * 0.75 + (n - 0.5) * 1.15 : -1.0;
	heat = out_by < 0.0 ? -1.0 : heat;
	if (out_by >= 0.0 && out_by < 2.0) heat = max(heat, 0.72 * lit + 0.35 * head + 0.3 * flare);
	vec4 c = vec4(0.0);
	if (r < radius) {                            // the disc, a breath of light on its face near the fire
		float edge = smoothstep(9.0, 0.0, radius - r) * lit * (0.5 + 0.5 * n);
		c = vec4(edge > 0.62 ? vec3(0.23, 0.07, 0.05) : edge > 0.36 ? vec3(0.10, 0.04, 0.045) : vec3(0.022, 0.018, 0.026), 1.0);
	} else if (heat > 0.98) c = vec4(1.0, 0.95, 0.78, 1.0);
	else if (heat > 0.70) c = vec4(1.0, 0.74, 0.35, 1.0);
	else if (heat > 0.42) c = vec4(0.91, 0.42, 0.14, 1.0);
	else if (heat > 0.20) c = vec4(0.58, 0.17, 0.07, 1.0);
	else if (heat > 0.04) c = vec4(0.27, 0.07, 0.05, 1.0);
	else if (out_by < 1.2) c = vec4(0.20, 0.10, 0.09, 1.0);   // the rim that waits
	COLOR = c * COLOR;
}
"""

var part: float = 0.0:
	set(v):
		part = v
		(material as ShaderMaterial).set_shader_parameter("part", v)
var flare: float = 0.0:
	set(v):
		flare = v
		(material as ShaderMaterial).set_shader_parameter("flare", v)


func _init(radius: float) -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = Vector2.ONE * ART * PX
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = CODE
	mat.set_shader_parameter("art", ART)
	mat.set_shader_parameter("radius", radius)
	material = mat
