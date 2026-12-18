// Agua del Lerma y de las fuentes. Opaca a propósito: el Lerma es turbio y así el SSR la refleja
// entera (un agua transparente pierde los reflejos de pantalla en Forward+).
// - Dos capas de normales de ruido (sin texturas importadas) que corren con la corriente.
// - Fresnel: de frente se ve el color del agua; rasante, el cielo y las fachadas (SSR/radiancia).
// - Destellos del sol por la rugosidad baja y un ondulado lento en la luz.
shader_type spatial;

uniform sampler2D wave_a : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D wave_b : hint_normal, filter_linear_mipmap, repeat_enable;
uniform vec3 deep_color : source_color = vec3(0.07, 0.11, 0.08);
uniform vec3 shallow_color : source_color = vec3(0.2, 0.24, 0.15);
uniform bool use_vertex_color = false;
uniform vec2 flow = vec2(-0.05, 0.012);   // m/s, en el plano XZ del mundo
uniform float scale_a = 0.09;             // repeticiones por metro
uniform float scale_b = 0.23;
uniform float normal_strength = 0.55;
uniform float roughness = 0.04;
uniform float fresnel_power = 4.0;

// Segundos de animación: los escribe DayNightCycle. No usar TIME: obligaría al editor a redibujar sin parar.
uniform float tiempo = 0.0;

varying vec3 world_pos;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec2 p = world_pos.xz;
	vec2 uv_a = p * scale_a + flow * tiempo * scale_a;
	vec2 uv_b = p.yx * scale_b * vec2(1.0, -1.0) + flow * tiempo * scale_b * 1.6 + vec2(0.37, 0.11);
	vec3 na = texture(wave_a, uv_a).rgb * 2.0 - 1.0;
	vec3 nb = texture(wave_b, uv_b).rgb * 2.0 - 1.0;
	vec3 n = normalize(vec3(na.xy + nb.xy, na.z * nb.z));
	NORMAL_MAP = n * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = normal_strength;
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float fres = pow(1.0 - facing, fresnel_power);
	vec3 base = mix(shallow_color, deep_color, 0.5 + 0.5 * n.x);
	if (use_vertex_color) {
		base *= COLOR.rgb * 1.6;
	}
	// Rasante, el agua oscurece su color propio y deja el reflejo.
	ALBEDO = base * (1.0 - fres * 0.85);
	METALLIC = 0.0;
	SPECULAR = 0.5 + fres * 0.5;
	ROUGHNESS = roughness;
}
