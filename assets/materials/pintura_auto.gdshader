// Pintura de coche: base metalizada con barniz, juntas de puertas, cofre y cajuela, y polvo abajo.
// Las juntas se dibujan por posición en el espacio de BodyMesh (origen a 0.55 m del suelo): nítidas a
// cualquier distancia y sin textura. Los valores por defecto son los del sedán (tools/build_sedan.py);
// los demás vehículos traen los suyos en VehicleModel.paint_parameters.
shader_type spatial;

uniform vec4 paint : source_color = vec4(0.13, 0.36, 0.7, 1.0);
uniform float dust : hint_range(0.0, 1.0) = 0.45;
uniform vec3 door_lines = vec3(-0.815, 0.340, 1.02);  // z del inicio, la junta y el fin de las puertas (99 = no hay)
uniform float belt = 0.905;          // y de la cintura
uniform float sill = 0.275;          // y del borde inferior de las puertas
uniform float arch_radius = 0.46;
uniform vec2 fascia = vec2(-1.86, 1.88);
uniform vec2 hood = vec2(-2.05, -0.965);
uniform vec2 trunk = vec2(1.52, 2.04);    // 99 = sin cajuela
uniform vec2 gate = vec2(0.0);       // portón trasero: media anchura y borde inferior (0 = no hay)
uniform float tail_z = 1.9;
uniform vec2 fuel = vec2(1.45, 0.83);
uniform float bed_line = 99.0;       // z de la separación entre cabina y caja
uniform vec4 band_color : source_color = vec4(0.0);  // franja lateral (taxi); a = 0, sin franja
uniform vec2 band_y = vec2(0.0);
uniform sampler2D ruido : filter_linear_mipmap, repeat_enable;

varying vec3 p;
varying vec3 n;

void vertex() {
	p = VERTEX + vec3(0.0, 0.55, 0.0);
	n = NORMAL;
}

// Línea de 4 mm con suavizado por derivada; se funde cuando mide menos de un píxel.
float gap(float d, float px) {
	float w = 0.0024;
	return (1.0 - smoothstep(w, w + px * 1.2, abs(d))) * clamp(w * 2.5 / px, 0.0, 1.0);
}

float inside(float v, float a, float b) {
	return step(a, v) * step(v, b);
}

void fragment() {
	float px = max(length(fwidth(p)), 0.0002);
	vec3 an = abs(n);
	float line = 0.0;
	if (an.x > 0.55 && p.y < belt) {
		float doors = inside(p.y, sill, belt - 0.005);
		line = max(line, gap(p.z - door_lines.x, px) * doors);
		line = max(line, gap(p.z - door_lines.y, px) * doors);
		// La puerta trasera termina siguiendo el arco de la rueda.
		float rear = p.y > 0.60 ? p.z - door_lines.z : length(vec2(p.z - 1.35, p.y - 0.36)) - arch_radius;
		line = max(line, gap(rear, px) * doors * step(p.z, door_lines.z + 0.03) * step(door_lines.z, 50.0));
		line = max(line, gap(p.y - sill, px) * inside(p.z, door_lines.x, door_lines.z < 50.0 ? 0.90 : door_lines.y));
		// Salpicadera y fascias.
		line = max(line, gap(p.z - fascia.x, px) * step(p.y, belt - 0.105));
		line = max(line, gap(p.z - fascia.y, px) * step(p.y, belt - 0.045));
		line = max(line, gap((p.z - bed_line) * 0.4, px * 0.4));
		if (p.x > 0.0) {
			vec2 q = abs(p.zy - fuel) - vec2(0.055, 0.05);
			line = max(line, gap(length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 0.012, px));
		}
	}
	if (n.y > 0.5 && p.y < belt + 0.06) {
		float w = 0.745 - 0.02 * smoothstep(1.2, 2.1, abs(p.z));
		line = max(line, gap(abs(p.x) - w, px) * (inside(p.z, hood.x, hood.y) + inside(p.z, trunk.x, trunk.y)));
		line = max(line, gap(p.z - hood.y, px) * step(abs(p.x), w));
		line = max(line, gap(p.z - trunk.x, px) * step(abs(p.x), w));
	}
	if (an.z > 0.6 && p.z > tail_z && gate.x > 0.0) {
		line = max(line, gap(abs(p.x) - gate.x, px) * step(gate.y, p.y));
		line = max(line, gap(p.y - gate.y, px) * step(abs(p.x), gate.x));
	} else if (an.z > 0.6 && p.z > tail_z) {
		line = max(line, gap(p.y - 0.845, px) * step(abs(p.x), 0.725));
		line = max(line, gap(p.y - 0.56, px) * step(abs(p.x), 0.40));
	}
	vec3 grain = texture(ruido, p.zy * 1.3 + p.xx).rgb;
	float low = smoothstep(0.62, 0.22, p.y + (grain.r - 0.5) * 0.22);
	float dirt = clamp(low * 0.75 + (grain.b - 0.5) * 0.12, 0.0, 1.0) * dust;
	vec3 c = paint.rgb * (0.96 + 0.08 * grain.r);
	float band = band_color.a * inside(p.y, band_y.x, band_y.y) * step(0.55, an.x) * step(abs(p.z), 1.75);
	c = mix(c, band_color.rgb, band);
	c = mix(c, vec3(0.20, 0.165, 0.125), dirt);
	ALBEDO = mix(c, vec3(0.012), line);
	METALLIC = 0.28 * (1.0 - dirt) * (1.0 - line);
	ROUGHNESS = mix(0.40, 0.85, max(dirt, line));
	SPECULAR = 0.5;
	CLEARCOAT = 0.85 * (1.0 - dirt * 0.8) * (1.0 - line);
	CLEARCOAT_ROUGHNESS = 0.06 + 0.25 * dirt;
	AO = 1.0 - line * 0.8;
}
