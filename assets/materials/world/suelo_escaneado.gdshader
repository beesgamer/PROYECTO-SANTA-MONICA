// Asfalto y tierra con texturas escaneadas (Poly Haven, CC0), proyectadas en planta.
// Mezcla dos superficies con ruido amplio y lee la segunda a otra escala y girada, así no se
// nota el mosaico. ARM = oclusión, rugosidad y metal.
shader_type spatial;

uniform sampler2D albedo_a : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_a : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_a : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D albedo_b : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_b : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D arm_b : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform float metros_a = 3.0;
uniform float metros_b = 4.3;
uniform vec3 tinte_a : source_color = vec3(1.0);
uniform vec3 tinte_b : source_color = vec3(1.0);
uniform float mezcla : hint_range(0.0, 1.0) = 0.5;
uniform float relieve = 1.0;
uniform float variacion = 0.35;

varying vec3 mundo;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	// Marco fijo X/Z: la proyección es en planta y las mallas del suelo no traen tangentes.
	TANGENT = normalize(vec3(1.0, 0.0, 0.0) - NORMAL * NORMAL.x);
	BINORMAL = normalize(cross(TANGENT, NORMAL));
}

void fragment() {
	vec2 p = mundo.xz;
	vec2 q = mat2(vec2(0.829, 0.559), vec2(-0.559, 0.829)) * p;
	vec3 amplio = texture(ruido, p / 37.0).rgb;
	vec3 medio = texture(ruido, p.yx / 9.0).rgb;
	float m = smoothstep(0.38, 0.62, mix(amplio.r, medio.b, 0.35) + (mezcla - 0.5));
	vec3 a = texture(albedo_a, p / metros_a).rgb * tinte_a;
	vec3 b = texture(albedo_b, q / metros_b).rgb * tinte_b;
	vec3 arm = mix(texture(arm_a, p / metros_a).rgb, texture(arm_b, q / metros_b).rgb, m);
	vec3 n = mix(texture(normal_a, p / metros_a).rgb, texture(normal_b, q / metros_b).rgb, m);
	ALBEDO = mix(a, b, m) * (1.0 + (medio.r - 0.5) * variacion + (amplio.b - 0.5) * variacion);
	NORMAL_MAP = n;
	NORMAL_MAP_DEPTH = relieve;
	AO = arm.r;
	AO_LIGHT_AFFECT = 0.25;
	ROUGHNESS = clamp(arm.g, 0.35, 1.0);
	SPECULAR = 0.4;
}
