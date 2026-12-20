shader_type spatial;
// Humo, polvo, fuego y explosiones: tarjeta que mira a la cámara con una secuencia simulada
// (flipbook). El humo recibe el sol, las sombras y el cielo como un volumen, así que no brilla de
// noche; el fuego se separa por su color y emite. Los bordes se funden contra lo que tocan.
// Se usa con partículas: INSTANCE_CUSTOM.y = vida (0..1), .z = cuadro inicial, .x = giro.
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled;

uniform sampler2D secuencia : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D profundidad : hint_depth_texture, filter_nearest, repeat_disable;
uniform vec2 cuadros = vec2(8.0, 8.0);
// Vueltas de la secuencia en la vida de la partícula. Con una sola empieza en el primer cuadro.
uniform float vueltas = 1.0;
uniform bool en_bucle = false;
// Parte de la secuencia que se salta al empezar (los primeros cuadros son una bola compacta).
uniform float desde : hint_range(0.0, 0.9) = 0.0;
uniform float densidad = 1.0;
// Aclara la secuencia para que el color final lo ponga la partícula.
uniform float claridad = 1.0;
// Brillo de la parte ardiente (0 = solo humo).
uniform float fuego = 0.0;
// Distancias (m) a las que se funde contra lo sólido y ante la cámara.
uniform float contacto = 0.5;
uniform float camara_cerca = 0.4;
uniform float camara_lejos = 1.6;

varying flat vec4 celdas;
varying flat float mezcla;
varying vec2 lado;

void vertex() {
	float total = cuadros.x * cuadros.y;
	float cuadro = mix(desde, 1.0, INSTANCE_CUSTOM.y) * vueltas * (en_bucle ? total : total - 1.0);
	if (en_bucle) {
		cuadro += floor(INSTANCE_CUSTOM.z * total);
	}
	float primero = floor(cuadro);
	float segundo = primero + 1.0;
	mezcla = cuadro - primero;
	if (en_bucle) {
		primero = mod(primero, total);
		segundo = mod(segundo, total);
	} else {
		primero = min(primero, total - 1.0);
		segundo = min(segundo, total - 1.0);
	}
	celdas = vec4(mod(primero, cuadros.x), floor(primero / cuadros.x), mod(segundo, cuadros.x), floor(segundo / cuadros.x));
	lado = UV * 2.0 - 1.0;

	float s = sin(INSTANCE_CUSTOM.x);
	float c = cos(INSTANCE_CUSTOM.x);
	float tamano = length(MODEL_MATRIX[0].xyz);
	VERTEX.xy = mat2(vec2(c, s), vec2(-s, c)) * VERTEX.xy * tamano;
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(
		vec4(normalize(INV_VIEW_MATRIX[0].xyz), 0.0),
		vec4(normalize(INV_VIEW_MATRIX[1].xyz), 0.0),
		vec4(normalize(INV_VIEW_MATRIX[2].xyz), 0.0),
		MODEL_MATRIX[3]);
	MODELVIEW_NORMAL_MATRIX = mat3(MODELVIEW_MATRIX);
	// Normal de esfera: el lado que da al sol queda claro y el contrario en sombra.
	NORMAL = normalize(vec3(mat2(vec2(c, s), vec2(-s, c)) * vec2(lado.x, -lado.y), 0.75));
}

void fragment() {
	vec4 a = texture(secuencia, (celdas.xy + UV) / cuadros);
	vec4 b = texture(secuencia, (celdas.zw + UV) / cuadros);
	vec4 color = mix(a, b, mezcla);

	float fondo = texture(profundidad, SCREEN_UV).r;
	vec4 punto = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, fondo, 1.0);
	float separacion = VERTEX.z - punto.z / punto.w;
	float alfa = clamp(color.a * densidad, 0.0, 1.0) * COLOR.a;
	// Algunos cuadros llegan al borde de su celda: sin esto se ve un corte recto.
	alfa *= 1.0 - smoothstep(0.78, 0.98, max(abs(lado.x), abs(lado.y)));
	alfa *= smoothstep(0.0, contacto, separacion);
	alfa *= smoothstep(camara_cerca, camara_lejos, -VERTEX.z);

	// Lo que arde es naranja o blanco muy claro; el humo es gris.
	float ardor = fuego > 0.0 ? smoothstep(0.04, 0.35, color.r - color.b * 0.6) : 0.0;
	ALBEDO = clamp(color.rgb * claridad, 0.0, 1.0) * COLOR.rgb * (1.0 - ardor);
	EMISSION = color.rgb * ardor * fuego * COLOR.rgb;
	NORMAL = normalize(NORMAL);
	ALPHA = alfa;
	ROUGHNESS = 1.0;
}

void light() {
	// Luz envolvente más la que atraviesa el humo cuando el sol queda detrás.
	float directa = clamp(dot(NORMAL, LIGHT) * 0.6 + 0.4, 0.0, 1.0);
	float traves = pow(clamp(dot(-VIEW, LIGHT), 0.0, 1.0), 5.0) * 0.5 * (1.0 - ALPHA);
	DIFFUSE_LIGHT += (directa + traves) * ATTENUATION * LIGHT_COLOR / PI;
}
