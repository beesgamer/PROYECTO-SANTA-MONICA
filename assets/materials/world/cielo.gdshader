// Cielo: degradado por hora + disco y halo del sol + nubes fotografiadas.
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
uniform sampler2D nubes : repeat_enable, filter_linear_mipmap;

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
		vec2 uv = vec2(atan(EYEDIR.x, -EYEDIR.z) / TAU + 0.5 + yaw, acos(clamp(up, 0.0, 1.0)) / (PI * 0.5));
		vec2 n = textureLod(nubes, uv, 0.0).rg;
		vec3 cloud = mix(cloud_shadow, cloud_light * cloud_energy, n.r);
		cloud += LIGHT0_COLOR * power * 0.5 * pow(facing, 24.0) * n.r;
		// Cerca del horizonte la bruma se come las nubes.
		float cover = n.g * cloud_amount * smoothstep(0.0, 0.14, up);
		color = mix(color, cloud, cover);
		if (!AT_CUBEMAP_PASS && LIGHT0_ENABLED) {
			float disc = smoothstep(0.99994, 0.99998, dot(EYEDIR, LIGHT0_DIRECTION));
			color += LIGHT0_COLOR * power * disc * 30.0 * (1.0 - cover * 0.9);
		}
	} else {
		color = mix(ground_horizon_color, ground_bottom_color, 1.0 - pow(1.0 + up, 6.0));
	}
	COLOR = color;
}
