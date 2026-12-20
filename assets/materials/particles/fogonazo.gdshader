shader_type spatial;
// Fogonazo del arma: estrella que mira a la cámara; "giro" cambia en cada disparo.
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, shadows_disabled;

uniform sampler2D estrella : source_color, filter_linear_mipmap, repeat_disable;
uniform float energia = 5.0;
instance uniform float giro = 0.0;

void vertex() {
	float tamano = length(MODEL_MATRIX[0].xyz);
	float s = sin(giro);
	float c = cos(giro);
	VERTEX.xy = mat2(vec2(c, s), vec2(-s, c)) * VERTEX.xy * tamano;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(INV_VIEW_MATRIX[0].xyz), 0.0),
		vec4(normalize(INV_VIEW_MATRIX[1].xyz), 0.0),
		vec4(normalize(INV_VIEW_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]);
}

void fragment() {
	vec4 color = texture(estrella, UV);
	ALBEDO = color.rgb * energia;
	ALPHA = color.a;
}
