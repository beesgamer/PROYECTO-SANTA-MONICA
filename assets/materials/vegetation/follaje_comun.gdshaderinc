// Partes comunes del follaje (racimos con alfa y masas opacas).
// - Viento: las hojas se mecen más cuanto más altas están (VERTEX.y del modelo); ráfagas que
//   recorren la ciudad; cada árbol tiene su fase (posición de la instancia).
// - Luz con envoltura (wrap) y transmisión: la cara en sombra de una copa no se vuelve un bloque
//   negro, y a contraluz las hojas dejan pasar el sol, como en las copas reales.
// - Relleno de cielo: una pizca de luz que no depende del SSAO (a baja resolución el SSAO de
//   tantos huecos entre hojas oscurecía las copas hasta volverlas manchas).

// Segundos de animación: los escribe DayNightCycle. No usar TIME: obligaría al editor a redibujar sin parar.
uniform float tiempo = 0.0;
uniform vec4 tint : source_color = vec4(1.0);
uniform float wind_strength = 1.0;
uniform float wind_speed = 1.3;
// Altura (m del modelo) desde la que empieza a moverse y a la que se mueve del todo.
uniform vec2 sway_heights = vec2(0.8, 4.5);
uniform float sway_amount = 0.07;
uniform float flutter_amount = 0.035;
uniform float hue_variation = 0.12;
uniform float roughness = 0.75;
// 0 = luz de Lambert; 0.5 = la luz "envuelve" media copa más allá del terminador.
uniform float wrap = 0.45;
uniform vec3 transmission : source_color = vec3(0.42, 0.55, 0.16);
uniform float sky_fill = 0.13;
// Pasto: el color de abajo se oscurece (sombra de contacto entre briznas).
uniform float base_darkening = 0.0;

varying float variation;
varying float height01;

float foliage_hash(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

// Llamar desde vertex(): variation = foliage_variation(MODEL_MATRIX);
// height01 = foliage_height(VERTEX); VERTEX = foliage_wind(VERTEX, MODEL_MATRIX, tiempo, variation);
float foliage_variation(mat4 model) {
	return foliage_hash(floor(model[3].xz * 3.0));
}

float foliage_height(vec3 vertex) {
	return clamp(vertex.y / max(sway_heights.y, 0.01), 0.0, 1.0);
}

vec3 foliage_wind(vec3 vertex, mat4 model, float time, float phase) {
	float w = smoothstep(sway_heights.x, sway_heights.y, vertex.y) * wind_strength;
	vec3 world = (model * vec4(vertex, 1.0)).xyz;
	float t = time * wind_speed + phase * 6.2831;
	float gust = 0.6 + 0.4 * sin(time * 0.35 + world.x * 0.02 + world.z * 0.013);
	vec2 sway = vec2(sin(t * 0.9), cos(t * 0.7)) * sway_amount * gust;
	vec2 flutter = vec2(sin(t * 3.7 + world.y * 2.1 + world.x * 1.3), cos(t * 4.3 + world.z * 1.9)) * flutter_amount;
	vertex.xz += (sway + flutter * gust) * w;
	vertex.y += sin(t * 3.1 + world.x * 2.3) * flutter_amount * 0.4 * w;
	return vertex;
}

vec3 foliage_color(vec3 base) {
	vec3 col = base * tint.rgb;
	col *= mix(vec3(1.08, 1.04, 0.85), vec3(0.88, 1.0, 1.08), variation) * (1.0 + (variation - 0.5) * hue_variation);
	col *= mix(1.0, mix(0.45, 1.0, smoothstep(0.0, 0.7, height01)), base_darkening);
	return col;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	float wrapped = max((ndl + wrap) / (1.0 + wrap), 0.0);
	vec3 light_color = ATTENUATION * LIGHT_COLOR / PI;
	DIFFUSE_LIGHT += wrapped * light_color;
	// Transmisión: mirando hacia el sol a través de la copa.
	float through = pow(clamp(dot(VIEW, -LIGHT), 0.0, 1.0), 3.0) * clamp(-ndl * 0.5 + 0.6, 0.0, 1.0);
	DIFFUSE_LIGHT += through * transmission * light_color * 1.6;
	// Brillo pequeño y suave de las hojas enceradas.
	vec3 h = normalize(LIGHT + VIEW);
	// Teñido de hoja: en blanco, cada lóbulo de la copa mostraba una mancha pálida de borde duro.
	SPECULAR_LIGHT += pow(max(dot(NORMAL, h), 0.0), 24.0) * (1.0 - roughness) * 0.5 * ALBEDO * light_color * max(ndl, 0.0);
}
