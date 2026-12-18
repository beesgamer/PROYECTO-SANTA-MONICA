// Pelo en capas: cada capa (COLOR.a, 0 raíz .. 1 punta) se recorta más, así quedan mechones sueltos
// con volumen. COLOR.r = densidad (baja en el nacimiento). UV en metros, v a lo largo del mechón.
shader_type spatial;
render_mode cull_disabled;

instance uniform vec4 body_color : source_color = vec4(0.05, 0.035, 0.025, 1.0);
// 1 con gorra: no se dibuja lo que tapa (COLOR.b).
instance uniform float capped = 0.0;
uniform sampler2D mechones : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	vec3 t = texture(mechones, UV * vec2(9.0, 5.0)).rgb;
	vec3 f = texture(mechones, UV * vec2(27.0, 13.0)).rgb;
	float strand = mix(t.r, f.r, 0.5);
	float layer = COLOR.a;
	float keep = strand * 0.75 + t.g * 0.35 - layer * 0.62 + (COLOR.r - 1.0) * 0.75 + 0.18 - capped * COLOR.b * 2.0;
	ALPHA = clamp((keep - 0.12) / max(fwidth(keep), 0.0001) + 0.5, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ALBEDO = body_color.rgb * (0.35 + 0.75 * layer) * (0.6 + 0.9 * strand);
	ROUGHNESS = 0.62;
	SPECULAR = 0.22;
	AO = 0.35 + 0.65 * layer;
	AO_LIGHT_AFFECT = 0.5;
	BACKLIGHT = body_color.rgb * 0.25;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
