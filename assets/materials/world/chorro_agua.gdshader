shader_type spatial;
// Chorros de las fuentes (entities/world/fountain_jets.gd). Cada instancia es una cinta que mira a la
// cámara y sigue la parábola de su agua: INSTANCE_CUSTOM = velocidad de salida (m/s) y tiempo de
// vuelo; COLOR = grosor (m), rotura, fase y tipo (0 = chorro, 1 = círculo de espuma en la pila).
// El dibujo se calcula por el instante en que salió cada gota (tiempo - vuelo), así que el grano, el
// vaivén y las gotas sueltas viajan con el agua y se separan al caer, como en un chorro de verdad.
// Sin TIME: `tiempo` lo escribe DayNightCycle.
render_mode blend_mix, depth_draw_never, cull_disabled, skip_vertex_transform, shadows_disabled;

uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;
uniform vec3 tinte : source_color = vec3(0.76, 0.86, 0.91);
uniform float opacidad = 0.66;
uniform float gravedad = 9.8;
// Distancia (m) a la que los chorros terminan de desvanecerse.
uniform float alcance = 75.0;
uniform float tiempo = 0.0;

varying float vuelo;
varying float salida;
varying float rapidez;
varying flat vec4 dato;
varying float lejania;

void vertex() {
	dato = COLOR;
	vec3 origen = MODEL_MATRIX[3].xyz;
	vec3 camara = INV_VIEW_MATRIX[3].xyz;
	lejania = distance(origen, camara);
	vec3 punto;
	if (dato.a > 0.5) {
		// Disco sobre el agua.
		punto = origen + vec3(UV.x * 2.0 - 1.0, 0.0, UV.y * 2.0 - 1.0) * dato.x;
		vuelo = 0.0;
		salida = tiempo + dato.z * 17.0;
		rapidez = 1.0;
		NORMAL = mat3(VIEW_MATRIX) * vec3(0.0, 1.0, 0.0);
	} else {
		vuelo = UV.y * INSTANCE_CUSTOM.w;
		salida = tiempo - vuelo + dato.z * 37.0;
		vec3 inicial = mat3(MODEL_MATRIX) * INSTANCE_CUSTOM.xyz;
		// La bomba late y la boquilla tiembla: cada gota conserva el empujón con el que salió.
		float v0 = length(inicial);
		inicial *= 1.0 + 0.016 * sin(salida * 3.7) + 0.008 * sin(salida * 8.9);
		inicial += v0 * (0.004 + 0.012 * dato.y) * vec3(sin(salida * 8.1) + 0.5 * sin(salida * 14.3), 0.0, sin(salida * 6.7 + 2.0) + 0.5 * sin(salida * 12.1));
		punto = origen + inicial * vuelo;
		punto.y -= 0.5 * gravedad * vuelo * vuelo;
		vec3 velocidad = inicial - vec3(0.0, gravedad * vuelo, 0.0);
		rapidez = length(velocidad) + 0.001;
		vec3 hacia = normalize(camara - punto);
		vec3 lado = cross(velocidad / rapidez, hacia);
		lado = normalize(lado + vec3(1e-5, 0.0, 0.0));
		// Se adelgaza al acelerar y se abre al romperse. Nunca menos de medio píxel.
		float ancho = dato.x * (sqrt(clamp(v0 / rapidez, 0.4, 2.2)) + vuelo * (0.35 + 1.8 * dato.y));
		ancho = max(ancho, lejania * 0.0012);
		punto += lado * (UV.x - 0.5) * 2.0 * ancho;
		NORMAL = mat3(VIEW_MATRIX) * normalize(hacia + lado * (UV.x - 0.5) * 1.6);
	}
	VERTEX = (VIEW_MATRIX * vec4(punto, 1.0)).xyz;
}

void fragment() {
	float x = UV.x * 2.0 - 1.0;
	float alfa;
	if (dato.a > 0.5) {
		float r = length(UV * 2.0 - 1.0);
		vec2 giro = (UV - 0.5) * dato.x;
		float burbujas = texture(ruido, giro * 1.7 + vec2(salida * 0.11, -salida * 0.07)).r * 0.6
			+ texture(ruido, giro * 3.9 - vec2(salida * 0.17, salida * 0.13)).g * 0.4;
		alfa = smoothstep(0.42 + r * 0.38, 0.62 + r * 0.42, burbujas) * (1.0 - smoothstep(0.5, 1.0, r)) * 0.8;
		NORMAL = normalize(NORMAL);
	} else {
		// Hebras largas en el chorro entero; gotas cada vez más separadas al romperse.
		float a = texture(ruido, vec2(x * 0.11 + dato.z * 3.0, salida * 2.6)).r;
		float b = texture(ruido, vec2(x * 0.23 + dato.z * 5.0, salida * 6.3)).g;
		float grano = a * 0.5 + b * 0.5;
		float rotura = clamp(dato.y + vuelo * (0.25 + dato.y * 0.6), 0.0, 1.0);
		float cuerpo = 1.0 - x * x;
		float umbral = mix(0.16, 0.6, rotura);
		float denso = grano * (0.45 + 0.75 * cuerpo);
		alfa = smoothstep(umbral, umbral + 0.16, denso) * smoothstep(0.0, 0.35, cuerpo);
		// El chorro entero es casi transparente: solo blanquean los bordes y la espuma.
		float espuma = smoothstep(0.38, 0.72, denso) * 0.75 + x * x * 0.3 + rotura * 0.35;
		alfa *= clamp(0.12 + espuma * 0.8, 0.0, 1.0);
		alfa *= smoothstep(0.0, 0.02, UV.y) * (1.0 - smoothstep(0.96, 1.0, UV.y));
		NORMAL = normalize(NORMAL + vec3((a - 0.5) * 0.9, (b - 0.5) * 0.9, 0.0));
	}
	ALBEDO = tinte;
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	ALPHA = alfa * opacidad * (1.0 - smoothstep(alcance * 0.7, alcance, lejania));
}

void light() {
	// El agua rota deja pasar y dispersa la luz: brilla a contraluz.
	float directa = clamp(dot(NORMAL, LIGHT) * 0.5 + 0.5, 0.0, 1.0);
	float traves = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 3.0) * 1.4;
	DIFFUSE_LIGHT += (directa + traves) * ATTENUATION * LIGHT_COLOR / PI;
	vec3 medio = normalize(LIGHT + VIEW);
	SPECULAR_LIGHT += pow(clamp(dot(NORMAL, medio), 0.0, 1.0), 60.0) * 1.2 * ATTENUATION * LIGHT_COLOR / PI;
}
