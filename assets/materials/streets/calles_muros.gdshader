// Atlas calles_muros de todas las calles: muros, herrería, puertas, anuncios y rótulos en un solo material
// (un draw call por malla). Qué es cada cara lo dicen los datos por vértice que escribe tools/rotulos_kit.py:
//   COLOR.a  1 = muro y lo demás, 0.75 = cara de anuncio, 0.5 = texto impreso, 0.25 = pintado en el muro
//   UV2      muro: ((altura + 2) / 18, distancia al remate / 18); anuncio: 0..1 en la cara; texto: color del fondo
// Opaco y sin discard: la pintura gastada se mezcla con el color del muro de debajo, no se recorta.
shader_type spatial;
render_mode cull_back;

#include "res://assets/materials/world/muro_comun.gdshaderinc"
#include "res://assets/materials/world/vidrio_interior.gdshaderinc"

uniform sampler2D atlas_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D atlas_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
group_uniforms rotulos;
uniform float desgaste_pintado : hint_range(0.0, 1.0) = 0.28;
uniform float decolorado : hint_range(0.0, 1.0) = 0.3;
group_uniforms;
uniform float farol_encendido : hint_range(0.0, 1.0) = 0.0; // lo escribe DayNightCycle

varying vec3 mundo;
varying vec3 normal_mundo;
varying flat float tipo;
varying flat vec3 fondo;

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	normal_mundo = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	tipo = COLOR.a;
	float rg = floor(UV2.x * 1024.0);
	vec3 c = vec3(floor(rg / 32.0), mod(rg, 32.0), floor(UV2.y * 32.0)) / 31.0;
	fondo = c * c;
}

bool en(vec2 p, vec4 r) {
	return all(greaterThanEqual(p, r.xy)) && all(lessThan(p, r.xy + r.zw));
}

// Región "vidrio" del atlas: cada vidrio la cubre entera, así que su UV va de 0 a 1 de orilla a orilla.
const vec4 R_VIDRIO = vec4(1280.0, 768.0, 256.0, 256.0);

void fragment() {
	// Tamaño real del vidrio: metros que avanza la posición por unidad de UV (constante en cada cara plana).
	vec2 uv_vidrio = (UV * 2048.0 - R_VIDRIO.xy) / R_VIDRIO.zw;
	vec3 px = dFdx(mundo);
	vec3 py = dFdy(mundo);
	vec2 ux = dFdx(uv_vidrio);
	vec2 uy = dFdy(uv_vidrio);
	float det = ux.x * uy.y - uy.x * ux.y;
	float distancia = length(VERTEX);
	vec3 tex = texture(atlas_albedo, UV).rgb;
	vec3 orm = texture(atlas_orm, UV).rgb;
	vec3 tinte = COLOR.rgb;
	float rugosidad = orm.g;
	float relieve = 1.0;
	vec3 color;
	vec3 n = normalize(normal_mundo);
	if (tipo > 0.88) {
		vec2 p = UV * 2048.0;
		// Estuco, aplanado y concreto son muro; la cantera se ensucia igual pero conserva su color.
		bool muro = en(p, vec4(0.0, 0.0, 1024.0, 1024.0)) || en(p, vec4(512.0, 1024.0, 512.0, 512.0)) || en(p, vec4(1536.0, 1024.0, 512.0, 512.0));
		bool cantera = en(p, vec4(1024.0, 0.0, 512.0, 512.0));
		color = tex * ((muro || cantera) ? armonizar(tinte) : tinte);
		if ((muro || cantera) && abs(n.y) < 0.5 && UV2.x > 0.001) {
			envejecer(color, rugosidad, mundo, n, UV2.x * 18.0 - 2.0, UV2.y * 18.0);
		}
	} else {
		float mancha = ruido_muro(mundo, n, vec2(3.1)).r;
		float grano = ruido_muro(mundo, n, vec2(0.9)).b;
		if (tipo > 0.62) {
			// Cara de anuncio: polvo en el borde, chorreado corto desde arriba y color comido por el sol.
			color = tex * mix(tinte, vec3(luz_de(tinte)), 0.12);
			color = mix(color, color * 0.9 + 0.04, decolorado * smoothstep(0.2, 1.0, UV2.y) * (0.5 + mancha));
			float chorro = ruido_muro(mundo, n, vec2(1.1, 7.0)).g;
			vec2 orilla = min(UV2, 1.0 - UV2);
			float polvo = (1.0 - smoothstep(0.0, 0.1, min(orilla.x, orilla.y))) * 0.35 * grano + smoothstep(0.45, 0.85, chorro) * smoothstep(0.35, 1.0, UV2.y) * 0.22;
			color *= mix(vec3(1.0), vec3(0.55, 0.5, 0.44), clamp(polvo, 0.0, 1.0));
			rugosidad = mix(0.42, 0.7, clamp(polvo * 2.0 + 0.3 * mancha, 0.0, 1.0));
			relieve = 0.7;
		} else if (tipo > 0.38) {
			// Vinil o acrílico: casi intacto, algo más pálido que recién puesto.
			color = tex * mix(tinte, vec3(luz_de(tinte)) * 1.05 + 0.015, 0.1 + 0.12 * mancha);
			rugosidad = 0.48;
			relieve = 0.5;
		} else {
			// Esmalte sobre el muro: conserva el grano y el relieve de debajo, se aclara con el sol y deja ver
			// el muro en las crestas gastadas y en el pie.
			float brocha = ruido_muro(mundo.yxy, vec3(0.0, 0.0, 1.0), vec2(0.35, 1e6)).g;
			vec3 tinta = mix(tinte, mix(vec3(luz_de(tinte)), fondo, 0.35), decolorado * (0.45 + 0.9 * mancha));
			float gasto = smoothstep(0.56, 0.78, grano * 0.6 + mancha * 0.25 + (tex.g - 0.8) * 0.5 + (1.0 - orm.r) * 0.3 + 0.06) * desgaste_pintado;
			gasto = max(gasto, (brocha - 0.35) * 0.22);
			color = tex * mix(tinta, armonizar(fondo), clamp(gasto, 0.0, 0.9));
			rugosidad = clamp(orm.g - 0.08 * (1.0 - gasto), 0.6, 0.95);
		}
	}
	bool es_vidrio = tipo > 0.88 && en(UV * 2048.0, R_VIDRIO) && abs(det) > 1e-12 && abs(n.y) < 0.4;
	vec2 medida = vec2(0.0);
	vec3 eje_u = vec3(0.0);
	vec3 eje_v = vec3(0.0);
	bool es_farol = false;
	if (es_vidrio) {
		eje_u = (px * uy.y - py * ux.y) / det;
		eje_v = (py * ux.x - px * uy.x) / det;
		medida = vec2(length(eje_u), length(eje_v));
		es_farol = abs(n.y) > 0.1 && min(tinte.r, tinte.g) > 0.9; // calles_kit.farol() de lejos (de cerca, tools/faroles.gd)
		es_vidrio = !es_farol && min(medida.x, medida.y) > 0.4; // medidores y focos no llevan cuarto dentro
	}
	ALBEDO = color;
	ROUGHNESS = rugosidad;
	METALLIC = tipo > 0.88 ? orm.b : 0.0;
	SPECULAR = 0.35;
	AO = orm.r;
	AO_LIGHT_AFFECT = 0.3;
	NORMAL_MAP = texture(atlas_normal, UV).rgb;
	NORMAL_MAP_DEPTH = relieve;
	if (es_vidrio) {
		vec3 vista = normalize(mundo - CAMERA_POSITION_WORLD);
		vec3 derecha = normalize(cross(vec3(0.0, 1.0, 0.0), n));
		vec2 uv01 = clamp(vec2(dot(eje_u, derecha) > 0.0 ? uv_vidrio.x : 1.0 - uv_vidrio.x, eje_v.y > 0.0 ? uv_vidrio.y : 1.0 - uv_vidrio.y), 0.0, 1.0);
		vec3 centro = floor(mundo - eje_u * (uv_vidrio.x - 0.5) - eje_v * (uv_vidrio.y - 0.5) + 0.5);
		float base = UV2.x * 18.0 - 2.0 - uv01.y * medida.y;
		vec3 d = vec3(dot(vista, derecha), vista.y, max(-dot(vista, n), 0.02));
		vec3 dentro = interior_vidrio(medida, uv01, base, d, centro, max(length(px), length(py)), distancia);
		float fresnel = 0.04 + 0.96 * pow(1.0 - clamp(-dot(vista, n), 0.0, 1.0), 5.0);
		vec4 calle = calle_reflejada(reflect(vista, n), mundo);
		ALBEDO = vec3(0.012);
		EMISSION = dentro * (1.0 - fresnel) + calle.rgb * calle.a * fresnel;
		ROUGHNESS = 0.05;
		METALLIC = 0.0;
		SPECULAR = 0.5 * (1.0 - calle.a);
		AO = 1.0;
		NORMAL_MAP_DEPTH = 0.0;
	}
	if (es_farol) {
		// Vidrio chico y delgado en un material opaco: pinta un fondo neutro (muro o cielo) y el foco.
		vec3 vista = normalize(mundo - CAMERA_POSITION_WORLD);
		float fresnel = 0.04 + 0.96 * pow(1.0 - clamp(-dot(vista, n), 0.0, 1.0), 5.0);
		vec4 calle = calle_reflejada(reflect(vista, n), mundo);
		vec3 detras = mix(vec3(0.2, 0.19, 0.17), vec3(0.34, 0.38, 0.42), clamp(vista.y * 1.5, 0.0, 1.0)) * luz_dia;
		float foco = pow(clamp(-dot(vista, n), 0.0, 1.0), 6.0);
		vec3 luz = vec3(1.0, 0.62, 0.3) * farol_encendido * (0.8 + 2.2 * foco);
		ALBEDO = vec3(0.05);
		EMISSION = detras * 0.6 * (1.0 - fresnel) + calle.rgb * calle.a * fresnel + luz;
		ROUGHNESS = 0.08;
		METALLIC = 0.0;
		SPECULAR = 0.5 * (1.0 - calle.a);
		AO = 1.0;
		NORMAL_MAP_DEPTH = 0.0;
	}
}
