shader_type canvas_item;
// A cut-out rig turning to ash from the feet up (RigSwap): on the art grid, an ordered 4 x 4 dither decides which art pixels are gone;
// the ones about to go glow, each in one of the three edge colours.
uniform float amount = 0.0;
uniform float grid = 6.0;
uniform float top = 0.0;
uniform float bottom = 864.0;
uniform vec4 edge_0 : source_color = vec4(1.0);
uniform vec4 edge_1 : source_color = vec4(1.0);
uniform vec4 edge_2 : source_color = vec4(1.0);
varying vec2 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

float bayer2(vec2 a) {
	a = floor(a);
	return fract(a.x / 2.0 + a.y * a.y * 0.75);
}

void fragment() {
	vec2 cell = floor(at / grid);
	float d = bayer2(cell * 0.5) * 0.25 + bayer2(cell);
	float h = (bottom - cell.y * grid) / (bottom - top);   // 0 at the soles, 1 at the hat
	float left = h + d * 0.3 - amount * 1.56;              // under 0: gone
	if (left < 0.0) {
		COLOR.a = 0.0;
	} else if (amount > 0.0 && COLOR.a > 0.5 && left < 0.26) {   // about to go: an ember in one of the three colours, cell by cell
		float r = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
		COLOR.rgb = r < 0.3 ? edge_0.rgb : (r < 0.62 ? edge_1.rgb : edge_2.rgb);
	}
}
