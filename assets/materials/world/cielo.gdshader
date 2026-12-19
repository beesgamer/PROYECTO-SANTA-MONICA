// Cielo: degradado por hora + disco y halo del sol + nubes fotografiadas; de noche, luna con manchas,
// estrellas y el resplandor cálido de la ciudad sobre el horizonte (también tiñe la bruma y las nubes).
// nubes.png sale de un HDRI (Poly Haven, CC0): R = luz de la nube, G = cobertura, medio cielo.
// Los cuatro colores los escribe DayNightCycle. Sin TIME: si el cielo cambiara cada frame,
// Godot recalcularía la radiancia en cada uno.
shader_type sky;

uniform vec3 sky_top_color : source_color = vec3(0.12, 0.29, 0.62);
uniform vec3 sky_horizon_color : source_color = vec3(0.62, 0.74, 0.86);
uniform vec3 ground_horizon_color : source_color = vec3(0.55, 0.55, 0.52);
uniform vec3 ground_bottom_color : source_color = vec3(0.25, 0.24, 0.22);
uniform vec3 cloud_light : source_color = vec3(1.0, 0.97, 0.92);
uniform vec3 cloud_shadow : source_color = vec3(0.42, 0.5, 0.62);
uniform float cloud_energy = 1.35;
uniform float cloud_amount : hint_range(0.0, 1.0) = 1.0;
uniform float yaw = 0.0; // gira las nubes: 0.595 es el sol de la foto
uniform float noche : hint_range(0.0, 1.0) = 0.0;
uniform vec3 luz_ciudad : source_color = vec3(0.3, 0.225, 0.16);
uniform sampler2D nubes : repeat_enable, filter_linear_mipmap;

const float RADIO_LUNA = 0.0165; // radianes: algo mayor que la real, como se recuerda a simple vista

vec3 azar3(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.xxy + p.yxx) * p.zyx);
}

// Una estrella en unas pocas celdas de una retícula sobre la esfera.
vec3 estrellas(vec3 dir) {
	vec3 celda = floor(dir * 70.0);
	vec3 r = azar3(celda + 200.0);
	if (r.x > 0.09) { return vec3(0.0); }
	vec3 centro = normalize((celda + 0.3 + 0.4 * azar3(celda + 331.0)) / 70.0);
	float brillo = 0.12 + 0.9 * pow(r.y, 6.0);
	float punto = 1.0 - smoothstep(0.0003, 0.0011 + 0.0006 * brillo, distance(dir, centro));
	return mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.85, 0.68), r.z) * punto * brillo;
}

// rgb = cara de la luna, a = disco.
vec4 luna(vec3 dir, vec3 hacia) {
	vec3 derecha = normalize(cross(vec3(0.0, 1.0, 0.0), hacia));
	vec2 p = vec2(dot(dir, derecha), dot(dir, cross(hacia, derecha))) / RADIO_LUNA;
	float r = length(p);
	if (r > 1.1 || dot(dir, hacia) < 0.0) { return vec4(0.0); }
	float mares = 0.0;
	mares += 1.0 - smoothstep(0.12, 0.42, distance(p, vec2(-0.32, 0.36)));
	mares += 1.0 - smoothstep(0.08, 0.32, distance(p, vec2(0.2, 0.42)));
	mares += 1.0 - smoothstep(0.1, 0.36, distance(p, vec2(0.42, 0.12)));
	mares += 1.0 - smoothstep(0.15, 0.5, distance(p, vec2(-0.5, -0.12)));
	mares += 1.0 - smoothstep(0.06, 0.28, distance(p, vec2(-0.12, -0.36)));
	vec3 cara = vec3(1.0, 0.95, 0.86) * mix(1.0, 0.62, min(mares, 1.0)) * mix(1.0, 0.8, r * r);
	return vec4(cara, 1.0 - smoothstep(0.94, 1.04, r));
}

void sky() {
	float up = EYEDIR.y;
	vec3 color;
	if (up >= 0.0) {
		float t = 1.0 - pow(1.0 - up, 3.2);
		color = mix(sky_horizon_color, sky_top_color, t);
		float facing = LIGHT0_ENABLED ? max(dot(EYEDIR, LIGHT0_DIRECTION), 0.0) : 0.0;
		float power = LIGHT0_ENABLED ? min(LIGHT0_ENERGY, 1.5) : 0.0;
		// Dispersión hacia el sol: aclara y calienta ese lado del cielo.
		color += LIGHT0_COLOR * power * (0.10 * pow(facing, 6.0) + 0.22 * pow(facing, 60.0));
		color += luz_ciudad * noche * pow(1.0 - up, 7.0);
		vec2 uv = vec2(atan(EYEDIR.x, -EYEDIR.z) / TAU + 0.5 + yaw, acos(clamp(up, 0.0, 1.0)) / (PI * 0.5));
		vec2 n = textureLod(nubes, uv, 0.0).rg;
		vec3 cloud = mix(cloud_shadow, cloud_light * cloud_energy, n.r);
		cloud += LIGHT0_COLOR * power * 0.5 * pow(facing, 24.0) * n.r;
		cloud += luz_ciudad * noche * 0.35 * pow(1.0 - up, 3.0) * (1.0 - n.r * 0.5);
		// Cerca del horizonte la bruma se come las nubes.
		float cover = n.g * cloud_amount * smoothstep(0.0, 0.14, up);
		if (!AT_CUBEMAP_PASS && noche > 0.01) {
			color += estrellas(EYEDIR) * noche * smoothstep(0.04, 0.3, up) * (1.0 - 0.8 * pow(facing, 12.0));
		}
		color = mix(color, cloud, cover);
		if (!AT_CUBEMAP_PASS && LIGHT0_ENABLED && noche > 0.5) {
			vec4 cara = luna(EYEDIR, LIGHT0_DIRECTION);
			color = mix(color, cara.rgb * 1.5, cara.a * smoothstep(0.0, 0.25, power) * (1.0 - cover * 0.85));
		} else if (!AT_CUBEMAP_PASS && LIGHT0_ENABLED) {
			float disc = smoothstep(0.99994, 0.99998, dot(EYEDIR, LIGHT0_DIRECTION));
			color += LIGHT0_COLOR * power * disc * 30.0 * (1.0 - cover * 0.9);
		}
	} else {
		color = mix(ground_horizon_color, ground_bottom_color, 1.0 - pow(1.0 + up, 6.0));
		color += luz_ciudad * noche * 0.5 * pow(1.0 + up, 7.0);
	}
	COLOR = color;
}
