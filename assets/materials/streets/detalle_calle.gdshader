// Detalles de la calle (tapas, coladeras, aceite, grietas, bacheo, flechas): mallas rasantes con un solo atlas.
// COLOR.a = intensidad de cada pieza. Se funden con la distancia en vez de desaparecer de golpe.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_tex : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float fundido_desde = 65.0;
uniform float fundido_hasta = 90.0;

varying float lejos;

void vertex() {
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	lejos = length(v.xyz);
	v.xyz *= 0.998;   // ver pintura_vial.gdshader
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	vec4 c = texture(albedo_tex, UV);
	vec3 n = texture(normal_tex, UV).rgb;
	ALBEDO = c.rgb * COLOR.rgb;
	ALPHA = c.a * COLOR.a * (1.0 - smoothstep(fundido_desde, fundido_hasta, lejos));
	NORMAL_MAP = vec3(n.rg, 1.0);
	ROUGHNESS = n.b;
	SPECULAR = 0.45;
}
