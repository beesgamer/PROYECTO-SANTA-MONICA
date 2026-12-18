// Racimos de hojas con alfa y briznas de pasto.
// Recorte alfa (ALPHA_SCISSOR_THRESHOLD): pasada opaca, con sombras, SSAO y SSR.
// - El alfa se afila con su derivada y se compensa por nivel de mipmap: a baja resolución
//   o lejos el follaje conserva su cobertura (no se deshace en huecos ni en masa opaca).
// - Los racimos no proyectan sombra del sol (cast_card_shadows): la sombra la hace la masa de
//   la copa y se ahorran ~1.5 ms de GPU. En la pasada de sombra direccional la proyección es
//   ortográfica: ahí los vértices se colapsan en un punto.
shader_type spatial;
render_mode cull_disabled;

#include "res://assets/materials/vegetation/follaje_comun.gdshaderinc"

uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic;
uniform vec2 albedo_size = vec2(1024.0, 1024.0);
uniform float alpha_cut : hint_range(0.0, 1.0) = 0.5;
// Cuánto sube el alfa por cada nivel de mipmap (los promedios de alfa bajan al reducir).
uniform float mip_alpha_boost = 0.25;
// Con true (ramitas de los árboles) proyectan sombra solo las cartas con COLOR.a >= 0.5: la luz pasa
// por los huecos de la copa sin pagar el doble de geometría en las cuatro cascadas.
uniform bool cast_card_shadows = false;
uniform float normal_depth = 0.6;
uniform float saturation = 1.0;
// Reflejo del cielo: alto, las hojas del fondo de la copa se ven azuladas.
uniform float specular : hint_range(0.0, 1.0) = 0.5;

void vertex() {
	variation = foliage_variation(MODEL_MATRIX);
	height01 = foliage_height(VERTEX);
	VERTEX = foliage_wind(VERTEX, MODEL_MATRIX, tiempo, variation);
	if (PROJECTION_MATRIX[3][3] > 0.5 && (!cast_card_shadows || COLOR.a < 0.5)) {
		VERTEX = vec3(0.0);
	}
}

void fragment() {
	vec4 tex = texture(albedo_tex, UV);
	vec2 texel = UV * albedo_size;
	float lod = max(0.0, 0.5 * log2(max(dot(dFdx(texel), dFdx(texel)), dot(dFdy(texel), dFdy(texel)))));
	float a = tex.a * (1.0 + lod * mip_alpha_boost);
	// Afilado: borde nítido de un píxel en vez de un umbral que se come las hojas finas.
	a = (a - alpha_cut) / max(fwidth(a), 0.0001) + 0.5;
	ALPHA = clamp(a, 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	vec3 col = foliage_color(mix(vec3(dot(tex.rgb, vec3(0.3, 0.59, 0.11))), tex.rgb, saturation) * COLOR.rgb);
	ALBEDO = col;
	EMISSION = col * sky_fill;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	ROUGHNESS = roughness;
	SPECULAR = specular;
	// Normal de la copa (la de los vértices) en las dos caras: la carta se ilumina como copa.
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;
	}
}
