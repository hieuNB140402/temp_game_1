shader_type spatial;
render_mode unshaded, cull_back;
// 3-tone cel shading from a fixed light direction; colours are palette entries (snapped again in post).

uniform vec3 c_dark : source_color = vec3(0.1, 0.1, 0.12);
uniform vec3 c_mid : source_color = vec3(0.2, 0.2, 0.24);
uniform vec3 c_light : source_color = vec3(0.35, 0.34, 0.4);
uniform vec3 light_dir = vec3(0.6, 0.76, 0.22);
uniform float t_mid = 0.12;
uniform float t_light = 0.62;
uniform bool emissive = false;

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float d = dot(n, normalize(light_dir));
	vec3 col = d > t_light ? c_light : (d > t_mid ? c_mid : c_dark);
	if (emissive) {
		col = c_light;
	}
	ALBEDO = col;
}
