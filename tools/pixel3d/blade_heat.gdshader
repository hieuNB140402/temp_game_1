shader_type spatial;
render_mode unshaded, cull_back;
// Katana: charred steel that heats along the blade (0 at the guard, 1 at the tip) from `front` with strength `level`.

uniform float blade_len = 1.0;
uniform float seg_start = 0.0;
uniform float seg_span = 1.0;
uniform float front = 0.0;
uniform float level = 0.0;
uniform vec3 light_dir = vec3(0.6, 0.76, 0.22);
uniform vec3 steel_dark : source_color = vec3(0.16, 0.15, 0.17);
uniform vec3 steel_mid : source_color = vec3(0.4, 0.38, 0.42);
uniform vec3 steel_light : source_color = vec3(0.7, 0.72, 0.8);
uniform vec3 f0 : source_color = vec3(0.48, 0.14, 0.07);
uniform vec3 f1 : source_color = vec3(0.78, 0.2, 0.055);
uniform vec3 f2 : source_color = vec3(0.96, 0.38, 0.07);
uniform vec3 f3 : source_color = vec3(1.0, 0.6, 0.12);
uniform vec3 f4 : source_color = vec3(1.0, 0.82, 0.26);
uniform vec3 f5 : source_color = vec3(1.0, 0.94, 0.6);

varying float along;

void vertex() {
	along = clamp(seg_start + (VERTEX.x / blade_len + 0.5) * seg_span, 0.0, 1.0);
}

void fragment() {
	vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float d = dot(n, normalize(light_dir));
	float h = 0.0;
	if (along <= front) {
		h = level * (1.0 - 0.35 * (front - along) / max(front, 0.01));
	}
	vec3 col;
	if (h < 0.12) {
		col = d > 0.55 ? steel_light : (d > 0.0 ? steel_mid : steel_dark);
	} else {
		float k = clamp(h + (d > 0.55 ? 0.18 : (d < 0.0 ? -0.12 : 0.0)), 0.0, 1.0) * 5.0;
		int i = int(round(k));
		col = i <= 0 ? f0 : (i == 1 ? f1 : (i == 2 ? f2 : (i == 3 ? f3 : (i == 4 ? f4 : f5))));
	}
	ALBEDO = col;
}
