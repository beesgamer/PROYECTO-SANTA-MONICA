// Flores de los arbustos (geometría, sin textura). Cada mata elige su color por su posición y una de
// cada cuatro no está en flor. COLOR.r = luz dentro de la mata, COLOR.g = tono de cada flor.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/materials/vegetation/follaje_comun.gdshaderinc"

uniform vec3 bugambilia : source_color = vec3(0.62, 0.05, 0.27);
uniform vec3 coral : source_color = vec3(0.75, 0.2, 0.1);
uniform vec3 blanca : source_color = vec3(0.72, 0.66, 0.56);
uniform float sin_flor : hint_range(0.0, 1.0) = 0.25;

void vertex() {
	variation = foliage_variation(MODEL_MATRIX);
	height01 = foliage_height(VERTEX);
	VERTEX = foliage_wind(VERTEX, MODEL_MATRIX, tiempo, variation);
	// Sin sombra propia (en la pasada del sol la proyección es ortográfica): la da el follaje.
	if (variation < sin_flor || PROJECTION_MATRIX[3][3] > 0.5) {
		VERTEX = vec3(0.0);
	}
}

void fragment() {
	float suerte = fract(variation * 13.7);
	vec3 color = suerte < 0.55 ? bugambilia : suerte < 0.8 ? coral : blanca;
	color *= mix(vec3(0.75, 0.7, 0.8), vec3(1.2, 1.15, 1.05), COLOR.g) * COLOR.r;
	ALBEDO = color;
	EMISSION = color * sky_fill;
	ROUGHNESS = 0.8;
	SPECULAR = 0.15;
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
