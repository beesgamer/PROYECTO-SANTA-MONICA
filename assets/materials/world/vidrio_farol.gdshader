// Vidrio de las farolas de la plaza y de los portales: delgado, algo empolvado y transparente.
// De noche (`encendido`, lo escribe DayNightCycle) se tiñe con la luz del foco. No ilumina nada:
// las luces de la calle son nodos que se colocan a mano.
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_never, shadows_disabled;

uniform float encendido : hint_range(0.0, 1.0) = 0.0;
uniform vec3 luz : source_color = vec3(1.0, 0.66, 0.34);
uniform sampler2D ruido_muros : filter_linear_mipmap, repeat_enable;

varying vec3 mundo;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	float canto = 1.0 - abs(dot(normalize(NORMAL), VIEW));
	float fresnel = 0.04 + 0.96 * pow(canto, 5.0);
	float polvo = texture(ruido_muros, vec2(mundo.x + mundo.z, mundo.y) * 0.9).r;
	ALBEDO = vec3(0.46, 0.45, 0.4);
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	EMISSION = luz * encendido * (0.9 + 0.5 * polvo);
	ALPHA = clamp(0.07 + 0.16 * polvo + 0.6 * fresnel + 0.22 * encendido, 0.0, 0.85);
}
