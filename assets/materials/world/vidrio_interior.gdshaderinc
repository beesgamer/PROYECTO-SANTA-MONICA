// Vidrio de escaparates y ventanas, común a calles_muros.gdshader y fachada_generica.gdshader.
// - Interior Mapping: detrás del plano del vidrio hay un cuarto de 4 x 3 x 4 m que no existe como malla.
//   interiores.png (tools/build_interiores.py) trae 8 cuartos vistos desde 4 m delante de su boca: RGB = color
//   y A = profundidad / 4 m. El rayo de la vista avanza por el cuarto hasta tocar esa profundidad, así que
//   mostradores, maniquíes y muebles se mueven con paralaje.
// - Reflejo: el del cielo lo pone el motor con su Fresnel (y el SSR donde esté activo); el de la calle de
//   enfrente sale de reflejo_calle.png, una panorámica hecha en el propio juego (tools/hornear_reflejo.gd).
// - luz_dia y encendidos los escribe DayNightCycle: de noche solo algunos cuartos tienen la luz prendida.

group_uniforms vidrio;
uniform sampler2D interiores : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D reflejo_calle : source_color, filter_linear_mipmap, repeat_enable, hint_default_transparent;
uniform float luz_dia : hint_range(0.0, 1.0) = 1.0;
uniform float encendidos : hint_range(0.0, 1.0) = 0.0;
uniform float tiendas_abiertas : hint_range(0.0, 1.0) = 0.0;
uniform float brillo_interior = 0.2;
uniform float brillo_noche = 0.85;
group_uniforms;

const vec3 CUARTO = vec3(4.0, 3.0, 4.0);
const float OJO = 4.0; // distancia de la cámara con que se hornearon

float azar(vec2 p) {
	p = fract(p * vec2(0.1031, 0.1030));
	p += dot(p, p.yx + 33.33);
	return fract((p.x + p.y) * p.x * 43.7);
}

vec2 uv_cuarto(vec3 p, float celda) {
	float k = OJO / (OJO + p.z);
	vec2 q = vec2(0.5 + p.x * k / CUARTO.x, 0.5 - (p.y - 1.5) * k / CUARTO.y);
	q = clamp(q, vec2(0.003), vec2(0.997)); // sin sangrado del cuarto vecino
	return (q + vec2(mod(celda, 4.0), floor(celda / 4.0))) * vec2(0.25, 0.5);
}

// p = punto del vidrio en el cuarto (x centrado, y desde el piso, en m); d = dirección de la vista con d.z > 0
// hacia dentro; huella = metros de vidrio por píxel; pasos = calidad del rayo.
vec3 ver_cuarto(vec3 p, vec3 d, float celda, float huella, int pasos) {
	vec3 lejos = vec3(d.x > 0.0 ? 2.0 : -2.0, d.y > 0.0 ? 3.0 : 0.0, CUARTO.z);
	vec3 t3 = (lejos - p) / (sign(d) * max(abs(d), vec3(1e-4)));
	float fin = max(min(t3.x, min(t3.y, t3.z)), 0.0);
	float a = 0.0;
	float b = fin;
	for (int i = 1; i <= pasos; i++) {
		float t = fin * float(i) / float(pasos);
		vec3 q = p + d * t;
		if (q.z > textureLod(interiores, uv_cuarto(q, celda), 0.0).a * CUARTO.z + 0.03) {
			b = t;
			break;
		}
		a = t;
	}
	for (int i = 0; i < 4; i++) {
		float t = 0.5 * (a + b);
		vec3 q = p + d * t;
		if (q.z > textureLod(interiores, uv_cuarto(q, celda), 0.0).a * CUARTO.z + 0.03) { b = t; } else { a = t; }
	}
	vec3 q = p + d * b;
	float lod = log2(max(huella * (1.0 + b * 0.25) * 256.0, 1.0));
	vec3 c = textureLod(interiores, uv_cuarto(q, celda), lod).rgb;
	// Entra más luz cerca del vidrio.
	return c * mix(1.2, 0.8, clamp(q.z / CUARTO.z, 0.0, 1.0));
}

// Cortina de tela: devuelve color y opacidad. x = -1..1 a lo ancho de la ventana.
vec4 cortina(float x, float metros, float suerte, float tono) {
	float abierta = suerte < 0.3 ? 0.0 : suerte < 0.75 ? mix(0.35, 0.7, fract(suerte * 37.0)) : 2.0;
	float tela = smoothstep(abierta - 0.01, abierta + 0.01, abs(x));
	float pliegue = 0.72 + 0.28 * sin(metros * 42.0 + sin(metros * 9.0) * 2.0);
	vec3 c = tono < 0.35 ? vec3(0.72, 0.68, 0.58) : tono < 0.6 ? vec3(0.5, 0.22, 0.16) : tono < 0.8 ? vec3(0.3, 0.4, 0.46) : vec3(0.75, 0.73, 0.7);
	return vec4(c * pliegue, tela);
}

// Luz que sale del vidrio. vidrio = (ancho, alto) en m, uv = 0..1 con y hacia arriba, base = altura del borde
// inferior sobre la banqueta, d = vista en ejes (derecha, arriba, dentro), id = centro de la ventana en el mundo.
vec3 interior_vidrio(vec2 vidrio, vec2 uv, float base, vec3 d, vec3 id, float huella, float distancia) {
	float r1 = azar(id.xz * 1.7 + id.y * 3.1);
	float r2 = azar(id.zx * 2.3 + 17.0 + id.y);
	float r3 = azar(id.xz * 0.9 + 51.0);
	bool tienda = base < 1.0 && vidrio.y > 1.5;
	// Los frentes muy anchos se parten en varios locales.
	float locales = ceil(vidrio.x / 6.5);
	float ux = uv.x * locales;
	r1 = fract(r1 + floor(ux) * 0.37);
	float x = (fract(ux) - 0.5) * vidrio.x / locales;
	float piso = tienda ? max(base, 0.0) : (vidrio.y > 1.9 ? 0.05 : 0.9);
	float escala = max(1.0, max(vidrio.x / locales / 3.8, (piso + vidrio.y) / 2.92));
	vec3 p = vec3(x, piso + uv.y * vidrio.y, 0.0) / escala;
	float celda = tienda ? floor(r1 * 4.999) : (base < 1.0 ? 3.0 : 5.0) + floor(r1 * (base < 1.0 ? 4.999 : 2.999));
	// La mitad de los cuartos, en espejo: ocho imágenes parecen dieciséis.
	float espejo = r2 < 0.5 && celda != 2.0 ? -1.0 : 1.0;
	p.x *= espejo;
	// Paralaje algo contenido: a ras del muro, un mapa de profundidad estira los bordes de los muebles.
	d.xy *= 0.75;
	vec3 color = ver_cuarto(p, vec3(d.x * espejo, d.y, d.z), celda, huella / escala, distancia < 22.0 ? 20 : 6);
	color *= mix(vec3(0.92, 0.97, 1.05), vec3(1.08, 1.0, 0.88), r3);
	float prendida = step(r2, tienda ? tiendas_abiertas : encendidos);
	// De noche cada foco tiene su color (cálido en casi todas las casas, frío en algunas tiendas) y su fuerza.
	float calidez = tienda ? smoothstep(0.25, 0.75, r3) : smoothstep(-0.5, 0.35, r3);
	vec3 foco = mix(vec3(0.9, 1.0, 1.06), vec3(1.25, 0.88, 0.52), calidez) * mix(0.65, 1.2, fract(r3 * 7.0));
	color *= mix(foco, vec3(1.0), luz_dia);
	// Tienda cerrada: queda una luz de noche al fondo.
	float apagada = tienda ? 0.035 : 0.012;
	float luz = mix(prendida > 0.5 ? brillo_noche : apagada, brillo_interior * mix(0.75, 1.15, r3), luz_dia);
	if (!tienda) {
		float dentro = x + d.x / max(d.z, 0.2) * 0.1;
		vec4 tela = cortina(dentro / (0.5 * vidrio.x), dentro, r2, r3);
		color = mix(color, tela.rgb * mix(0.8, 1.15, luz_dia), tela.a);
	}
	return color * luz;
}

// Calle reflejada: rgb ya con la luz del día, a = cuánto tapa al cielo.
vec4 calle_reflejada(vec3 reflejo, vec3 mundo) {
	vec2 uv = vec2(atan(reflejo.x, -reflejo.z) / TAU + 0.5 + (mundo.x + mundo.z) * 0.004, acos(clamp(reflejo.y, -1.0, 1.0)) / PI);
	vec4 c = textureLod(reflejo_calle, uv, 1.5);
	return vec4(c.rgb * mix(0.02, 1.0, luz_dia), c.a);
}
