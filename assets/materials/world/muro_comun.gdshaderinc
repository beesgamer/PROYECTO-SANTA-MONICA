// Desgaste y paleta comunes de los muros: fachadas de las calles (calles_muros.gdshader) y volúmenes
// genéricos (fachada_generica.gdshader). Un solo sitio para que ninguna fachada desentone con la de al lado.

uniform sampler2D ruido_muros : hint_default_white, filter_linear_mipmap, repeat_enable;

group_uniforms desgaste;
uniform float suciedad_pie : hint_range(0.0, 1.5) = 1.0;
uniform float suciedad_remate : hint_range(0.0, 1.5) = 1.0;
uniform float pintura_caida : hint_range(0.0, 1.0) = 0.6;
group_uniforms paleta;
uniform float saturacion : hint_range(0.0, 1.0) = 0.78;
uniform float blanco_maximo : hint_range(0.3, 1.0) = 0.7;

float luz_de(vec3 c) {
	return dot(c, vec3(0.2126, 0.7152, 0.0722));
}

// Pintura vinílica al sol: baja la saturación y recorta los blancos, que pasaban del albedo de la cal.
vec3 armonizar(vec3 c) {
	float l = luz_de(c);
	// Los blancos neutros se veían lavanda a la sombra: la cal y la vinílica tiran a crema.
	float neutro = 1.0 - smoothstep(0.06, 0.3, max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b)));
	c *= mix(vec3(1.0), vec3(1.04, 1.0, 0.9), neutro);
	c = max(mix(vec3(l), c, saturacion), vec3(0.0));
	return c * (blanco_maximo / max(blanco_maximo, l) * 0.55 + 0.45);
}

// Ruido del muro proyectado por el eje del mundo que más mira al muro, con mezcla suave a 45°. No usar
// dot(mundo, tangente): en esquinas con la normal suavizada la coordenada se dispara y salen picos.
vec3 ruido_muro(vec3 mundo, vec3 n, vec2 metros) {
	float w = smoothstep(0.4, 0.6, n.z * n.z / max(n.x * n.x + n.z * n.z, 1e-4));
	vec3 r = vec3(0.0);
	if (w > 0.001) { r += w * texture(ruido_muros, mundo.xy / metros).rgb; }
	if (w < 0.999) { r += (1.0 - w) * texture(ruido_muros, mundo.zy / metros).rgb; }
	return r;
}

// mundo y n = posición y normal en el mundo, alto = metros sobre la banqueta, bajo_remate = metros hasta
// el remate. Salpicadura y humedad al pie, escurrimientos bajo el alero; en medio, solo un cambio de tono.
void envejecer(inout vec3 color, inout float rugosidad, vec3 mundo, vec3 n, float alto, float bajo_remate) {
	float mancha = ruido_muro(mundo, n, vec2(7.3)).r;
	float grano = ruido_muro(mundo, n, vec2(2.3, 1.77)).b;
	float chorro = ruido_muro(mundo, n, vec2(3.1, 11.0)).g;
	float h = max(alto, 0.0);
	color *= 0.94 + 0.12 * mancha;
	// Pie: salpicadura de lluvia (30 cm) y humedad que sube con borde irregular.
	float salpica = exp(-h / 0.24) * (0.35 + 0.9 * grano);
	float humedad = (1.0 - smoothstep(0.05, 0.35 + 1.1 * mancha, h)) * (0.35 + 0.5 * grano);
	float pie = clamp(salpica * 0.75 + humedad * 0.55, 0.0, 1.0) * suciedad_pie;
	color *= mix(vec3(1.0), vec3(0.56, 0.5, 0.43), clamp(pie, 0.0, 1.0));
	// Pintura caída: únicamente en los primeros 50 cm y sin contorno recortado.
	float caida = smoothstep(0.6, 0.7, grano * 0.55 + mancha * 0.45 + 0.2 * (1.0 - h / 0.3)) * (1.0 - smoothstep(0.25, 0.6, h)) * pintura_caida;
	color = mix(color, vec3(0.36, 0.325, 0.28), caida * 0.7);
	// Remate: escurrimientos que nacen en la cornisa y se pierden hacia abajo.
	float b = max(bajo_remate, 0.0);
	float lluvia = exp(-b / 0.75) * smoothstep(0.38, 0.8, chorro) + exp(-b / 0.16) * 0.35;
	color *= mix(vec3(1.0), vec3(0.6, 0.56, 0.5), clamp(lluvia * 0.75 * suciedad_remate, 0.0, 1.0));
	rugosidad = clamp(mix(rugosidad, 0.95, 0.5 * pie + 0.3 * caida), 0.6, 0.97);
}
