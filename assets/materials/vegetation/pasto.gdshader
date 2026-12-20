// Briznas de pasto de geometría (mata de tools/sembrar_pasto.gd), sin textura ni recorte alfa.
// La malla trae la línea central de cada brizna: UV = (lado -1..1, altura 0..1), UV2 = pie de la
// brizna, TANGENT = hacia dónde se abre, COLOR = (turno 0..1, tono, sequedad).
// Con la distancia no desaparece de golpe: primero se encogen las briznas de turno alto mientras
// las demás se ensanchan, después todas se hunden en el suelo, que tiene su mismo color.
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec3 color_pie : source_color = vec3(0.16, 0.2, 0.07);
uniform vec3 color_punta : source_color = vec3(0.42, 0.5, 0.2);
uniform vec3 color_seco : source_color = vec3(0.6, 0.55, 0.33);
uniform float ancho = 0.0034;
// Distancias (m): aclareo de las briznas sobrantes y hundimiento final.
uniform vec2 aclareo = vec2(7.0, 18.0);
uniform vec2 final = vec2(34.0, 50.0);
uniform float viento = 1.0;
// Segundos de animación: los escribe DayNightCycle (nada de TIME).
uniform float tiempo = 0.0;

varying vec3 color;
varying float altura;

void vertex() {
	vec3 sitio = MODEL_MATRIX[3].xyz;
	float lejos = distance(sitio, INV_VIEW_MATRIX[3].xyz);
	altura = UV.y;
	vec3 pie = vec3(UV2.x, 0.0, UV2.y);

	float turno = COLOR.r;
	float vivo = 1.0 - smoothstep(mix(aclareo.x, aclareo.y, 1.0 - turno) - 3.0, mix(aclareo.x, aclareo.y, 1.0 - turno), lejos);
	vivo = turno < 0.325 ? 1.0 : vivo;
	float hundido = 1.0 - smoothstep(final.x, final.y, lejos + turno * 6.0);

	// Más anchas de lejos: menos briznas cubren lo mismo y ninguna baja de un píxel.
	float grueso = ancho * (1.0 + 1.3 * smoothstep(aclareo.x, aclareo.y, lejos) + lejos * 0.028);
	vec3 punto = VERTEX + TANGENT.xyz * UV.x * grueso * (1.0 - altura * altura * 0.85);
	punto = mix(pie, punto, vivo * hundido);
	vec3 mundo = (MODEL_MATRIX * vec4(punto, 1.0)).xyz;
	// Manchas amplias: las mismas lecturas de ruido que el suelo (suelo_escaneado.gdshader).
	vec3 amplio = textureLod(ruido, sitio.xz / 37.0, 1.0).rgb;
	vec3 medio = textureLod(ruido, sitio.zx / 9.0, 1.0).rgb;
	mundo.y += (medio.g - 0.5) * 0.07 * altura * hundido;

	// Olas de viento que recorren el césped más un temblor propio.
	float ola = sin(dot(sitio.xz, vec2(0.55, 0.35)) - tiempo * 1.7) * 0.5 + 0.5;
	float empuje = (0.012 + 0.03 * ola * ola) * viento;
	float temblor = sin(tiempo * 5.3 + COLOR.g * 40.0 + sitio.x * 3.0) * 0.005 * viento;
	mundo.xz += vec2(0.83, 0.56) * (empuje + temblor) * altura * altura;

	VERTEX = (inverse(MODEL_MATRIX) * vec4(mundo, 1.0)).xyz;
	// Casi hacia arriba: se ilumina como el suelo, con un poco de volumen en cada brizna.
	NORMAL = normalize(vec3(0.0, 1.0, 0.0) + NORMAL * 0.35 + TANGENT.xyz * UV.x * 0.3);

	float seco = clamp(COLOR.b + (amplio.r - 0.5) * 1.3, 0.0, 1.0);
	vec3 punta = mix(color_punta, color_seco, seco * seco);
	punta *= 0.82 + 0.36 * COLOR.g;
	color = mix(color_pie, punta, mix(altura, 0.5, smoothstep(10.0, 34.0, lejos)));
	color *= 1.0 + (medio.r - 0.5) * 0.4;
}

void fragment() {
	ALBEDO = color;
	// Las caras traseras traen la normal invertida: se verían negras.
	NORMAL = normalize(FRONT_FACING ? NORMAL : -NORMAL);
	ROUGHNESS = 0.75;
	SPECULAR = 0.25;
	// Entre las briznas llega menos cielo.
	AO = mix(0.45, 1.0, altura);
	AO_LIGHT_AFFECT = 0.5;
}

void light() {
	float ndl = dot(NORMAL, LIGHT);
	vec3 luz = ATTENUATION * LIGHT_COLOR / PI;
	DIFFUSE_LIGHT += clamp((ndl + 0.25) / 1.25, 0.0, 1.0) * luz;
	// A contraluz las puntas se encienden.
	float traves = pow(clamp(dot(VIEW, -LIGHT), 0.0, 1.0), 4.0) * altura;
	DIFFUSE_LIGHT += traves * vec3(0.9, 1.0, 0.45) * 0.8 * luz;
}
