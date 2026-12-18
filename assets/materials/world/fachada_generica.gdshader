// Volúmenes genéricos de manzana (Blockout): estuco del atlas de calles proyectado en el mundo.
// Los muros se proyectan a lo largo de su propio plano (sirve para cualquier orientación) y
// las azoteas desde arriba. El color por vértice tiñe el estuco; los colores de vidrio, puerta
// y cortina del preprocesador (preparar_mapa.py) reciben su propio acabado. Desgaste y paleta: los mismos
// que las fachadas modeladas (muro_comun.gdshaderinc). UV2 = ((altura + 2) / 18, distancia al remate / 18):
// la escribe tools/acabar_genericos.gd; sin ella, el muro sale limpio.
shader_type spatial;
render_mode cull_back;

#include "res://assets/materials/world/muro_comun.gdshaderinc"
#include "res://assets/materials/world/vidrio_interior.gdshaderinc"

uniform sampler2D atlas_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
// Regiones del atlas (x, y, ancho, alto en píxeles de 2048) y metros que cubren.
const vec4 R_ESTUCO = vec4(0.0, 0.0, 1024.0, 1024.0);
const vec4 R_AZOTEA = vec4(1024.0, 1536.0, 512.0, 512.0);
const vec4 R_TABLAS = vec4(1536.0, 512.0, 256.0, 512.0);
const vec4 R_CORTINA = vec4(1536.0, 0.0, 512.0, 512.0);
const vec3 VIDRIO = vec3(0.17, 0.2, 0.24);
const vec3 PUERTA = vec3(0.33, 0.22, 0.15);
const vec3 CORTINA = vec3(0.45, 0.46, 0.47);

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

vec2 region_uv(vec2 uv, vec4 region, vec2 meters) {
	return (region.xy + fract(uv / meters) * region.zw) / 2048.0;
}

void fragment() {
	vec3 n = normalize(world_normal);
	bool roof = n.y > 0.6;
	vec3 tangent = roof ? vec3(1.0, 0.0, 0.0) : normalize(vec3(-n.z, 0.0, n.x) + vec3(1e-4, 0.0, 0.0));
	vec3 bitangent = roof ? vec3(0.0, 0.0, -1.0) : vec3(0.0, 1.0, 0.0);
	vec2 uv = roof ? world_pos.xz * vec2(1.0, -1.0) : vec2(dot(world_pos, tangent), world_pos.y);
	vec3 tint = COLOR.rgb;
	float glass = 1.0 - smoothstep(0.02, 0.05, distance(tint, VIDRIO));
	float door = 1.0 - smoothstep(0.02, 0.05, distance(tint, PUERTA));
	float shutter = 1.0 - smoothstep(0.02, 0.05, distance(tint, CORTINA));
	vec4 region = roof ? R_AZOTEA : R_ESTUCO;
	vec2 meters = roof ? vec2(5.0) : vec2(4.0);
	if (door > 0.5) { region = R_TABLAS; meters = vec2(1.2, 2.4); }
	if (shutter > 0.5) { region = R_CORTINA; meters = vec2(2.0); }
	vec2 dx = dFdx(uv / meters) * region.zw / 2048.0;
	vec2 dy = dFdy(uv / meters) * region.zw / 2048.0;
	vec2 tuv = region_uv(uv, region, meters);
	vec3 albedo = textureGrad(atlas_albedo, tuv, dx, dy).rgb;
	vec3 orm = textureGrad(atlas_orm, tuv, dx, dy).rgb;
	vec3 nm = textureGrad(atlas_normal, tuv, dx, dy).rgb * 2.0 - 1.0;
	bool textured_tint = door > 0.5 || shutter > 0.5;
	vec3 color = door > 0.5 ? albedo * vec3(0.5, 0.31, 0.2) : shutter > 0.5 ? albedo * 0.75 : albedo * (roof ? tint : armonizar(tint));
	float rough = orm.g;
	if (!roof && glass < 0.5 && UV2.x > 0.001) {
		// Guardapolvo pintado: cada predio (cada tinte) elige uno de tres colores o ninguno.
		float predio = fract(dot(tint, vec3(127.1, 311.7, 74.7)) * 3.17);
		vec3 zocalo = predio < 0.3 ? vec3(0.36, 0.17, 0.11) : predio < 0.55 ? vec3(0.42, 0.31, 0.2) : vec3(0.3, 0.33, 0.35);
		if (predio < 0.8) { color = mix(color, albedo * zocalo * 1.15, 1.0 - smoothstep(0.985, 1.0, UV2.x * 18.0 - 2.0)); }
		envejecer(color, rough, world_pos, n, UV2.x * 18.0 - 2.0, UV2.y * 18.0);
	}
	ALBEDO = color;
	ROUGHNESS = rough;
	METALLIC = shutter > 0.5 ? 0.6 : 0.0;
	AO = orm.r;
	AO_LIGHT_AFFECT = 0.3;
	vec3 bump = normalize(tangent * nm.x * 0.3 + bitangent * nm.y * 0.3 + n * max(nm.z, 0.2));
	if (glass > 0.5) {
		// Aquí no hay UV por ventana: los cuartos van en una retícula de 3.4 m por piso a lo largo del muro.
		vec3 vista = normalize(world_pos - CAMERA_POSITION_WORLD);
		vec3 derecha = normalize(cross(vec3(0.0, 1.0, 0.0), n));
		float alto = UV2.x > 0.001 ? UV2.x * 18.0 - 2.0 : world_pos.y;
		float largo = dot(world_pos, derecha) / 3.4;
		float nivel = floor(alto / 3.3);
		vec2 uv01 = vec2(fract(largo), clamp((alto - nivel * 3.3) / 2.9, 0.0, 1.0));
		vec3 centro = vec3(floor(largo), nivel * 5.0, floor(dot(world_pos, n) + 0.5));
		vec3 d = vec3(dot(vista, derecha), vista.y, max(-dot(vista, n), 0.02));
		vec3 dentro = interior_vidrio(vec2(3.4, 2.9), uv01, nivel * 3.3, d, centro, max(length(dFdx(world_pos)), length(dFdy(world_pos))), length(VERTEX));
		float fresnel = 0.04 + 0.96 * pow(1.0 - clamp(-dot(vista, n), 0.0, 1.0), 5.0);
		vec4 calle = calle_reflejada(reflect(vista, n), world_pos);
		ALBEDO = vec3(0.012);
		EMISSION = dentro * (1.0 - fresnel) + calle.rgb * calle.a * fresnel;
		ROUGHNESS = 0.05;
		METALLIC = 0.0;
		SPECULAR = 0.5 * (1.0 - calle.a);
		AO = 1.0;
		bump = n;
	}
	NORMAL = normalize((VIEW_MATRIX * vec4(bump, 0.0)).xyz);
}
