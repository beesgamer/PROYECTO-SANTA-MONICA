// Agua de las fuentes: translúcida (el Lerma usa agua.gdshader, opaca y turbia).
// - Refracción: lee la pantalla desplazada por las normales de las ondas.
// - Tinte por profundidad: compara la profundidad de la escena con la de la superficie, así el
//   fondo de azulejo se ve claro donde hay poca agua y se pierde hacia el centro.
// - Ondas suaves de dos capas de ruido + anillos lentos alrededor de donde caen los chorros.
// - Fresnel: rasante refleja el cielo (radiancia) y deja de verse el fondo.
// Las superficies transparentes no reciben SSR: el reflejo viene del cielo y del especular del sol.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, specular_schlick_ggx;

uniform sampler2D wave_a : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D wave_b : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec3 shallow_color : source_color = vec3(0.45, 0.66, 0.62);
uniform vec3 deep_color : source_color = vec3(0.04, 0.2, 0.24);
uniform float depth_falloff = 2.2;        // 1/m: cuánto absorbe el agua
uniform float clarity = 0.82;             // transparencia en aguas someras
uniform float refraction = 0.025;
uniform vec2 flow = vec2(0.05, 0.03);
uniform float scale_a = 0.6;
uniform float scale_b = 1.3;
uniform float normal_strength = 0.35;
uniform float roughness = 0.03;
uniform float fresnel_power = 5.0;
uniform float ripple_strength = 0.25;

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
	// Anillos concéntricos que salen del centro de la pila (donde caen los chorros).
	vec2 center = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xz;
	vec2 d = p - center;
	float r = length(d) + 1e-4;
	float ring = sin(r * 9.0 - tiempo * 3.2) * exp(-r * 0.35) * ripple_strength;
	vec2 ripple = d / r * ring;
	vec3 n = normalize(vec3(na.xy + nb.xy + ripple, na.z * nb.z));
	NORMAL_MAP = n * 0.5 + 0.5;
	NORMAL_MAP_DEPTH = normal_strength;

	// Profundidad del agua bajo este píxel (lineal, en metros a lo largo de la vista).
	vec2 offset = n.xy * refraction;
	vec2 suv = SCREEN_UV + offset;
	float raw = texture(depth_tex, suv).r;
	vec4 view_pos = INV_PROJECTION_MATRIX * vec4(suv * 2.0 - 1.0, raw, 1.0);
	float scene_depth = -view_pos.z / view_pos.w;
	float surface_depth = -VERTEX.z;
	// Si lo desplazado está delante del agua (un objeto que sobresale), no refractar.
	if (scene_depth < surface_depth) {
		suv = SCREEN_UV;
		raw = texture(depth_tex, suv).r;
		view_pos = INV_PROJECTION_MATRIX * vec4(suv * 2.0 - 1.0, raw, 1.0);
		scene_depth = -view_pos.z / view_pos.w;
	}
	float thickness = max(scene_depth - surface_depth, 0.0);
	float absorb = 1.0 - exp(-thickness * depth_falloff);
	vec3 behind = textureLod(screen_tex, suv, 0.0).rgb;

	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float fres = pow(1.0 - facing, fresnel_power);
	vec3 water = mix(shallow_color, deep_color, absorb);
	// Lo que se ve a través: el fondo teñido; con más agua o más rasante, el color del agua.
	vec3 through = mix(behind * shallow_color * 1.4, water, absorb * (1.0 - clarity * 0.5));
	// El fondo transmitido va por EMISSION (no lo vuelve a iluminar el sol); ALBEDO lleva el color
	// propio del agua, que recibe luz y cielo.
	float see = (1.0 - fres) * (1.0 - absorb * 0.65) * clarity;
	ALBEDO = water * (1.0 - see);
	EMISSION = through * see;
	ALPHA = 1.0;
	SPECULAR = 0.5;
	ROUGHNESS = roughness;
	METALLIC = 0.0;
}
