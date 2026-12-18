// Piel: normal horneada del esculpido (poros, tendones, rasgos) y máscaras por vértice:
// COLOR.r = labios, COLOR.g = cejas y barba, COLOR.b = cavidad (0.5 = plano).
shader_type spatial;

instance uniform vec4 body_color : source_color = vec4(0.62, 0.45, 0.33, 1.0);
instance uniform vec4 second_color : source_color = vec4(0.06, 0.04, 0.03, 1.0);

uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;

void fragment() {
	vec3 blotch = texture(ruido, UV * 5.0).rgb;
	vec3 fine = texture(ruido, UV * 23.0).rgb;
	// Los tonos del juego venían de cuando el cuerpo era de un solo color: algo menos saturados.
	vec3 c = mix(vec3(dot(body_color.rgb, vec3(0.3, 0.6, 0.1))), body_color.rgb, 0.78);
	c *= 0.93 + 0.14 * blotch.r;
	c.r *= 1.0 + 0.10 * (blotch.b - 0.5);
	c *= 0.95 + 0.10 * fine.b;
	float cavity = COLOR.b;
	c *= mix(0.72, 1.0, smoothstep(0.15, 0.5, cavity));
	c = mix(c, c * vec3(0.92, 0.52, 0.50), COLOR.r * 0.85);
	float hair = COLOR.g * (0.75 + 0.5 * fine.b);
	c = mix(c, second_color.rgb, clamp(hair, 0.0, 0.92));
	ALBEDO = c;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = 1.15;
	ROUGHNESS = mix(0.50 + 0.14 * fine.b, 0.36, COLOR.r);
	SPECULAR = 0.42;
	AO = smoothstep(0.0, 0.45, cavity);
	AO_LIGHT_AFFECT = 0.3;
	// La luz entra en la piel: sombras rojizas y bordes translúcidos.
	BACKLIGHT = c * vec3(0.12, 0.05, 0.035);
}
