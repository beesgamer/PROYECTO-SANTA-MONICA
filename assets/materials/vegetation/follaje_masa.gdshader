// Masa interior de las copas y setos: opaca (sin descarte de píxeles, para que la prueba de
// profundidad temprana funcione) y con caras traseras ocultas. Mismo viento y luz que los
// racimos (follaje_comun.gdshaderinc), así se mueven juntos.
shader_type spatial;
render_mode cull_back;

#include "res://assets/materials/vegetation/follaje_comun.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;

void vertex() {
	variation = foliage_variation(MODEL_MATRIX);
	height01 = foliage_height(VERTEX);
	VERTEX = foliage_wind(VERTEX, MODEL_MATRIX, tiempo, variation);
}

void fragment() {
	vec3 col = foliage_color(texture(albedo_tex, UV).rgb * COLOR.rgb);
	ALBEDO = col;
	EMISSION = col * sky_fill;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = 0.6;
	ROUGHNESS = roughness;
}
