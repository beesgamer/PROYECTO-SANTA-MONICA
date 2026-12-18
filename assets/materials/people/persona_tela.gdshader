// Ropa de las personas (tools/build_personas.py). Un material para todas las prendas: el color y
// el tejido son parámetros de instancia. COLOR.r = pliegues, COLOR.g = costura o suela. UV en metros.
shader_type spatial;
render_mode cull_disabled;

instance uniform vec4 body_color : source_color = vec4(0.8, 0.8, 0.8, 1.0);
// Segundo color: franjas, cuadros, costura del pantalón o suela.
instance uniform vec4 second_color : source_color = vec4(0.85, 0.83, 0.78, 1.0);
// 0 lisa, 1 franjas, 2 cuadros, 3 mezclilla, 4 zapato, 5 estampado al pecho.
instance uniform int weave_type = 0;

uniform sampler2D jersey_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D denim_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D denim : filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
	vec3 c = body_color.rgb;
	float fold = COLOR.r;
	float seam = COLOR.g;
	ROUGHNESS = 0.88;
	SPECULAR = 0.25;
	if (weave_type == 3) {
		float d = texture(denim, UV * 5.0).r;
		// Desgaste: claro en los pliegues salientes y en el frente del muslo.
		float wear = smoothstep(0.85, 1.0, fold) * 0.22;
		c = c * (0.45 + d * 0.95) + wear * 0.10;
		float stitch = smoothstep(0.5, 0.9, seam) * step(0.35, fract(UV.x * 130.0));
		c = mix(c, second_color.rgb * 0.5, stitch * 0.10);
		NORMAL_MAP = texture(denim_normal, UV * 5.0).rgb;
		NORMAL_MAP_DEPTH = 0.7;
	} else if (weave_type == 4) {
		c = mix(c, second_color.rgb, step(0.5, seam));
		ROUGHNESS = mix(0.55, 0.8, seam);
		SPECULAR = 0.45;
	} else {
		if (weave_type == 1) {
			c = mix(c, second_color.rgb, smoothstep(0.46, 0.5, abs(fract(UV.y * 14.0) - 0.5) + 0.12));
		} else if (weave_type == 2) {
			vec2 g = smoothstep(0.28, 0.32, abs(fract(UV * 11.0) - 0.5));
			c = mix(c, second_color.rgb, (g.x + g.y) * 0.42);
		}
		c *= 1.0 - 0.10 * smoothstep(0.4, 0.9, seam);
		NORMAL_MAP = texture(jersey_normal, UV * 7.0).rgb;
		NORMAL_MAP_DEPTH = 0.8;
	}
	ALBEDO = c * mix(0.62, 1.0, fold);
	AO = mix(0.45, 1.0, fold);
	AO_LIGHT_AFFECT = 0.35;
	// Pelusa del tejido: borde claro a contraluz.
	RIM = 0.12;
	RIM_TINT = 0.8;
	if (!FRONT_FACING) {
		ALBEDO *= 0.35;
	}
}
