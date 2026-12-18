// Bandera de México: la forma la simula FlagCloth (Verlet); aquí solo se pinta la tela a partir
// de las UV (verde, blanco, rojo y escudo simplificado) y se ilumina por las dos caras.
shader_type spatial;
render_mode cull_disabled;

uniform vec3 green : source_color = vec3(0.0, 0.32, 0.17);
uniform vec3 white : source_color = vec3(0.93, 0.93, 0.9);
uniform vec3 red : source_color = vec3(0.66, 0.04, 0.09);
uniform float flag_length = 3.1;
uniform float flag_height = 1.8;

void fragment() {
	vec2 uv = UV;
	vec3 col = uv.x < 1.0 / 3.0 ? green : (uv.x < 2.0 / 3.0 ? white : red);
	// Escudo simplificado: águila parda sobre nopal verde, dentro de un óvalo de laurel.
	vec2 c = (uv - vec2(0.5, 0.5)) * vec2(flag_length, flag_height);
	float r = length(c * vec2(1.15, 1.0));
	col = mix(col, vec3(0.38, 0.27, 0.12), smoothstep(0.24, 0.22, r) * smoothstep(0.08, 0.1, r + c.y * 0.4));
	col = mix(col, vec3(0.12, 0.3, 0.12), smoothstep(0.29, 0.27, r) * smoothstep(0.23, 0.25, r) * step(c.y, 0.05));
	ALBEDO = col;
	ROUGHNESS = 0.88;
	SPECULAR = 0.25;
	// La tela fina deja pasar la luz.
	BACKLIGHT = col * 0.5;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
