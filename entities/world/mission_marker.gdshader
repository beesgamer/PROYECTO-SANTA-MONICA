shader_type spatial;
// Aro rasante translúcido de los marcadores (misiones, tienda, guardado y taller). Es
// pintura sobre el suelo: opaco en el borde, casi invisible dentro. Sin pulso: con TIME, el editor redibujaría la ciudad sin parar.
// El color es un parámetro de instancia: todos los marcadores comparten el material.
render_mode unshaded, depth_draw_never, shadows_disabled;

// rgb = color; a = opacidad máxima del aro.
instance uniform vec4 marker_color : source_color = vec4(0.93, 0.79, 0.45, 0.35);
// Media anchura y media profundidad (m); en un aro redondo, x es el radio.
uniform vec2 half_size = vec2(1.5, 1.5);
uniform bool is_rectangle = false;
uniform float band_width = 0.12;
uniform float fill_ratio : hint_range(0.0, 1.0) = 0.22;

varying vec2 v_ground;

void vertex() {
	v_ground = VERTEX.xz;
}

void fragment() {
	// Distancia al borde, hacia dentro.
	vec2 to_side = half_size - abs(v_ground);
	float inset = is_rectangle ? min(to_side.x, to_side.y) : half_size.x - length(v_ground);
	float softness = max(fwidth(inset), 0.01);
	float band = 1.0 - smoothstep(band_width - softness, band_width + softness, inset);
	ALBEDO = marker_color.rgb;
	ALPHA = marker_color.a * mix(fill_ratio, 1.0, band) * 0.9;
}
