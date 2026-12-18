shader_type spatial;
// Material único de todos los pickups: el color viene en los vértices y el resaltado es
// un parámetro de instancia (0 = apagado), así que no hay materiales por objeto.

instance uniform float highlight : hint_range(0.0, 1.0) = 0.0;
uniform float highlight_energy : hint_range(0.0, 2.0) = 0.45;

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.8;
	EMISSION = COLOR.rgb * highlight * highlight_energy;
}
