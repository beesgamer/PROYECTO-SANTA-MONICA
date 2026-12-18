// Material compartido por todos los cuerpos (peatones, policías y jugador, HumanoidBody).
// El color de cada pieza es un parámetro de instancia (set_instance_shader_parameter):
// variedad sin duplicar materiales ni romper el agrupado de dibujo.
shader_type spatial;

instance uniform vec4 body_color : source_color = vec4(0.8, 0.8, 0.8, 1.0);

void fragment() {
	// Trama de tela muy suave y oclusión en las caras que miran abajo (axilas, entrepierna).
	float weave = 0.97 + 0.03 * sin(UV.x * 600.0) * sin(UV.y * 400.0);
	float down = clamp(-NORMAL.y, 0.0, 1.0);
	ALBEDO = body_color.rgb * weave;
	ROUGHNESS = 0.82;
	SPECULAR = 0.3;
	AO = 1.0 - down * 0.35;
	AO_LIGHT_AFFECT = 0.4;
	// La piel transmite algo de luz por los bordes.
	BACKLIGHT = body_color.rgb * 0.08;
}
