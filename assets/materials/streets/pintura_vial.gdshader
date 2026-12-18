// Cebras y rayas de PinturaVial y guarniciones amarillas: el color por vértice de la malla, gastado con ruido en el mundo. Donde más
// pasan las llantas la pintura casi desaparece y entre el grano asoma el asfalto.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back;

uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform float desgaste : hint_range(0.0, 1.0) = 0.47;
uniform float gama = 2.0;   // 2 = color por vértice en sRGB (PinturaVial); 1 = lineal (guarniciones)

varying vec3 mundo;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Un 0.2 % más cerca de la cámara sobre el mismo rayo: nunca parpadea contra el asfalto.
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v.xyz *= 0.998;
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() {
	vec3 amplio = texture(ruido, mundo.xz / 17.0).rgb;
	vec3 medio = texture(ruido, mundo.zx / 2.1).rgb;
	vec3 fino = texture(ruido, mundo.xz / 0.55).rgb;
	float resto = medio.r * 0.45 + fino.b * 0.55 + (amplio.r - 0.5) * 0.5 - (desgaste - 0.5);
	ALBEDO = pow(COLOR.rgb, vec3(gama)) * (0.72 + 0.3 * medio.g);
	ALPHA = smoothstep(0.36, 0.52, resto) * 0.92;
	ROUGHNESS = 0.7;
	SPECULAR = 0.4;
}
